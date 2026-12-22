"""Écrit controle-horloge.json : les plans d'essai du décor « horloge » (images fixes à montrer à Pierre)."""
import json
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parents[1]))
from decors import figurant  # noqa: E402

base = json.loads((ICI.parents[2] / "scripts" / "fil-rouge.json").read_text())["personnages"]
persos = {k: base[k] for k in ("heros", "sarah", "hugo", "kevin", "maire", "boulangere")}
persos["maire"] = {**persos["maire"], "accessoires": persos["maire"]["accessoires"] + ["casque"]}
VENT = ["#f1c40f", "#e74c3c", "#2ecc71", "#ff7fa8", "#3498db"]
for i, k in enumerate(("heros", "hugo", "kevin", "sarah")):
    acc = [a for a in persos[k].get("accessoires", [])]
    persos[k + "-vent"] = {**persos[k], "accessoires": acc + [f"echarpe-vent-{VENT[i]}"]}
    persos[k + "-ecole"] = {**persos[k], "accessoires": acc + ["cartable"]}
for i in range(20):
    persos[f"h{i}"] = figurant(900 + i)
plans = []


def p(id, x, z, rot, anim="idle", expr="content", y=0, **k):
    return {"id": id, "position": [x, y, z], "rotationY": rot, "anim": anim, "expression": expr, **k}


def plan(nom, texte, camera, personnages=(), objets=(), mouvement="avant", **reglages):
    plans.append({"nom": nom, "texte": texte, "decor": "horloge", "cadrage": "large", "mouvement": mouvement, "camera": camera,
                  "personnages": list(personnages), "objets": list(objets), "reglagesDecor": reglages})


plan("01-monde", "Dans cette ville, on vit sur les aiguilles d'une horloge géante.",
     {"de": [[14, 172, 178], [14, 165, 172]], "vers": [[2, 0, 14], [2, 0, 12]], "fov": 74},
     petite=203, grande=287, trotteuse=[146, 6], chaines=False)
plan("02-fissure", "Et cette semaine, la mienne est en train de casser.",
     {"de": [[16.5, 7.4, -96], [15.5, 6.8, -97]], "vers": [[1.5, 1.6, -106.5], [1.5, 1.5, -106.5]], "fov": 58},
     [p("heros", 3.2, -109.5, 45, "regarde-bas", "choque")], repere="trotteuse", trotteuse=[60, 6], grande=300, fissure=0.55, pli=1.5,
     libre=[-125, -88])
plan("03-riches", "Les riches vivent sur la petite aiguille.",
     {"de": [[-1.5, 6.6, -22], [-1.0, 6.4, -23]], "vers": [[0.6, 2.7, -37], [0.6, 2.7, -37]], "fov": 54},
     [p("maire", -2.6, -35.6, 70, "assis", "fier"), p("boulangere", 3.4, -35.6, -70, "assis", "content")],
     [{"type": "table-the", "position": [0.4, 0, -35.4]}],
     repere="petite", chaines=False, petite=205, grande=295, trotteuse=[325, 6], libre=[-45, -20])
plan("05-trotteuse", "Et nous, sur la trotteuse. Un tour par minute.",
     {"de": [[2.0, 9.2, -99], [2.0, 9.0, -100]], "vers": [[2.7, 2.9, -117], [2.7, 2.9, -117]], "fov": 60},
     [p("heros", 4.6, -112, -8, "tend", "choque"), p("sarah-vent", 4.9, -118.5, 60, "idle", "gene"),
      p("hugo-vent", 4.9, -124, 60, "bras-leves", "rire"), p("kevin-vent", 5.0, -129.5, 60, "idle", "peur")],
     [{"type": "soupe", "position": [4.0, 3.95, -110.3]}],
     repere="trotteuse", trotteuse=[62, 6], grande=310, libre=[-150, -100])
plan("06-saut", "Pour aller à l'école, il faut sauter quand on croise la grande aiguille.",
     {"de": [[17, 8.5, -45], [16, 8.2, -46]], "vers": [[0.5, 4.8, -64], [0.5, 4.8, -64]], "fov": 62},
     [p("heros-ecole", 4.4, -62.2, 70, "bras-leves", "rire", y=2.7), p("hugo-ecole", -0.6, -65.2, 60, "salut", "content", y=1.6),
      p("sarah-ecole", 8.0, -67, 20, "victoire", "rire"), p("kevin-ecole", 6.5, -56.5, 60, "allonge", "gene")],
     repere="grande", grande=40, trotteuse=[27, 6], libre=[-75, -40])
plan("08-bache", "Le chiffre sept est caché sous une bâche.",
     {"de": [[-72, 40, 148], [-70, 39, 144]], "vers": [[-46, 9, 82], [-46, 9, 82]], "fov": 58},
     chaines=False, petite=196, grande=330, trotteuse=[100, 6])
plan("14-plie", "Jeudi, quatre-vingt-dix. Et la trotteuse a plié.",
     {"de": [[31, 8, -80], [33, 8, -82]], "vers": [[4, -3.5, -115], [4, -4, -115]], "fov": 66},
     [p("heros", 4.6, -102.5, 120, "bras-leves", "peur"), p("hugo", 4.4, -98, 130, "accroupi", "choque")],
     repere="trotteuse", trotteuse=[60, 4], grande=300, fissure=0.6, pli=14, penchees=13, glisse=1.2, libre=[-150, -85],
     lampadaire={"de": [13, -5, -118], "vitesse": [1, -7, 0], "rot": [50, 60]})
plan("18-chaines", "Derrière la maison du maire, il y avait des chaînes. Énormes.",
     {"de": [[-45, 6.5, 2], [-43, 6.5, 0]], "vers": [[-19, -0.5, -27], [-19, -0.5, -27]], "fov": 62},
     [p("heros", -27, -16, 200, "idle", "choque", y=-5), p("hugo", -31.5, -14.5, 170, "regarde-haut", "surpris", y=-5)],
     repere="petite", petite=207, grande=297, trotteuse=[337, 6])
plan("26-cloche", "La bâche est tombée. Dessous, il y avait un dessin.",
     {"de": [[-62, 72, 128], [-60, 76, 124]], "vers": [[-42, 0, 76], [-42, 0, 76]], "fov": 50},
     [p("heros", -28, 74, 235, "regarde-bas", "choque"), p("hugo", -27, 67.5, 260, "regarde-bas", "surpris"), p("maire", -30.5, 80, 215, "regarde-bas", "peur"),
      p("sarah", -53, 63, 110, "regarde-bas", "surpris")],
     petite=210, grande=0, trotteuse=[60, 6], chaines=False, bache=False)
plan("31-main", "Et une main est descendue. Grande comme le ciel.",
     {"de": [[3.0, 7.6, -69.5], [3.0, 7.2, -68.8]], "vers": [[0.5, 17, 0], [0.5, 19, 0]], "fov": 80},
     [p("heros", 4.6, -56.5, 0, "regarde-haut", "choque"), p("sarah", 0.6, -53, 10, "bras-leves", "peur"), p("kevin", 1.4, -60, 172, "court", "peur"),
      p("hugo", 4.0, -49, 0, "tremble", "peur")],
     repere="trotteuse", trotteuse=[330, 0], petite=210, grande=0, chaines=False, bache=False, main=[20, -12], humeur="choque",
     libre=[-150, -38])
(ICI / "controle-horloge.json").write_text(json.dumps({"titre": "controle", "personnages": persos, "plans": plans}, ensure_ascii=False, indent=1))
print(len(plans), "plans")
