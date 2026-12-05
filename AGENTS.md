# AGENTS.md - KUBO Kodi Repository

This repository is a Kodi add-on repository published on GitHub Pages:
`https://matpc9345.github.io/repokubo/`

## Layout
- Root holds `addons.xml`, `addons.xml.md5`, `index.html`, `repository.kubo/` and the
  `repository.kubo-0.1.0.zip` repository add-on.
- Each add-on lives in its own folder (e.g. `SXMe Helper/`, `TheIntroDB 2.2.1+K3.MOD.TMDBH/`)
  and contains one or more `<addon_id>-<version>.zip` files plus an `index.html`.
- `repo/` holds extra repository add-ons (jurialmunkey, tidb.repo).
- `.freebuff/` is AI tooling state and must never be committed or published.

## Automation
`build_indexes.py` regenerates everything from the zip files:
- scans every `*.zip` (except `.freebuff/`, `.git/`, `.github/`),
- extracts each add-on's `addon.xml` from inside the zip,
- groups by add-on id and keeps the zip with the lexically largest file name
  (newest version),
- writes `addons.xml` and `addons.xml.md5`,
- regenerates the Apache-style `index.html` for the root and every subdirectory.

Run locally:
```
python3 build_indexes.py
```

GitHub Actions (`.github/workflows/update-repo-index.yml`) runs it on every push to
`main` and commits the regenerated files back with `[skip ci]` to avoid loops.

## Adding a new add-on version
1. Drop the new `<addon_id>-<version>.zip` into the right folder (create one if needed).
2. Commit and push to `main`.
3. The workflow regenerates `addons.xml`, `addons.xml.md5` and the `index.html` files.
4. Verify on GitHub Pages after the action completes.

## Rules
- Never commit `.freebuff/`.
- Keep a single repository add-on zip: `repository.kubo-0.1.0.zip`. Do not add
  `repository.kubo.zip`.
- Do not hand-edit `addons.xml`, `addons.xml.md5` or any `index.html`: they are
  generated. Edit the zips (or the script) instead.
- The old Kodi File Manager install path still works because every folder keeps
  an `index.html` listing its zips.
