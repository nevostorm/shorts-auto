"""Écrit controle-numero2.json : images d'essai de l'épisode 1 (place, Grand Mur, numéros lumineux)."""
import json
from pathlib import Path
ICI = Path(__file__).resolve().parent
P = json.loads((ICI.parents[2] / "scripts" / "horloge.json").read_text())["personnages"]
persos = {
    "heros": {**P["heros"], "numero": 2}, "sarah": {**P["sarah"], "numero": 3}, "hugo": {**P["hugo"], "numero": 1},
    "kevin": {"peau": "#eab892", "haut": "#1f9d57", "typeHaut": "tshirt", "bas": "#2c3e50", "cheveux": "#3b2a1a", "coiffure": "courte", "numero": 1},
    "mere": {"peau": "#eab892", "haut": "#c96f5e", "typeHaut": "chemise", "bas": "#4a4560", "cheveux": "#5a3a22", "coiffure": "chignon", "numero": 3},
    "factrice": {"peau": "#8d5a3b", "haut": "#2c5aa0", "typeHaut": "chemise", "bas": "#23335c", "cheveux": "#1a1a1a", "coiffure": "longue", "accessoires": ["casquette-#f2b632"], "numero": 1},
    "prof": {"peau": "#f0c9a8", "haut": "#c0392b", "typeHaut": "tshirt", "bas": "#2b2f3a", "cheveux": "#c9a15a", "coiffure": "courte", "accessoires": ["moustache"], "numero": 1},
    "fleuriste": {"peau": "#d9a27c", "haut": "#e58fb0", "typeHaut": "tshirt", "bas": "#5b7a4a", "cheveux": "#a0442b", "coiffure": "boucles", "accessoires": ["tablier-#3f7d4f"], "numero": 1},
}
F = {"peau": "#d9a27c", "bas": "#2c3e50", "cheveux": "#2a1c14", "coiffure": "boucles"}
persos.update({"frere1": {**F, "haut": "#c0392b", "typeHaut": "sweat", "taille": 1.1, "numero": 1}, "frere2": {**F, "haut": "#7a4fb0", "typeHaut": "sweat", "taille": 0.88, "numero": 2},
               "frere3": {**F, "haut": "#1f7a6b", "typeHaut": "tshirt", "taille": 0.66, "numero": 3}})
plans = []


def p(id, x, z, rot, anim="idle", expr="neutre", y=0, **k):
    return {"id": id, "position": [x, y, z], "rotationY": rot, "anim": anim, "expression": expr, **k}


def plan(nom, texte, de, vers, fov, personnages=(), objets=(), decor="mur-soir", **reglages):
    plans.append({"nom": nom, "texte": texte, "decor": decor, "cadrage": "large", "mouvement": "avant", "camera": {"de": de, "vers": vers, "fov": fov},
                  "personnages": list(personnages), "objets": list(objets), "reglagesDecor": reglages})


FOULE = [{"centre": [0, -3], "n": 24, "rayon": 12.5, "aplat": 0.62, "vers": [0, 60], "ecart": 3.7, "numeros": [1, 3, 2, 4, 2, 1, 1, 3, 2, 5, 1, 2]}]
for nom, dec in (("01-soir", "mur-soir"), ("01-jour", "mur")):
    plan(nom, "Dans cette ville, on naît avec un numéro.", [0, 8.0, 23], [0, 5.6, -20], 76, decor=dec, foules=FOULE)
plan("02-freres", "Le premier enfant, c'est le 1.", [0.2, 4.8, 10.5], [0.1, 3.0, -8], 56,
     [p("frere1", -3.0, -5.0, 6, "mains-hanches", "fier"), p("frere2", 0.5, -4.6, 0, "idle", "content"), p("frere3", 3.3, -4.2, -6, "salut", "rire")])
plan("08-calin", "Quand deux frères se serrent dans les bras, leurs numéros s'allument.", [0.0, 3.3, 5.6], [0.0, 3.0, -5], 52,
     [p("frere1", -1.35, -5.0, 20, "calin-D", "content", allume=1), p("frere2", 1.2, -4.8, -20, "calin-G", "rire", allume=1)])
plan("11-numero", "Et j'ai le numéro 2.", [0.0, 3.9, 2.4], [0.0, 3.75, -5], 46, [p("heros", 0, -5.0, 0, "idle", "gene")])
plan("12-trou", "Dans notre cadre, il y a un trou.", [2.2, 5.6, -5.6], [-0.4, 4.3, -23], 54, [p("heros", -1.5, -17.4, 168, "regarde-haut", "triste")])
plan("12b-cadre", "Il y a un trou.", [0.4, 5.8, -17.3], [0.0, 5.45, -23.5], 50)
plan("13-mere", "C'est une erreur. Ça arrive.", [0.3, 5.4, -4.0], [0.2, 3.5, -22], 56,
     [p("heros", -2.3, -17.4, 50, "idle", "triste"), p("mere", 2.4, -16.6, 28, "idle", "gene")])
plan("27-affiches", "On a collé des affiches partout.", [0.0, 4.8, -3.6], [-0.1, 3.3, -22], 58,
     [p("sarah", 2.2, -15.6, -8, "tend", "content", tient="affiche-cherche"), p("heros", -3.1, -19.2, 172, "touche-mur", "determine")], affiches=True)
plan("32-suspects", "Kevin. La factrice. Le prof de sport. La fleuriste. Et Hugo.", [0, 12.5, 9.5], [0, 2.6, -8.5], 62,
     [p("kevin", -4.3, -10.0, 10, "mains-hanches", "malicieux"), p("factrice", 0, -10.4, 0, "idle", "gene"), p("prof", 4.3, -10.0, -10, "mains-hanches", "colere"),
      p("fleuriste", -2.3, -3.8, 6, "idle", "neutre"), p("hugo", 2.3, -3.8, -6, "idle", "gene")])
(ICI / "controle-numero2.json").write_text(json.dumps({"titre": "controle", "personnages": persos, "plans": plans}, ensure_ascii=False, indent=1))
print([(i + 1, q["nom"]) for i, q in enumerate(plans)])
