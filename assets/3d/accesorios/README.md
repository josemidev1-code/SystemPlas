# Accesorios 3D

Hay dos conjuntos de modelos independientes, a propósito:

1. **Montaje de la máquina** — `data/accesorios3d.json`. Modelos originales geométricos, ya orientados y dimensionados para la escena. El robot, molde, carro y cable están incorporados en la máquina `inyectora-systemplast-v3.glb`.
2. **Visor de producto** — `data/productos3d.json`. Candidatos visuales multivista de Tripo AI en `assets/3d/productos/`, más la mica geométrica. El usuario activa el visor; no se solicitan estos GLB de forma automática. Los modelos de Tripo NO tienen escala/origen de montaje validado.

| Archivo de montaje | Nodo | Reserva X × Y × Z (m) | Triángulos |
|---|---|---|---:|
| acc-resistencia-cilindro.glb | MONTAJE_CILINDRO_Z1…Z4 | 0,145 × 0,32 × 0,32 | 4.240 |
| acc-resistencia-cilindro-mica.glb | mismos nodos | misma reserva | 2.372 |
| acc-resistencia-boquilla.glb | MONTAJE_BOQUILLA | 0,085 × 0,14 × 0,14 | 856 |
| acc-eoat.glb | MONTAJE_EOAT | 0,26 × 0,40 × 0,52 | 4.572 |
| acc-hrs.glb | MONTAJE_HRS | 0,51 × 0,305 × 0,33 | 12.640 |

Máquina v3: 19.792 triángulos, 994.528 bytes. Cable del HRS recogido junto al carro, canaleta baja y pasacables. La escena habitual con las cuatro zonas de cerámica suma 54.820 triángulos, sin texturas externas. La verificación BVH registra cero intersecciones máquina/accesorio en los 11 montajes/variantes. Informe y fuentes: `tools/3d/`.

Los anillos de montaje tienen eje X y origen centrado, HRS frente +Z y origen en base, EOAT agarre −X. La web monta en los nodos sin escala heurística. Los agujeros pasantes tienen 181,86 mm (cerámica), 181,83 mm (mica), 71,93 mm (boquilla) en la geometría ilustrativa. Las cajas son reservas de escena, no cotas de fabricante. `aproximacion:true` indica modelo visual disponible y `validado:false` indica que no está certificado.

| Archivo individual Tripo | Triángulos | Texturas PBR |
|---|---:|---|
| tripo-resistencia-cilindro-multivista.glb | 18.884 | 1024 px |
| tripo-resistencia-boquilla-multivista.glb | 19.242 | 1024 px |
| tripo-eoat-multivista.glb | 18.070 | 1024 px |
| tripo-hrs-multivista.glb | 18.644 | 1024 px |

Los cuatro fueron generados a partir de cuatro vistas recreadas de fotos de productos del catálogo, con GLB 2.0, mapas base color, normal y metal/roughness. La foto real sigue siendo la referencia. Representaciones ilustrativas; revisar medidas y caras ocultas con fabricante antes de cualquier afirmación técnica. No usar los candidatos de Tripo en montaje sin comprobar eje, paso, envolvente, escala/origen y colisiones.

Para reconstruir los modelos, usar Blender 4.3 desde la raíz del repo, con una carpeta temporal:
```bash
mkdir -p /tmp/systemplast-3d/output
blender -b --python tools/3d/build_models.py -- /tmp/systemplast-3d/output
blender -b --python tools/3d/verify_models.py -- /tmp/systemplast-3d
blender -b --python tools/3d/render_assembly.py -- /tmp/systemplast-3d
```
Copiar los resultados a las rutas correspondientes solo después de verificar y regenerar el póster. No sustituir directamente la máquina ni los archivos de Tripo.

## Compresión (29/11/2026)

Todos los GLB publicados van comprimidos; `GLTFLoader` ya trae `MeshoptDecoder` en `catalogo3d.js` y `producto3d.js`.

- Máquina y accesorios de montaje: `gltf-transform meshopt <in> <out> --level medium` (cuantización + Meshopt). Mismos nodos, nombres, `extras` (ruta del cable) y transformaciones de montaje; posiciones de los accesorios iguales al milímetro. Máquina 971 → 383 KB; accesorios 1,3 MB → 483 KB.
- Tripo (visor individual): `gltf-transform optimize <in> <out> --compress meshopt --texture-compress webp --simplify false --texture-size 1024`. 4,5 MB → 1,2 MB. Las texturas pasan a WebP (`EXT_texture_webp`); si un navegador no lo admite, el visor muestra la foto.
- Tras regenerar un modelo con Blender, volver a comprimirlo antes de publicarlo. `gltf-transform` se instala con `npm i @gltf-transform/cli` en una carpeta temporal (no es dependencia del sitio).
