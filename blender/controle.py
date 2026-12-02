"""
Planches de contrôle Remotion / Blender des décors et des objets (chantier 3 de la migration).

  python blender/controle.py props out/controle-decors.json
      -> script de contrôle : pour chaque décor, un plan « decor » (vue d'ensemble, sans personnage)
         et un plan « moyen » (le héros au centre) ; puis un plan avec les 20 objets posés.
  node scripts/planche.mjs out/controle-decors.json out/controle/remotion 1 [chrome]
      -> images Remotion (p01.png …)
  python blender/controle.py blender out/controle-decors.json out/controle/blender [n° de plans]
      -> images Blender (même image du plan que planche.mjs : 65 % de sa durée)
  python blender/controle.py planches out/controle-decors.json out/controle blender/controle/decors
      -> une planche JPEG par décor : Remotion à gauche, Blender à droite (vue d'ensemble + plan moyen)
"""
import json
import subprocess
import sys
from pathlib import Path

ICI = Path(__file__).parent

DECORS = ["rue-jour", "rue-nuit", "classe", "cour", "cour-foule", "cantine", "mairie", "mairie-nuit",
          "salle-mariage", "boulangerie", "place", "place-nuit", "chambre", "chambre-nuit", "salon", "salon-nuit",
          "cinema", "cinema-ecran", "maternite", "gymnase", "stade", "bibliotheque"]

OBJETS = ["cadeau", "livre", "ballon", "basket", "telephone", "ecrin", "diplome", "bouquet", "pancarte", "trophee",
          "grille-pain", "miroir", "chaussette", "bonbons", "baguette", "echiquier", "reglement", "porte", "arbre", "table"]

HEROS = {"peau": "#eab892", "haut": "#e74c3c", "typeHaut": "sweat", "bas": "#23283c", "cheveux": "#4a2f1d",
         "coiffure": "courte"}


def script_controle():
    plans = []
    for d in DECORS:
        plans.append({"texte": "x", "decor": d, "cadrage": "decor", "mouvement": "fixe", "flash": False,
                      "personnages": []})
        plans.append({"texte": "x", "decor": d, "cadrage": "moyen", "mouvement": "fixe", "flash": False,
                      "personnages": [{"id": "heros", "position": [0, 0, 0], "expression": "content"}]})
    # objets : petits objets sur 3 rangées devant, grands au fond
    objets = []
    petits = OBJETS[:17]
    for i, t in enumerate(petits):
        rang, col = divmod(i, 6)
        objets.append({"type": t, "position": [-3.75 + col * 1.5, 0.6, 1.5 - rang * 1.6], "couleur": None})
    objets += [{"type": "porte", "position": [-3.5, 0, -4]}, {"type": "arbre", "position": [0, 0, -4.5]},
               {"type": "table", "position": [3.5, 0, -3.6]}]
    for o in objets:
        if o.get("couleur") is None:
            o.pop("couleur", None)
    plans.append({"texte": "x", "decor": "cour", "cadrage": "plongee", "mouvement": "fixe", "zoom": 1.25,
                  "flash": False, "personnages": [], "objets": objets})
    return {"script": {"titre": "controle-decors", "personnages": {"heros": HEROS}, "plans": plans}}


def image_du_plan(script, n):
    """Même repère que scripts/planche.mjs (sans voix : 65 % de la durée du plan)."""
    p = script["plans"][n - 1]
    nb = len(p["texte"].split())
    return round(max(54, nb * 11 + 9) * 0.65)


def blender(props, dossier, numeros=None):
    script = json.loads(Path(props).read_text())["script"]
    dossier = Path(dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    nums = numeros or range(1, len(script["plans"]) + 1)
    for n in nums:
        f = image_du_plan(script, n)
        tmp = dossier / f"tmp{n:02d}"
        subprocess.run([sys.executable, str(ICI / "plan.py"), props, str(n), str(tmp), "--images", f"{f}:{f + 1}",
                        "--res", "1", "--ech", "8"], check=True)
        (tmp / f"{f:04d}.png").rename(dossier / f"p{n:02d}.png")
        t = json.loads((tmp / "temps.json").read_text())
        print(f"plan {n} ({script['plans'][n - 1]['decor']}, {script['plans'][n - 1]['cadrage']}) : "
              f"construction {t['construction_s']} s, image {t['temps_s'][0]} s", flush=True)
        (dossier / f"p{n:02d}.json").write_text(json.dumps(t))
        (tmp / "temps.json").unlink()
        tmp.rmdir()


def planches(props, dossier, sortie):
    from PIL import Image, ImageDraw, ImageFont
    script = json.loads(Path(props).read_text())["script"]
    dossier, sortie = Path(dossier), Path(sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    police = ImageFont.truetype(str(ICI.parent / "public/polices/Poppins-Bold.ttf"), 30)
    W, H = 540, 960

    def charge(chemin):
        if chemin.exists():
            return Image.open(chemin).convert("RGB").resize((W, H), Image.LANCZOS)
        im = Image.new("RGB", (W, H), "#444")
        ImageDraw.Draw(im).text((20, 20), "manquante", fill="white", font=police)
        return im

    groupes = {}
    for n, p in enumerate(script["plans"], 1):
        cle = "objets" if p.get("objets") else p["decor"]
        groupes.setdefault(cle, []).append(n)
    for cle, nums in groupes.items():
        pl = Image.new("RGB", (W * 2 + 30, (H + 50) * len(nums) + 10), "#1c1c1c")
        d = ImageDraw.Draw(pl)
        for k, n in enumerate(nums):
            y = 10 + k * (H + 50)
            cad = script["plans"][n - 1]["cadrage"]
            d.text((10, y), f"{cle} · {cad} · Remotion", fill="white", font=police)
            d.text((W + 20, y), "Blender", fill="white", font=police)
            pl.paste(charge(dossier / "remotion" / f"p{n:02d}.png"), (10, y + 40))
            pl.paste(charge(dossier / "blender" / f"p{n:02d}.png"), (W + 20, y + 40))
        pl.save(sortie / f"{cle}.jpg", quality=88)
        print(sortie / f"{cle}.jpg")


if __name__ == "__main__":
    action = sys.argv[1]
    if action == "props":
        Path(sys.argv[2]).parent.mkdir(parents=True, exist_ok=True)
        Path(sys.argv[2]).write_text(json.dumps(script_controle(), ensure_ascii=False, indent=1))
    elif action == "blender":
        nums = None
        if len(sys.argv) > 4:
            nums = [int(x) for x in sys.argv[4].split(",")]
        blender(sys.argv[2], sys.argv[3], nums)
    elif action == "planches":
        planches(sys.argv[2], sys.argv[3], sys.argv[4])
