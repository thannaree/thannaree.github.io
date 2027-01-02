#!/usr/bin/env python3
"""Build Bow's static website from validated, hierarchical photo content."""
import argparse
import hashlib
import html
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlparse

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent
GALLERIES = ("macro", "animals", "landscape", "fireworks")
CATEGORIES = (*GALLERIES, "travel", "profile")
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
ICON = '<span class="zoom-icon" aria-hidden="true"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" focusable="false" aria-hidden="true"><path d="M14 4h6v6M20 4l-7 7M10 20H4v-6M4 20l7-7"/></svg></span>'
MARKER = ".bow-generated"


def read_json(path):
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ValueError(f"{path}: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{path}: expected a JSON object")
    return value


def alt_text(value, context):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{context}: required nonempty descriptive alt text")
    return value.strip()


def sort_order(value, context):
    if type(value) is not int or value < 0:
        raise ValueError(f"{context}: order must be a nonnegative integer")
    return value


def blob_sha(path):
    data = path.read_bytes()
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def read_catalog(root):
    catalog, slugs, expected_metadata, errors = {}, {}, set(), []
    photos = root / "photos"
    for path in sorted(photos.rglob("*")):
        if not path.is_file():
            continue
        key = path.relative_to(photos).as_posix()
        if path.name in {".gitkeep", ".DS_Store"} or path.suffix.lower() == ".json":
            continue
        if path.suffix.lower() not in EXTENSIONS:
            errors.append(f"{key}: unsupported image format; use JPG, PNG or WebP")
            continue
        if path.relative_to(photos).parts[0] not in CATEGORIES or "/" not in key:
            errors.append(f"{key}: put the photo inside a supported category folder")
            continue
        meta_path = path.with_suffix(".json")
        expected_metadata.add(meta_path)
        try:
            meta = read_json(meta_path)
            alt = alt_text(meta.get("alt"), meta_path)
            order = sort_order(meta.get("order", 1000000000), meta_path)
            slug = re.sub(r"[^a-z0-9]+", "-", path.stem.lower()).strip("-")
            if not slug or slug.endswith("-thumb"):
                raise ValueError(f"{key}: invalid image name (reserved -thumb suffix)")
            if slug in slugs:
                raise ValueError(f"{key}: output filename conflicts with {slugs[slug]}; rename one photo")
            slugs[slug] = key
            with Image.open(path) as image:
                image.verify()
            catalog[key] = {"source": path, "meta": meta, "alt": alt, "order": order,
                            "slug": slug, "category": key.split("/")[0]}
        except (ValueError, OSError, Image.DecompressionBombError) as exc:
            errors.append(str(exc))
    for path in sorted(photos.rglob("*.json")):
        if path not in expected_metadata:
            errors.append(f"{path}: metadata has no matching photo")
    if errors:
        raise ValueError("Photo validation failed:\n  " + "\n  ".join(errors))
    return catalog


def lookup(catalog, key, context, category=None):
    if not isinstance(key, str) or key not in catalog:
        raise ValueError(f"{context}: unknown photo reference {key!r}")
    if category and catalog[key]["category"] != category:
        raise ValueError(f"{context}: expected a photo from {category}")
    return catalog[key]


def ordered(items):
    return sorted(items, key=lambda pair: (pair[1]["order"], pair[0].casefold(), pair[0]))


def write_images(root, stage, catalog):
    dest = stage / "assets" / "redesign"
    dest.mkdir(parents=True, exist_ok=True)
    for item in catalog.values():
        source, slug = item["source"], item["slug"]
        full, thumb = dest / f"{slug}.webp", dest / f"{slug}-thumb.webp"
        preserved_thumb = root / "legacy-thumbnails" / f"{slug}.webp"
        saved_hash = item["meta"].get("preservedSourceBlob")
        if (source.suffix.lower() == ".webp" and saved_hash and preserved_thumb.is_file()
                and blob_sha(source) == saved_hash):
            # Seeded WebPs are already optimized. Preserve their exact bytes.
            shutil.copyfile(source, full)
            shutil.copyfile(preserved_thumb, thumb)
        else:
            with Image.open(source) as raw:
                full_image = ImageOps.exif_transpose(raw)
                full_image = full_image.convert("RGBA" if "A" in full_image.getbands() else "RGB")
                full_image.thumbnail((1800, 1800), Image.Resampling.LANCZOS)
                full_image.save(full, "WEBP", quality=85, method=6)
                preview = full_image.copy()
                preview.thumbnail((740, 740), Image.Resampling.LANCZOS)
                preview.save(thumb, "WEBP", quality=82, method=6)
        for label, path in (("full", full), ("thumb", thumb)):
            with Image.open(path) as image:
                item[label] = {"url": path.relative_to(stage).as_posix(), "size": image.size}


def escape(value):
    return html.escape(str(value), quote=True)


def image_tag(photo, variant="thumb", eager=False, alt=None):
    info = photo[variant]
    width, height = info["size"]
    attributes = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    alt = photo["alt"] if alt is None else alt
    return (f'<img class="" src="{escape(info["url"])}" width="{width}" height="{height}" '
            f'alt="{escape(alt)}" {attributes}>')


def card(photo):
    return (f'<figure class="photo-card"><a class="photo-link" href="{escape(photo["full"]["url"])}" '
            f'data-photo aria-label="Enlarge: {escape(photo["alt"])}">'
            + image_tag(photo) + ICON + "</a></figure>")


def settings(root, catalog):
    site = read_json(root / "site.json")
    home = read_json(root / "homepage.json")
    travel = read_json(root / "travel.json")
    url = site.get("baseUrl")
    parsed = urlparse(url) if isinstance(url, str) else None
    if not parsed or parsed.scheme != "https" or not parsed.netloc or parsed.query or parsed.fragment:
        raise ValueError("site.json: baseUrl must be the HTTPS site URL, without query or fragment")
    if type(site.get("noIndex")) is not bool:
        raise ValueError("site.json: noIndex must be true or false")
    lookup(catalog, site.get("aboutPortrait"), "site.json: aboutPortrait", "profile")
    lookup(catalog, home.get("portrait"), "homepage.json: portrait", "profile")
    featured = home.get("featuredCollections")
    if not isinstance(featured, dict) or set(featured) != set(GALLERIES):
        raise ValueError("homepage.json: featuredCollections must contain the four gallery categories")
    for cat, key in featured.items():
        lookup(catalog, key, f"homepage.json: {cat}", cat)
    lookup(catalog, home.get("featuredTravel"), "homepage.json: featuredTravel")
    lookup(catalog, travel.get("featured"), "travel.json: featured")
    cross = travel.get("crossListed", [])
    if not isinstance(cross, list):
        raise ValueError("travel.json: crossListed must be an array")
    seen = set()
    for entry in cross:
        if not isinstance(entry, dict):
            raise ValueError("travel.json: crossListed entry must be an object")
        key = entry.get("photo")
        photo = lookup(catalog, key, "travel.json: crossListed")
        if photo["category"] == "travel" or key in seen:
            raise ValueError(f"travel.json: repeated travel photo {key}")
        seen.add(key)
        sort_order(entry.get("order", 1000000000), "travel.json")
        if "alt" in entry:
            alt_text(entry["alt"], "travel.json")
    return site, home, travel


def render(root, stage, catalog, site, home, travel):
    categories = {cat: ordered([(k, v) for k, v in catalog.items() if v["category"] == cat])
                  for cat in GALLERIES}
    values = {
        "BASE_URL": escape(site["baseUrl"].rstrip("/")),
        "ROBOTS": '<meta name="robots" content="noindex, nofollow">' if site["noIndex"] else "",
        "HOME_PORTRAIT": image_tag(catalog[home["portrait"]], "full", eager=True),
        "HOME_TRAVEL": image_tag(catalog[home["featuredTravel"]], "full"),
        "ABOUT_PORTRAIT": image_tag(catalog[site["aboutPortrait"]], "full", eager=True),
        "TRAVEL_FEATURE": image_tag(catalog[travel["featured"]], "full", eager=True),
    }
    for cat, entries in categories.items():
        values["GALLERY_" + cat.upper()] = "".join(card(photo) for _, photo in entries)
        values["HOME_" + cat.upper()] = image_tag(catalog[home["featuredCollections"][cat]])
    first = next(photo for cat in GALLERIES for _, photo in categories[cat])
    values["FIRST_PHOTO_THUMB"] = escape(first["thumb"]["url"])
    travel_items = [(key, photo["order"], photo, photo["alt"])
                    for key, photo in catalog.items() if photo["category"] == "travel"]
    for entry in travel.get("crossListed", []):
        photo = catalog[entry["photo"]]
        travel_items.append((entry["photo"], entry.get("order", 1000000000), photo, entry.get("alt", photo["alt"])))
    travel_items.sort(key=lambda item: (item[1], item[0].casefold(), item[0]))
    values["TRAVEL_GRID"] = "".join("<figure>" + image_tag(photo, alt=alt) + "</figure>"
                                    for _, _, photo, alt in travel_items)
    for template in sorted((root / "templates").glob("*.html")):
        original = template.read_text(encoding="utf-8")
        def replace(match):
            token = match.group(1)
            if token not in values:
                raise ValueError(f"{template}: unknown template token {token}")
            return values[token]
        output = re.sub(r"\{\{([A-Z_]+)\}\}", replace, original)
        (stage / template.name).write_text(output, encoding="utf-8")


def build(root, output):
    root = Path(root).resolve()
    output = Path(output).resolve()
    if output == root or output in root.parents or any(
            output == root / name or root / name in output.parents
            for name in ("photos", "static", "templates", "legacy-thumbnails", ".github")):
        raise ValueError("Choose a dedicated output directory, such as dist")
    if output.exists() and not (output / MARKER).is_file():
        raise ValueError(f"{output}: refusing to overwrite a directory not created by this generator")
    catalog = read_catalog(root)
    site, home, travel = settings(root, catalog)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".bow-build-", dir=output.parent) as temporary:
        stage = Path(temporary) / "site"
        shutil.copytree(root / "static", stage)
        write_images(root, stage, catalog)
        render(root, stage, catalog, site, home, travel)
        (stage / ".nojekyll").touch()
        (stage / MARKER).touch()
        # A broken validation or render never replaces the previous build.
        if output.exists():
            shutil.rmtree(output)
        stage.rename(output)
    gallery_count = sum(photo["category"] in GALLERIES for photo in catalog.values())
    print(f"Built {gallery_count} gallery photographs, {len(catalog)} total source photographs -> {output}")
    return catalog


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    try:
        build(ROOT, args.output)
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        print(f"BUILD FAILED: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
