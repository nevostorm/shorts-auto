"""
Planche de contrôle des gestes Mixamo : une ligne par geste, 6 instants répartis sur le geste.
  python planche_mixamo.py <dossier sortie> [geste1,geste2…] [echantillons=8]
Une image par geste : <dossier>/<geste>.jpg (vue de trois quarts, personnage avec objet si le geste en tient un).
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from PIL import Image, ImageDraw, ImageFont

import bpy
import mixamo
import rendu
from personnage import Personnage

SORTIE = Path(sys.argv[1])
CHOIX = sys.argv[2].split(",") if len(sys.argv) > 2 and sys.argv[2] else list(mixamo.REGLAGES)
ECH = int(sys.argv[3]) if len(sys.argv) > 3 else 8
POLICE = Path(__file__).parent.parent / "public/polices/Poppins-ExtraBold.ttf"
OBJETS = {"telephone": "telephone", "lance": "ballon", "victoire": "trophee"}
import os
N = int(os.environ.get("N", 6))
ROT = float(os.environ.get("ROT", 0.5))
PLAGE = os.environ.get("PLAGE")  # "a:b" : images du geste à montrer
SORTIE.mkdir(parents=True, exist_ok=True)

for geste in CHOIX:
    if not mixamo.a_geste(geste):
        print("pas de geste Mixamo :", geste)
        continue
    t0 = time.time()
    scene = rendu.nouvelle_scene()
    col = scene.collection
    n = mixamo.longueur(geste)
    boucle = mixamo.REGLAGES[geste].get("boucle", True)
    a, b = map(int, PLAGE.split(":")) if PLAGE else (0, n - 1)
    instants = [round(a + i * (b - a) / (N - 1)) for i in range(N)]
    for i, f in enumerate(instants):
        p = Personnage(f"p{i}", {"coiffure": "courte"}, col, n_visage=256)
        # décalage annulé : on veut l'image f du geste lui-même
        p.poser(f, ((i - (N - 1) / 2) * 6.5, 0, 0), ROT, geste, "content", graine=0, graine_pose=0,
                tient=OBJETS.get(geste))
    W, H = int(6.5 * 48 * N), 560
    rendu.camera(scene, (16, 9, 60), (0, 2.6, 0), ortho=W / 48)
    rendu.eclairage_studio(scene, (10, 20, 14))
    rendu.reglages(scene, W, H, ECH, transparent=True)
    suffixe = os.environ.get("SUFFIXE", "")
    out = SORTIE / f"{geste}{suffixe}.png"
    scene.render.filepath = str(out)
    bpy.ops.render.render(write_still=True)
    im = Image.open(out).convert("RGBA")
    bg = Image.new("RGBA", im.size, "#dcecf7")
    bg.alpha_composite(im)
    d = ImageDraw.Draw(bg)
    fnt = ImageFont.truetype(str(POLICE), 30)
    d.text((20, 14), f"{geste}  ({n} images, {'boucle' if boucle else 'une fois'})", font=fnt, fill="#1b2a3a")
    for i, f in enumerate(instants):
        d.text((W / 2 + (i - (N - 1) / 2) * 6.5 * 48 - 10, H - 40), f"im. {f}", font=fnt, fill="#1b2a3a", anchor="mm")
    bg.convert("RGB").save(SORTIE / f"{geste}{suffixe}.jpg", quality=85)
    out.unlink()
    print(f"{geste}: {time.time() - t0:.0f} s")
