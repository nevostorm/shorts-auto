"""Écrit controle-ocean.json : les plans d'essai du décor « océan » (images fixes à montrer à Pierre)."""
import json
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parents[1]))
PERRON, RAMEUSE, ASSIS = 9.6, [0, 0, 6.2], [0, 0.1, 0.5]   # voir decors_ocean.py
QUAI = -PERRON - 0.15

persos = {k: v for k, v in json.loads((ICI.parents[2] / "scripts" / "horloge.json").read_text())["personnages"].items() if k in ("heros", "kevin", "boulangere")}
persos["maire"] = {"peau": "#e8b996", "haut": "#2c3e50", "typeHaut": "costume", "bas": "#2c3e50", "cheveux": "#9a9a9a", "coiffure": "courte", "accessoires": ["echarpe-maire", "moustache"]}
persos["mere"] = {"peau": "#eab892", "haut": "#c4687a", "typeHaut": "chemise", "bas": "#4a4560", "cheveux": "#8d7565", "coiffure": "chignon"}
persos["mere-blessee"] = {**persos["mere"], "accessoires": ["bandages"]}
persos["mere-boulangere"] = {"peau": "#f0c9a8", "haut": "#e9b44c", "typeHaut": "chemise", "bas": "#6b4a35", "cheveux": "#d9d4cc", "coiffure": "chignon", "accessoires": ["lunettes"]}
plans = []


def p(id, x, z, rot, anim="idle", expr="neutre", y=0, **k):
    return {"id": id, "position": [x, y, z], "rotationY": rot, "anim": anim, "expression": expr, **k}


def sur(id, nom, pos, rot=0, anim="idle", expr="neutre", **k):
    return {"id": id, "sur": nom, "position": list(pos), "rotationY": rot, "anim": anim, "expression": expr, **k}


def plan(nom, texte, decor, de, vers, fov, personnages=(), objets=(), **reglages):
    plans.append({"nom": nom, "texte": texte, "decor": "ocean-" + decor, "cadrage": "large", "mouvement": "avant",
                  "camera": {"de": de, "vers": vers, "fov": fov}, "personnages": list(personnages), "objets": list(objets), "reglagesDecor": reglages})


# plan 1 (retravaillé avec Pierre le 24/12) : un enfant de dos tend les bras, sa mère s'éloigne ; les autres maisons rapetissent en file
persos["enfant"] = {"peau": "#eab892", "haut": "#e2574c", "typeHaut": "sweat", "bas": "#3b4a6b", "cheveux": "#5a3a22", "coiffure": "courte"}
for i, (peau, haut, bas, cheveux, coiffure) in enumerate((("#f0c9a8", "#e9b44c", "#6b4a35", "#b9b4ae", "chignon"), ("#c68a5e", "#5fa58a", "#3b4a6b", "#d9d4cc", "longue"),
                                                          ("#8d5a3c", "#d9774c", "#44506b", "#8f8a86", "boucles"))):
    persos[f"mere{i}"] = {"peau": peau, "haut": haut, "typeHaut": "chemise", "bas": bas, "cheveux": cheveux, "coiffure": coiffure}
V = -3.0   # recul des maisons, unités par seconde (bien visible en 3 s)
FILE = [{"nom": n, "modele": m, "pos": [x, [z, V]], "lacet": l, "lumiere": z > -60, **({"amarre": [-7, 1.0]} if n == "a" else {})} for n, m, x, z, l in (
    ("a", 0, -3.5, -35, 6), ("b", 4, -24, -60, 16), ("c", 3, 11, -73, -8), ("d", 1, -13, -99, 8), ("e", 2, 24, -116, -12), ("f", 5, -46, -112, 18),
    ("g", 0, 2, -142, 0), ("h", 4, -32, -158, 0), ("i", 1, 40, -168, 0))]
plan("01-monde", "Dans cette ville, la maison de ta mère s'éloigne.", "soir", [[-8.7, 17.5, 15], [-8.7, 18.8, 15.6]], [[-6.9, 1.6, -22], [-6.7, 1.4, -25]], 62,
     [p("enfant", -9.6, 2.0, 172, "tend", "triste"), sur("mere", "a", (1.4, 0, 8.0), 0, "salut", "triste"), sur("mere0", "b", (1.2, 0, 7.8), 0, "idle", "triste"),
      sur("mere1", "c", (1.2, 0, 7.8), 0, "salut", "triste"), sur("mere2", "d", (1.2, 0, 7.8), 0, "idle", "triste")],
     maisons=FILE, iles=15, ecart=48, vide=[-400, 400, -185, 0], avance=[0, V], sillage=1, arbres=False)
plan("02-un-metre", "Un mètre par jour sans l'appeler.", "soir", [10.2, 6.4, 6.4], [3.6, 2.2, -9], 60,
     [sur("mere", "m", (1.8, 0, 7.8), 0, "salut", "triste")],
     maisons=[{"nom": "m", "modele": 0, "pos": [2, -21], "lacet": 8, "amarre": [7, 1.0]}], vide=[-14, 20, -60, 0])
plan("03-boulangere", "La boulangère appelle chaque matin. Sa mère habite encore contre sa porte.", "matin", [-19, 7.5, -1.5], [2, 3.4, -0.5], 54,
     [p("boulangere", 0.6, 2.2, 180, "idle", "content"), sur("mere-boulangere", "m", (1.0, 0, 8.0), 0, "salut", "content")],
     maisons=[{"nom": "m", "modele": 3, "pos": [0, QUAI]}], volets=1)
plan("05-maire", "Le maire, lui, a besoin d'une longue-vue.", "soir", [-15.8, 6.6, 8.2], [-21.4, 4.5, -2], 58,
     [p("maire", -20.7, 3.7, 199, "regarde-bas", "neutre")], [{"type": "longue-vue", "position": [-19.2, 0, 1.6], "rotationY": 19}],
     iles=0, maisons=[{"nom": "loin", "modele": 1, "pos": [-71, -146], "lacet": 22}])
plan("13-volets", "Ouvre tes volets, petit.", "matin", [8.4, 4.8, -4.2], [-1.4, 3.9, 4.6], 54,
     [p("boulangere", 1.8, 2.6, 58, "idle", "triste")], volets=0)
plan("21-barque", "Je comptais chaque coup de rame.", "nuit", [3.6, 1.6, -29], [0, 0.6, -40], 52,
     [sur("heros", "barque", ASSIS, 0, "rame", "gene")], barque={"pos": [0, -40]}, iles=0, vue=75)
plan("24-perron", "Un perron. Son perron.", "nuit", [4.5, 3.0, -33], [-0.6, 2.4, -56], 58,
     [sur("heros", "barque", (0, 0.1, 0.5), 200, "idle", "surpris")], barque={"pos": [1.2, -47.5], "lacet": 12, "rame": False}, iles=0,
     maisons=[{"nom": "maman", "modele": "maman", "pos": [0, -62], "lampe": 0, "rames": "posees"}], vue=70)
plan("26-rames", "Et puis j'ai vu les rames. Usées jusqu'au bois.", "nuit", [-1.5, 3.6, -53.3], [1.5, 0.7, -55.7], 54,
     iles=0, maisons=[{"nom": "maman", "modele": "maman", "pos": [0, -62], "lampe": 0, "rames": "posees"}], lampe=[2.5, 5.5, -50, 26, "#ffcf96"])
plan("27-traits", "Et sur le mur, des traits. Mille cinquante-cinq.", "nuit", [20.5, 5.2, -65.5], [5.5, 4.4, -62.2], 58,
     [sur("heros", "maman", (7.65, 0.05, -1.95), 270, "touche-mur", "triste")], iles=0,
     maisons=[{"nom": "maman", "modele": "maman", "pos": [0, -62], "lampe": 0, "rames": "posees"}], lampe=[13, 5.5, -57, 40, "#ffc27a"])
plan("30-dernier", "Les traits s'arrêtaient il y a quarante jours.", "nuit", [10.8, 4.9, -70.6], [5.9, 3.7, -65.2], 46,
     [sur("heros", "maman", (7.65, 0.05, -1.95), 270, "touche-mur", "triste")], iles=0,
     maisons=[{"nom": "maman", "modele": "maman", "pos": [0, -62], "lampe": 0, "rames": "posees"}], lampe=[12, 6, -61, 30, "#ffc27a"])
plan("34-manger", "Elle a dit : tu as mangé ?", "nuit", [-3.7, 5.8, -58.4], [1.2, 3.1, -62.8], 60,
     [sur("mere-blessee", "maman", (1.7, 0.75, -1.9), 0, "assis-blesse", "neutre"), sur("heros", "maman", (0.5, 0.2, 0.8), 157, "agenouille", "triste")],
     iles=0, maisons=[{"nom": "maman", "modele": "maman", "pos": [0, -62], "lampe": 0.8, "rames": "posees"}], lampe=[-2.5, 6.2, -59, 7, "#ffd9b0"])
plan("36-matin", "Au matin, sa maison touchait la mienne.", "matin", [-23, 9, -3], [0, 4.0, 0.2], 56,
     [p("heros", 1.2, 2.0, 200, "idle", "content", y=0.2), sur("mere-blessee", "maman", (1.3, 0, 8.7), 0, "idle", "content")],
     maisons=[{"nom": "maman", "modele": "maman", "pos": [0, QUAI], "lampe": 1, "rames": "posees"}], volets=1, vide=[-60, 40, -45, 0])
plan("38-volets", "Alors j'ai ouvert mes volets.", "soir", [-2.8, 5.5, 14.2], [-1.9, 4.2, 0], 70,
     [p("heros", -0.9, 8.6, 172, "idle", "surpris", y=0.2)], volets=1, rament=True, meres=5, chambre=2.2, iles=80, ecart=21, vide=[-60, 60, -42, 0])
plan("40-elles-rament", "Et elles avançaient. Elles ramaient toutes.", "soir", [0, 27, 5], [0, 3, -50], 64,
     rament=True, meres=16, iles=95, ecart=22, avance=[0, 1.2])
(ICI / "controle-ocean.json").write_text(json.dumps({"titre": "controle", "personnages": persos, "plans": plans}, ensure_ascii=False, indent=1))
print(len(plans), "plans")
