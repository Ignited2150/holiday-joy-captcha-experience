"""Bundle index.html and assets/ into one self-contained HTML file.

Usage:  python3 build.py
Output: dist/ignited-holiday-standalone.html (images inlined as data URIs)
"""
import base64
import pathlib
import re

ROOT = pathlib.Path(__file__).parent
ASSETS = ROOT / "assets"


def data_uri(name: str) -> str:
    mime = "image/svg+xml" if name.endswith(".svg") else "image/png"
    return f"data:{mime};base64," + base64.b64encode((ASSETS / name).read_bytes()).decode()


html = (ROOT / "index.html").read_text()

# Captcha tiles are added by script as assets/tile${i}.png, so inline them as an array.
tiles = "[" + ",".join(f'"{data_uri(f"tile{i}.png")}"' for i in range(9)) + "]"
html = html.replace('<img src="assets/tile${i}.png" alt="">', '<img src="${TILES[i]}" alt="">')
html = html.replace("(() => {\n  /* ---------- fit", "(() => {\n  const TILES = " + tiles + ";\n  /* ---------- fit", 1)

html = re.sub(r"assets/([\w-]+\.(?:png|svg))", lambda m: data_uri(m.group(1)), html)
assert "assets/" not in html, "an asset reference was not inlined"

out = ROOT / "dist" / "ignited-holiday-standalone.html"
out.parent.mkdir(exist_ok=True)
out.write_text(html)
print(f"wrote {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB)")
