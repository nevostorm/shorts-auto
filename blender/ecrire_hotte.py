"""Écrit scripts/hotte.json (tous les plans de la hotte du Père Noël). `python blender/ecrire_hotte.py`
Repère et réglages : voir l'en-tête de decors_hotte.py. Script : scripts/brouillons/hotte.md."""
import json
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from decors import figurant  # noqa: E402

RACINE = Path(__file__).resolve().parent.parent
base = json.loads((RACINE / "scripts" / "fil-rouge.json").read_text())["personnages"]
persos = {k: base[k] for k in ("heros", "sarah", "hugo", "kevin", "maire")}
persos["lea"] = {"peau": "#f0c9a8", "haut": "#ff9ec4", "typeHaut": "sweat", "bas": "#ffd1e3", "cheveux": "#8a5a30", "coiffure": "longue", "taille": 0.8}
persos["boulanger"] = {"peau": "#e8b996", "haut": "#fafafa", "typeHaut": "chemise", "bas": "#8a2d45", "cheveux": "#7a4a26", "coiffure": "courte",
                       "accessoires": ["moustache", "bonnet-#ffffff"]}
for i in range(8):
    persos[f"r{i}"] = {**figurant(700 + i), "typeHaut": "costume" if i % 2 else "chemise", "accessoires": ["bonnet-" + ["#d8343c", "#e9a62b", "#2f66c4"][i % 3]]}
plans = []


def p(id, x, z, rot, anim="idle", expr="content", y=0, **k):
    return {"id": id, "position": [x, y, z], "rotationY": rot, "anim": anim, "expression": expr, **k}


def tenu(id, x, y, z, rot, anim, expr, **k):
    """Personnage porté par la main (repère : pied de la maison tenue)."""
    return p(id, x, z, rot, anim, expr, y, sur="main", **k)


def face(q, az=14, dist=(6.6, 5.7), h=4.6, vise=3.7, fov=44):
    x, y, z = q["position"]
    a = math.radians(q["rotationY"] + az)
    pos = lambda d: [round(x + math.sin(a) * d, 2), round(y + h, 2), round(z + math.cos(a) * d, 2)]
    return {"de": [pos(dist[0]), pos(dist[1])], "vers": [x, y + vise, z], "fov": fov}


def cam(de, a, vers, vers2=None, fov=56):
    return {"de": [de, a], "vers": [vers, vers2 or vers], "fov": fov}


def va(de, a, u=(0, 1), mode=None):
    return {"de": de, "a": a, "u": list(u), **({"mode": mode} if mode else {})}


def plan(texte, camera, personnages=(), objets=(), mouvement="avant", flash=False, decor="hotte", r=None, **k):
    q = {"texte": texte, "decor": decor, "cadrage": "large", "mouvement": mouvement, "camera": camera,
         "personnages": list(personnages), "reglagesDecor": r or {}, "flash": flash}
    if objets:
        q["objets"] = list(objets)
    plans.append({**q, **k})


def son(nom, a=0.0, volume=0.6):
    return {"son": nom, "a": a, "volume": volume}


ARRET = [son("grelots", 0, 0.35), son("choc-sourd", 0.3, 0.7)]       # le traîneau s'arrête
SECOUSSE = va(0.5, 0, (0.1, 0.8))
JULES = {"3": ["JULES", 12]}                                        # une maison des années passées (celle du boulanger, JADE, est prise au plan 17)
LOIN = [13, 13, 20]                                                 # lampe du bas écartée : la main passe au centre
# ---------------------------------------------------------------- 1. le monde
plan("Dans cette ville, on vit au fond de la hotte du Père Noël.", cam([0, 30, 60], [0, 25, 52], [0, 60, -30], [0, 54, -30], 100), sons=[son("grelots", 0.55, 0.25)])
plan("Et ce soir, une main va descendre.", cam([5, 2.6, 15], [4.4, 2.4, 14], [0.5, 34, -14], [0.5, 27, -14], 84),
     [p("heros", 0.6, 4.5, 176, "regarde-haut", "peur")], r={"main": {"pos": [1, va(112, 58), -20], "ouverte": 1, "haut": 10, "tourne": -80, "lacet": 10}, "ombre": va(0, 0.55, (0.1, 0.8)), "humeur": "peur"},
     sons=[son("vent", 0, 0.4), son("grogne", 0.3, 0.45)])
plan("À chaque arrêt, elle attrape une maison.", cam([11, 60, -14], [9, 59, -17], [0, 60, -58], [0, 57, -58], 64),
     r={"autres": JULES, "main": {"pos": [0, va(66, 50.5, (0, 0.75), "chute"), -60], "ouverte": 0.75, "haut": 10.2, "lacet": 0, "tourne": -66}, "ombre": 0.25, "humeur": "terrifie"}, sons=[son("whoosh", 0.35, 0.5), son("choc-sourd", 0.72, 0.6)])
plan("Avec les gens dedans.", cam([8, 60, -14], [7, 63, -16], [0, 62, -40], [0, 66, -40], 62),
     [tenu("r0", -2.35, 0.25, 4.1, 0, "bras-leves", "terrifie")], r={"autres": JULES, "guirlandes": False, "main": {"pos": [0, [58, 4], -40], "tient": "3", "lacet": va(-16, 6)}, "humeur": "peur"}, sons=[son("whoosh", 0.05, 0.4)])
plan("Personne n'est jamais revenu.", cam([-0.5, 13.5, 12.5], [-0.4, 12, 11.2], [0.1, 3.4, 2], None, 55),
     [p("heros", -1.5, 2, 8, "regarde-haut", "triste"), p("kevin", 1.8, 1.2, -8, "regarde-haut", "peur")], pauseApres=0.3)
plan("Les riches vivent tout en haut, avec vue sur les étoiles.", cam([3.4, 51.6, -62], [2.6, 51.4, -61], [0, 62, -50], [0, 64, -50], 84),
     [p("r1", -1.4, -53.0, 62, "montre", "fier", 49), p("r2", 2.3, -52.9, -75, "regarde-haut", "content", 49)], r={"absentes": ["3"], "lampe": [0.5, 55.5, -60, 45]})
plan("Nous, tout au fond, dans le noir.", cam([-1, 6.5, 13], [-1.4, 6.0, 11], [-7.5, 4.0, -8], None, 60), [p("heros", -4.4, 0.5, 15, "idle", "gene")])
SOFA = ob = {"type": "kit:furniture/loungeSofa", "taille": 3.2}
plan("Alors ce soir, bizarrement, les riches veulent tous déménager en bas.", cam([3, 7, 21], [1.5, 6.4, 19.5], [0, 4.2, -6], None, 64),
     [p("r1", -6.4, 3.2, 90, "court", "peur", deplacement={"vers": [3.0, 0, 3.2], "debut": 0, "fin": 1, "anim": "court"}),
      p("r2", -3.4, 7.4, 90, "court", "terrifie", deplacement={"vers": [8.4, 0, 7.4], "debut": 0, "fin": 1, "anim": "court"}),
      p("r4", 9, -0.6, 270, "marche", "gene", deplacement={"vers": [-0.5, 0, -0.6], "debut": 0, "fin": 1, "anim": "marche"}), p("heros", -6.6, -1.8, 40, "haussement", "confus")],
     [{**SOFA, "position": [-4.4, 5.0, 3.2], "rotationY": 0, "deplacement": {"vers": [5.0, 5.0, 3.2], "debut": 0, "fin": 1, "sautille": True}}])
# ---------------------------------------------------------------- 2. les indices
plan("Ici, chaque maison a une étiquette, avec un prénom dessus.", cam([6.2, 5.0, 4.4], [7.6, 5.4, 2.4], [9.6, 4.6, -5], [10.0, 5.2, -4.4], 54), flash=True, sons=[son("page", 0.3, 0.5)])
plan("Léa. Tom. Inès. Personne ne sait qui c'est.", cam([9, 6, 12], [8, 9.5, 10], [11.5, 6.5, -6], [10.5, 14, -18], 64))
plan("La nôtre n'en a pas.", cam([-1.6, 5.6, 6.4], [-2.0, 5.5, 5.4], [-5.4, 4.0, -4.6], None, 58), [p("heros", -3.5, -1.8, 205, "montre", "triste")])
plan("Alors à l'école, on m'appelle Sans-Nom.", cam([0.5, 6.4, 17], [0.5, 5.8, 15], [0, 4.2, -2], None, 58),
     [p("heros", -0.2, 4, 8, "idle", "gene"), p("hugo", 4.4, 0.2, -30, "haussement", "gene"), p("kevin", -4.6, 0.4, 35, "moque", "rire"), p("sarah", 0.9, -2.8, 0, "moque", "rire")])
m = p("maire", -19.4, 8.6, 78, "idle", "fier")
plan("Le maire dit que c'est une erreur.", cam([-10.6, 5.2, 11.4], [-11.8, 5.0, 11], [-20, 3.9, 8.6], None, 50), [m])
plan("Mais il regarde toujours ailleurs.", cam([-11.4, 5.0, 8.0], [-12.6, 4.8, 8.2], [-19.8, 3.9, 8.6], None, 46),
     [{**m, "expression": "gene", "reaction": {"a": 0.2, "anim": "regarde-derriere", "expression": "gene"}}], pauseApres=0.2)
plan("Et il répète : à Noël, chacun finit par trouver sa place.", cam([0.6, 7.4, 17], [0.4, 6.8, 15], [0, 4.4, -2], None, 58),
     [p("maire", 0, -3.0, 0, "bras-leves", "fier"), p("r3", -2.7, 4.2, 160, "applaudit", "content"), p("r5", 2.7, 4.4, 200, "applaudit", "content"), p("heros", -3.6, -1.6, 50, "reflechit", "confus")])
# ---------------------------------------------------------------- 3. la nuit commence
plan("20 heures. Premier arrêt.", cam([1, 11, 30], [0.6, 10.4, 28], [0, 17, -20], None, 72),
     [p("heros", -4, 6, 190, "idle", "surpris"), p("hugo", 1.2, 6.6, 185, "bras-leves", "peur"), p("sarah", 5.4, 5.4, 175, "accroupi", "peur")],
     mouvement="secousse", r={"trembler": SECOUSSE, "ombre": va(0, 0.4, (0.4, 1)), "humeur": "peur"}, texteEcran="20 h", flash=True, prononciation="Vingt heures. Premier arrêt.", sons=ARRET)
plan("La maison du boulanger.", cam([9, 57, -18], [8, 62, -20], [0, 60, -44], [0, 66, -44], 60), [tenu("boulanger", -2.35, 0.25, 4.1, 0, "bras-leves", "terrifie")],
     r={"guirlandes": False, "main": {"pos": [0, [56, 5], -44], "tient": "3", "lacet": va(10, -8)}, "humeur": "terrifie"}, sons=[son("whoosh", 0.05, 0.5)])
plan("21 heures. Trois arrêts d'un coup.", cam([-16, 60, -8], [-14, 62, -10], [-22, 60, -44], [-21, 64.5, -40], 66), [tenu("r6", -2.35, 0.25, 4.1, 0, "bras-leves", "terrifie")],
     r={"guirlandes": False, "main": {"pos": [-22, [52.5, 3.5], -38], "tient": "2", "lacet": va(18, 34)}, "absentes": ["3", "0", "1"], "trembler": va(0.4, 0, (0, 0.6)), "humeur": "terrifie"},
     texteEcran="21 h", prononciation="Vingt et une heures. Trois arrêts d'un coup.", sons=[*ARRET, son("whoosh", 0.4, 0.5)])
plan("22 heures, toute la rue des riches.", cam([5, 63, -6], [4, 62, -8], [3, 58, -50], [3, 60, -50], 78),
     [p("r1", -1.6, -53.6, 10, "bras-leves", "terrifie", 49)], r={"guirlandes": False, "main": {"pos": [8, [54.5, 2.2], -42], "tient": "5", "lacet": -14}, "absentes": ["0", "1", "2", "3", "4", "6"], "humeur": "terrifie"},
     texteEcran="22 h", prononciation="Vingt-deux heures, toute la rue des riches.", sons=[son("grelots", 0, 0.35), son("whoosh", 0.15, 0.5)])
LIT = {"type": "kit:furniture/bedDouble", "taille": 4.2}
plan("Kevin s'est caché sous son lit.", cam([3.4, 2.4, 17], [2.8, 2.2, 14.6], [0.8, 2.9, 2], None, 50), [p("kevin", 0.8, 3.4, 8, "agenouille", "peur")],
     [{**LIT, "position": [0.8, 4.2, 3.2], "rotationY": 90}, *({"type": "cadeau", "taille": 4.4, "position": [x, 0, 2.6], "rotationY": x * 5} for x in (-3.2, 4.8))], r={"prises": 7, "humeur": "peur"})
plan("Elle a pris le lit.", cam([9, 12, 16], [8, 19, 15], [0.6, 9.5, 0], [0.6, 20.5, 0], 62), [tenu("kevin", 0.4, -6.3, 1.9, 10, "suspendu", "terrifie")],
     [{**LIT, "sur": "main", "position": [0, 0, 0]}], r={"prises": 7, "lampe_bas": LOIN, "main": {"pos": [0.6, va(9, 24, (0, 1)), -3], "haut": 1.2, "lacet": 8}, "humeur": "choque"}, sons=[son("whoosh", 0.05, 0.5), son("boing", 0.2, 0.4)])
plan("Et la maison.", cam([7, 41, -8], [6, 44, -10], [0, 46, -36], [0, 52, -36], 60), r={"prises": 10, "main": {"pos": [0, [39, 9], -34], "tient": "10", "lacet": va(-8, 6)}, "humeur": "choque"}, sons=[son("whoosh", 0.05, 0.5)], pauseApres=0.3)
plan("À 23 heures, elle s'est arrêtée au-dessus de chez Hugo.", cam([-3.4, 2.8, 14.5], [-2.8, 2.6, 13], [6, 14, -8], [6.4, 11, -8], 78),
     [p("heros", 0.6, 4.6, 150, "regarde-haut", "choque")], r={"prises": 14, "main": {"pos": [9, va(46, 10, (0, 0.8)), -8.5], "ouverte": 1, "haut": 7.6, "lacet": -10, "tourne": -80}, "ombre": va(0.1, 0.5, (0.1, 0.8)), "humeur": "peur"},
     texteEcran="23 h", prononciation="À vingt-trois heures, elle s'est arrêtée au-dessus de chez Hugo.", mouvement="secousse", sons=[son("grelots", 0, 0.35), son("choc-sourd", 0.55, 0.7), son("grogne", 0.4, 0.4)])
H = {"prises": 14, "humeur": "choque"}
plan("Aide-moi !", cam([3.4, 5.4, 6.2], [3.8, 6.4, 5.4], [6.4, 5.4, -4], [6.4, 7.4, -4], 52), [tenu("hugo", -2.35, 0.25, 4.1, 0, "bras-leves", "terrifie")],
     r={**H, "main": {"pos": [9.5, [1.2, 1.6], -8.5], "tient": "hugo", "lacet": -22}}, parlant="hugo", emotion=0.8, mouvement="secousse")
plan("J'ai sauté.", cam([13, 3.2, 14], [12.6, 4.4, 12.6], [2.6, 4.2, 0], [6.4, 8.6, -5], 66),
     [p("heros", 1.5, 3, 130, "saute", "determine", deplacement={"vers": [8.4, 8.6, -4.4], "debut": 0.05, "fin": 1, "anim": "saute"})],
     r={**H, "main": {"pos": [8, [6.4, 3], -9], "tient": "hugo", "lacet": -10}}, sons=[son("whoosh", 0.2, 0.6)])
PEND = lambda expr, **k: tenu("heros", 7.4, 4.3, 0.4, 5, "suspendu", expr, **k)
plan("Et je me suis accroché au gant.", cam([16, 30, 26], [16, 33, 24], [4, 37, -9], [4, 42, -9], 62),
     [PEND("peur"), tenu("hugo", -2.35, 0.25, 4.1, 10, "bras-leves", "choque")], r={**H, "main": {"pos": [0.5, [24, 5], -9], "tient": "hugo", "lacet": 12}})
# ---------------------------------------------------------------- 4. dehors
plan("On est montés. Très haut.", cam([15, 116, 20], [13, 124, 18], [3, 84, -6], [3, 100, -6], 72),
     [PEND("terrifie"), tenu("hugo", -2.35, 0.25, 4.1, 10, "tremble", "terrifie")], r={**H, "main": {"pos": [0, va(74, 100), -6], "tient": "hugo", "lacet": va(12, 30)}}, flash=True, sons=[son("vent", 0, 0.5)])
plan("Et pour la première fois, j'ai vu dehors.", cam([13, 128, 13], [12, 131, 12], [6.5, 138, -4], [6.5, 144, -4], 58), [PEND("surpris")],
     r={**H, "main": {"pos": [0, va(130, 138), -5], "tient": "hugo", "lacet": 14}}, sons=[son("vent", 0, 0.35), son("cloche", 0.45, 0.3)], pauseApres=0.3)
LEA = p("lea", 0.55, -4.7, 0, "assis", "endormi", 0.15)
MS = {"nom": "hugo", "etiquette": "LÉA", "taille": 0.17}
plan("Un salon. Un sapin.", cam([3.6, 4.2, 12.5], [2.4, 3.8, 11.4], [-3.4, 3.8, -3.6], None, 56), decor="salon-noel", flash=True, sons=[son("cloche", 0.05, 0.25)])
plan("Et une petite fille qui dormait sur le canapé.", cam([3.0, 4.2, 5.2], [2.4, 3.9, 3.6], [0.55, 3.0, -4.7], None, 48), [LEA], decor="salon-noel")
T17 = {"taille": 0.17}
plan("La main a posé la maison d'Hugo tout doucement.", cam([2.6, 3.4, 11.5], [2.2, 3.0, 9.8], [-1.6, 3.0, -2], [-1.6, 2.2, -1], 50),
     [LEA, tenu("hugo", -2.35, 0.25, 4.1, 10, "tremble", "peur", **T17), PEND("surpris", **T17)], decor="salon-noel",
     r={"main": {"pos": [-1.9, va(2.6, 0.02, (0, 0.8)), 1.4], "taille": 0.17, "tient": "hugo", "maison": MS, "lacet": 12}}, sons=[son("choc-bois", 0.8, 0.35)])
plan("Sur l'étiquette, il y avait écrit : Léa.", cam([1.75, 1.0, 4.6], [1.9, 1.0, 4.3], [1.95, 0.45, 1.6], [2.85, 2.2, -2.9], 60), decor="salon-noel",
     r={"maison": {**MS, "pos": [1.5, 0, 1.6], "rot": 4}}, sons=[son("cloche", 0.7, 0.4)], pauseApres=0.4)
plan("On n'était pas des prisonniers.", cam([0.6, 2.4, 4.0], [0.35, 2.4, 3.5], [-0.6, 1.95, 1.2], None, 46), [PEND("surpris", **T17)], decor="salon-noel",
     r={"main": {"pos": [-1.9, 0.9, 1.4], "taille": 0.17, "ouverte": 0, "haut": 7.6, "lacet": 12}})
plan("On était des cadeaux.", cam([-1.6, 1.2, 6.8], [-2.0, 1.4, 6.0], [-5.0, 2.4, -2], [-5.0, 1.8, -2], 58), decor="salon-noel", r={"maison": {**MS, "pos": [-3.4, 0, 1.0], "rot": 18}}, sons=[son("cloche", 0.3, 0.4)], pauseApres=0.4)
plan("Regarde… elle nous attendait.", cam([0.5, 1.0, 4.1], [0.45, 1.0, 3.8], [0.2, 0.85, 0], None, 54), [LEA, p("hugo", 0.12, 1.75, 30, "idle", "content", **T17)], decor="salon-noel",
     r={"maison": {**MS, "pos": [-1.5, 0, 0.9], "rot": 14}}, parlant="hugo", pauseApres=0.4)
# ---------------------------------------------------------------- 5. le vrai danger
V = {"vide": True}
plan("Mais moi, la main m'a reposé dans la hotte.", cam([9, 9, 17], [8, 6.4, 15], [0, 16, -1], [0, 7.4, -1], 66), [tenu("heros", 0, 3.6, 0.6, 20, "suspendu", "triste")],
     r={**V, "lampe_bas": LOIN, "main": {"pos": [0, va(16, -3.4, (0, 0.92)), 0], "haut": 7.6, "lacet": 10}}, flash=True, sons=[son("whoosh", 0.1, 0.4)])
plan("Il ne restait plus rien.", cam([3, 52, 44], [2, 48, 40], [-6, 0, -4], None, 66), [p("heros", -1, 4, 200, "idle", "triste")], r=V, sons=[son("vent", 0, 0.4)])
plan("Juste ma maison. Et celle du maire.", cam([5, 9, 40], [2.5, 8, 33], [-13, 8, -5], [-13.5, 6, 0], 66), [p("heros", -4, 2, 260, "idle", "triste"), p("maire", -17.5, 9, 100, "idle", "triste")], r=V)
m = p("maire", -18.6, 9, 84, "idle", "triste")
plan("Les maisons sans étiquette, personne ne les a demandées.", cam([-9.6, 5.2, 11.6], [-10.8, 5.0, 11.2], [-19, 3.9, 9], None, 48), [m], r=V, parlant="maire")
h = p("heros", -7, 4, 285, "idle", "colere")
plan("Il le savait.", face(h, 10, (6.8, 6.0), 4.7, 3.7, 44), [h], r=V)
plan("Parce que la sienne non plus n'en avait pas.", cam([-11, 5.6, 14.2], [-12.4, 5.4, 13], [-23.6, 4.4, 7.4], None, 54), [p("maire", -20.4, 9.7, 250, "montre", "triste")], r=V, pauseApres=0.3)
plan("Depuis soixante ans.", cam([-14.6, 9.6, 18], [-16, 9.2, 17], [-25.4, 5.8, 7.6], None, 54), [p("maire", -20.6, 10.2, 60, "main-poche", "triste")], r=V, sons=[son("vent", 0, 0.35)], pauseApres=0.3)
h = p("heros", -7, 4, 285, "haussement", "triste")
plan("Alors on reste ici ? Tous les ans ?", face(h, -12, (7.4, 6.4), 4.6, 3.6, 46), [h], r=V, parlant="heros", emotion=0.5, pauseApres=0.3)
plan("Le maire n'a pas répondu.", cam([-9.4, 5.2, 21], [-9.8, 5.0, 19.6], [-10.2, 3.7, 8], None, 56), [p("heros", -7.9, 7.4, 300, "idle", "triste"), p("maire", -12.6, 8.4, 312, "idle", "triste")], r=V, pauseApres=0.4)
plan("Dernier arrêt. La main est descendue.", cam([10, 2.8, 22], [9, 2.6, 20.5], [-3, 26, -6], [-3, 17, -6], 80), [p("heros", -2.6, 5, 180, "regarde-haut", "surpris"), p("maire", 2.4, 6.4, 185, "regarde-haut", "surpris")],
     mouvement="secousse", r={**V, "trembler": va(0.3, 0, (0, 0.5)), "main": {"pos": [-4, va(90, 22), -8], "ouverte": 1, "haut": 10, "lacet": 20, "tourne": -80}, "ombre": va(0, 0.35)}, texteEcran="Minuit", flash=True, sons=[*ARRET, son("bong", 0.1, 0.4)])
# ---------------------------------------------------------------- 6. la fin
plan("Elle a cherché.", cam([12, 5, 24], [11, 5, 22.5], [7, 12, -6], [-2, 12, -6], 76), [p("heros", -2.6, 3, 190, "regarde-haut", "peur"), p("maire", 4.6, 5.0, 190, "regarde-haut", "peur")],
     r={**V, "main": {"pos": [va(16, -2), 5, -9], "ouverte": 1, "haut": 10, "lacet": va(-6, 24), "tourne": -80}, "ombre": 0.25}, sons=[son("tissu", 0.2, 0.5)])
plan("Elle a touché mon toit. Et elle s'est arrêtée.", cam([8, 3.2, 16], [7.2, 3.2, 14.4], [-7, 13, -7], [-7, 11.5, -7], 72), [p("heros", -2.6, 1.5, 215, "regarde-haut", "surpris")],
     r={**V, "main": {"pos": [-9.5, va(6, 0.4, (0, 0.4)), -7.5], "ouverte": 1, "haut": 10, "lacet": 24, "tourne": -80}}, sons=[son("choc-sourd", 0.38, 0.5)])
plan("Pas d'étiquette.", cam([-1.0, 5.2, 7.6], [-1.6, 5.1, 6.2], [-4.7, 4.1, -4.8], None, 54), [p("heros", -2.7, -0.6, 28, "idle", "triste", regard=0)], r=V, pauseApres=1.0)
STY = {"ouverte": 0, "haut": 7.6, "tourne": -50, "stylo": True}
plan("Alors elle a pris un stylo.", cam([9, 6, 18], [7.6, 6, 15.5], [-2, 16, -3], [-3, 12, -3], 66), [p("heros", -1.6, 3, 215, "regarde-haut", "surpris")],
     r={**V, "lampe_bas": LOIN, "etiquette": "", "main": {**STY, "pos": [va(4, -1.6), va(24, 5), 2], "lacet": 24}}, sons=[son("pop", 0.35, 0.4)])
plan("Et elle a écrit.", cam([-7.6, 5.0, 2.4], [-7.4, 5.0, 1.4], [-5.8, 4.8, -4.8], None, 50), r={**V, "etiquette": "", "ecrit": va(0, 0.55, (0.05, 1)), "main": {**STY, "pos": [0, 0, 0], "lacet": 24}},
     sons=[son("stylo", 0.05, 0.7)], pauseApres=0.9)
plan("À Noël, chacun finit par trouver sa place.", cam([8.5, 47, 17], [7.6, 52, 15.5], [0.4, 48, -3], [0.4, 53.4, -3], 54),
     [tenu("maire", 2.0, 0.05, 5.4, 8, "idle", "content"), tenu("heros", -2.2, 0.05, 5.4, 20, "victoire", "rire")],
     r={**V, "guirlandes": False, "etiquette": "", "perron": True, "main": {"pos": [0, va(44, 50), -6], "tient": "heros", "lacet": va(6, 16)}}, parlant="maire", sons=[son("grelots", 0.1, 0.3)], pauseApres=0.3)
K = {"nom": "heros", "seed": 2, "rang": -1, "etiquette": "TOI", "taille": 0.2, "pos": [-3.6, 0, 1.2], "rot": 16}
DOS = {**K, "rot": 196}
plan("Ce soir, regarde bien sous ton sapin.", cam([2.4, 4.6, 12], [0.6, 3.4, 9.6], [-4.4, 4.2, -2.6], [-4.4, 2.4, -1], 56), decor="salon-noel", r={"maison": {**DOS}}, flash=True)
plan("Si un paquet bouge…", cam([-1.4, 1.5, 6.0], [-2.0, 1.3, 4.9], [-3.5, 0.8, 1.2], None, 46), decor="salon-noel", r={"maison": {**DOS, "bouge": va(0, 1, (0.35, 0.6))}},
     sons=[son("choc-bois", 0.5, 0.35), son("choc-bois", 0.75, 0.3)], pauseApres=0.8)
T20 = {"taille": 0.2}                                               # de dos jusqu'à la fin : l'étiquette n'apparaît qu'au dernier plan
plan("ne le secoue pas.", cam([-3.0, 1.05, 5.7], [-3.05, 1.0, 5.3], [-3.3, 0.72, 2.2], None, 50),
     [p("heros", -3.72, 2.35, 14, "bras-leves", "gene", **T20), p("maire", -2.82, 2.3, 0, "bras-croises", "gene", **T20)], decor="salon-noel", r={"maison": {**DOS}}, pauseApres=0.5)
plan("Sur l'étiquette, c'est ton prénom.", cam([-1.9, 1.05, 4.6], [-2.5, 1.0, 3.35], [-3.0, 0.9, 1.9], [-2.93, 0.93, 1.9], 40), decor="salon-noel", r={"maison": K}, sons=[son("cloche", 0.6, 0.45)], pauseApres=1.4)

amb = lambda s, a, b, v: {"fichier": f"sons/{s}.wav", "dePlan": a, "aPlan": b, "volume": v, "boucle": True}
n = lambda t: next(i for i, q in enumerate(plans, 1) if q["texte"].startswith(t))
script = {
    "titre": "Dans cette ville, on vit au fond de la hotte du Père Noël. Et ce soir, une main va descendre 🎅",
    "sousTitres": "groupes", "echantillons": 4, "personnages": persos, "plans": plans,
    "ambiances": [amb("vent", 1, n("Et pour la première"), 0.08), amb("vent", n("Mais moi"), n("À Noël, chacun"), 0.1)],
}
(RACINE / "scripts" / "hotte.json").write_text(json.dumps(script, ensure_ascii=False, indent=1))
print(len(plans), "plans,", sum(len(q["texte"]) for q in plans), "caractères")
