# Changelog

## Unreleased
- Added automated index/catalog generation (`build_indexes.py`).
- Excluded external repository add-ons under `repo/` (jurialmunkey, tidb.repo) from
  `addons.xml`; only `repository.kubo` is published in the catalog.
- Made `repository.kubo` functional: added `<path>repo/repository.kubo-0.1.0.zip</path>`
  to its `addon.xml` (inside the zip and the unzipped copy) so Kodi can locate the zip.
- Added GitHub Actions workflow (`.github/workflows/update-repo-index.yml`) that
  regenerates `addons.xml`, `addons.xml.md5` and all `index.html` files on push.
- Added `AGENTS.md` with operational rules.
- Updated `.gitignore` to exclude `.freebuff/` and the legacy `repository.kubo.zip`.
- Regenerated `addons.xml` (5 add-ons) and per-folder `index.html` files.

## 0.1.0
- Initial repository with `repository.kubo` add-on.
