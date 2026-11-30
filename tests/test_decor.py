"""Tests de la decoración y la entrada.  Ejecutar: python3 -m unittest tests/test_decor.py -v"""
import glob
import os
import unittest

from test_build import ROOT, Base, page, setUpModule  # noqa: F401


class Enlaces(Base):
    def test_todas_las_paginas_enlazan_decor_y_entrada(self):
        for f in glob.glob(os.path.join(ROOT, "*.html")):
            with open(f, encoding="utf-8") as fh:
                html = fh.read()
            self.has('href="assets/css/bundle.css?v=', html)
        with open(os.path.join(ROOT, "assets/css/bundle.css"), encoding="utf-8") as fh:
            self.has("/* assets/css/decor.css */", fh.read())
            self.has('src="assets/js/entrance.js"', html)


class Cabeceras(Base):
    def test_cabecera_interior_lleva_cuadricula_y_regla(self):
        html = page("contacto.html")
        self.has('<div class="decor-grid" aria-hidden="true"></div>', html)
        self.has('<div class="decor-ruler" aria-hidden="true"></div>', html)

    def test_cabecera_con_video_tambien(self):
        self.has('class="decor-grid"', page("hrs-controladores.html"))

    def test_ficha_marcada_para_entrar(self):
        self.has('<section class="pdp" data-enter>', page("serie-mtc-b.html"))

    def test_portada_no_cambia_su_entrada(self):
        self.lacks('class="decor-grid"', page("index.html"))


class Momentos(Base):
    def test_empresa_se_revela(self):
        self.has('about-photo" data-moment="picture-develops"', page("quienes-somos.html"))

    def test_portada_dos_momentos_como_maximo(self):
        self.assertLessEqual(page("index.html").count("data-moment="), 2)

    def test_portada_sin_resistencias_ni_eoat(self):
        # el cliente (2026-11-30): fuera de la portada las resistencias a medida, las garras EOAT y sus vídeos
        html = page("index.html")
        for sec in ('id="resistencias"', 'id="eoat"', 'id="eoat-video"', "reels.js", "data-moment="):
            self.lacks(sec, html)
        self.has('href="resistencias-electricas.html"', html)
        self.has('href="eoat-accesorio-robotica.html"', html)

    def test_productos_empieza_por_la_maquina(self):
        # el cliente (2026-11-30): la máquina interactiva al principio del catálogo, antes de las familias
        html = page("productos.html")
        self.assertLess(html.index("machine-teaser"), html.index("cat-jump"))

    def test_portada_sin_seccion_de_controladores(self):
        # el cliente (2026-11-21): la sección de controladores sobra en la portada; su tarjeta y su página siguen
        html = page("index.html")
        self.lacks('id="hrs"', html)
        self.has('href="hrs-controladores.html"', html)
        self.lacks('assets/backgrounds/backgrounds.css', html)

if __name__ == "__main__":
    unittest.main()
