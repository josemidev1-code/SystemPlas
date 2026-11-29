"""Genera la versión .webp de cada imagen que las páginas usan (src, srcset, poster, data-src, preload).

Uso: python3 tools/webp.py   (después de python3 build.py; luego otra vez build.py para que las páginas la usen)
Necesita Node y el paquete `sharp` (p. ej. `npm i sharp` en una carpeta y NODE_PATH=<carpeta>/node_modules). build.py solo cambia a .webp si el archivo existe, así que sin esta herramienta
la web sigue funcionando con los JPEG/PNG.
"""
import glob
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ATTR = re.compile(r'(?:src|srcset|poster|data-src|data-poster|href)="([^"]+)"')
IMG = re.compile(r'assets/[\w/.-]+\.(?:jpg|jpeg|png)')

wanted = set()
for page in glob.glob(os.path.join(ROOT, "*.html")):
    html = open(page, encoding="utf-8").read()
    html = re.sub(r"<script[\s\S]*?</script>", "", html)   # JSON-LD y datos: sus URLs no se tocan
    for value in ATTR.findall(html):
        wanted.update(IMG.findall(value))
for js in glob.glob(os.path.join(ROOT, "assets", "js", "*.js")):
    wanted.update(IMG.findall(open(js, encoding="utf-8").read()))
for js in [os.path.join(ROOT, "data", f) for f in ("accesorios3d.json",)]:
    wanted.update(IMG.findall(open(js, encoding="utf-8").read()))

jobs = []
for rel in sorted(wanted):
    src = os.path.join(ROOT, rel)
    if not os.path.isfile(src):
        continue
    dst = os.path.splitext(src)[0] + ".webp"
    if os.path.isfile(dst) and os.path.getmtime(dst) >= os.path.getmtime(src):
        continue
    jobs.append({"src": src, "dst": dst, "png": rel.endswith(".png")})
if not jobs:
    print("WebP al día")
    sys.exit(0)
import json
import tempfile
with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
    json.dump(jobs, fh)
sys.exit(subprocess.run(["node", os.path.join(ROOT, "tools", "webp-sharp.mjs"), fh.name]).returncode)
