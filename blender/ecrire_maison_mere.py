"""Écrit scripts/maison-de-ta-mere.json (tous les plans de « la maison de ta mère »). `python blender/ecrire_maison_mere.py`
Repère et réglages : voir l'en-tête de decors_ocean.py. Script : scripts/brouillons/maison-de-ta-mere.md."""
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
PERRON, RAMEUSE, ASSIS = 9.6, (0, 0, 6.2), (0, 0.1, 0.5)   # voir decors_ocean.py
QUAI = -PERRON - 0.15
essais = json.loads((RACINE / "blender" / "controle" / "ocean" / "controle-ocean.json").read_text())
persos = essais["personnages"]
persos["mere-kevin"] = {"peau": "#f0c9a8", "haut": "#5b8fc9", "typeHaut": "chemise", "bas": "#4a4560", "cheveux": "#a8a19a", "coiffure": "longue"}
plans = []


def p(id, x, z, rot, anim="idle", expr="neutre", y=0, **k):
    return {"id": id, "position": [x, y, z], "rotationY": rot, "anim": anim, "expression": expr, **k}


def sur(id, nom, pos, rot=0, anim="idle", expr="neutre", **k):
    return {"id": id, "sur": nom, "position": list(pos), "rotationY": rot, "anim": anim, "expression": expr, **k}


def cam(de, a, vers, vers2=None, fov=56):
    return {"de": [de, a], "vers": [vers, vers2 or vers], "fov": fov}


def va(de, a, u=(0, 1), mode=None):
    return {"de": de, "a": a, "u": list(u), **({"mode": mode} if mode else {})}


def son(nom, a=0.0, volume=0.6):
    return {"son": nom, "a": a, "volume": volume}


def plan(texte, heure, camera, personnages=(), objets=(), r=None, mouvement="avant", **k):
    q = {"texte": texte, "decor": "ocean-" + heure, "cadrage": "large", "mouvement": mouvement, "camera": camera,
         "personnages": list(personnages), "reglagesDecor": r or {}}
    if objets:
        q["objets"] = list(objets)
    plans.append({**q, **k})


def essai(nom):
    return next(q for q in essais["plans"] if q["nom"] == nom)


def maman(z=-62, lampe=0, rames="posees", **k):
    return {"nom": "maman", "modele": "maman", "pos": [0, z], "lampe": lampe, "rames": rames, **k}


def chez_elle(x, y, z, zm=-62):
    """Repère de la maison de la mère -> scène."""
    return [x, y, round(z + zm, 2)]


# table et téléphone du héros, sous sa fenêtre : mêmes objets dans tous les plans de la chambre (7 à 42)
TABLE = [{"type": "kit:furniture/sideTable", "taille": 3.5, "position": [-3.3, 0.18, 7.2], "rotationY": 180},
         {"type": "telephone-fixe", "position": [-3.3, 2.69, 7.2], "rotationY": 20, "couleur": "#e9b44c"}]
DECROCHE = [TABLE[0], {**TABLE[1], "type": "telephone-decroche"}]
SEULE = {"iles": 0}
# ---------------------------------------------------------------- 1. le monde
q1 = essai("01-monde")
plan("Dans cette ville, la maison de ta mère s'éloigne.", "soir", q1["camera"], q1["personnages"], r=q1["reglagesDecor"])
plan("Un mètre par jour sans l'appeler.", "soir", cam([10.2, 6.4, 6.4], [9.8, 6.0, 5.4], [3.6, 2.2, -9], [3.6, 2.4, -14], 60), [sur("mere", "m", (1.8, 0, 7.8), 0, "salut", "triste")],
     r={"maisons": [{"nom": "m", "modele": 0, "pos": [2, [-20, -2.2]], "lacet": 8, "amarre": [7, 1.0]}], "vide": [-14, 20, -75, 0], "sillage": 1}, sons=[son("bois-grince", 0.1, 0.4)])
plan("La boulangère appelle chaque matin. Sa mère habite encore contre sa porte.", "matin", cam([-19, 7.5, -1.5], [-14.5, 6.6, -2.2], [2, 3.4, -0.5], None, 54),
     [p("boulangere", 0.6, 2.2, 205, "idle", "content"), sur("mere-boulangere", "m", (1.0, 0, 8.0), 0, "salut", "content")],
     r={"maisons": [{"nom": "m", "modele": 3, "pos": [0, QUAI]}], "volets": 1})
plan("Kevin appelle le dimanche. Il lui faut déjà une barque.", "matin", cam([-3.2, 3.6, -4.2], [-3.0, 3.4, -6.0], [0.4, 2.0, -18], [0.2, 2.2, -21], 56),
     [sur("kevin", "barque", ASSIS, 0, "rame", "gene"), sur("mere-kevin", "k", (1.4, 0, 8.0), 0, "salut", "content")],
     r={"barque": {"pos": [0.6, [-15.5, -1.0]], "lanterne": 0}, "maisons": [{"nom": "k", "modele": 4, "pos": [-3, -44], "lacet": 6}], "iles": 20, "vide": [-30, 24, -80, 0]}, sons=[son("rame", 0.1, 0.4), son("rame", 0.6, 0.4)])
q5 = essai("05-maire")
plan("Le maire, lui, a besoin d'une longue-vue.", "soir", cam([-15.8, 6.6, 8.2], [-16.6, 6.4, 7.0], [-21.4, 4.5, -2], None, 58), q5["personnages"], q5["objets"], r=q5["reglagesDecor"])
plan("Et les mères n'appellent jamais les premières. Elles disent qu'elles ne veulent pas déranger.", "soir",
     cam(chez_elle(-0.4, 5.6, 4.0), chez_elle(-0.3, 5.3, 3.4), chez_elle(0.75, 3.0, -2.2), None, 66), [sur("mere", "maman", (1.7, 0.75, -1.9), -18, "assis-blesse", "triste", regard=-0.4)],
     r={**SEULE, "maisons": [maman(lampe=1)], "lampe": [-2.2, 6.2, -59, 8, "#ffd9b0"]})
# ---------------------------------------------------------------- 2. moi
G = 13
plan("Moi, je suis parti à dix-huit ans, en claquant la porte.", "matin", cam([6.4, 4.4, 7.4], [6.6, 4.5, 6.8], [G - 2.0, 3.4, -4.5], [G - 1.6, 3.6, -1], 60),
     [p("heros", G - 2.5, -4.0, 0, "marche", "colere", deplacement={"vers": [G - 2.2, 0, 1.6], "debut": 0, "fin": 1, "anim": "marche"})],
     r={"maisons": [{**maman(QUAI, 1, None), "pos": [G, QUAI]}], "traits": 0, "porte": va(1, 0, (0, 0.3), "chute"), "vide": [-20, 45, -60, 0], "arbres": False}, flash=True, sons=[son("porte-ferme", 0.28, 0.9), son("pas-bois", 0.45, 0.3)])
plan("Au début, je n'appelais pas parce que j'étais en colère.", "matin", cam([-8.0, 4.8, 8.2], [-8.0, 4.8, 7.6], [-8.9, 4.0, -6], None, 58),
     [p("heros", -7.7, 0.9, 4, "bras-croises", "colere")], r={"maisons": [{**maman(0, 1, None), "pos": [-13, [-26, -1.8]], "lacet": 4}], "traits": 0, "vide": [-40, 26, -70, 0], "sillage": 1, "arbres": False})
plan("Après, je n'appelais plus parce que j'avais honte.", "soir", cam([-4.6, 5.5, 11.6], [-4.5, 5.4, 11.1], [-1.6, 3.5, 7.5], None, 72),
     [p("heros", -0.5, 8.3, 272, "main-poche", "gene", y=0.2, regard=-0.3)], TABLE,
     r={"volets": 1, "chambre": 2.2, "iles": 0, "maisons": [maman(-62, 1, None)], "traits": 0, "vide": [-30, 30, -110, 0], "lueurs": 60})
plan("Ça fait trois ans. Mille quatre-vingt-quinze mètres.", "soir", cam([-7.8, 6.6, 7.0], [-7.8, 7.2, 7.8], [-7.2, 3.3, -8], None, 68),
     [p("heros", -8.6, 1.5, 180, "idle", "triste")], r={"iles": 0, "lueurs": 0, "maisons": [{**maman(0, 1, None), "pos": [-4, -150]}], "traits": 0, "arbres": False}, texteEcran="1 095 m", pauseApres=0.3)
plan("Alors j'ai fermé mes volets, côté mer. Pour ne pas voir.", "soir", cam([-2.8, 5.5, 14.2], [-2.6, 5.4, 13.4], [-1.9, 4.2, 0], None, 70),
     [p("heros", -0.2, 7.9, 176, "idle", "triste", y=0.2)], TABLE, r={"volets": va(1, 0, (0.2, 0.75)), "chambre": va(3.4, 0.3, (0.35, 0.95)), "iles": 0, "maisons": [maman(-80, 1, None)], "traits": 0, "lueurs": 60},
     sons=[son("bois-grince", 0.25, 0.5), son("choc-bois", 0.72, 0.7)], pauseApres=0.4)
plan("Depuis quarante jours, la boulangère me répète la même chose.", "matin", cam([0.6, 5.4, -8.6], [0.5, 5.2, -7.4], [-0.1, 3.5, 3.2], None, 55),
     [p("boulangere", -2.0, 2.8, 112, "idle", "triste"), p("heros", 1.8, 2.8, 214, "main-poche", "gene")], r={"volets": 0}, flash=True)
plan("Ouvre tes volets, petit.", "matin", cam([4.4, 4.9, 1.0], [4.0, 4.8, 1.2], [-0.9, 3.9, 3.0], None, 50), [p("boulangere", -0.6, 3.0, 108, "idle", "triste")], r={"volets": 0}, parlant="boulangere", pauseApres=0.3)
plan("Je croyais qu'elle parlait du soleil.", "matin", cam([-3.4, 3.4, -4.6], [-2.8, 3.4, -3.8], [1.4, 4.6, 3.6], None, 54), [p("heros", 1.2, 2.2, 214, "regarde-haut", "confus")], r={"volets": 0})
# ---------------------------------------------------------------- 3. la lampe
DEVANT = [-3.5, 6.5, 0.5, 16, "#ffcf96"]
plan("Et ce soir, elle a frappé à ma porte.", "nuit", cam([-4.6, 4.8, 1.6], [-3.6, 4.7, 2.2], [2.4, 3.7, 5.0], None, 54), [p("boulangere", 2.3, 3.9, 338, "touche-mur", "gene")],
     r={"volets": 0, "iles": 0, "lampe": DEVANT}, flash=True, sons=[son("choc-bois", 0.25, 0.7), son("choc-bois", 0.36, 0.7), son("choc-bois", 0.47, 0.8)])
plan("Sa lampe est éteinte.", "nuit", cam([3.6, 5.0, 5.4], [3.0, 4.9, 4.7], [-1.4, 4.0, -5], None, 52), [p("boulangere", 0.4, 0.4, 32, "idle", "triste")],
     r={"volets": 0, "iles": 0, "lampe": [4.6, 6.5, 5.0, 14, "#ffcf96"]}, parlant="boulangere", emotion=0.4, pauseApres=0.5)
plan("J'ai appelé. Pour la première fois en trois ans.", "nuit", cam([2.8, 5.4, 13.4], [2.2, 5.2, 12.8], [-1.7, 3.7, 7.4], None, 58), [p("heros", -1.0, 8.2, 28, "au-telephone", "gene", y=0.2, tient="combine", couleurObjet="#e9b44c")], DECROCHE,
     r={"volets": 0, "chambre": 2.6, "iles": 0}, sons=[son("tonalite", 0.6, 0.25)])
plan("Ça a sonné. Longtemps. Personne n'a répondu.", "nuit", cam(chez_elle(-3.5, 4.4, 0.8), chez_elle(-2.9, 4.0, -0.2), chez_elle(-1.4, 2.7, -2.7), None, 48),
     r={**SEULE, "maisons": [maman()], "lampe": [-3.4, 6.2, -60.0, 34, "#b4c8ff"]}, sons=[son("sonnerie-courte", 0.03, 0.4), son("sonnerie-courte", 0.36, 0.4), son("sonnerie-courte", 0.7, 0.35)], pauseApres=1.0)
plan("N'y va pas ! Une maison partie ne revient jamais !", "nuit", cam([13.4, 5.2, -8.6], [13.0, 5.1, -7.8], [10.6, 3.7, 2.4], None, 54),
     [p("maire", 12.3, 2.0, 190, "haussement", "gene"), p("heros", 8.9, 2.4, 150, "idle", "determine")], r={"iles": 0, "lampe": [9.6, 6.6, -5, 40, "#ffcf96"], "arbres": False}, parlant="maire", emotion=0.6)
plan("J'ai pris une barque. Et je suis entré dans le brouillard.", "nuit", cam([3.4, 7.6, 5.2], [2.8, 6.8, 3.6], [0, 0.6, -13], [0, 0.6, -24], 56), [sur("heros", "barque", ASSIS, 0, "rame", "determine")],
     r={"barque": {"pos": [0, [-9, -2.6]]}, "iles": 0, "vue": 88}, sons=[son("rame", 0.1, 0.5), son("rame", 0.45, 0.45), son("rame", 0.8, 0.35)])
# ---------------------------------------------------------------- 4. quarante mètres
plan("Mille quatre-vingt-quinze mètres. Je comptais chaque coup de rame.", "nuit", cam([3.6, 1.6, -19], [3.2, 1.6, -23.5], [0, 0.6, -30], [0, 0.6, -35], 52), [sur("heros", "barque", ASSIS, 0, "rame", "gene")],
     r={"barque": {"pos": [0, [-30, -1.2]]}, "iles": 0, "vue": 75}, sons=[son("rame", 0.1, 0.5), son("rame", 0.55, 0.5)])
plan("Dix. Vingt. Trente.", "nuit", cam([-14, 7.6, -31], [-13, 7.0, -33], [0, 0.4, -36.2], [0, 0.4, -39.2], 52), [sur("heros", "barque", ASSIS, 0, "rame", "determine")],
     r={"barque": {"pos": [0, [-36, -1.6]]}, "iles": 0, "vue": 60}, sons=[son("rame", 0.05, 0.5), son("rame", 0.38, 0.5), son("rame", 0.7, 0.5)])
plan("À quarante, ma barque a cogné quelque chose.", "nuit", cam([-2.6, 2.6, -36.8], [-2.3, 2.8, -39.4], [0.2, 0.9, -48], [0.1, 1.2, -49], 54), [sur("heros", "barque", ASSIS, 0, "rame", "gene", reaction={"a": 0.6, "expression": "surpris"})],
     r={"barque": {"pos": [0, va(-44.6, -48.4, (0, 0.6), "chute")]}, "iles": 0, "vue": 25, "maisons": [maman()]}, sons=[son("choc-bois", 0.59, 1.0)], pauseApres=0.7)
q24 = essai("24-perron")
plan("Un perron. Son perron.", "nuit", cam([4.5, 3.0, -33], [3.8, 3.2, -36.5], [-0.6, 2.4, -56], None, 58), q24["personnages"], r=q24["reglagesDecor"], pauseApres=0.3)
plan("Impossible. Elle aurait dû être à plus d'un kilomètre.", "nuit", cam([-3.4, 3.0, -55.0], [-2.7, 2.9, -53.8], [0.6, 1.6, -47], None, 52), [sur("heros", "barque", (0, 0.1, 0.5), 196, "idle", "confus")],
     r={"barque": {"pos": [0.6, -46.6], "rame": False}, "iles": 0, "vue": 70, "maisons": [maman()], "lampe": [-3.0, 5.0, -52.5, 26, "#ffcf96"]})
q26 = essai("26-rames")
plan("Et puis j'ai vu les rames. Usées jusqu'au bois.", "nuit", cam([-1.9, 4.2, -52.6], [-1.3, 3.2, -53.7], [1.5, 0.7, -55.7], None, 54), r={**q26["reglagesDecor"]}, pauseApres=0.3)
q27 = essai("27-traits")
plan("Et sur le mur, des traits. Mille cinquante-cinq.", "nuit", cam([11.0, 4.8, -65.6], [20.5, 5.2, -65.5], [5.5, 4.4, -64.2], [5.5, 4.4, -62.2], 58), q27["personnages"], r=q27["reglagesDecor"], mouvement="arriere", pauseApres=0.4)
plan("Un par nuit.", "nuit", cam([14.0, 5.0, -63.4], [13.2, 4.9, -63.0], [6.2, 3.9, -59.7], None, 50), [sur("mere", "maman", (7.5, 0.05, 2.3), 270, "touche-mur", "triste")],
     r={**SEULE, "traits": 515, "maisons": [maman(lampe=1)], "lampe": [11.6, 6, -56.5, 26, "#ffc27a"]}, sons=[son("craie", 0.3, 0.6)], pauseApres=0.3)
plan("Chaque jour, je la faisais reculer d'un mètre. Et chaque nuit, elle ramait pour revenir.", "nuit", cam([9.0, 5.2, -29], [7.6, 4.6, -30.5], [0.4, 2.2, -50], [0.4, 2.6, -46], 54),
     [sur("mere", "maman", RAMEUSE, 0, "rame", "neutre")], r={**SEULE, "vue": 85, "maisons": [maman([-57, 1.1], 1, "rame")], "lampe": [4.5, 6.0, -40, 20, "#ffc27a"]},
     sons=[son("rame", 0.05, 0.5), son("rame", 0.35, 0.5), son("rame", 0.65, 0.5)])
q30 = essai("30-dernier")
plan("Les traits s'arrêtaient il y a quarante jours.", "nuit", cam([12.4, 5.2, -71.4], [10.8, 4.9, -70.6], [5.9, 3.7, -65.2], None, 46), q30["personnages"], r=q30["reglagesDecor"], pauseApres=0.4)
# ---------------------------------------------------------------- 5. elle
plan("Maman ?", "nuit", cam(chez_elle(0.5, 5.0, -3.0), chez_elle(0.1, 4.9, -2.4), chez_elle(-2.3, 3.8, 3.0), None, 58), [sur("heros", "maman", (-2.3, 0.18, 2.5), 154, "idle", "triste")],
     r={**SEULE, "porte": 1, "maisons": [maman(lampe=0.35)], "lampe": [-1.0, 5.8, -60.6, 6, "#ffd9b0"]}, parlant="heros", emotion=0.5, sons=[son("grince", 0.0, 0.25)], pauseApres=0.5)
BL = lambda expr, **k: sur("mere-blessee", "maman", (1.7, 0.75, -1.9), 0, "assis-blesse", expr, **k)
LUM = [-2.5, 6.2, -59, 7, "#ffd9b0"]
plan("Elle était dans son fauteuil. Les mains bandées.", "nuit", cam(chez_elle(-1.9, 5.6, 3.8), chez_elle(-0.4, 5.0, 2.4), chez_elle(1.7, 3.5, -2.0), None, 62), [BL("endormi")],
     r={**SEULE, "maisons": [maman(lampe=0.7)], "lampe": LUM}, pauseApres=0.8)
plan("Elle a ouvert les yeux. Trois ans que j'avais peur de ce qu'elle allait me dire.", "nuit", cam(chez_elle(0.3, 5.1, 3.9), chez_elle(0.7, 5.0, 3.0), chez_elle(1.7, 4.1, -1.9), None, 52),
     [BL("endormi", reaction={"a": 0.12, "expression": "neutre"})], r={**SEULE, "maisons": [maman(lampe=0.8)], "lampe": LUM}, pauseApres=0.3)
q34 = essai("34-manger")
plan("Elle a dit : tu as mangé ?", "nuit", cam([-3.7, 5.8, -58.4], [-3.1, 5.5, -59.0], [1.2, 3.1, -62.8], None, 60), q34["personnages"], r=q34["reglagesDecor"], pauseApres=1.5)
plan("Cette nuit-là, c'est moi qui ai ramé.", "nuit", cam([-8.4, 5.0, -27], [-7.2, 4.6, -28], [0.6, 2.4, -46], [0.6, 2.6, -42], 54),
     [sur("heros", "maman", RAMEUSE, 0, "rame", "determine"), sur("mere-blessee", "maman", (2.9, 0.1, 5.6), -14, "idle", "neutre")],
     r={**SEULE, "vue": 85, "maisons": [maman([-54, 1.5], 1, "rame")], "lampe": [-4.0, 6.0, -37, 20, "#ffc27a"]}, sons=[son("rame", 0.05, 0.5), son("rame", 0.5, 0.5)], pauseApres=0.3)
q36 = essai("36-matin")
plan("Au matin, sa maison touchait la mienne.", "matin", cam([-23, 9, -3], [-19, 8, -3], [0, 4.0, 0.2], None, 56), q36["personnages"], r=q36["reglagesDecor"] | {"volets": 0}, flash=True, sons=[son("choc-bois", 0.05, 0.35)], pauseApres=0.3)
# ---------------------------------------------------------------- 6. la fin
plan("Elle m'avait fait promettre de ne rien te dire.", "matin", cam([4.0, 5.0, -4.4], [3.6, 4.9, -3.8], [-1.8, 3.8, 3.2], None, 52),
     [p("boulangere", -0.4, 2.6, 140, "idle", "gene"), p("heros", -4.1, 2.2, 78, "idle", "surpris")], r={"volets": 0, "maisons": [maman(QUAI, 1)], "vide": [-60, 40, -45, 0]}, parlant="boulangere")
MERES = {"rament": True, "avance": [0, 1.6], "sillage": 1}
plan("Alors j'ai ouvert mes volets.", "soir", cam([-2.8, 5.5, 14.2], [-2.6, 5.4, 13.4], [-1.9, 4.2, 0], None, 70), [p("heros", -0.2, 7.9, 176, "idle", "surpris", y=0.2)], TABLE,
     r={**MERES, "volets": va(0, 1, (0.1, 0.7)), "chambre": va(0.8, 5.5, (0.1, 0.65)), "meres": 5, "iles": 80, "ecart": 21, "vide": [-60, 60, -42, 0]}, flash=True, sons=[son("bois-grince", 0.1, 0.5)], pauseApres=0.4)
plan("Dans le brouillard, il y avait des centaines de lampes.", "soir", cam([0, 22, 5], [0, 28, 3], [0, 4, -78], None, 60), r={"iles": 0, "lueurs": 460, "avance": [0, 1.6]}, sons=[son("cloche", 0.3, 0.2)])
q40 = essai("40-elles-rament")
plan("Et elles avançaient.", "soir", cam([0, 27, 5], [0, 24, 3], [0, 3, -50], None, 64), r={**q40["reglagesDecor"], **MERES, "avance": [0, 2.6]}, sons=[son("rame", 0.1, 0.5), son("rame", 0.6, 0.5)], pauseApres=0.5)
RAM = [{"nom": n, "modele": m, "pos": [x, [z, 1.8]], "lacet": l, "rames": "rame"} for n, m, x, z, l in (("a", 3, 6.2, -41, -6), ("b", 0, -9.5, -55, 7), ("c", 1, 11, -74, -6))]
plan("Elles ramaient toutes.", "soir", cam([-0.8, 9.6, -7], [-0.8, 8.8, -8.4], [-0.4, 2.8, -38], None, 58),
     [sur("mere-boulangere", "a", RAMEUSE, 0, "rame", "content"), sur("mere0", "b", RAMEUSE, 0, "rame", "content"), sur("mere2", "c", RAMEUSE, 0, "rame", "neutre")],
     r={**MERES, "avance": [0, 1.8], "maisons": RAM, "meres": 6, "iles": 70, "ecart": 22, "vide": [-30, 30, -72, 0]}, sons=[son("rame", 0.05, 0.6), son("rame", 0.55, 0.6)], pauseApres=0.6)
plan("Ce soir, si tu peux encore… appelle-la.", "soir", cam([-1.2, 5.6, 12.6], [-1.9, 5.2, 11.2], [-2.8, 3.0, 6.6], None, 60), objets=TABLE,
     r={**MERES, "volets": 1, "chambre": 3.4, "meres": 5, "iles": 80, "ecart": 21, "vide": [-60, 60, -42, 0]}, pauseApres=2.0)

amb = lambda s, a, b, v: {"fichier": f"sons/{s}.wav", "dePlan": a, "aPlan": b, "volume": v, "boucle": True}
n = lambda t: next(i for i, q in enumerate(plans, 1) if q["texte"].startswith(t))
script = {
    "titre": "Dans cette ville, la maison de ta mère s'éloigne d'un mètre chaque jour où tu ne l'appelles pas. Toi, elle serait à combien de mètres ? 🌊",
    "sousTitres": "groupes", "echantillons": 4, "personnages": persos, "plans": plans,
    "ambiances": [amb("vagues", 1, len(plans), 0.12), amb("vent", n("Et ce soir"), n("Les traits"), 0.07)],
}
(RACINE / "scripts" / "maison-de-ta-mere.json").write_text(json.dumps(script, ensure_ascii=False, indent=1))
print(len(plans), "plans,", sum(len(q["texte"]) for q in plans), "caractères")
