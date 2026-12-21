"""Écrit scripts/fil-rouge.json (les 46 plans du fil rouge). `python blender/ecrire_fil_rouge.py`
Repère : falaise gauche x < -9, Vide au milieu, caméra souvent au-dessus du Vide. rotationY 90 = face au Vide."""
import json
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from decors import figurant  # noqa: E402

RACINE = Path(__file__).resolve().parent.parent
base = json.loads((RACINE / "scripts" / "super-pouvoir.json").read_text())["personnages"]
persos = {k: base[k] for k in ("heros", "sarah", "hugo", "kevin", "maire", "boulangere", "ines")}
persos["amie"] = {"peau": "#c98d63", "haut": "#ff7fa8", "typeHaut": "sweat", "bas": "#34495e", "cheveux": "#2a1a12", "coiffure": "longue"}
persos["facteur"] = {"peau": "#e8b996", "haut": "#f1c40f", "typeHaut": "chemise", "bas": "#1f3a5f", "cheveux": "#4a3426", "coiffure": "courte",
                     "accessoires": ["kepi", "moustache"]}
for i in range(40):
    persos[f"h{i}"] = figurant(900 + i)
B = -9.0
J, S, N = "falaises", "falaises-soir", "falaises-nuit"
plans = []


def p(id, x, z, rot, anim="idle", expr="content", y=0, **k):
    return {"id": id, "position": [round(x, 2), round(y, 2), round(z, 2)], "rotationY": rot, "anim": anim, "expression": expr, **k}


def descente(z, x=1.35):
    return [[B + 0.3, 0.12, z], [B + x, -2.5, z], [B + x, -46, z]]


def fil(*chemin, **k):
    return {"chemin": list(chemin), "part": True, **k}


def face(q, az=14, dist=(6.6, 5.7), h=4.5, vise=3.7, fov=42):
    """Caméra devant un personnage, tournée de `az` degrés, qui avance doucement."""
    x, y, z = q["position"]
    a = math.radians(q["rotationY"] + az)
    pos = lambda d: [round(x + math.sin(a) * d, 2), round(y + h, 2), round(z + math.cos(a) * d, 2)]
    return {"de": [pos(dist[0]), pos(dist[1])], "vers": [x, y + vise, z], "fov": fov}


def plan(texte, decor, camera, personnages=(), fils=(), reglages=None, mouvement="avant", flash=False, **k):
    q = {"texte": texte, "decor": decor, "cadrage": "large", "mouvement": mouvement, "camera": camera, "personnages": list(personnages)}
    if fils:
        q["fils"] = list(fils)
    if reglages:
        q["reglagesDecor"] = reglages
    plans.append({**q, "flash": flash, **k})


def coups(*c, v=0.8):
    """Trois coups : même instants sur le fil et dans le son."""
    return [{"son": "corde", "a": a, "volume": v} for a in c]


SEUL = {"habitants": 16}
# ---------------------------------------------------------------- 1. le monde
LARGE = {"de": [[0, 25, 54], [0, 19, 44]], "vers": [[0, 0, -8], [0, -2, -12]], "fov": 64}
plan("Dans cette ville, un fil rouge te relie à la personne que tu vas aimer.", J, LARGE,
     reglages={"fil_kevin": True, "habitants": 34, "zone_libre": None, "zone_fils": [26, 60]})
plan("Et cette année, le brouillard monte.", J, {"de": [[0, 15, 16], [0, 12.5, 12]], "vers": [[0, -13, -14], [0, -12, -16]], "fov": 66},
     reglages={"brume": [-7, 4.2], "zone_fils": [-20, 60], "zone_libre": None}, sons=[{"son": "grince", "a": 0.1, "volume": 0.12}])
plan("Le fil apparaît un matin, aux deux poignets en même temps.", J,
     {"de": [[-16.6, 6.6, 8.6], [-15.8, 6.3, 7.8]], "vers": [[-7, 2.8, -1.6], [-6.4, 2.8, -1.6]], "fov": 60},
     [p("h30", -11.4, 0, 62, "regarde-poignet", "surpris"), p("h31", 10.8, -5, -72, "regarde-poignet", "surpris")],
     [fil("h30:D", "h31:G", tension=0.93, pousse=[0.3, 0.62])], {"zone_droite": [-13, 4], "zone_fils": [-22, 60]}, sons=coups(0.62))
plan("Et il ne casse jamais. Alors ici, on s'en sert pour tout.", J,
     {"de": [[-3.5, 9, -1], [2.5, 8.4, -3]], "vers": [[0, 6, -19], [0, 6, -19]], "fov": 56}, reglages={"zone_fils": [-15, 60]})
plan("La boulangère livre ses croissants par-dessus le Grand Vide.", J,
     {"de": [[-17.5, 7, 12], [-15.5, 6.6, 11]], "vers": [[-5, 2.4, -4], [-3, 2.4, -4]], "fov": 58},
     [p("boulangere", -11, 0, 62, "salut")],
     [fil("boulangere:G", [11, 5.5, -9], tension=0.93, porte=[{"type": "panier", "u": [0.05, 0.75]}])])
hugo = p("hugo", -10.7, 0, 90, "salut", "amoureux")
plan("Et Hugo a trouvé son amoureuse en quatre secondes. Elle habitait en face.", J,
     {"de": [[15.6, 6.6, -6], [14.8, 6.2, -5.4]], "vers": [[-3, 2.8, 0], [-5, 2.8, 0]], "fov": [58, 48]},
     [hugo, p("amie", 11.2, -1.5, -80, "salut", "amoureux")], [fil("hugo:G", "amie:G", tension=0.94)], {"zone_droite": [-11, 14]})
# ---------------------------------------------------------------- 2. mon fil
h = p("heros", -13, 1, 45, "regarde-poignet", "amoureux")
plan("Puis un matin, le mien est apparu.", J, face(h, 8, (7, 5.4), 4.6, 3.3, 42), [h],
     [fil("heros:D", [-12.2, 0.07, 3], [-9.4, 0.12, 6], tension=0.45, pousse=[0.1, 0.8])], SEUL, flash=True, sons=[{"son": "vrai", "a": 0.35, "volume": 0.3}])
plan("Il est allé jusqu'au bord du Vide. Et là… il est descendu.", J,
     {"de": [[-17, 5.2, 6.5], [-6.2, 8.6, 6.8]], "vers": [[-12.4, 1.2, 0], [-8.4, -3.4, -1.2]], "fov": 60},
     [p("heros", -14, -0.4, 80, "idle", "surpris")], [fil("heros:D", [-11.5, 0.07, -0.9], *descente(-1.0, 1.8), tension=0.7, pousse=[0, 0.85])], SEUL)
plan("Tout droit. Dans le brouillard.", J,
     {"de": [[-3.4, 9.5, 5.5], [-3.0, 10.5, 4.8]], "vers": [[-9.6, -1, -1.0], [-8.4, -5, -1.4]], "fov": 72},
     [p("heros", -10.3, 0, 60, "regarde-bas", "choque")], [fil("heros:D", *descente(-1.0, 1.8), tension=0.97)], SEUL,
     texteEcran="EN BAS ?!", pauseApres=0.3)
plan("Sauf qu'en bas, tout le monde le sait, il n'y a personne. Le maire a même interdit de regarder.", J,
     {"de": [[-2.6, 5.6, 8.5], [-4.2, 5.2, 7]], "vers": [[-12, 2.8, -2.6], [-11.8, 2.8, -2.8]], "fov": 54},
     [p("maire", -14, -1.4, 52, "bras-croises", "fier", bracelet="G")], reglages={"panneau": "INTERDIT\nDE REGARDER\nEN BAS", "habitants": 16})
k = p("kevin", -13.4, 1, 48, "main-poche", "rire")
plan("Il est amoureux d'un caillou !", J, face(k, 4, (7.4, 6.4), 4.5, 3.3, 44), [k], reglages=SEUL, parlant="kevin")
plan("Toute la ville a rigolé. Surtout Kevin, une main dans la poche.", J,
     {"de": [[-5.2, 5.4, 11], [-6.6, 5, 9.4]], "vers": [[-13.4, 2.6, 0], [-13.2, 2.6, 0]], "fov": 54},
     [p("kevin", -11.2, 1.6, 40, "main-poche", "rire"), p("hugo", -13.8, 0, 50, "moque", "rire", bracelet="G"), p("boulangere", -16.2, 1.4, 55, "moque", "rire", bracelet="G"),
      p("h0", -16.6, -3, 50, "moque", "rire", bracelet="G"), p("h1", -12.6, -3.6, 45, "moque", "rire", bracelet="G")], reglages={"habitants": 16, "humeur": "rire"})
m = p("maire", -13, 0, 50, "haussement", "fier", bracelet="G")
plan("Un fil qui descend, ça n'existe pas !", J, face(m, -8, (6.8, 6), 4.6, 3.8, 42), [m], reglages=SEUL, parlant="maire")
plan("J'ai voulu le couper. Les ciseaux ont cassé. Même la hache.", J,
     {"de": [[-6.4, 5.8, 9.4], [-7.4, 5, 8]], "vers": [[-13.4, 1.7, 0.4], [-13.3, 1.5, 0.6]], "fov": 52},
     [p("heros", -15, -0.8, 60, "essouffle", "etourdi")], [fil("heros:D", [-12.6, 0.07, 0.4], *descente(0.6), tension=0.9)], SEUL,
     objets=[{"type": "ciseaux-casses", "position": [-12.2, 0, 1.9], "rotationY": 25, "taille": 1.15}, {"type": "hache-cassee", "position": [-14.2, 0, 2.6], "rotationY": -20, "taille": 1.1},
             {"type": "ciseaux-casses", "position": [-11.2, 0, -1.3], "rotationY": 160, "taille": 0.9}],
     sons=[{"son": "casse", "a": 0.5, "volume": 0.55}, {"son": "casse", "a": 0.85, "volume": 0.8}])
# ---------------------------------------------------------------- 3. trois petits coups (nuit)
NU = {"habitants": 6}
dn = [[B + 2.1, -3, -1.6], [B + 2.1, -46, -1.6]]
assis = lambda e, **k_: p("heros", -9.2, 0, 72, "assis-bord", e, **k_)
plan("Mais ce soir-là, le fil a bougé.", N, {"de": [[1.5, 5, 11], [0, 4.6, 10]], "vers": [[-10, 2.0, -1], [-9.6, 1.8, -1]], "fov": 52},
     [assis("triste", reaction={"a": 0.66, "expression": "surpris"})], [fil("heros:D", *dn, tension=0.95, coups=[0.68])], NU, flash=True, sons=coups(0.68))
POIGNET = {"de": [[-3.6, 3.4, 3.6], [-4.4, 3.2, 2.8]], "vers": [[-8.1, 1.7, -0.9], [-8.1, 1.7, -0.9]], "fov": 42}
plan("Trois petits coups.", N, POIGNET, [assis("surpris")], [fil("heros:D", *dn, tension=0.95, coups=[0.25, 0.47, 0.69])], NU, pauseApres=0.5, sons=coups(0.25, 0.47, 0.69, v=1))
plan("J'ai tiré trois fois.", N, {"de": [[-3, 4, 5.4], [-3.8, 3.8, 4.6]], "vers": [[-8.9, 2.5, -0.3], [-8.9, 2.5, -0.3]], "fov": 46},
     [assis("determine")], [fil("heros:D", *dn, tension=0.95, coups=[0.2, 0.34, 0.48], sens="part")], NU, pauseApres=1.0, sons=coups(0.2, 0.34, 0.48, v=0.5))
plan("Trois coups m'ont répondu.", N, {"de": [[-5.2, 7.4, 3.6], [-5.6, 8, 3]], "vers": [[-7.4, -4, -1.6], [-7.6, -2.5, -1.6]], "fov": 62},
     [assis("choque")], [fil("heros:D", *dn, tension=0.95, coups=[0.4, 0.58, 0.76])], NU, pauseApres=0.3, sons=coups(0.4, 0.58, 0.76, v=1))
h = p("heros", -11, 0, 60, "victoire", "rire")
plan("Il y a quelqu'un !", N, face(h, 0, (8.6, 7.4), 4.2, 3.4, 50), [h], [fil("heros:D", *descente(-1.0), tension=0.8)], NU, parlant="heros", emotion=0.7)
plan("Personne ne m'a cru. Mais Kevin, lui, est devenu tout blanc.", J,
     {"de": [[-5.4, 5.2, 9.6], [-7.4, 4.8, 6.6]], "vers": [[-13, 2.8, 0], [-12.2, 3.6, 0.8]], "fov": [52, 40]},
     [p("kevin", -12, 0.8, 44, "main-poche", "rire", reaction={"a": 0.5, "expression": "terrifie"}), p("hugo", -14.8, -0.6, 50, "haussement", "confus", bracelet="G"), p("maire", -15.6, -3.8, 50, "bras-croises", "fier", bracelet="G")], reglages=SEUL)
plan("Pendant un mois, chaque soir, on s'est dit bonne nuit comme ça.", N, {"de": [[7, 9, 13], [10, 11, 17]], "vers": [[-10, 1, -2], [-10, 1.5, -3]], "fov": 58},
     [assis("content")], [fil("heros:D", *dn, tension=0.95, coups=[0.35, 0.5, 0.65])], {"habitants": 10}, sons=coups(0.35, 0.5, 0.65))
# ---------------------------------------------------------------- 4. le fil se tend (coucher de soleil)
h = p("heros", -14.5, 0, 72, "regarde-poignet", "peur")
co = [0.12, 0.2, 0.28, 0.36, 0.44, 0.52, 0.6, 0.68, 0.76, 0.84, 0.92]
plan("Et puis un soir : dix coups. Vingt coups.", S, face(h, -14, (6.4, 5), 4.4, 3.1, 42), [h],
     [fil("heros:D", *descente(-1.2), tension=[[0, 0.75], [1, 0.98]], coups=co)], SEUL, flash=True, sons=coups(*co, v=0.7))
plan("Le fil s'est tendu, et il m'a traîné jusqu'au bord !", S, {"de": [[-7, 4.6, 9], [-4.4, 4.4, 8]], "vers": [[-15, 2.2, 0], [-10.4, 1.8, 0]], "fov": 54},
     [p("heros", -18, 0, 90, "tire", "terrifie", deplacement={"vers": [-10.3, 0, 0], "debut": 0.12, "fin": 0.9, "anim": "tire"})],
     [fil("heros:M", *descente(0), tension=1, tremble=0.06)], SEUL, mouvement="secousse", sons=[{"son": "grince", "a": 0.15, "volume": 0.5}])
h = p("heros", -10.4, 0, 90, "tire", "terrifie")
plan("Hugo ! Aide-moi !", S, face(h, -38, (6, 5.2), 4.8, 3.4, 44), [h], [fil("heros:M", *descente(0), tension=1, tremble=0.06)], SEUL,
     mouvement="secousse", parlant="heros", emotion=0.8)
plan("On a tiré à deux. Beaucoup trop lourd.", S, {"de": [[-3, 5, 9.4], [-3.8, 4.8, 8.6]], "vers": [[-12.6, 2.2, -0.2], [-12.4, 2.2, -0.2]], "fov": 52},
     [p("heros", -11.6, 0, 90, "tire", "peur", deplacement={"vers": [-10.7, 0, 0], "debut": 0.5, "fin": 0.95, "anim": "tire"}),
      p("hugo", -14.3, 0, 90, "tire", "colere", deplacement={"vers": [-13.4, 0, 0], "debut": 0.5, "fin": 0.95, "anim": "tire"})],
     [fil("hugo:M", "heros:M", *descente(0), tension=1, tremble=0.04)], SEUL, sons=[{"son": "grince", "a": 0.55, "volume": 0.4}])
FILE = [p("heros", -11, 0, 90, "tire", "peur"), p("hugo", -13.7, 0, 90, "tire", "colere"), p("boulangere", -16.4, 0, 90, "tire", "colere"),
        p("maire", -19.1, 0, 90, "tire", "peur"), p("h0", -21.8, 0, 90, "tire", "colere")]
FFILE = fil("h0:M", "maire:M", "boulangere:M", "hugo:M", "heros:M", *descente(0), tension=1, tremble=0.03)
plan("La boulangère, le maire, toute la rue est venue.", S, {"de": [[-2, 6.5, 13], [-4, 6.6, 15]], "vers": [[-14, 2.0, -0.5], [-15, 2.0, -0.5]], "fov": 60},
     FILE + [p("kevin", -11.7, -6.8, 30, "main-poche", "gene")], [FFILE])
plan("Ça ne suffisait pas. Kevin restait derrière, la main dans la poche.", S,
     {"de": [[-17.4, 5.6, 11.4], [-17, 5.2, 10.4]], "vers": [[-15.4, 2.3, 0], [-16, 2.5, 1]], "fov": [54, 48]},
     [p("kevin", -15.6, 3.4, -28, "main-poche", "gene")] + FILE, [FFILE], SEUL)
h = p("heros", -11, 0, 90, "tire", "colere")
plan("Kevin ! Avec tes deux mains !", S, face(h, 34, (5.6, 4.8), 4.7, 3.5, 44), [h, FILE[1]], [fil("hugo:M", "heros:M", *descente(0), tension=1, tremble=0.05)],
     SEUL, mouvement="secousse", parlant="heros", emotion=0.8)
k = p("kevin", -14.5, 3.4, 40, "main-poche", "triste", reaction={"a": 0.42, "anim": "montre-poignet"})
plan("Alors, Kevin a sorti sa main.", S, {**face(k, -10, (5.6, 5.4), 4.6, 4.6, 40), "vers": [[-14.5, 4.75, 3.4], [-14.5, 3.7, 3.4]]}, [k], [fil("kevin:G", [-12.4, 0.07, 5.4], [-9.6, 0.1, 8], tension=0.6, apparait=0.46)],
     SEUL, pauseApres=0.8, sons=coups(0.55, v=0.6))
plan("Il avait un fil. Et le sien aussi descendait.", S, {"de": [[-9.4, 4.8, 8.6], [-3.6, 8, 7]], "vers": [[-13.6, 2.8, 3], [-8.6, -3, 0.6]], "fov": 56},
     [p("kevin", -14, 2.6, 60, "montre-poignet", "triste")], [fil("kevin:G", [-11.4, 0.07, 3], *descente(1.4, 1.8), tension=0.75)], SEUL)
k = p("kevin", -13.4, 1, 46, "montre-poignet", "gene")
plan("Ça fait un an. J'avais trop honte.", S, face(k, 10, (6.4, 5.4), 4.4, 3.6, 42), [k], [fil("kevin:G", [-11.6, 0.07, 3.4], [-9.6, 0.1, 5], tension=0.6)],
     SEUL, parlant="kevin", pauseApres=0.4)
# ---------------------------------------------------------------- 5. au bout du fil
D2 = -9
DEUX = [p("heros", -11, 0, 90, "tire", "determine"), p("hugo", -13.7, 0, 90, "tire", "determine"), p("maire", -16.4, 0, 90, "tire", "colere"), p("h0", -19.1, 0, 90, "tire", "determine"),
        p("kevin", -11, D2 + 4, 90, "tire", "determine"), p("boulangere", -13.7, D2 + 4, 90, "tire", "colere"), p("h1", -16.4, D2 + 4, 90, "tire", "determine"), p("h2", -19.1, D2 + 4, 90, "tire", "colere")]
FD = [fil("h0:M", "maire:M", "hugo:M", "heros:M", *descente(0, 1.8), tension=1, tremble=0.03), fil("h2:M", "h1:M", "boulangere:M", "kevin:M", *descente(D2 + 4, 1.8), tension=1, tremble=0.03)]
plan("Toute la ville a tiré sur les deux fils.", S, {"de": [[0, 9.5, 12], [-1.5, 11, 13.5]], "vers": [[-13, 1.2, -2.5], [-13, 1.2, -2.5]], "fov": 58}, DEUX, FD, flash=True)
MOU = [[0, 1], [0.45, 1], [0.6, 0.3]]
plan("Et soudain, le mien est devenu tout mou.", S, {"de": [[-3.4, 4.8, 7.4], [-4.2, 4.4, 6.6]], "vers": [[-10.8, 1.9, -0.2], [-10.6, 1.8, -0.2]], "fov": 50},
     [p("heros", -12.6, 0, 80, "tire", "determine", reaction={"a": 0.55, "anim": "idle", "expression": "choque"})],
     [fil("heros:D", *descente(-0.8, 1.7), tension=MOU)], SEUL, pauseApres=0.4)
h = p("heros", -12.6, 0, 70, "regarde-poignet", "triste", reaction={"a": 0.6, "expression": "confus"})
plan("Mais un fil ne casse jamais. Alors s'il était mou…", S, face(h, -10, (6.2, 5), 4.5, 3.4, 42), [h], [fil("heros:D", *descente(-0.8, 1.7), tension=0.3)], SEUL, pauseApres=0.3)
plan("C'est qu'elle était arrivée.", S, {"de": [[-14.6, 3.6, 4], [-13.4, 3.1, 3.2]], "vers": [[-8.8, 0.5, 0.5], [-8.8, 0.7, 0.5]], "fov": 50},
     [p("sarah", -8.15, 0, -78, "agrippe", "determine", y=-6.4, deplacement={"vers": [-8.15, -3.9, 0], "debut": 0.25, "fin": 0.75, "anim": "agrippe"})],
     [fil([-14.5, 0.08, -4], [-11, 0.08, -2.4], *descente(-2), tension=0.35)], SEUL)
plans[-1]["personnages"][0]["rotationFixe"] = True
plan("Tu en as mis, du temps !", S, {"de": [[-17.5, 5.6, 5], [-16.2, 5.2, 4]], "vers": [[-8.6, 1.0, -0.5], [-8.6, 1.2, -0.5]], "fov": 48},
     [p("sarah", -8.15, 0, -78, "agrippe", "malicieux", y=-3.5)], [fil([-14.5, 0.08, -4], [-11, 0.08, -2.4], *descente(-2), tension=0.35)], SEUL, parlant="sarah", emotion=0.5)
grimp = []
for c, z in enumerate((-0.5, -9)):
    for i in range(14):
        cc = i % 2 == 1
        dx, dz = (1.15, -0.95) if cc else (-0.7, -0.95)
        grimp.append(p(f"h{c * 14 + i + 4}", B + 2.3 + dx, z + dz, 40, "grimpe-coucou" if cc else "grimpe",
                       ["content", "rire", "surpris", "rire", "fier", "content"][i % 6], y=-7.2 - i * 2.9 - c * 1.3))
plan("Et derrière Sarah, accrochée à nos fils, il y avait toute une ville.", S,
     {"de": [[2, 7, 12], [5.5, 9.5, 16]], "vers": [[-8.5, -5, -3], [-7.5, -5.5, -4]], "fov": 68},
     [p("sarah", -10.6, 3.2, 70, "salut", "content", bracelet="G"), p("heros", -13, -0.5, 90, "tire", "choque"), p("hugo", -15.7, -0.5, 90, "tire", "surpris"),
      p("kevin", -13, -9, 90, "tire", "choque"), p("maire", -15.7, -9, 90, "tire", "choque")] + grimp,
     [fil("hugo:M", "heros:M", *descente(-0.5, 2.3), tension=1), fil("maire:M", "kevin:M", *descente(-9, 2.3), tension=1)], {"zone_fils": [-24, 60]}, pauseApres=0.4)
s = p("sarah", -12, 0.6, 50, "idle", "triste")
plan("En bas, l'eau montait. Elle poussait le brouillard. Vos fils étaient la seule sortie.", S, face(s, 6, (7.2, 5.6), 4.6, 3.7, 44),
     [s, p("h5", -14.8, -3.2, 50, "essouffle", "ko"), p("h6", -10.6, -4, 60, "idle", "content")], [fil("sarah:G", [-10.8, 0.07, 3.6], [-13.5, 0.07, 6], tension=0.4)], SEUL, parlant="sarah")
DUO = {"de": [[-12.3, 5, 9.6], [-12.3, 4.7, 8.6]], "vers": [[-12.3, 2.9, 0], [-12.3, 3, 0]], "fov": 48}
duo = [p("kevin", -14, 0, 48, "idle", "gene"), p("ines", -10.6, 0, -42, "bras-croises", "furieux")]
plan("Au bout du fil de Kevin : Inès. Un an qu'elle tirait, sans réponse.", S, DUO, duo, [fil("kevin:D", "ines:D", tension=0.55)], SEUL, pauseApres=0.3)
plan("Euh… salut ?", S, face(duo[0], -14, (6.6, 5.8), 4.6, 3.7, 44),
     duo, [fil("kevin:D", "ines:D", tension=0.55)], SEUL, parlant="kevin", pauseApres=0.5)
# ---------------------------------------------------------------- 6. la fin
plan("Depuis, la ville d'en bas vit avec nous.", J, LARGE, reglages={"habitants": 76, "pas": 2.5, "zone_libre": None, "zone_fils": [26, 60], "humeur": "content"}, flash=True)
BANC = {"de": [[4.5, 4.8, 0.6], [3.4, 4.5, 0.4]], "vers": [[-9.2, 1.7, 0], [-9.2, 1.7, 0]], "fov": 60}
NUIT_DUO = {"habitants": 6, "lampe": [-3, 5.5, 0, 26]}
couple = [p("heros", -9.2, 2.7, 100, "assis-bord", "content"), p("sarah", -9.2, -2.7, 80, "assis-bord", "content")]
fc = lambda **k_: fil("heros:D", "sarah:G", tension=0.8, **k_)
plan("Et chaque soir, avec Sarah, on se dit bonne nuit. Trois petits coups.", N, BANC, couple, [fc(coups=[0.62, 0.7, 0.78])], NUIT_DUO, texteEcran="FIN", pauseApres=1.0,
     sons=coups(0.62, 0.7, 0.78))
# ---------------------------------------------------------------- 7. scène bonus
plan("Enfin… presque.", N, {"de": BANC["de"][1], "vers": BANC["vers"][1], "fov": 60}, [{**couple[0], "expression": "surpris"}, {**couple[1], "expression": "surpris"}],
     [fc()], NUIT_DUO, texteEcran="FIN", texteChute=True, sons=[{"son": "whoosh", "a": 0.3, "volume": 0.5}])
CIEL = lambda x, z: [[x, 90, z]]
f = p("facteur", -13, 1, 48, "regarde-poignet", "surpris", reaction={"a": 0.66, "anim": "regarde-haut", "expression": "choque"})
plan("Ce matin, le facteur a reçu son fil.", J, face(f, 8, (7.6, 6.6), 4.6, 3.7, 46), [f], [fil("facteur:D", *CIEL(-12.4, 0.4), tension=1)], SEUL, flash=True)
f = p("facteur", -13, 1, 48, "regarde-haut", "choque")
plan("Il monte. Tout droit. Vers le ciel.", J, {"de": [[-7.5, 3, 7], [-8.6, 2.2, 5.6]], "vers": [[-12.8, 5, 0.8], [-12.2, 26, 0.2]], "fov": [56, 66]},
     [f], [fil("facteur:D", *CIEL(-12.4, 0.4), tension=1)], {"nuages_haut": True, "habitants": 16})
plan("À ton avis, qui est au bout ?", J, {"de": [[-9.2, 12.5, 5.6], [-9.6, 11.4, 4.8]], "vers": [[-12.8, 4.2, 0.8], [-12.8, 4.4, 0.8]], "fov": 50},
     [f], [fil("facteur:D", *CIEL(-12.4, 0.4), tension=1, coups=[0.56, 0.68, 0.8])], {"nuages_haut": True, "habitants": 20}, pauseApres=0.8, sons=coups(0.56, 0.68, 0.8, v=1))

n = lambda t: next(i for i, q in enumerate(plans, 1) if q["texte"].startswith(t))
nuit1, nuit1b, soir, fin = n("Mais ce soir-là"), n("Il y a quelqu'un"), n("Et puis un soir"), n("Et chaque soir")
script = {
    "titre": "Dans cette ville, un fil rouge te relie à ton grand amour. Le mien descend dans le vide 😳",
    "sousTitres": "groupes", "echantillons": 4, "personnages": persos, "plans": plans,
    "ambiances": [{"fichier": f"sons/{s}.wav", "dePlan": a, "aPlan": b, "volume": v, "boucle": True} for s, a, b, v in (
        ("vent", 1, nuit1 - 1, 0.10), ("nuit", nuit1, nuit1b, 0.14), ("vent", nuit1b + 1, soir - 1, 0.08), ("vent", soir, fin - 1, 0.20), ("nuit", fin, fin + 1, 0.14), ("vent", fin + 2, len(plans), 0.12))],
}
(RACINE / "scripts" / "fil-rouge.json").write_text(json.dumps(script, ensure_ascii=False, indent=1))
print(len(plans), "plans,", sum(len(q["texte"]) for q in plans), "caractères")
