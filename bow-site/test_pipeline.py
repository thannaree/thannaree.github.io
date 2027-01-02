#!/usr/bin/env python3
"""Pipeline regression tests: baseline parity, validation, addition, removal, homepage."""
import argparse
import difflib
import hashlib
import json
import shutil
import tempfile
from pathlib import Path

from PIL import Image
from build import build, GALLERIES, ROOT


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parity(output, baseline):
    names = ("index.html", "about.html", "photography.html", "travel.html",
             "contact.html", "photo_showcase.html", "trip.html")
    for name in names:
        expected = (baseline / name).read_text(encoding="utf-8")
        # One existing sunset file was a byte-identical duplicate. Reference the
        # same landscape photo from both places instead of publishing two files.
        if name == "travel.html":
            expected = expected.replace("thai-sunset-thumb.webp", "phitsanulok-sunset-thumb.webp")
        actual = (output / name).read_text(encoding="utf-8")
        if expected != actual:
            diff = "\n".join(difflib.unified_diff(expected.splitlines(), actual.splitlines(),
                                                   fromfile=f"review/{name}", tofile=f"generated/{name}", n=0))
            raise AssertionError(f"Baseline HTML differs: {name}\n{diff[:5000]}")
    for path in sorted(output.rglob("*")):
        if path.is_file() and path.suffix in {".webp", ".jpg", ".png", ".css", ".js"}:
            relative = path.relative_to(output)
            original = baseline / relative
            check(original.is_file() and digest(path) == digest(original), f"Baseline asset differs: {relative}")
    print("PASS: all seven HTML pages match the existing review (one deduplicated sunset URL); all generated assets byte-identical.")


def run(baseline=None):
    with tempfile.TemporaryDirectory() as work:
        work = Path(work)
        source = work / "source"
        shutil.copytree(ROOT, source, ignore=shutil.ignore_patterns("dist", ".git", "__pycache__", ".venv"))
        output = work / "dist"
        catalog = build(source, output)
        expected_count = sum(photo["category"] in GALLERIES for photo in catalog.values())
        page = output / "photography.html"
        original = digest(page)
        check(page.read_text().count(" data-photo ") == expected_count, "initial gallery count")
        if baseline:
            check(expected_count == 17, "baseline should contain 17 gallery photos")
            parity(output, baseline)
        filename = "pipeline-test-example.jpg"
        photo = source / "photos" / "macro" / filename
        check(not photo.exists(), "test filename already exists")
        Image.new("RGB", (1000, 600), "#8565a5").save(photo)
        try:
            build(source, output)
        except ValueError as exc:
            check("pipeline-test-example.json" in str(exc), "missing metadata should identify filename")
        else:
            raise AssertionError("missing metadata unexpectedly passed")
        check(digest(page) == original, "failed build changed previous output")
        print("PASS: missing metadata rejects build; previous output untouched.")
        meta = photo.with_suffix(".json")
        meta.write_text(json.dumps({"alt": "Test image & description", "order": 10000000}), encoding="utf-8")
        build(source, output)
        text = page.read_text()
        check(text.count(" data-photo ") == expected_count + 1, "addition count")
        macro = text.split('id="macro" data-gallery', 1)[1].split("</section>", 1)[0]
        check("pipeline-test-example.webp" in macro and "Test image &amp; description" in macro, "correct category and escaped alt")
        for variant, expected_size in (("", (1000, 600)), ("-thumb", (740, 444))):
            path = output / "assets" / "redesign" / f"pipeline-test-example{variant}.webp"
            with Image.open(path) as image:
                check(image.size == expected_size, "optimized image dimensions")
        print("PASS: new photo is optimized and automatically added to the right category.")
        homefile = source / "homepage.json"
        original_home = homefile.read_bytes()
        config = json.loads(original_home)
        config["featuredCollections"]["macro"] = "macro/" + filename
        homefile.write_text(json.dumps(config), encoding="utf-8")
        build(source, output)
        check('src="assets/redesign/pipeline-test-example-thumb.webp"' in (output / "index.html").read_text(), "homepage change")
        print("PASS: homepage.json changes the featured photo.")
        photo.unlink()
        meta.unlink()
        try:
            build(source, output)
        except ValueError as exc:
            check("unknown photo reference" in str(exc), "dangling homepage reference should fail")
        else:
            raise AssertionError("deleted featured photo unexpectedly passed")
        homefile.write_bytes(original_home)
        build(source, output)
        check(digest(page) == original, "delete did not restore original gallery")
        check(not (output / "assets" / "redesign" / "pipeline-test-example.webp").exists(), "stale generated photo")
        print("PASS: dangling homepage reference rejects build; removing photo+metadata removes gallery entry and assets.")
        # Travel folders use the same required metadata and automatically feed travel.
        travel_test = source / "photos" / "travel" / "pipeline-test-travel.png"
        Image.new("RGB", (400, 300), "#818ba2").save(travel_test)
        travel_test.with_suffix(".json").write_text(json.dumps({"alt": "Test travel photograph"}), encoding="utf-8")
        build(source, output)
        check("pipeline-test-travel-thumb.webp" in (output / "travel.html").read_text(), "travel addition")
        check("pipeline-test-travel.webp" not in page.read_text(), "travel leaked into photography")
        print("PASS: travel photos automatically appear on the Travel page.")
    print("All pipeline tests passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline", type=Path)
    args = parser.parse_args()
    run(args.baseline.resolve() if args.baseline else None)
