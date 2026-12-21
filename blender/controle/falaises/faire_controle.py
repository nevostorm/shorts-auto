"""Écrit controle-fil-rouge.json : les plans d'essai du décor « falaises » (images fixes à montrer à Pierre)."""
import json
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parents[1]))
from decors import figurant  # noqa: E402

base = json.loads((ICI.parents[2] / "scripts" / "super-pouvoir.json").read_text())["personnages"]
persos = {k: base[k] for k in ("heros", "sarah", "hugo", "kevin", "maire", "boulangere", "ines")}
for i in range(40):
    persos[f"h{i}"] = figurant(900 + i)
B = -9.0


def p(id, x, z, rot, anim="idle", expr="content", y=0, **k):
    return {"id": id, "position": [x, y, z], "rotationY": rot, "anim": anim, "expression": expr, **k}


plans = []


def descente(z, x=1.35):
    """Points du fil qui passe le bord puis tombe dans la brume, sans toucher la roche."""
    return [[B + 0.3, 0.12, z], [B + x, -2.5, z], [B + x, -46, z]]


def plan(nom, texte, camera, personnages=(), fils=(), decor="falaises", reglages=None, mouvement="avant", **k):
    plans.append({"nom": nom, "texte": texte, "decor": decor, "cadrage": "large", "mouvement": mouvement, "camera": camera,
                  "personnages": list(personnages), "fils": list(fils), "reglagesDecor": reglages or {}, **k})


plan("01-monde", "Dans cette ville, un fil rouge te relie à la personne que tu vas aimer.",
     {"de": [[0, 25, 54], [0, 19, 44]], "vers": [[0, 0, -8], [0, -2, -12]], "fov": 64},
     reglages={"fil_kevin": True, "habitants": 34, "zone_libre": None, "zone_fils": [26, 60]})
plan("04-panier", "La boulangère livre ses croissants par-dessus le Grand Vide.",
     {"de": [[-17.5, 7, 12], [-15.5, 6.6, 11]], "vers": [[-5, 2.4, -4], [-3, 2.4, -4]], "fov": 58},
     [p("boulangere", -11, 0, 62, "salut")],
     [{"chemin": ["boulangere:G", [11, 5.5, -9]], "tension": 0.93, "porte": [{"type": "panier", "u": [0.05, 0.75]}]}])
plan("08-en-bas", "Tout droit. Dans le brouillard.",
     {"de": [[-3.4, 9.5, 5.5], [-3.0, 10.5, 4.8]], "vers": [[-9.6, -1, -1.0], [-8.4, -5, -1.4]], "fov": 72},
     [p("heros", -10.3, 0, 60, "regarde-bas", "choque")],
     [{"chemin": ["heros:D", *descente(-1.0, 1.8)], "tension": 0.97}])
plan("14-nuit", "Mais ce soir-là, le fil a bougé.",
     {"de": [[1.5, 5, 11], [0, 4.6, 10]], "vers": [[-10, 2.0, -1], [-9.6, 1.8, -1]], "fov": 52},
     [p("heros", -9.2, 0, 72, "assis-bord", "surpris")],
     [{"chemin": ["heros:D", [B + 2.1, -3, -1.6], [B + 2.1, -46, -1.6]], "tension": 0.95, "coups": [1.0, 1.7, 2.4]}], decor="falaises-nuit")
plan("25-file", "La boulangère, le maire, toute la rue est venue.",
     {"de": [[-2, 6.5, 13], [-4, 6.6, 15]], "vers": [[-14, 2.0, -0.5], [-15, 2.0, -0.5]], "fov": 60},
     [p("heros", -11, 0, 90, "tire", "peur"), p("hugo", -13.7, 0, 90, "tire", "colere"),
      p("boulangere", -16.4, 0, 90, "tire", "colere"), p("maire", -19.1, 0, 90, "tire", "peur"), p("h0", -21.8, 0, 90, "tire", "colere"),
      p("kevin", -11.7, -6.8, 30, "main-poche", "gene")],
     [{"chemin": ["h0:M", "maire:M", "boulangere:M", "hugo:M", "heros:M", *descente(0)], "tension": 1, "tremble": 0.03}])
plan("35-sarah", "Tu en as mis, du temps !",
     {"de": [[-17.5, 5.6, 5], [-16.2, 5.2, 4]], "vers": [[-8.6, 1.0, -0.5], [-8.6, 1.2, -0.5]], "fov": 48},
     [p("sarah", -8.15, 0, -78, "agrippe", "fier", y=-3.5), p("heros", -13.4, -3.2, 60, "tire", "choque")],
     [{"chemin": ["heros:M", *descente(-1.5)], "tension": 0.8}])
grimp = []
for k, z in enumerate((-0.5, -9)):
    for i in range(14):
        coucou = i % 2 == 1  # un sur deux tient le fil d'une main et salue, côté Vide ; l'autre grimpe, côté roche
        dx, dz = (1.15, -0.95) if coucou else (-0.7, -0.95)
        grimp.append(p(f"h{k * 14 + i + 4}", B + 2.3 + dx, z + dz, 40, "grimpe-coucou" if coucou else "grimpe",
                       ["content", "rire", "surpris", "rire", "fier", "content"][i % 6], y=-7.2 - i * 2.9 - k * 1.3))
plan("36-toute-une-ville", "Et derrière Sarah, accrochée à nos fils, il y avait toute une ville.",
     {"de": [[2, 7, 12], [5.5, 9.5, 16]], "vers": [[-8.5, -5, -3], [-7.5, -5.5, -4]], "fov": 68},
     [p("sarah", -10.6, 3.2, 70, "salut", "content", bracelet="G"), p("heros", -13, -0.5, 90, "tire", "choque"),
      p("hugo", -15.7, -0.5, 90, "tire", "surpris"), p("kevin", -13, -9, 90, "tire", "choque"), p("maire", -15.7, -9, 90, "tire", "choque")] + grimp,
     [{"chemin": ["hugo:M", "heros:M", *descente(-0.5, 2.3)], "tension": 1},
      {"chemin": ["maire:M", "kevin:M", *descente(-9, 2.3)], "tension": 1}],
     reglages={"zone_fils": [-24, 60]})
# états du fil : tendu, mou, un coup qui arrive
for nom, t in (("fil-tendu", {"tension": 1, "tremble": 0.05}), ("fil-mou", {"tension": 0.25}), ("fil-coup", {"tension": 0.95, "coups": [0.75]})):
    plan(nom, "un deux trois quatre", {"de": [-8.5, 4.8, 10.5], "vers": [-12, 2.2, 0], "fov": 52},
         [p("heros", -14.6, 0, 62, "idle", "surpris")],
         [{"chemin": ["heros:D", *descente(-0.4)], **t}])
(ICI / "controle-fil-rouge.json").write_text(json.dumps({"titre": "controle", "personnages": persos, "plans": plans}, ensure_ascii=False, indent=1))
print(len(plans), "plans")
