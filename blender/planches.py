"""
Planches de contrôle Blender, mêmes mises en page que PlancheExpressions / PlanchePoses (Remotion).
  python planches.py expressions|poses <sortie.png> [echelle=1] [echantillons=32]
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from PIL import Image, ImageDraw, ImageFont

import rendu
from personnage import Personnage, HAUTEUR_TETE
from visage import EXPRESSIONS

QUOI = sys.argv[1]
SORTIE = sys.argv[2]
ECHELLE = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
ECH = int(sys.argv[4]) if len(sys.argv) > 4 else 32
POLICE = Path(__file__).parent.parent / "public/polices/Poppins-ExtraBold.ttf"

scene = rendu.nouvelle_scene()
col = scene.collection
t0 = time.time()

if QUOI == "expressions":
    W, H, COLS, ZOOM = 1080, 1920, 4, 125
    lignes = -(-len(EXPRESSIONS) // COLS)
    for i, e in enumerate(EXPRESSIONS):
        c, l = i % COLS, i // COLS
        x = (c - (COLS - 1) / 2) * 2.2
        y = ((lignes - 1) / 2 - l) * 2.3 - HAUTEUR_TETE - 0.35
        p = Personnage(f"p{i}", {"coiffure": "courte"}, col, n_visage=512)
        p.poser(10, (x, y, l * 3), 0, "idle", e, graine=i * 7 + 50)
    rendu.camera(scene, (0, 0, 30), (0, 0, 0), ortho=H / ZOOM)
    rendu.eclairage_studio(scene, (4, 8, 12))
    fond = "#cfe6f7"
else:
    W, H, ZOOM = 1920, 1920, 52
    GESTES = [("idle", None), ("marche", None), ("court", None), ("pointe", None), ("tend", "cadeau"),
              ("bras-croises", None), ("bras-leves", None), ("victoire", "trophee"), ("salut", None), ("applaudit", None),
              ("haussement", None), ("mains-hanches", None), ("reflechit", None), ("telephone", "telephone"), ("moque", None),
              ("agenouille", "ecrin"), ("assis", None), ("tombe", None), ("essouffle", None), ("lance", "ballon"),
              ("danse", None), ("lit", "livre"), ("tremble", None), ("saute", None), ("allonge", None)]
    for i, (a, obj) in enumerate(GESTES):
        c, l = i % 5, i // 5
        expr = "etourdi" if a in ("tombe", "allonge") else "rire" if a == "moque" else "content"
        p = Personnage(f"p{i}", {"coiffure": "courte"}, col, n_visage=256)
        p.poser(10, ((c - 2) * 6.0, (2 - l) * 6.6 - 1, l * 6), 0.35, a, expr, graine=i * 9, tient=obj)
    rendu.camera(scene, (14, 9, 60), (0, 0, 0), ortho=W / ZOOM)
    rendu.eclairage_studio(scene, (10, 20, 14))
    fond = "#dcecf7"

rendu.reglages(scene, int(W * ECHELLE), int(H * ECHELLE), ECH, transparent=True)
import os
if os.environ.get("VUE"):
    scene.view_settings.view_transform = os.environ["VUE"]
    scene.view_settings.look = os.environ.get("LOOK", "None")
    scene.view_settings.exposure = float(os.environ.get("EXPO", "0"))
if os.environ.get("BORD"):  # rendu partiel : x0,x1,y0,y1 (0..1, y depuis le bas)
    x0, x1, y0, y1 = map(float, os.environ["BORD"].split(","))
    scene.render.use_border = True
    scene.render.use_crop_to_border = False
    scene.render.border_min_x, scene.render.border_max_x = x0, x1
    scene.render.border_min_y, scene.render.border_max_y = y0, y1
t1 = time.time()
scene.render.filepath = SORTIE
import bpy
bpy.ops.render.render(write_still=True)
t2 = time.time()

im = Image.open(SORTIE).convert("RGBA")
bg = Image.new("RGBA", im.size, fond)
bg.alpha_composite(im)
if QUOI == "expressions":
    d = ImageDraw.Draw(bg)
    f = ImageFont.truetype(str(POLICE), int(30 * ECHELLE))
    lignes = -(-len(EXPRESSIONS) // 4)
    for i, e in enumerate(EXPRESSIONS):
        c, l = i % 4, i // 4
        x = W / 2 + (c - 1.5) * 2.2 * 125
        y = H / 2 - (((lignes - 1) / 2 - l) * 2.3 - 1.05) * 125
        d.text((x * ECHELLE, (y + 18) * ECHELLE), e, font=f, fill="#1b2a3a", anchor="mm")
bg.convert("RGB").save(SORTIE)
print(f"construction {t1 - t0:.1f} s, rendu {t2 - t1:.1f} s -> {SORTIE}")
