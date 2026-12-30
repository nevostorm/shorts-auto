"""Images du jeu affichées sur l'écran de la chambre : la vue du plan 1 en 16:9 (même caméra, donc le recul du plan 9 et la plongée du plan 16 raccordent).
  python blender/controle/passant/images_ecran.py [noms…] [--res 0.6] [--ech 16]"""
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parent.parent)]
import bpy  # noqa: E402
from PIL import Image  # noqa: E402
import faire_controle as F  # noqa: E402
import plan as P  # noqa: E402

p, ob = F.p, F.ob
CHEV = lambda *a, **k: p("chevalier", *a, **k)
VUES = {"village": ([F.ANCIEN], []),
        "coup-de-pied": ([CHEV(-1.5, 1.0, 62, "coup-de-pied", "fier")], [ob("balai", 1.7, 2.1, 1.4, 0)]),
        "ennui": ([CHEV(0, 1.2, 200, "marche", "neutre")], []),
        "poule": (F.SOL, F.POULE)}
args = sys.argv[1:]
opt = lambda n, d: float(args[args.index(n) + 1]) if n in args else d
res, ech = opt("--res", 0.6), int(opt("--ech", 16))
noms = [a for a in args if a in VUES] or list(VUES)
for nom in noms:
    gens, objets = VUES[nom]
    cam = {"de": F.VUE1["de"][0], "vers": F.VUE1["vers"][0], "fov": 50}
    script = {"personnages": F.persos, "plans": [{"texte": "a b c d e", "decor": "village", "cadrage": "large", "camera": cam, "personnages": F.VILLAGE + gens, "objets": objets, "reglagesDecor": {}}]}
    r = P.RenduPlan(script, 1, {"ech": ech, "res": 1})
    s = bpy.context.scene
    s.render.resolution_x, s.render.resolution_y = int(1920 * res), int(1080 * res)
    r.poser(20)
    s.render.filepath = f"/tmp/ecran-{nom}.png"
    bpy.ops.render.render(write_still=True)
    d = ICI.parent.parent / "images" / "passant"
    d.mkdir(parents=True, exist_ok=True)
    Image.open(f"/tmp/ecran-{nom}.png").convert("RGB").resize((1920, 1080), Image.LANCZOS).save(d / f"{nom}.jpg", quality=88)
    print(nom, "ok", flush=True)
