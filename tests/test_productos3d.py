"""Pruebas del catálogo individual, carga diferida y presupuesto de assets."""
import io
import json
import re
import struct
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "data/productos3d.json").read_text())
EXPECTED = {
    "anillo-calefactor-ceramico", "resistencia-en-cobre-puro", "serie-mtc-b",
    "eoat-accesorio-robotica", "resistencia-en-acero-inoxidable-de-mica",
}

def setUpModule():
    subprocess.run([sys.executable, str(ROOT / "build.py")], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)

def glb(path):
    b = path.read_bytes()
    magic, version, length, n, kind = struct.unpack_from("<4sIIII", b)
    assert magic == b"glTF" and version == 2 and length == len(b) and kind == 0x4E4F534A
    return json.loads(b[20:20+n]), b[28+n:]

def image_size(data):
    # PNG, JPEG o WebP medidos desde su cabecera, sin dependencias externas.
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        kind = data[12:16]
        if kind == b"VP8 ":
            w, h = struct.unpack_from("<HH", data, 26)
            return w & 0x3FFF, h & 0x3FFF
        if kind == b"VP8L":
            b = int.from_bytes(data[21:25], "little")
            return (b & 0x3FFF) + 1, ((b >> 14) & 0x3FFF) + 1
        if kind == b"VP8X":
            return int.from_bytes(data[24:27], "little") + 1, int.from_bytes(data[27:30], "little") + 1
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return struct.unpack_from(">II", data, 16)
    if data.startswith(b"\xff\xd8"):
        f = io.BytesIO(data[2:])
        while f.read(1) == b"\xff":
            marker = f.read(1)[0]
            while marker == 0xff: marker = f.read(1)[0]
            if marker == 0xda: break
            n = struct.unpack(">H", f.read(2))[0]
            seg = f.read(n-2)
            if marker in (0xc0,0xc1,0xc2,0xc3): return struct.unpack_from(">HH",seg,1)[::-1]
    raise AssertionError("Textura no reconocida")

class Productos3D(unittest.TestCase):
    def test_rutas_asociadas_a_los_cinco_productos(self):
        self.assertEqual(set(DATA), EXPECTED)
        for slug, product in DATA.items():
            with self.subTest(slug=slug):
                page = (ROOT / (slug+".html")).read_text()
                self.assertIn(f'data-model="{product["glb"]}"', page)
                self.assertIn("data-product3d-open", page)
                self.assertIn("Ver en 3D", page)
                self.assertIn('aria-haspopup="dialog"', page)
                self.assertIn('aria-labelledby="product3d-title"', page)
                self.assertIn("Modelo 3D ilustrativo", page)
                self.assertIn("assets/js/producto3d.js", page)
                self.assertLess(page.index('<script type="importmap">'), page.index('<script type="module"'))
                self.assertNotIn('src="'+product["glb"]+'"', page)
                self.assertNotIn('href="'+product["glb"]+'"', page)

    def test_sin_carga_en_productos_sin_modelo(self):
        for page in ROOT.glob("*.html"):
            if page.stem in EXPECTED: continue
            content = page.read_text()
            self.assertNotIn("assets/js/producto3d.js", content, page.name)
            self.assertNotIn("data-product3d-open", content, page.name)

    def test_glb_pbr_ligeros(self):
        for slug, product in DATA.items():
            with self.subTest(slug=slug):
                path = ROOT / product["glb"]
                self.assertTrue(path.is_file())
                self.assertLess(path.stat().st_size, 1_600_000)
                j, binary = glb(path)
                triangles = sum(j["accessors"][q["indices"]]["count"]//3 for m in j["meshes"] for q in m["primitives"])
                self.assertGreater(triangles,0)
                self.assertLessEqual(triangles,20_000)
                if product["origen"].startswith("Tripo"):
                    self.assertTrue(any(m.get("normalTexture") for m in j["materials"]))
                    self.assertTrue(any(m["pbrMetallicRoughness"].get("metallicRoughnessTexture") for m in j["materials"]))
                    for image in j["images"]:
                        v = j["bufferViews"][image["bufferView"]]; start=v.get("byteOffset",0)
                        self.assertLessEqual(max(image_size(binary[start:start+v["byteLength"]])),1024)

    def test_carga_diferida_y_limpieza(self):
        js = (ROOT / "assets/js/producto3d.js").read_text()
        self.assertNotRegex(js, r"(?m)^import\s")
        self.assertIn("open.addEventListener('click'", js)
        self.assertIn("import('three')", js)
        self.assertIn("fetch(widget.dataset.model", js)
        self.assertIn("renderer.forceContextLoss()", js)
        self.assertIn("s.abort.abort()", js)
        self.assertIn("dialog.addEventListener('close'", js)
        scene = (ROOT / "assets/js/catalogo3d.js").read_text()
        self.assertNotRegex(scene, r"(?m)^import\s")
        self.assertIn("quality === 'static'", scene)
        self.assertIn("import('three')", scene)

if __name__ == "__main__":
    unittest.main()
