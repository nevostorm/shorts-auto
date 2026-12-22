"""Écrit controle-hotte.json : les plans d'essai du décor « hotte » (images fixes à montrer à Pierre)."""
import json
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parents[1]))
from decors import figurant  # noqa: E402

persos = {k: v for k, v in json.loads((ICI.parents[2] / "scripts" / "horloge.json").read_text())["personnages"].items() if k in ("heros", "sarah", "hugo", "kevin", "boulangere")}
persos["maire"] = {"peau": "#e8b996", "haut": "#2c3e50", "typeHaut": "costume", "bas": "#2c3e50", "cheveux": "#9a9a9a", "coiffure": "courte", "accessoires": ["echarpe-maire", "moustache"]}
persos["lea"] = {"peau": "#f0c9a8", "haut": "#ff9ec4", "typeHaut": "sweat", "bas": "#ffd1e3", "cheveux": "#8a5a30", "coiffure": "longue", "taille": 0.8}
for i in range(8):
    persos[f"r{i}"] = {**figurant(700 + i), "typeHaut": "costume" if i % 2 else "chemise", "accessoires": ["bonnet-" + ["#d8343c", "#e9a62b", "#2f66c4"][i % 3]]}
plans = []


def p(id, x, z, rot, anim="idle", expr="content", y=0, **k):
    return {"id": id, "position": [x, y, z], "rotationY": rot, "anim": anim, "expression": expr, **k}


def plan(nom, texte, camera, personnages=(), objets=(), decor="hotte", **reglages):
    plans.append({"nom": nom, "texte": texte, "decor": decor, "cadrage": "large", "mouvement": "avant", "camera": camera,
                  "personnages": list(personnages), "objets": list(objets), "reglagesDecor": reglages})


plan("01-monde", "Dans cette ville, on vit au fond de la hotte du Père Noël.",
     {"de": [[0, 30, 60], [0, 28, 57]], "vers": [[0, 60, -30], [0, 60, -30]], "fov": 100})
plan("03-main", "À chaque arrêt, elle attrape une maison. Avec les gens dedans.",
     {"de": [[8, 46, 30], [8, 46, 28]], "vers": [[-2, 66, -40], [-2, 68, -40]], "fov": 72},
     main={"pos": [2, [64, 5], -40], "tient": "3", "lacet": -12}, humeur="peur")
plan("05-fond", "Nous, tout au fond, dans le noir.",
     {"de": [[-1, 6.5, 13], [-1, 6.2, 12]], "vers": [[-7.5, 4.0, -8], [-7.5, 4.0, -8]], "fov": 60},
     [p("heros", -4.4, 0.5, 15, "idle", "gene")])
plan("08-sans-nom", "La nôtre n'en a pas. Alors à l'école, on m'appelle Sans-Nom.",
     {"de": [[0.5, 7.5, 25], [0.5, 7, 23.5]], "vers": [[0.6, 7, -8], [0.6, 7, -8]], "fov": 70},
     [p("heros", -4.2, 2, 10, "haussement", "gene"), p("hugo", 3.4, 1.5, -15, "idle", "content")])
plan("16-accroche", "J'ai sauté. Et je me suis accroché au gant.",
     {"de": [[16, 30, 26], [16, 32, 25]], "vers": [[4, 37, -9], [4, 39, -9]], "fov": 62},
     [{"id": "heros", "sur": "main", "position": [7.4, 4.3, 0.4], "rotationY": 5, "anim": "suspendu", "expression": "peur"}],
     main={"pos": [0.5, [24, 6], -9], "tient": "hugo", "lacet": 12}, prises=9, humeur="choque")
plan("18-salon", "Un salon. Un sapin. Et une petite fille qui dormait sur le canapé.",
     {"de": [[2.6, 3.4, 11.5], [2.4, 3.4, 11]], "vers": [[-2.3, 2.9, -3], [-2.3, 2.9, -3]], "fov": 48},
     [p("lea", 0.55, -4.7, 0, "assis", "endormi", y=0.15)], decor="salon-noel",
     maison={"nom": "hugo", "etiquette": "LÉA", "pos": [-1.9, 0, 1.4], "taille": 0.17, "rot": 12},
     main={"pos": [-1.9, [0.5, 0.6], 1.4], "taille": 0.17, "ouverte": 0.7, "haut": 7.6, "lacet": 12, "tourne": -62})
plan("23-vide", "Il ne restait plus rien. Juste ma maison. Et celle du maire.",
     {"de": [[5, 9, 40], [4.5, 9, 38.5]], "vers": [[-13, 10, -5], [-13, 10, -5]], "fov": 62},
     [p("heros", -4, 2, 260, "idle", "triste"), p("maire", -17.5, 9, 100, "idle", "triste")], vide=True)
plan("28-pas-etiquette", "Elle a touché mon toit. Et elle s'est arrêtée.",
     {"de": [[8, 3.2, 16], [7.6, 3.2, 15]], "vers": [[-7, 13, -7], [-7, 13, -7]], "fov": 72},
     [p("heros", -2.6, 1.5, 215, "regarde-haut", "surpris"), p("maire", -17, 6, 130, "regarde-haut", "surpris")], vide=True,
     main={"pos": [-9.5, 0.6, -7.5], "ouverte": 1, "haut": 10, "lacet": 24, "tourne": -80})
(ICI / "controle-hotte.json").write_text(json.dumps({"titre": "controle", "personnages": persos, "plans": plans}, ensure_ascii=False, indent=1))
print(len(plans), "plans")
