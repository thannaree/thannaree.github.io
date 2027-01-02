# Bow's photo portfolio — content-driven website

This folder is a complete, portable source project. **You do not edit the generated HTML to add photos.** The generator turns your source photos, metadata, homepage selection and templates into a static site. The [ICSC-Corp review website](https://icsc-corp.github.io/bow-portfolio/) is the visual baseline; existing optimized gallery photographs and thumbnails were preserved without recompression.

## Cutover from pull request #2 (recommended for Bow's existing repository)

This PR intentionally adds the new project under `bow-site/` alongside the original site. **Merging PR #2 by itself does not activate the redesign.** The old root-level HTML, photographs, other assets and current Pages settings are unchanged. The workflow under `bow-site/.github/workflows/pages.yml` is an inactive template; GitHub only runs workflow files in the repository-root `.github/workflows/` directory.

### A. Review and prepare (no live deployment)

1. Review and merge PR #2 when ready to accept the source into your repository. Retain the original site and photos as a rollback path. Record the current Pages publishing source and branch/folder in Settings → Pages before changing anything.
2. On a follow-up branch based on your own `master`, edit `bow-site/site.json`: set `"baseUrl": "https://thannaree.github.io"` and keep `"noIndex": true` for initial verification. Never deploy the review URL as the canonical address of the new live site.
3. Create `.github/workflows/bow-pages.yml` at the **repository root** by copying the portable template `bow-site/.github/workflows/pages.yml`. Keep the source project in `bow-site/`; there is no need to move, overwrite or archive the original `photos/` directory.
4. In the copied root workflow, add these top-level defaults (alongside `permissions:` and `jobs:`, not inside a step):

   ```yaml
   defaults:
     run:
       working-directory: bow-site
   ```

   Change the Pages artifact upload step from `path: dist` to `path: bow-site/dist`. This is necessary because an action's `path` is relative to the repository root, whereas the Python commands now run inside `bow-site/`.

5. For the first cutover, make the new root workflow manual-only by replacing its existing `on:` block with:

   ```yaml
   on:
     workflow_dispatch:
   ```

   No publishing job will start automatically when this configuration is merged. Review and merge the follow-up branch. Optionally run the local build/test instructions below from inside `bow-site/` before proceeding. The original site remains available under its existing publishing configuration until the cutover is initiated.

### B. Switch the live site when approved

1. In your original repository (not Michael's fork), open **Settings → Pages → Build and deployment → Source** and select **GitHub Actions**. Do not create an additional starter workflow; we already supplied one.
2. In **Settings → Actions → General**, make sure GitHub Actions and the required standard actions are allowed. If an environment protection rule exists for `github-pages`, permit deployment from `master` and approve the deployment when prompted.
3. Open **Actions → Build and publish Bow's site → Run workflow**, choose `master`, and run it. Wait for both the build and deploy jobs to succeed. The build generates only `bow-site/dist/` and deploys that folder as the website root. Neither the originals nor the archive source are deleted.
4. Verify `https://thannaree.github.io/` on desktop and mobile: all pages, gallery categories, photo viewer and keyboard controls, dark mode, contact links, social preview and canonical addresses.
5. When you're comfortable with the new site, restore the automatic trigger in the root workflow:

   ```yaml
   on:
     push:
       branches: [master]
     workflow_dispatch:
   ```

   Set `"noIndex": false` in `bow-site/site.json` when you are ready for search engines to index the redesigned site. Commit these changes to `master` and wait for the automated deployment to succeed.
6. From then on, adding a photo plus its required metadata to `bow-site/photos/<category>/` and committing to `master` automatically validates, builds and publishes the site. Invalid photo metadata stops the build before deployment, leaving the prior successful deployment intact.

### C. Roll back if necessary

- If the redesign is not satisfactory after the switch, first disable the new root workflow (Actions → select the workflow → Disable workflow), then restore the recorded original **Settings → Pages** publishing source, branch and folder. For example, if the original was branch publishing from `master` / root, select that again.
- Wait for the original site to deploy again. The old HTML and original photo directories have not been replaced, so there is no need to rewrite history or recover the entire photo library.
- Fix or review the redesign on a branch before repeating the cutover. Do not delete the original source until you explicitly choose to archive it after a verified launch.

Reference: [GitHub's official Pages publishing-source instructions](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).

## Publish a new photograph

1. Open `bow-site/photos/` in your GitHub repository if you installed via PR #2 (or `photos/` for a standalone root installation).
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

## Alternative: standalone root installation (not needed for PR #2)

If installing into a new or empty repository instead of using the non-destructive PR #2 layout, copy **the contents of this entire folder** into the root of your own repository (`thannaree/thannaree.github.io`) on a new branch first. The hidden `.github/workflows/pages.yml` folder is important: workflow files must be at the root of the GitHub repository, not nested under a site directory. Keep a backup of the original site/photos. The generator only publishes `dist/` and does not delete the old original photos from Git; retain and verify independent backups of old source files before planning any separate repository cleanup. Only the new categorized photo folders should live under this project's `photos/`; keep full-resolution originals in an independent photo archive outside the Git repository. Deleting tracked files alone does not remove them from Git history. Do not commit `dist/` or a virtual environment.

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

Install Python 3.12. Run the following from the source project directory (`bow-site/` for PR #2), not the repository root:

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

## Review website versus your own site

[The ICSC-Corp review website](https://icsc-corp.github.io/bow-portfolio/) is a static, organization-owned review snapshot, deployed independently from the production pipeline. It is for client acceptance, not for uploading new photos or configuring your own production Pages site.

This PR contains the complete portable source project in `bow-site/`. Use the cutover instructions above in your own repository. You do not need Michael's personal review site, temporary test branch or downloadable artifacts to deploy. Run `python test_pipeline.py` locally, or let the production workflow validate and build the content before it publishes. The production URL must be `https://thannaree.github.io`; the initial review value in `site.json` is not the production canonical address.

The first migration intentionally preserves the current design. A byte-identical duplicate sunset image is represented once in the source and reused in the Travel gallery. Changing the public URL or indexing flag is an intentional launch-time change.
