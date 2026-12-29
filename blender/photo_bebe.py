"""Fabrique blender/images/photo-bebe.png (photo entière : mère jeune et bébé Kevin), que la demi-photo de l'épisode 3 déchire. `python blender/photo_bebe.py`"""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageEnhance

ICI = Path(__file__).resolve().parent
s = {"personnages": {"mere-jeune": {"peau": "#eab892", "haut": "#e07f6a", "typeHaut": "tshirt", "bas": "#4a4560", "cheveux": "#5a3a22", "coiffure": "longue"}},
     "plans": [{"texte": "Photo.", "decor": "maternite", "cadrage": "large", "camera": {"de": [0.62, 4.6, 9.6], "vers": [0.62, 4.02, 0], "fov": 62},
                "personnages": [{"id": "mere-jeune", "position": [-0.25, 0, 0], "rotationY": 4, "anim": "tend", "expression": "content", "tient": "bebe-bras"}]}]}
t = Path("/tmp/photo-bebe")
t.mkdir(exist_ok=True)
(t / "s.json").write_text(json.dumps(s))
subprocess.run([sys.executable, str(ICI / "plan.py"), str(t / "s.json"), "1", str(t), "--images", "5:6", "--res", "1", "--ech", "24"], check=True)
im = Image.open(t / "0005.png").convert("RGB")
im = im.crop((0, 520, 1080, 520 + 812))
im = ImageEnhance.Color(im).enhance(0.86)                    # tirage un peu passé, tons chauds
r, g, b = im.split()
im = Image.merge("RGB", (r.point(lambda v: min(255, int(v * 1.03 + 8))), g.point(lambda v: min(255, int(v * 0.99 + 6))), b.point(lambda v: int(v * 0.86 + 8))))
(ICI / "images").mkdir(exist_ok=True)
im.save(ICI / "images" / "photo-bebe.png")
