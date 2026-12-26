"""Écrit controle-soleil.json : les plans d'essai du décor « soleil » (images fixes à montrer à Pierre)."""
import json
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parents[1]))
persos = {k: v for k, v in json.loads((ICI.parents[2] / "scripts" / "horloge.json").read_text())["personnages"].items() if k in ("heros", "sarah", "hugo", "boulangere")}
persos["maire"] = {"peau": "#e8b996", "haut": "#2c3e50", "typeHaut": "costume", "bas": "#2c3e50", "cheveux": "#9a9a9a", "coiffure": "courte", "accessoires": ["echarpe-maire", "moustache"]}
persos["kevin-bronze"] = {"peau": "#f3d3b8", "bronzage": "#c4512f", "haut": "#2ecc71", "typeHaut": "tshirt", "bas": "#2c3e50", "cheveux": "#3b2a1a", "coiffure": "courte"}
persos["kevin-nuit"] = {**persos["kevin-bronze"], "typeHaut": "pyjama", "haut": "#58c98a", "bas": "#58c98a", "accessoires": ["bonnet-nuit-#2f8f5c"]}
persos["voisin"] = {"peau": "#e0aa84", "haut": "#e08a3c", "typeHaut": "chemise", "bas": "#5a4a3c", "cheveux": "#c9c4bc", "coiffure": "courte", "accessoires": ["moustache"]}
persos["voisine"] = {"peau": "#c68a5e", "haut": "#3f9a94", "typeHaut": "chemise", "bas": "#44506b", "cheveux": "#2a1c14", "coiffure": "chignon", "accessoires": ["lunettes"]}
persos["monsieur"] = {"peau": "#f0c9a8", "haut": "#c8574a", "typeHaut": "sweat", "bas": "#3b4a6b", "cheveux": "#d9d4cc", "coiffure": "courte", "accessoires": ["lunettes"]}
plans = []


def p(id, x, z, rot, anim="idle", expr="neutre", y=0, **k):
    return {"id": id, "position": [x, y, z], "rotationY": rot, "anim": anim, "expression": expr, **k}


def plan(nom, texte, de, vers, fov, personnages=(), objets=(), decor="soleil", **reglages):
    plans.append({"nom": nom, "texte": texte, "decor": decor, "cadrage": "large", "mouvement": "avant",
                  "camera": {"de": de, "vers": vers, "fov": fov}, "personnages": list(personnages), "objets": list(objets), "reglagesDecor": reglages})


plan("01-monde", "Dans cette ville, une dispute bloque le soleil.", [4.0, 14.5, 11.5], [-2.8, 11.4, -16], 64,
     [p("heros", -3.6, -6.5, 292, "bras-croises", "furieux"), p("sarah", 1.6, -7.8, 58, "bras-croises", "furieux")], craie=False)
plan("03-haie", "D'habitude, on fait la paix avant le dîner.", [-10.5, 6.2, -16.5], [-9.6, 3.0, 0], 52,
     [p("voisin", -12.4, -3.4, 80, "tend", "gene"), p("voisine", -6.8, -3.4, 280, "tend", "degout")], [{"type": "haie", "position": [-9.6, 0, -2.6]}], craie=False)
plan("05-kevin", "Kevin a bronzé en dormant. D'un seul côté.", [2.6, 5.4, -9.0], [1.7, 3.1, 2], 50,
     [p("kevin-bronze", 0.6, 0.6, 186, "haussement", "gene")], [{"type": "transat", "position": [5.2, 0, 3.5], "rotationY": 200}], craie=False)
plan("08-craie", "Alors le maire a tracé une ligne au bord d'une ombre.", [6.0, 9.0, 18.0], [-1.2, 1.2, 1.5], 56,
     [p("maire", 4.6, 7.4, 262, "craie", "determine", tient="baton-craie")])
plan("11-chat", "Même un monsieur et son chat.", [0.6, 5.4, -11.0], [0.0, 2.5, 1], 54,
     [p("monsieur", -2.6, 0.4, 125, "bras-croises", "colere"), p("maire", 0.0, 4.6, 180, "tend", "content")], [{"type": "chat", "position": [2.7, 0, 0.2], "rotationY": 215, "taille": 1.4}])
plan("13-biscottes", "Le maire grignotait des biscottes.", [-4.2, 5.0, -1.4], [-0.6, 3.7, 8.5], 50,
     [p("maire", -1.6, 7.6, 196, "grignote", "gene", tient="biscotte"), p("boulangere", 3.6, 14, 100, "marche", "colere", tient="baguette")])
plan("21-pyjamas", "Toute la ville est venue sous ma fenêtre. En pyjama.", [4.6, 11.5, -13.5], [12.0, 4.2, 1.5], 62,
     [p("heros", 15.0, 0, 262, "idle", "gene", y=6.4), p("maire", 9.0, -4.6, 70, "bras-leves", "furieux"), p("kevin-nuit", 9.6, 0.2, 85, "pointe", "colere")],
     foules=[{"centre": [5.0, 4.0], "n": 12, "rayon": 6.0, "vers": [15, 0]}])
plan("28-ombre", "Tout le monde a regardé l'ombre.", [1.6, 19.5, 18.5], [0.4, 0.0, 2.6], 60, [p("maire", -3.4, 8.2, 85, "regarde-bas", "peur")],
     foules=[{"centre": [7.6, 4.0], "n": 7, "rayon": 3.4, "vers": [1, 6]}, {"centre": [-6.6, 1.6], "n": 6, "rayon": 3.2, "vers": [1, 6]}])
plan("31-cave", "Je tremblais. Et une main a pris la mienne.", [0.2, 5.0, 9.6], [0.0, 3.5, -2.5], 58,
     [p("heros", -2.2, -1.2, 5, "donne-main-D", "gene"), p("sarah", 2.0, -1.2, -5, "donne-main-G", "neutre")], decor="cave")
plan("35-sortie", "Et l'ombre n'avait pas bougé.", [-6.0, 5.4, 4.6], [-7.0, 3.6, 24], 52,
     [p("heros", -9.1, 19.0, 178, "donne-main-G", "surpris"), p("sarah", -4.9, 19.0, 182, "donne-main-D", "surpris")])
plan("41-pardon", "Pardon.", [1.6, 5.0, -4.2], [0.3, 3.5, 6.6], 50,
     [p("maire", -2.0, 6.0, 135, "idle", "triste"), p("boulangere", 2.8, 6.0, 245, "tend", "content", tient="baguette")])
plan("43-ligne", "Et l'ombre a dépassé la ligne.", [3.4, 4.6, 15.6], [0.8, 0.0, 6.4], 46, [], haut=0.9)
plan("44-couche", "Le soleil s'est couché.", [4.4, 15.5, 13.5], [-2.8, 10.6, -16], 62,
     [p("maire", -4.6, -5.0, 20, "allonge", "endormi"), p("kevin-nuit", 2.2, -3.0, 110, "allonge", "endormi")], haut=0.33,
     foules=[{"centre": [0, -4], "n": 9, "rayon": 9.5, "anim": "allonge", "expr": "endormi"}])
plan("45-nuit", "Sauf nous deux.", [2.6, 11.5, 8.0], [-2.4, 10.6, -16], 62,
     [p("heros", -2.9, -8.6, 196, "donne-main-G", "neutre"), p("sarah", 1.2, -9.65, 192, "donne-main-D", "neutre")], haut=0)
plan("46-enface", "Et de l'autre côté de la Terre, le soleil s'est levé.", [4.4, 14.5, 13.5], [-2.8, 11.0, -16], 62, decor="soleil-enface", craie=False, haut=0.62,
     foules=[{"centre": [-1.5, -9], "n": 8, "rayon": 6.5, "vers": [-6, -40], "pyjama": False, "anim": "ebloui", "lampe": True}])
T = [("#8d5a3c", "#e8a530", "#3b4a6b", "#1a1a1a", "boucles"), ("#f0c9a8", "#3f9a94", "#5a4a3c", "#c9a15a", "longue"), ("#c68a5e", "#d9574c", "#2c3e50", "#2a1c14", "courte"),
     ("#eab892", "#7f6bc4", "#44506b", "#d9d4cc", "chignon"), ("#e0aa84", "#4f9a5a", "#3b2f2a", "#4a2f1d", "courte")]
for i, (a, b, c, d, e) in enumerate(T):
    persos[f"loin{i}"] = {"peau": a, "haut": b, "typeHaut": "sweat", "bas": c, "cheveux": d, "coiffure": e}
plan("47-attendaient", "Ça faisait onze jours qu'ils attendaient.", [1.8, 6.4, -18.5], [-0.6, 3.6, -2], 56,
     [p("loin0", -4.3, -1.2, 175, "idle", "surpris", tient="lanterne"), p("loin1", 1.7, -3.6, 200, "ebloui", "content"), p("loin2", 4.6, -1.0, 190, "idle", "content", tient="lanterne"),
      p("loin3", -1.0, 1.6, 190, "idle", "surpris"), p("loin4", 2.2, 3.2, 200, "idle", "surpris", tient="lanterne")], decor="soleil-enface", craie=False, haut=0.7)
(ICI / "controle-soleil.json").write_text(json.dumps({"titre": "controle", "personnages": persos, "plans": plans}, ensure_ascii=False, indent=1))
print(len(plans), "plans")
