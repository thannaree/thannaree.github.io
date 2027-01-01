# Bow's photo portfolio — content-driven website

This folder is a complete, portable source project. **You do not edit the generated HTML to add photos.** The generator turns your source photos, metadata, homepage selection and templates into a static site. The current review site is the baseline; existing optimized gallery photographs and thumbnails were preserved without recompression.

## Publish a new photograph

1. Open `photos/` in your GitHub repository.
2. Choose the correct folder: `macro/`, `animals/`, `landscape/`, `fireworks/` or `travel/`. You can also create subfolders within these categories. `profile/` is for portraits used by the homepage and About page, not a gallery.
3. Upload the photo (JPG/JPEG, PNG or WebP), and create a JSON file alongside it with the same name but the extension `.json`. Example: `my-flower.jpg` and `my-flower.json`.

```json
{
  "alt": "A bee resting on the yellow center of a white flower.",
  "order": 5
}
```

- **alt is required.** Describe the subject of the photograph for someone who cannot see it. A filename by itself is not a description.
- order is optional. Lower numbers appear first; unordered photos appear at the end, alphabetically. Changing order does not change the photo itself.
- Each photo and metadata file must have a distinct base name. Output filenames are normalized to lower case with hyphens; if two names collide, rename one. Do not use names ending in `-thumb` (reserved for generated thumbnails).
- Upload the photo and metadata in the same commit if possible. If committed separately, the interim build will fail safely until the metadata is present.
- Commit the changes. The workflow validates the source, creates WebP full-size (up to 1800 pixels on the long side) and thumbnail (up to 740 pixels) versions, generates the site and publishes. It does not upscale, stretch or crop photographs in processing. New exports omit camera EXIF metadata. Existing migration WebPs are copied unchanged.
- To remove a photo, delete both the photo and its JSON file. If it is featured on the homepage/about/travel page, update that selection before committing the removal.

### Homepage and other featured images

Edit `homepage.json` to change the portrait, each category cover, or featured travel image. Use paths relative to the `photos/` directory, including the extension, just as in the existing config. You can reference the same photo more than once.

`site.json` controls the About portrait, site's public URL and indexing flag. `travel.json` defines the featured travel photo and optional cross-listed photos from other folders, so a landscape photo can appear on the Travel page without uploading a duplicate. New photos in the travel folder appear automatically. Cross-listed items can have an optional context-specific alt description and order.

## Transfer the project to your own GitHub Pages repository

When ready to launch, copy **the contents of this entire folder** into the root of your own repository (`thannaree/thannaree.github.io`) on a new branch first. The hidden `.github/workflows/pages.yml` folder is important: workflow files must be at the root of the GitHub repository, not nested under a site directory. Keep a backup of the original site/photos. The generator only publishes `dist/` and does not delete the old original photos from Git; move or archive old source files as desired, avoiding collisions with the new `photos/` directory. Only the new categorized photo folders should live under this project's `photos/`; keep the old uncategorized originals elsewhere (for example `archive-original-photos/`, or in a separate backup). Do not commit `dist/` or a virtual environment.

1. Change `site.json` → `baseUrl` to `https://thannaree.github.io`. Leave `noIndex` true for testing; set it false when ready for search engines.
2. Merge the new site into your intended publishing branch (main or master). If the original repository uses a different branch, edit the workflow's branch trigger accordingly.
3. In your repository, go to **Settings → Pages → Build and deployment → Source → GitHub Actions**. This allows the workflow to publish the generated site rather than treating the source folder as the website.
4. If required, enable Actions in Settings → Actions → General, and allow the default GitHub Pages environment to deploy from your publishing branch.
5. In the Actions tab, select **Build and publish Bow's site**. Run it manually if it hasn't already run. Review the build and deployment results. Your original site may remain live until the first successful new deployment.
6. Future commits to the publishing branch run the workflow automatically. If metadata or configuration is invalid, the build stops before deploying; the last successfully deployed site remains online. Read the failed step's error message, fix the file, and commit again.

Do this only when approved for launch. This workflow uses a standard hosted Linux runner; the public repository's standard runner minutes are free under GitHub's normal billing terms. It does not need a paid service or API key.

## Files for maintainers

- `photos/` — source images and companion metadata. The 21 seed photos include 17 galleries, two profile photos and two travel-only photos. Phuket and the Phitsanulok sunset are cross-used from Landscape.
- `homepage.json`, `travel.json`, `site.json` — selection and site settings.
- `templates/` — the current HTML design, with generated gallery/featured-image tokens.
- `static/` — CSS, JavaScript, favicon and social preview.
- `legacy-thumbnails/` — initial optimized preview files used only when the corresponding preserved source blob hash still matches. New photos do not need this folder or a preservedSourceBlob field. Do not edit migration hash fields.
- `build.py` — validation, image conversion and static generation.
- `test_pipeline.py` — automated addition, removal, required metadata, featured selections and travel tests.
- `.github/workflows/pages.yml` — portable production workflow; only activate Pages in Bow's repository when approved.
- `dist/` — generated site, safe to discard/rebuild; do not edit.

## Build locally (optional)

Install Python 3.12, then:

```sh
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python test_pipeline.py
python build.py
python -m http.server 8000 --directory dist
```

Visit http://localhost:8000 in your browser. The generator refuses to overwrite a directory it did not create. Validation failures leave the prior local output in place.

## Review branch versus your own site

In Michael's review repository, a separate root-level workflow runs only on the `thannaree-content-pipeline` branch and produces a downloadable test artifact without deploying or touching his existing site's Pages configuration. That test-only workflow is not part of this portable folder. The production workflow inside this folder is the one to transfer to your own repository. The test workflow also uploads a `bow-transfer-package` artifact containing a standalone `bow-source.zip` archive, including the hidden workflow directory. Extract it and copy the contents of `bow-site/` to your repository root. The original parity check runs while the seed content remains unchanged; actual additions or changes run the lifecycle tests without comparing against the historic fixed gallery.

The first migration intentionally preserves the current design. A byte-identical duplicate sunset image is represented once in the source and reused in the Travel gallery. Changing the public URL or indexing flag is an intentional launch-time change.
