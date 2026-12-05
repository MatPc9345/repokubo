#!/usr/bin/env python3
"""Regenerate the Kodi repository catalog and directory indexes.

Scans the repository for *.zip files, extracts each addon's metadata from the
addon.xml stored inside the zip, picks the newest version per addon id, and
writes:

  * addons.xml          (Kodi repository catalog)
  * addons.xml.md5      (md5 of addons.xml)
  * index.html          (Apache-style directory listing) for the root and for
                        every subdirectory, so Kodi's File manager can browse
                        the repository the "old way".

Newest version per addon id = the zip whose file name is the largest in
lexical order (matches the naming convention used in this repository).

Run locally:  python3 build_indexes.py
Run in CI:    the GitHub Actions workflow .github/workflows/update-repo-index.yml
"""

import hashlib
import html as htmlmod
import os
import re
import urllib.parse
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# Directories that must never be scanned or published.
EXCLUDE_DIRS = {".git", ".freebuff", ".github", "__pycache__", "node_modules"}
# Files that are never listed in an index.html.
HIDDEN_PREFIX = "."
# Only Kodi-relevant files are listed in an index.html (no dev/tracking files).
INDEX_ALLOWED_FILES = {"addons.xml", "addons.xml.md5"}

def is_listed_file(name: str) -> bool:
    if name.lower().endswith(".zip"):
        return True
    return name in INDEX_ALLOWED_FILES


def is_excluded_dir(name: str) -> bool:
    return name in EXCLUDE_DIRS or name.startswith(HIDDEN_PREFIX)


def collect_zips(root: Path):
    result = []
    for dirpath, dirnames, filenames in os.walk(root):
        # prune excluded directories in place
        dirnames[:] = [d for d in dirnames if not is_excluded_dir(d)]
        for fn in filenames:
            if fn.lower().endswith(".zip"):
                result.append(Path(dirpath) / fn)
    return result


def extract_addon_element(zip_path: Path):
    """Return (addon_id, addon_version, addon_element_text) or None."""
    try:
        with zipfile.ZipFile(zip_path) as zf:
            candidates = [n for n in zf.namelist()
                          if n.split("/")[-1] == "addon.xml"
                          and not n.startswith("__MACOSX")]
            if not candidates:
                return None
            # prefer the shortest path (top-level addon folder)
            candidates.sort(key=lambda n: (n.count("/"), len(n)))
            data = zf.read(candidates[0])
    except (zipfile.BadZipFile, OSError, KeyError):
        return None
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        text = data.decode("latin-1")
    m = re.search(r"<addon\b.*?</addon>", text, re.DOTALL | re.IGNORECASE)
    if not m:
        return None
    element = m.group(0).strip()
    idm = re.search(r'\bid\s*=\s*"([^"]*)"', element)
    verm = re.search(r'\bversion\s*=\s*"([^"]*)"', element)
    addon_id = idm.group(1) if idm else None
    addon_version = verm.group(1) if verm else None
    if not addon_id:
        return None
    return addon_id, addon_version, element


def _inject_path(element: str, rel_path: str) -> str:
    """Add or replace <path> inside the xbmc.addon.metadata extension.

    Kodi uses this path (relative to the repository datadir) to download the
    add-on zip. Generating it from the real file location makes the catalog
    correct regardless of how the zip or its folder is named.
    """
    def _repl(m):
        open_tag, inner, close_tag = m.group(1), m.group(2), m.group(3)
        if re.search(r"<path>.*?</path>", inner, re.DOTALL):
            inner = re.sub(r"<path>.*?</path>", f"<path>{rel_path}</path>", inner,
                           count=1, flags=re.DOTALL)
        else:
            inner = inner.rstrip() + f"\n        <path>{rel_path}</path>\n    "
        return open_tag + inner + close_tag

    new_element, count = re.subn(
        r'(<extension\s+point="xbmc\.addon\.metadata"[^>]*>)(.*?)(</extension>)',
        _repl, element, count=1, flags=re.DOTALL | re.IGNORECASE,
    )
    if count == 0:
        # no metadata extension found: append one before </addon>
        path_block = (f'    <extension point="xbmc.addon.metadata">\n'
                      f'        <path>{rel_path}</path>\n'
                      f'    </extension>\n')
        new_element = element.replace("</addon>", path_block + "</addon>", 1)
    return new_element


def build_addons_xml(zips):
    # group by addon id, pick zip with lexically largest basename
    groups = {}
    for zp in zips:
        # Only the repository.kubo repo add-on from repo/ is part of this catalog.
        # Other repository add-ons stored under repo/ (jurialmunkey, tidb.repo, ...)
        # are kept browsable via index.html but excluded from addons.xml.
        rel_parts = zp.relative_to(ROOT).parts
        if len(rel_parts) > 1 and rel_parts[0] == "repo" and not zp.name.startswith("repository.kubo"):
            continue
        info = extract_addon_element(zp)
        if info is None:
            continue
        addon_id, _version, element = info
        rel_path = zp.relative_to(ROOT).as_posix()
        # Kodi does not URL-encode spaces in <path>, causing HTTP 400 on GitHub Pages.
        # Encode spaces as %20 so the request is valid.
        rel_path = rel_path.replace(" ", "%20")
        element = _inject_path(element, rel_path)
        # extra safety: never import a repo/* add-on other than repository.kubo
        if len(rel_parts) > 1 and rel_parts[0] == "repo" and addon_id != "repository.kubo":
            continue
        groups.setdefault(addon_id, []).append((zp.name, element))
    chosen = []
    for addon_id in sorted(groups):
        # newest = largest filename in lexical order
        groups[addon_id].sort(key=lambda x: x[0])
        chosen.append(groups[addon_id][-1][1])
    body = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<addons>\n'
    body += "\n".join(chosen)
    if chosen:
        body += "\n"
    body += "</addons>\n"
    return body.encode("utf-8")


def make_index_html(dir_name: str, entries):
    """entries: list of (name, is_dir)"""
    dirs = sorted([e for e in entries if e[1]], key=lambda e: e[0].lower())
    files = sorted([e for e in entries if not e[1]], key=lambda e: e[0].lower())
    ordered = dirs + files
    lines = []
    lines.append('<!DOCTYPE html>')
    lines.append('<html lang="it">')
    lines.append('<head>')
    lines.append('<meta charset="UTF-8">')
    lines.append(f'<title>Index of {htmlmod.escape(dir_name)}</title>')
    lines.append('</head>')
    lines.append('<body>')
    lines.append(f'<h1>Index of {htmlmod.escape(dir_name)}</h1>')
    lines.append('<hr>')
    lines.append('<pre>')
    if dir_name != "repokubo" and dir_name != "":
        lines.append('<a href="../">../</a>')
    for name, is_dir in ordered:
        href = urllib.parse.quote(name, safe="")
        if is_dir:
            href += "/"
            label = name + "/"
        else:
            label = name
        lines.append(f'<a href="{href}">{htmlmod.escape(label)}</a>')
    lines.append('</pre>')
    lines.append('<hr>')
    lines.append('</body>')
    lines.append('</html>')
    lines.append("")
    return "\n".join(lines)


def generate_indexes(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if not is_excluded_dir(d))
        rel = Path(dirpath).relative_to(root)
        dir_name = root.name if rel == Path(".") else Path(dirpath).name
        entries = []
        for d in dirnames:
            entries.append((d, True))
        for fn in filenames:
            if fn.startswith(HIDDEN_PREFIX):
                continue
            if fn == "index.html":
                continue
            if not is_listed_file(fn):
                continue
            entries.append((fn, False))
        content = make_index_html(dir_name, entries)
        out = Path(dirpath) / "index.html"
        out.write_text(content, encoding="utf-8")


def main():
    zips = collect_zips(ROOT)
    addons_bytes = build_addons_xml(zips)
    (ROOT / "addons.xml").write_bytes(addons_bytes)
    md5 = hashlib.md5(addons_bytes).hexdigest()
    (ROOT / "addons.xml.md5").write_text(md5 + "\n", encoding="utf-8")
    generate_indexes(ROOT)
    print(f"Processed {len(zips)} zip(s).")
    print(f"Wrote addons.xml ({len(addons_bytes)} bytes), addons.xml.md5 ({md5}).")
    print("Regenerated index.html files.")


if __name__ == "__main__":
    main()
