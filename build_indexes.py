
from pathlib import Path
from datetime import datetime
from urllib.parse import quote
from html import escape
import os

ROOT = Path(__file__).resolve().parent

# Cartelle da non mostrare nell'indice
EXCLUDED_DIRS = {".git", ".github", "__pycache__"}

def make_index(folder: Path):
    entries = []

    for item in sorted(folder.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())):
        if item.name == "index.html":
            continue

        if item.is_dir() and item.name in EXCLUDED_DIRS:
            continue

        href = quote(item.name, safe="")

        if item.is_dir():
            href += "/"
            size = "-"
        else:
            size = f"{item.stat().st_size}B"

        modified = datetime.fromtimestamp(
            item.stat().st_mtime
        ).strftime("%Y-%b-%d %H:%M").upper()

        name = escape(item.name)
        entries.append(
            f'<a href="{href}">{name}/</a>  {modified}  {size}'
            if item.is_dir()
            else f'<a href="{href}">{name}</a>  {modified}  {size}'
        )

    # Link alla cartella superiore
    if folder != ROOT:
        entries.insert(0, '<a href="../">../</a>  2026-JAN-01 00:00  -')

    title = escape(folder.name if folder != ROOT else "KUBO")

    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>Index of {title}</title>
</head>
<body>
<h1>Index of {title}</h1>
<hr>
<pre>
{chr(10).join(entries)}
</pre>
<hr>
</body>
</html>
"""

    (folder / "index.html").write_text(html, encoding="utf-8")
    print(f"Creato: {folder / 'index.html'}")


def main():
    # Genera prima gli indici delle sottocartelle
    for current, dirs, files in os.walk(ROOT):
        dirs[:] = [
            d for d in dirs
            if d not in EXCLUDED_DIRS
        ]
        make_index(Path(current))

    print("\nIndici KUBO generati.")


if __name__ == "__main__":
    main()
