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
    mime = {"svg": "image/svg+xml", "jpg": "image/jpeg"}.get(name.rsplit(".", 1)[-1], "image/png")
    return f"data:{mime};base64," + base64.b64encode((ASSETS / name).read_bytes()).decode()


html = (ROOT / "index.html").read_text()

# Captcha tiles are added by script as assets/tile${i}.png, so inline them as an array.
tiles = "[" + ",".join(f'"{data_uri(f"tile{i}.jpg")}"' for i in range(9)) + "]"
html = html.replace('<img src="assets/tile${i}.jpg" alt="">', '<img src="${TILES[i]}" alt="">')
html = html.replace("(() => {\n", "(() => {\n  const TILES = " + tiles + ";\n", 1)

html = re.sub(r"assets/([\w-]+\.(?:png|jpg|svg))", lambda m: data_uri(m.group(1)), html)
assert "assets/" not in html, "an asset reference was not inlined"

out = ROOT / "dist" / "ignited-holiday-standalone.html"
out.parent.mkdir(exist_ok=True)
out.write_text(html)
print(f"wrote {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB)")

# ---- upload-ready website folder, zipped: dist/holiday-joy-website.zip
import shutil
import zipfile

site = ROOT / "dist" / "site" / "holiday-joy"
shutil.rmtree(site.parent, ignore_errors=True)
(site / "assets").mkdir(parents=True)
page = (ROOT / "index.html").read_text()
(site / "index.html").write_text(page)
used = set(re.findall(r"assets/([\w-]+\.(?:png|jpg|svg))", page)) | {f"tile{i}.jpg" for i in range(9)}
for name in sorted(used):
    shutil.copy(ASSETS / name, site / "assets" / name)
shutil.copy(ROOT / "tools" / "HOW-TO-UPLOAD.txt", site / "HOW-TO-UPLOAD.txt")
archive = ROOT / "dist" / "holiday-joy-website.zip"
with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(site.rglob("*")):
        z.write(f, f.relative_to(site.parent))
print(f"wrote {archive.relative_to(ROOT)} ({archive.stat().st_size // 1024} KB, {len(used)} images)")
