# SystemPlas

Web de SYSTEM PLAST — sistemas de control y plásticos industriales.

- Sitio estático (HTML + CSS + JS), publicado con GitHub Pages.
- Para regenerar las páginas tras editar `build.py` o `data/productos.json`:

```bash
python3 build.py
```

## Relevo y cierre

- [Relevo de Claude: estado del 3D y cuatro prioridades finales](docs/RELEVO-CLAUDE.md).
- [Modelos 3D montados e individuales](assets/3d/accesorios/README.md).
- Pruebas: `python3 -m unittest discover -s tests -q`.
