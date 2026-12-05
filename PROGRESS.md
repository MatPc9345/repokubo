# Progress

## Done
- Automated index/catalog generation via `build_indexes.py`.
- `addons.xml` now publishes only `repository.kubo` from `repo/` (external repos
  remain browsable via `index.html`).
- `repository.kubo` made functional via `<path>` to its zip.
- GitHub Actions workflow (`.github/workflows/update-repo-index.yml`).
- `addons.xml` / `addons.xml.md5` regenerated (5 add-ons).
- `index.html` regenerated for root and every add-on folder.
- `AGENTS.md`, `README.md`, `CHANGELOG.md`, `.gitignore` updated.
- `.freebuff/` excluded from publishing.

## Next
- Push to `main` and verify the workflow runs green.
- Verify GitHub Pages serves the updated `addons.xml` and folder indexes.
- Test install via Kodi File manager (old mode) on a sample folder.
