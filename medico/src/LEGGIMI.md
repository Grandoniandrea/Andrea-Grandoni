# Come rifare il modello 3D e il motore

1. Scaricare BodyParts3D (STL): `git clone --filter=blob:none https://github.com/Kevin-Mattheus-Moerman/bodyparts3d`
   e fare il checkout di `assets/BodyParts3D_data/stl/` e `parts_list_e.txt`.
2. `pip install trimesh fast-simplification numpy`
3. `python3 convert.py 0.02` (raggruppa le 934 parti nelle 68 zone di `classify.py`, alleggerisce) → `corpo-raw.glb`
4. `npx @gltf-transform/cli meshopt corpo-raw.glb ../corpo.glb --level medium`
5. Motore: `npm i three esbuild` poi
   `npx esbuild motore.js --bundle --minify --format=iife --outfile=../motore3d.js`

Licenza modello: BodyParts3D © 2008 DBCLS, CC BY-SA 2.1 JP (citata nella pagina Info).
Ogni zona in `classify.py` deve avere la sua scheda in `../dati.js`.
