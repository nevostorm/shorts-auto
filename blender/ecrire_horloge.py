"""Écrit scripts/horloge.json (tous les plans de l'horloge géante). `python blender/ecrire_horloge.py`
Repère d'une aiguille : elle pointe vers -z, avance vers +x, plancher y = 0 (voir l'en-tête de decors_horloge.py)."""
import json
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from decors import figurant  # noqa: E402

RACINE = Path(__file__).resolve().parent.parent
base = json.loads((RACINE / "scripts" / "fil-rouge.json").read_text())["personnages"]
persos = {k: base[k] for k in ("heros", "sarah", "hugo", "kevin", "maire", "boulangere")}
nu = persos["maire"]
persos["maire"] = {**nu, "accessoires": nu["accessoires"] + ["casque"]}
persos["maire-nu"] = nu                                             # casque retiré pour écouter Tic (plans 20-27)
persos["maire-blanc"] = {**persos["maire"], "peau": "#f3eeea"}
persos["mamie"] = {"peau": "#f0c9a8", "haut": "#8e6bbf", "typeHaut": "chemise", "bas": "#6b4a7a", "cheveux": "#e6e6ea", "coiffure": "chignon",
                   "accessoires": ["lunettes"], "taille": 0.9}
for k, c in (("heros", "#f1c40f"), ("hugo", "#e74c3c"), ("kevin", "#2ecc71"), ("sarah", "#ff7fa8"), ("mamie", "#3498db")):
    acc = persos[k].get("accessoires", [])
    persos[k + "-vent"] = {**persos[k], "accessoires": acc + [f"echarpe-vent-{c}"]}
    persos[k + "-ecole"] = {**persos[k], "accessoires": acc + ["cartable"]}
for i in range(8):
    persos[f"h{i}"] = figurant(900 + i)
plans = []
PT, GR = 207, 300                                                   # petite aiguille (cent ans par tour : immobile) ; grande
TROT, GRANDE, PETITE = "trotteuse", "grande", "petite"


def p(id, x, z, rot, anim="idle", expr="content", y=0, **k):
    return {"id": id, "position": [x, y, z], "rotationY": rot, "anim": anim, "expression": expr, **k}


def face(q, az=14, dist=(6.6, 5.7), h=4.6, vise=3.7, fov=44):
    """Caméra devant un personnage, tournée de `az` degrés, qui avance doucement."""
    x, y, z = q["position"]
    a = math.radians(q["rotationY"] + az)
    pos = lambda d: [round(x + math.sin(a) * d, 2), round(y + h, 2), round(z + math.cos(a) * d, 2)]
    return {"de": [pos(dist[0]), pos(dist[1])], "vers": [x, y + vise, z], "fov": fov}


def cam(de, a, vers, vers2=None, fov=56):
    return {"de": [de, a], "vers": [vers, vers2 or vers], "fov": fov}


def plan(texte, camera, personnages=(), repere="cadran", objets=(), mouvement="avant", flash=False, jeu=None, reglages=None, **k):
    r = {"repere": repere, "petite": PT, "grande": GR, "trotteuse": [60, 6], "chaines": False, **(reglages or {})}
    q = {"texte": texte, "decor": "horloge", "cadrage": "large", "mouvement": mouvement, "camera": camera,
         "personnages": list(personnages), "reglagesDecor": r, "flash": flash}
    if objets:
        q["objets"] = list(objets)
    plans.append({**q, **k})


def ob(type_, x, y, z, rot=0, **k):
    return {"type": type_, "position": [x, y, z], "rotationY": rot, **k}


def son(nom, a=0.0, volume=0.6):
    return {"son": nom, "a": a, "volume": volume}


def lent(*c):
    return [son("tic", a, 0.5) for a in c]


# ---------------------------------------------------------------- 1. le monde
plan("Dans cette ville, on vit sur les aiguilles d'une horloge géante.", cam([14, 176, 182], [10, 140, 146], [2, 0, 14], [0, 0, 8], 74),
     reglages={"petite": 203, "grande": 287, "trotteuse": [146, 6]})
plan("Et cette semaine, la mienne est en train de casser.", cam([16.5, 7.4, -96], [13.6, 6.0, -98], [1.5, 1.6, -106.5], [1.8, 2.0, -107], 58),
     [p("heros", 3.2, -109.5, 45, "regarde-bas", "choque")], TROT, mouvement="secousse",
     reglages={"fissure": 0.55, "pli": {"de": 0.6, "a": 2.2, "u": [0.25, 0.6], "mode": "choc"}, "libre": [-125, -88]}, sons=[son("casse", 0.25, 0.5), son("grince", 0.3, 0.45)])
plan("Les riches vivent sur la petite aiguille. Un tour en cent ans.", cam([-20, 22, -84], [-12, 18, -78], [0, 1, -34], [0, 1, -36], 56),
     repere=PETITE, reglages={"grande": 60, "trotteuse": [300, 6], "habitants": {"petite": 9}})
plan("Leur thé ne bouge même pas.", cam([-1.5, 6.4, -22], [-0.6, 5.4, -24.6], [0.5, 2.7, -37], [0.5, 2.6, -36], 54),
     [p("maire", -2.6, -35.6, 70, "assis", "fier"), p("boulangere", 3.4, -35.6, -70, "assis", "content")], PETITE, [ob("table-the", 0.4, 0, -35.4)],
     reglages={"petite": 205, "grande": 295, "trotteuse": [325, 6], "libre": [-45, -20]})
plan("Les gens normaux, sur la grande. Un tour par heure.", cam([0.5, 7.5, -70], [0.2, 6.6, -62], [0, 3, -30], [0, 3, -28], 60),
     [p("h1", 2.2, -50, 200, "marche", "content", deplacement={"vers": [2.2, 0, -56], "debut": 0, "fin": 1, "anim": "marche"}), p("h2", -2.6, -46, 30, "telephone", "neutre")],
     GRANDE, reglages={"grande": 300, "trotteuse": [340, 6], "habitants": {"grande": 14}, "libre": [-70, -40]})
VENT = [p("sarah-vent", 4.6, -116.4, 60, "idle", "gene"), p("hugo-vent", 4.9, -124, 60, "bras-leves", "rire"), p("kevin-vent", 5.0, -129.5, 60, "idle", "peur")]
RV = {"grande": 310, "libre": [-150, -100]}
plan("Et nous, sur la trotteuse.", cam([12.8, 6.6, -102.5], [12.4, 6, -104], [2.8, 3.2, -119], [2.8, 3.2, -118.4], 58),
     [p("heros-vent", 4.6, -111.6, 60, "salut", "rire")] + VENT, TROT, reglages=RV, sons=[son("whoosh", 0.05, 0.3)])
plan("Un tour par minute.", cam([2.0, 8.4, -101], [2.2, 7.2, -103.4], [2.7, 3.4, -117], [3.2, 3.4, -114], 58),
     [p("heros", 4.6, -112, -8, "tend", "choque")] + VENT, TROT, [ob("soupe", 4.0, 3.95, -110.3)], reglages={**RV, "trotteuse": [68, 6]}, sons=[son("boing", 0.1, 0.35)])
PAL = (9.2, -10.9)                                                   # palier de l'escalier de la trotteuse
saut = lambda a, b, x, z, bond=2.6, rot=40, apres="idle", y=0, **k: {"debut": a, "fin": b, "vers": [x, y, z], "bond": bond, "rot": rot, "apres": apres, **k}
CROISE = {"grande": 40, "trotteuse": {"croise": 31, "u": 0.5, "v": 6}, "libre": [-75, -40]}
plan("Pour aller à l'école, il faut sauter quand on croise la grande aiguille.", cam([17, 9, -44], [15, 7.6, -46], [0, 5, -64], [0.5, 4, -64], 62),
     [p("heros-ecole", PAL[0] - 0.3, -66.0, 20, "idle", "determine", y=PAL[1], sur=TROT, saut=saut(0.42, 0.56, 1.2, -57.5, rot=45, apres="victoire"), reaction={"a": 0.56, "expression": "rire"}),
      p("hugo-ecole", PAL[0] - 0.3, -63.2, 20, "idle", "content", y=PAL[1], sur=TROT, saut=saut(0.6, 0.76, 7.0, -61.5, rot=30, apres="salut"), reaction={"a": 0.6, "expression": "rire"}),
      p("sarah-ecole", -5.6, -66.5, 50, "applaudit", "rire")], GRANDE, reglages=CROISE, sons=[son("whoosh", 0.42, 0.35), son("whoosh", 0.6, 0.35)])
plan("Kevin rate une fois sur deux.", cam([14, 7.4, -47], [12.4, 7.2, -49.5], [3.5, 3.2, -61], [4.6, 1.6, -59.5], 56),
     [p("kevin-ecole", PAL[0] - 0.3, -64.6, 20, "idle", "peur", y=PAL[1], sur=TROT, saut=saut(0.1, 0.42, 6.2, -58.5, 3.4, 150, "allonge"), reaction={"a": 0.42, "expression": "ko"}),
      p("heros-ecole", 0.6, -63, 70, "moque", "rire"), p("sarah-ecole", -3.2, -60.5, 70, "moque", "rire")],
     GRANDE, reglages={**CROISE, "trotteuse": {"croise": 33, "u": 0.3, "v": 6}}, sons=[son("whoosh", 0.1, 0.3), son("boing", 0.42, 0.6)], pauseApres=0.4)
# ---------------------------------------------------------------- 2. l'indice
h = p("heros", 3.4, -60, 40, "reflechit", "malicieux")
RUE = {"grande": 310, "libre": [-75, -45]}
plan("Moi, on m'appelle Tic. Parce que je compte tout le temps.", face(h, 10, (8, 6.8)), [h], TROT, reglages=RUE, flash=True)
plan("Les secondes, les pas, les tours.", cam([5.2, 4.9, -57.5], [5.2, 4.7, -45.5], [2.4, 3, -69], [2.4, 3, -57], 54),
     [p("heros", 2.4, -69, 0, "marche", "determine", deplacement={"vers": [2.4, 0, -57], "debut": 0, "fin": 1, "anim": "marche"})], TROT,
     reglages={**RUE, "libre": [-76, -38]}, sons=lent(0.1, 0.37, 0.64, 0.9))
plan("Le chiffre sept est caché sous une bâche.", cam([-76, 44, 152], [-68, 34, 138], [-46, 9, 82], [-47, 8, 84], 58), reglages={"petite": 205, "grande": 330, "trotteuse": [100, 6]})
plan("« Travaux », dit le maire. Depuis cent ans.", cam([-42, 14, 139], [-43, 11.5, 134], [-48.2, 4.8, 111], [-47.7, 4.8, 111], 60),
     [p("maire", -42.4, 113.4, 10, "bras-croises", "fier")], reglages={"petite": 205, "grande": 330, "trotteuse": [100, 6]}, prononciation="Travaux, dit le maire. Depuis cent ans.")
m = p("maire", -1, -39.5, 38, "idle", "fier")
RP = {"petite": 205, "grande": 60, "trotteuse": [300, 6], "libre": [-60, -26]}
plan("Et le maire porte toujours un casque sur les oreilles.", face(m, -14, (8.2, 6.6)), [m], PETITE, reglages=RP)
m = p("maire", -1, -39.5, 38, "danse", "rire")
plan("Il dit que c'est la mode.", face(m, 6, (9.4, 8.6), 4.6, 3.1, 50), [m, p("h3", -5.2, -42.2, 50, "haussement", "confus"), p("boulangere", 3.4, -44.6, 10, "idle", "confus")], PETITE, reglages=RP)
MAMIE = p("mamie", -4.35, -58.5, 90, "assis", "malicieux")
plan("Mamie dit : une horloge, ça sert toujours à quelque chose.", cam([8, 5.8, -51.5], [6.8, 5.2, -52.8], [-2.5, 2.9, -60.8], [-2.6, 2.9, -60.6], 57),
     [MAMIE, p("heros", -1.4, -63.6, 25, "reflechit", "confus")], TROT, reglages=RUE, pauseApres=0.3)
# ---------------------------------------------------------------- 3. ça ralentit
plan("Lundi, notre tour a duré soixante et une secondes.", cam([64, 78, 118], [54, 70, 108], [16, 10, 8], [14, 10, 6], 64), reglages={"petite": 206, "grande": 250, "trotteuse": [112, 5.9]},
     texteEcran="61 s", flash=True, sons=lent(0.3, 0.6))
h = p("heros", 3.4, -58, 35, "idle", "neutre", reaction={"a": 0.55, "expression": "surpris", "anim": "reflechit"})
plan("Personne n'a remarqué. Sauf moi.", cam([10.4, 5.6, -47.2], [6.8, 4.9, -52], [2.6, 3.4, -60], [3.4, 3.7, -58], 50),
     [h, p("h0", -0.6, -63, 60, "telephone", "neutre"), p("h4", 5.6, -65.5, 10, "idle", "content"), p("h5", 1.0, -68.5, 60, "salut", "rire")], TROT, reglages={**RUE, "trotteuse": [60, 5.9]})
plan("Mardi, soixante-dix.", cam([-70, 74, 112], [-60, 66, 102], [-10, 10, 6], [-8, 10, 4], 64), reglages={"petite": 206, "grande": 20, "trotteuse": [226, 5.14]}, texteEcran="70 s", sons=lent(0.25, 0.75))
tb = [ob("table", 2.6, 0, -58, taille=1.25), ob("bol-soupe", 1.9, 2.47, -58.4), ob("bol-soupe", 3.5, 2.47, -58.2), ob("bol-soupe", 2.7, 2.47, -57.3)]
plan("Les gens étaient contents : la soupe restait dans les bols !", cam([10.6, 6.8, -46.6], [9.4, 6.2, -48], [2.4, 3.0, -59], [2.5, 3, -59], 56),
     [p("hugo", -0.8, -58.6, 70, "applaudit", "rire"), p("sarah", 2.0, -62, 20, "applaudit", "content"), p("kevin", 5.4, -61.6, -20, "victoire", "rire")], TROT, tb,
     reglages={**RUE, "trotteuse": [60, 5.14], "humeur": "rire"}, sons=[son("applaudissements", 0.35, 0.25)])
m = p("maire", -1, -39.5, 38, "bras-leves", "rire")
plan("C'est le progrès !", face(m, 8, (8.6, 7.6), 4.4, 3.7, 48), [m], PETITE, reglages={**RP, "petite": 206}, parlant="maire", emotion=0.5, finVoix=1.05)
plan("Jeudi, quatre-vingt-dix.", cam([30, 60, 150], [26, 50, 136], [18, 16, 10], [20, 16, 10], 62), reglages={"petite": PT, "grande": 330, "trotteuse": [140, 4], "fissure": 0.5, "pli": 3},
     texteEcran="90 s", sons=lent(0.2, 0.8))
PLIE = {"fissure": 0.6, "penchees": 13, "trotteuse": [60, 4], "libre": [-150, -85]}
plan("Et la trotteuse a plié.", cam([30, 9, -80], [34, 8, -84], [4, 0, -113], [4, -4, -115], 66),
     [p("heros", 4.6, -102.5, 120, "bras-leves", "peur"), p("hugo", 4.4, -98, 130, "accroupi", "choque")], TROT, mouvement="secousse",
     reglages={**PLIE, "pli": {"de": 2.5, "a": 14, "u": [0.12, 0.5], "mode": "choc"}, "penchees": {"de": 1, "a": 13, "u": [0.2, 0.6], "mode": "choc"},
               "lampadaire": {"de": [8, 4, -118], "vitesse": [2.6, -8, 0], "rot": [10, 70]}}, sons=[son("grince", 0.05, 0.7), son("casse", 0.2, 0.9)], pauseApres=0.8)
P = {**PLIE, "pli": 14, "trotteuse": [60, 3.5]}
plan("Vendredi, trois maisons ne tenaient plus que par un clou.", cam([17, 5, -110], [7.2, 0.4, -112.6], [0, -1.5, -124], [0.4, -2.4, -118.6], 56), repere=TROT, reglages=P, flash=True, sons=[son("grince", 0.45, 0.5)])
plan("Dont la nôtre.", cam([15.5, 6.6, -91], [13, 5.8, -93], [2.6, 1.8, -106], [2.8, 2.4, -103], 56),
     [p("heros", 4.4, -101, 55, "idle", "gene"), p("mamie", 1.2, -102, 60, "bras-croises", "neutre")], TROT, reglages=P)
# ---------------------------------------------------------------- 4. sous la bâche
plan("Si une aiguille force, c'est que quelque chose la retient.", cam([2.2, 4.9, -81.5], [2.2, 4.9, -48.5], [2.9, 3, -92], [2.9, 3, -59], 56),
     [p("heros", 3.2, -92, 0, "court", "determine", deplacement={"vers": [3.2, 0, -59], "debut": 0, "fin": 1, "anim": "court"})], TROT, reglages={**P, "libre": [-150, -40]}, flash=True)
C1 = {"grande": 40, "trotteuse": {"croise": 33, "u": 0.45, "v": 3.5}, "libre": [-75, -34]}
plan("Avec Hugo, on a sauté sur la grande aiguille.", cam([15.5, 3.4, -50], [14, 3.2, -51.5], [1.5, 5.4, -63], [2, 3.6, -62], 62),
     [p("heros", PAL[0] - 0.3, -66.0, 30, "idle", "determine", y=PAL[1], sur=TROT, saut=saut(0.28, 0.48, -1.0, -61, rot=35, apres="court")),
      p("hugo", PAL[0] - 0.3, -63.2, 30, "idle", "peur", y=PAL[1], sur=TROT, saut=saut(0.5, 0.74, 3.6, -63, rot=45, apres="essouffle"))], GRANDE, reglages=C1,
     sons=[son("whoosh", 0.28, 0.35), son("whoosh", 0.5, 0.35)])
C2 = {"grande": {"croise": PT - 7, "u": 0.4, "v": 0.6}, "trotteuse": [320, 3.5], "libre": [-60, -36], "lampe": [-9, 7, -43, 90]}
plan("Puis sur la petite.", cam([-13, 7, -41.8], [-12, 5.6, -42.4], [3.4, 5, -54], [0.6, 3.4, -52], 62),
     [p("heros", 13.0, -56.4, 30, "idle", "determine", y=-10.9, sur=GRANDE, saut=saut(0.12, 0.42, -2.4, -49.6, rot=-35, apres="court")),
      p("hugo", 13.0, -53.6, 30, "idle", "peur", y=-10.9, sur=GRANDE, saut=saut(0.34, 0.68, 1.2, -55.4, rot=-35, apres="essouffle"))], PETITE, reglages=C2,
     sons=[son("whoosh", 0.12, 0.35), son("whoosh", 0.34, 0.35)])
CH = {"chaines": True, "grande": 297, "trotteuse": [337, 3.5]}
plan("Derrière la maison du maire, il y avait des chaînes.", cam([-45, 6.5, 2], [-42, 5.6, -1], [-19, -0.5, -27], [-19, -0.5, -27], 62),
     [p("heros", -27, -16, 200, "idle", "choque", y=-5), p("hugo", -31.5, -14.5, 170, "regarde-haut", "surpris", y=-5)], PETITE, reglages=CH, sons=[son("roulement", 0.1, 0.35)])
plan("Énormes. Accrochées au cadran.", cam([-47.5, 1.4, -39.5], [-45, 2.6, -37.5], [-31, -2.2, -25], [-29.5, -1.4, -24.5], 60),
     [p("heros", -30.6, -20.6, 215, "regarde-haut", "choque", y=-5)], PETITE, reglages={**CH, "lampe": [-41, 2, -32, 60]}, sons=[son("casse", 0.1, 0.2)])
plan("Le maire empêchait la petite aiguille d'arriver au sept.", cam([-42, 84, 2], [-36, 72, -12], [-17, 0, -47], [-16, 0, -50], 60), repere=PETITE, reglages={**CH, "trotteuse": [292, 3.5]}, pauseApres=0.3)
h = p("heros", 1.2, -52.2, 0, "tend", "colere")
RD = {**CH, "libre": [-60, -34]}
plan("Lâchez tout ! Notre rue va tomber !", face(h, 22, (7, 5.6), 4.7, 3.7, 46), [h], PETITE, mouvement="secousse", reglages={**RD, "trotteuse": [180, 3.5]}, parlant="heros", emotion=0.8, finVoix=2.5)
m = p("maire-nu", -1, -39.5, 38, "bras-leves", "terrifie", parle=True)
plan("Vous ne comprenez pas ! Regardez d'abord sous la bâche !", face(m, -8, (8.4, 6.8), 4.6, 3.8, 48), [m], PETITE, reglages=RD, parlant="maire", emotion=0.6, finVoix=3.05)
plan("Mais une maison a glissé.", cam([22, 7, -118], [20, 5, -121], [2, -4, -134], [4, -6, -135], 58), repere=TROT, mouvement="secousse",
     reglages={**P, "pli": {"de": 14, "a": 17, "u": [0.1, 0.5], "mode": "choc"}, "glisse": {"de": 0, "a": 2.6, "u": [0.15, 0.7], "mode": "chute"}, "penchees": {"de": 13, "a": 18, "u": [0.15, 0.7]}},
     sons=[son("grince", 0.1, 0.8), son("casse", 0.55, 0.7)])
plan("On n'avait plus le temps.", cam([16.5, 6.2, -91], [14, 5.2, -93.5], [3, 2.2, -103], [3, 2.4, -102.4], 56),
     [p("kevin", 4.8, -103, 60, "accroupi", "terrifie"), p("sarah", 2.2, -99.6, 60, "bras-leves", "terrifie"), p("mamie", 0.6, -103.4, 70, "bras-croises", "neutre"),
      p("h0", -0.4, -96.6, 50, "bras-leves", "terrifie")], TROT, mouvement="secousse", reglages={**P, "pli": 17, "penchees": 18, "glisse": 2.6, "humeur": "terrifie"}, sons=[son("grince", 0.2, 0.5)])
plan("J'ai tiré la goupille.", cam([-15.5, 11.5, -25], [-14.6, 9.4, -25.2], [-8.6, 1.9, -25.5], [-7, 2.3, -25.5], 58),
     [p("heros", -6.9, -25.5, -90, "tire", "determine", rotationFixe=True, deplacement={"vers": [-3.2, 0, -25.5], "debut": 0.5, "fin": 0.72, "anim": "tire"})], PETITE,
     reglages={**CH, "libre": [-60, -10], "lampe": [-13, 9, -25.5, 60], "goupille": {"de": 0, "a": 3.7, "u": [0.5, 0.72]}}, sons=[son("grince", 0.1, 0.4), son("casse", 0.55, 1)])
# ---------------------------------------------------------------- 5. sept heures
plan("Les chaînes ont sauté.", cam([-46, 5, 0], [-44, 6, 0], [-24, -1.5, -26], [-24, -1.5, -27], 62), repere=PETITE, mouvement="secousse",
     reglages={**CH, "chaines": {"lache": 0.2}}, sons=[son("casse", 0.2, 1), son("roulement", 0.35, 0.6)])
plan("La trotteuse s'est redressée.", cam([34, 8, -82], [31, 9, -80], [4, -4, -115], [4, 0, -113], 66), repere=TROT,
     reglages={**PLIE, "pli": {"de": 17, "a": 0, "u": [0.1, 0.55], "mode": "choc"}, "penchees": {"de": 18, "a": 0, "u": [0.15, 0.6], "mode": "choc"},
               "glisse": {"de": 2.6, "a": 0, "u": [0.15, 0.6]}, "trotteuse": [60, 6]}, sons=[son("whoosh", 0.1, 0.6), son("boing", 0.4, 0.4)])
plan("Toute la rue a crié de joie.", cam([13.6, 7.4, -92.5], [12.6, 6.6, -94], [2, 2.8, -101.5], [2.2, 3, -101.5], 60),
     [p("kevin", 4.6, -102.6, 50, "saute", "rire"), p("sarah", 1.8, -98.4, 45, "victoire", "rire"), p("mamie", 0.8, -103, 50, "applaudit", "rire"), p("hugo", 5.0, -98.6, 45, "danse", "rire")],
     TROT, reglages={"libre": [-110, -88], "humeur": "rire"}, sons=[son("applaudissements", 0.1, 0.6)], pauseApres=0.6)
plan("Et la petite aiguille est arrivée sur le sept.", cam([-12, 86, 132], [-18, 74, 124], [-32, 0, 58], [-34, 0, 62], 56),
     reglages={"petite": {"de": PT, "a": 210, "u": [0.1, 0.85]}, "grande": 0, "trotteuse": [60, 6]}, sons=[son("tic", 0.85, 1)], flash=True)
plan("La bâche est tombée.", cam([-12, 38, 124], [-14, 42, 122], [-56, 2, 92], [-53, 2, 88], 60), reglages={"petite": 210, "grande": 0, "trotteuse": [75, 6], "bache": {"tombe": [0.05, 1.45]}}, sons=[son("whoosh", 0.15, 0.8)])
plan("Dessous, il y avait un dessin.", cam([-62, 66, 126], [-54, 52, 110], [-42, 0, 78], [-40, 0, 72], 50),
     [p("heros", -28, 74, 235, "regarde-bas", "choque"), p("hugo", -27, 67.5, 260, "regarde-bas", "surpris"), p("maire-nu", -30.5, 80, 215, "regarde-bas", "peur")],
     reglages={"petite": 210, "grande": 0, "trotteuse": [90, 6], "bache": False}, pauseApres=0.4)
m = p("maire-nu", -28, 74, 20, "main-poche", "gene")
OUV = {"petite": 210, "grande": 0, "trotteuse": [60, 6], "bache": False}
plan("Le maire a remis son casque.", face(m, 6, (6.4, 5.6), 5.0, 4.3, 46), [m], objets=[{"type": "casque-audio", "position": [0, 0, 0], "porteur": "maire-nu", "pose": [0.2, 0.6], "haut": 3.2}],
     reglages=OUV, sons=[son("pop", 0.6, 0.6)])
q = p("mamie", -4.35, -58.5, 90, "assis", "malicieux")
plan("Mamie dit : une horloge, ça sert toujours à quelque chose.", cam([4.2, 4.4, -56.5], [2.4, 4.0, -57.4], [-4.2, 2.9, -58.6], [-4.3, 3.1, -58.6], 44), [q], TROT, reglages={**RUE, "bache": False, "petite": 210})
plan("Ce n'était pas une horloge.", cam([0, 120, 176], [0, 138, 194], [0, 0, 18], [0, 0, 18], 66), reglages={**OUV, "trotteuse": [350, 6]}, pauseApres=0.5)
plan("C'était un réveil.", cam([-50, 50, 112], [-46, 44, 104], [-42, 0, 76], [-42, 0, 76], 54), mouvement="secousse", reglages={**OUV, "trotteuse": [15, 6]},
     sons=[son("sonnerie", 0.4, 0.75)], pauseApres=1.3)
# ---------------------------------------------------------------- 6. la fin
FIN = {"petite": 210, "grande": 0, "trotteuse": [324, 1.5], "bache": False, "libre": [-150, -38]}
plan("Au-dessus des nuages, quelque chose a grogné.", cam([10.5, 4.6, -45], [9, 3.8, -47], [2.6, 3.8, -57], [2.4, 4.6, -57], 60),
     [p("heros", 4.2, -53, 45, "bras-leves", "gene", reaction={"a": 0.45, "anim": "regarde-haut", "expression": "choque"}), p("kevin", 1.0, -56.5, 45, "bras-leves", "gene", reaction={"a": 0.52, "anim": "regarde-haut", "expression": "terrifie"}),
      p("hugo", 4.8, -58.5, 45, "accroupi", "gene", reaction={"a": 0.58, "anim": "regarde-haut", "expression": "terrifie"})], TROT, mouvement="secousse",
     reglages={**FIN, "ombre": {"de": 0, "a": 1, "u": [0.35, 0.75]}}, sons=[son("sonnerie", 0, 0.25), son("grogne", 0.35, 1)], pauseApres=0.5)
plan("Et une main est descendue. Grande comme le ciel.", cam([3.0, 7.6, -69.5], [3.0, 7.0, -68], [0.5, 24, 0], [0.5, 19, 0], 80),
     [p("heros", 4.6, -56.5, 0, "regarde-haut", "choque"), p("sarah", 0.6, -53, 10, "bras-leves", "peur"), p("kevin", 1.4, -60, 172, "court", "peur"),
      p("hugo", 4.0, -49, 0, "tremble", "peur")], TROT, reglages={**FIN, "main": {"de": 62, "a": 9, "u": [0.05, 1]}, "humeur": "choque", "ombre": 0.45}, sons=[son("sonnerie", 0, 0.3), son("vent", 0.1, 0.5)])
plan("Elle a appuyé sur le bouton.", cam([34, 48, 62], [28, 44, 52], [0, 36, 0], [0, 33, 0], 58), reglages={**OUV, "trotteuse": [250, 1.5], "main": {"de": 9, "a": 0, "u": [0.1, 0.55], "mode": "chute"}, "ombre": 0.35},
     sons=[son("sonnerie-courte", 0, 0.3), son("bong", 0.55, 1)], pauseApres=1.2)
m = p("maire-blanc", -1, -39.5, 38, "regarde-poignet", "choque")
RF = {"petite": 210, "grande": 60, "trotteuse": [300, 6], "bache": False, "libre": [-60, -28], "main": {"de": 24, "a": 90, "u": [0, 1]}, "ombre": 0.2}
plan("Le maire a regardé sa montre. Il était tout blanc.", face(m, 20, (8, 5.8), 4.4, 3.5, 46), [m], PETITE, reglages=RF, pauseApres=0.3)
m = p("maire-blanc", -1, -39.5, 38, "idle", "terrifie")
plan("Il a dit… encore cinq minutes.", face(m, -6, (6.0, 5.2), 4.6, 3.9, 44), [m], PETITE, reglages={**RF, "main": None}, parlant="maire", pauseApres=1.0)
plans[-1]["personnages"][0]["parle"] = True

n = lambda t: next(i for i, q in enumerate(plans, 1) if q["texte"].startswith(t))
lundi, mardi, jeudi, joie, reveil = n("Lundi"), n("Mardi"), n("Jeudi"), n("La trotteuse s'est"), n("C'était un réveil")
amb = lambda s, a, b, v: {"fichier": f"sons/{s}.wav", "dePlan": a, "aPlan": b, "volume": v, "boucle": True}
script = {
    "titre": "Dans cette ville, on vit sur les aiguilles d'une horloge géante. Et la mienne est en train de casser 😳",
    "sousTitres": "groupes", "echantillons": 4, "personnages": persos, "plans": plans,
    # le tic-tac ralentit avec l'aiguille ; plus rien après le BONG
    "ambiances": [amb("vent", 1, reveil - 1, 0.10), amb("tictac", 1, lundi - 1, 0.16), amb("tictac", joie, reveil - 2, 0.16), amb("tictac-lent", jeudi, joie - 1, 0.2)],
}
(RACINE / "scripts" / "horloge.json").write_text(json.dumps(script, ensure_ascii=False, indent=1))
print(len(plans), "plans,", sum(len(q["texte"]) for q in plans), "caractères")
