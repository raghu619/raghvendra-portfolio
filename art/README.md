# Site images

The 3D images are rendered with Blender's Python module and use the site's own font.

```bash
pip install bpy==5.3.1 playwright fonttools brotli
mkdir -p tex && python labels.py                  # carton and shelf-tag labels
python hero.py before wide 0.92 44 hero-before.png   # before | after, wide | tall
python tiles.py sort 0.9 44 sort.png                 # results | story | sort | budget | kotlin | price | word
```

`tiles.py` needs two static font files made from the variable Archivo fonts in `../fonts` (weight 860, width 88): `ar.ttf` from the latin file and `arx.ttf` from the latin-ext file, which has the rupee sign. The site uses the results as WebP in `assets/home/`.
