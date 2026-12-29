"""Écrit scripts/numero2-ep3.json (tous les plans de l'épisode 3 du « Numéro 2 », « L'échelle »). `python blender/ecrire_numero2_ep3.py`
Script validé le 29/12 : scripts/brouillons/serie-numero-2.md. Repères : en-têtes de decors_mur.py et decors_numero2*.py.
Lumière : l'aveu le soir (4, 5, 9 à 12), le souvenir dans la chambre nue (6 à 8), l'enquête de jour (13 à 40), la nuit (41 à 45).
Numéros : jamais `bras-croises`, poitrines au-dessus de 63 % de la hauteur (sous-titres de 67 à 72 %).
Indices semés : le pouce de Kevin sur la ligne « Mère » (36, 38), jamais dit ; le bébé n'est jamais montré de face (couffin, demi-photo) ;
la personne à qui la mère le confie n'est qu'une silhouette (7) ; Kevin a peur pour lui (31, 32). Le narrateur n'affirme JAMAIS que Kevin est innocent."""
import json
import math
import re
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
persos = json.loads((RACINE / "scripts" / "numero2-ep2.json").read_text())["personnages"]
P = persos
persos.update({
    "mere-jeune": {**P["mere"], "haut": "#e07f6a", "typeHaut": "tshirt", "coiffure": "longue"},
    "heros-petit": {**P["heros"], "haut": "#5fb0ea", "typeHaut": "tshirt", "taille": 0.55},
    "kevin-petit": {**P["kevin"], "taille": 0.58},
    "ombre-grande": {**P["ombre"], "taille": 1.16},
    "convive1": {**P["eleve1"], "numero": 2},
    "convive2": {**P["eleve2"], "taille": 1.0},
})
plans = []


def p(id, x, z, rot, anim="idle", expr="neutre", y=0, **k):
    return {"id": id, "position": [x, y, z], "rotationY": rot, "anim": anim, "expression": expr, **k}


def cam(de, a, vers, vers2=None, fov=50):
    return {"de": [de, a], "vers": [vers, vers2 or vers], "fov": fov}


def son(nom, a=0.0, volume=0.6):
    return {"son": nom, "a": a, "volume": volume}


def ob(type_, x, y, z, rot=0, **k):
    return {"type": type_, "position": [x, y, z], "rotationY": rot, **k}


def vers(x, z, debut, fin, anim="marche", y=0):
    return {"vers": [x, y, z], "debut": debut, "fin": fin, "anim": anim}


def plan(texte, decor, camera, personnages=(), objets=(), r=None, **k):
    q = {"texte": texte, "decor": decor, "cadrage": "large", "mouvement": "avant", "camera": camera, "personnages": list(personnages), "reglagesDecor": r or {}, "flash": False}
    if objets:
        q["objets"] = list(objets)
    if decor.endswith("-nuit"):
        q["halo"] = 0.12                                    # les numéros ne brûlent pas
    plans.append({**q, **k})


# repère du pied de l'échelle du Grand Mur : x de côté (> 0 à droite), z vers la place
A = 0.24


def E(x, y, z):
    ox, oz = 46 * math.sin(A) - 3.6 * math.sin(A), 22 - 46 * math.cos(A) + 3.6 * math.cos(A)
    return [round(ox + x * math.cos(A) - z * math.sin(A), 2), y, round(oz + x * math.sin(A) + z * math.cos(A), 2)]


def pe(id, x, z, rot, *a, **k):
    q = E(x, 0, z)
    return p(id, q[0], q[2], round(rot - math.degrees(A), 1), *a, **k)


def ce(de, a, v, v2=None, fov=50):
    return cam(E(*de), E(*a), E(*v), E(*(v2 or v)), fov)


NUM = {"numeros": True}
# ---------------------------------------------------------------- 1. l'aveu
FILE = [[1.35, 3.0, -16], [-0.9, -1.2, -10]]
plan("Dans cette ville, on naît avec un numéro.", "cantine", cam([-5.4, 7.6, 17.6], [-4.8, 7.2, 16.6], [1.9, 3.1, 0], None, 56), [p("mere-cantine", -2.6, -5.5, -6, "salut", "content")],
     r={**NUM, "service": 2.0, "attables": True, "passants": [{"places": FILE, "numeros": [2, 1, 3, 4, 1], "expr": ["content", "rire"], "anim": ["marche"], "va": [0, 2.6], "graine": 210}]}, sons=[son("cloche", 0.05, 0.25)])
plan("Je suis fils unique. Et j'ai le numéro 2.", "cantine", cam([0.9, 5.3, 11.0], [0.5, 5.0, 9.0], [0.1, 3.9, 1], None, 48), [p("heros", 0, 1.0, 6, "idle", "gene")],
     r={**NUM, "service": 2.0, "attables": True}, sons=[son("bong", 0.55, 0.3)])
plan("Dans huit jours, j'ai seize ans. Sans mon numéro 1, on me chasse de la ville.", "porte-ville", cam([3.2, 2.4, 9.6], [2.6, 2.8, 8.0], [0.2, 4.6, -8], None, 58),
     [p("heros", 0.75, 1.0, 8, "idle", "triste", tient="valise-main")], r={"grille": {"de": 1, "a": 0, "u": [0.55, 0.78], "mode": "chute"}}, texteEcran="J-8", flash=True, sons=[son("choc-metal", 0.76, 0.8)])
SOIR = {"affiches": False, "veilleuse": [-4.5, 6.2, 3.6], "appoint": [[3.4, 7.0, 7.5, 16, "#ffe3b8"]]}
plan("Et hier soir, ma mère a craqué.", "chambre-nuit", cam([0.6, 5.6, 13.4], [0.4, 5.2, 11.6], [0, 3.6, 0], None, 48),
     [p("mere", 1.55, 0.2, -12, "idle", "triste", reaction={"a": 0.45, "anim": "pleure", "expression": "triste"}), p("heros-veste", -1.75, -0.4, 34, "idle", "surpris")], r=SOIR, flash=True)
plan("Il existe.", "chambre-nuit", cam([0.3, 5.2, 7.0], [0.2, 5.1, 5.6], [0, 4.25, 0], None, 42), [p("mere", 0.1, -0.4, -4, "idle", "triste")], r=SOIR, parlant="mere", emotion=0.45, pauseApres=1.0, sons=[son("bong", 0.55, 0.35)])
VIDE = {"appoint": [[-3.4, 6.4, 6.5, 12, "#ffdcae"]]}
plan("J'étais seule. Je n'avais même pas de quoi le nourrir.", "piece-vide-nuit", cam([0.4, 6.0, 15.0], [0.4, 5.0, 12.4], [0.3, 3.3, 0], [0.35, 2.9, 0], 48),
     [p("mere-jeune", -0.9, -0.6, 14, "idle", "triste")], [ob("couffin", 1.6, 0, 0.7, -14, taille=0.95), ob("bol-vide", -1.3, 0, 2.7, 10, taille=1.25)], r=VIDE, voixDe="mere", emotion=0.45, flash=True, sons=[son("vent", 0.05, 0.25)])
plan("Alors elle l'a confié à quelqu'un, bébé.", "rue-nuit", cam([0.0, 5.0, 15.6], [0.0, 4.8, 14.2], [0.15, 3.5, 0], None, 48),
     [p("ombre-grande", 2.75, 0.0, -72, "tend", "neutre"), p("mere-jeune", -2.45, 0.2, 52, "tend", "triste")], [ob("couffin", 0.1, 2.35, 0.9, 0, taille=0.8)], r={"appoint": [[-3.6, 7.0, 5.6, 34, "#ffd9a0"], [1.5, 7.5, -5.0, 22, "#8fb0ff"]]}, sons=[son("vent", 0.1, 0.25)])
plan("Avec une veste tricotée trop grande. Pour qu'elle dure longtemps.", "piece-vide-nuit", cam([0.2, 5.4, 9.8], [0.3, 4.4, 7.6], [0.1, 3.3, 0], [0.3, 2.9, 0], 48),
     [p("mere-jeune", 0, -0.6, 2, "tend", "content", tient="veste")], [ob("couffin", 2.0, 0, 2.0, -20, taille=0.85)], r={"appoint": [[-3.0, 6.4, 6.0, 24, "#ffdcae"]]}, sons=[son("tissu", 0.15, 0.5)], pauseApres=0.3)
plan("J'ai demandé où il était.", "chambre-nuit", cam([-0.7, 5.0, 6.8], [-0.5, 4.95, 5.8], [0, 4.1, 0], None, 44), [p("heros-veste", 0, -0.4, -8, "idle", "surpris")], r=SOIR, flash=True)
plan("Ici. Je le vois tous les jours.", "chambre-nuit", cam([0.9, 5.2, 7.6], [0.7, 5.1, 6.4], [0.2, 4.15, 0], None, 44), [p("mere", 0.4, -0.6, 10, "idle", "triste", regard=-0.6, reaction={"a": 0.45, "expression": "neutre"})], r=SOIR, parlant="mere", emotion=0.45, pauseApres=0.4)
plan("Mais elle a signé un papier. Si elle dit son nom, il perd tout.", "piece-vide-nuit", cam([0.0, 5.0, 6.4], [0.0, 4.95, 5.7], [0, 4.4, 0], None, 46), (), [ob("papier-secret", 0, 4.9, 0, 0), ob("crayon-geant", 1.0, 3.72, 0.25, 0, taille=0.8)],
     r={"appoint": [[-1.6, 6.8, 5.2, 9, "#fff0d8"]]}, sons=[son("stylo", 0.12, 0.6), son("bong", 0.72, 0.35)])
plan("Sous son lit, il y avait deux valises. Une pour moi. Une pour elle.", "chambre-nuit", cam([0.5, 2.2, 13.0], [0.0, 1.9, 11.0], [0, 2.2, 0], [0, 2.0, 0], 50), (),
     [ob("lit-haut", 0, 0, 1.0), ob("valise", -1.25, 0, 3.2, 8, couleur="#3d7cc9", taille=1.12), ob("valise", 1.25, 0, 3.2, -8, couleur="#c96f5e", taille=1.12), ob("etiquette-lui", -1.2, 0.95, 3.72, 8, taille=0.95), ob("etiquette-moi", 1.2, 0.95, 3.72, -8, taille=0.95)],
     r={"affiches": False, "appoint": [[0.6, 3.6, 8.5, 12, "#ffe3b8"]]}, pauseApres=0.4, sons=[son("bois-grince", 0.05, 0.3)])
# ---------------------------------------------------------------- 2. le suspect
TAB = {"barres": {"prof": -1}, "jour": "J-8"}
plan("Elle le voit tous les jours ? Elle travaille où, ta mère ?", "enquete", cam([0.2, 6.8, 11.0], [0.1, 6.5, 9.8], [0, 4.9, -5], None, 52), [p("sarah", 1.65, -2.2, -24, "idle", "confus"), p("heros", -1.75, -2.6, 34, "idle", "confus")], r=TAB, parlant="sarah", flash=True)
plan("À la cantine.", "cantine", cam([0.5, 5.8, 6.6], [0.3, 5.6, 5.4], [0, 4.2, -5], None, 46), [p("mere-cantine", 0, -5.5, 4, "salut", "content")], r={**NUM, "service": 2.0}, pauseApres=0.3)
plan("Et à la cantine, un seul élève a toujours double ration de frites.", "cantine", cam([0.0, 7.6, 16.0], [0.0, 7.0, 13.4], [0, 3.8, 0], [0, 4.0, 0], 50),
     [p("convive1", -2.65, -1.0, 12, "tend", "triste", tient="plateau-haricots"), p("kevin", 0, 0.9, 0, "tend", "neutre", tient="plateau-frites"), p("convive2", 2.65, -1.0, -12, "tend", "triste", tient="plateau-haricots")], r={**NUM, "service": 2.0}, sons=[son("boing", 0.66, 0.3)])
plan("Kevin.", "cantine", cam([0.5, 5.6, 7.0], [0.4, 5.4, 5.6], [0.05, 3.9, 0], None, 44), [p("kevin", 0, 0, 4, "grignote", "fier")], [ob("grande-table", 0, 0, 2.2), ob("plateau-frites", 1.05, 2.1, 2.2, 8, taille=0.85)], r={**NUM, "service": 2.0}, pauseApres=0.6, sons=[son("bong", 0.1, 0.45)])
plan("Celui qui se moque de moi depuis la maternelle.", "classe", cam([0.3, 3.5, 10.4], [0.2, 3.2, 9.2], [0.1, 2.3, 0], None, 50), [p("kevin-petit", 1.15, 0.4, -40, "moque", "rire"), p("heros-petit", -1.15, 0.6, 14, "idle", "triste")], [ob("ballon", 2.2, 0.45, 2.0, couleur="#e74c3c")],
     r={"eleves": False}, texteDecor="École\nmaternelle", flash=True, sons=[son("boing", 0.35, 0.3)])
plan("Oh non.", "enquete", cam([0.3, 5.3, 7.2], [0.25, 5.2, 6.2], [0.05, 4.2, 0], None, 44), [p("sarah", 0.1, -0.8, -6, "idle", "gene")], r=TAB, parlant="sarah", emotion=0.5, pauseApres=0.4, sons=[son("faux", 0.5, 0.3)])
# ---------------------------------------------------------------- 3. les trois plans
plan("Entre frères, quand on se serre dans les bras, les numéros s'allument.", "salon", cam([0.1, 4.8, 10.6], [0.05, 4.6, 9.2], [0, 3.5, 0], None, 48),
     [p("prof", -1.3, 0, 20, "idle", "neutre", reaction={"a": 0.35, "anim": "calin-D", "expression": "rire"}, allume={"de": 0, "a": 1, "u": [0.66, 0.82]}),
      p("petit-2", 1.25, 0.2, -20, "idle", "neutre", taille=0.86, reaction={"a": 0.35, "anim": "calin-G", "expression": "rire"}, allume={"de": 0, "a": 1, "u": [0.66, 0.82]})], sons=[son("vrai", 0.69, 0.5)], flash=True)
plan("Il me fallait donc un câlin de Kevin.", "cour", cam([0.6, 5.0, 12.6], [0.5, 4.9, 11.4], [0.1, 3.7, 0], None, 48), [p("heros", -1.7, 1.2, 38, "haussement", "content"), p("kevin", 1.75, -0.4, 20, "idle", "degout")], r=NUM)
RANG1, RANG2 = [[-4.6, -1.2, 6], [-2.3, -1.2, 3]], [[-3.5, -3.9, 4], [-1.2, -3.9, 2], [1.2, -3.9, -2], [3.5, -3.9, -4]]
CLASSE = {**NUM, "passants": [{"places": RANG1, "numeros": [3, 1], "expr": ["content", "rire"], "graine": 300}, {"places": RANG2, "numeros": [2, 4, 1, 3], "expr": ["content", "neutre", "rire"], "graine": 320}]}
plan("Plan A : la photo de classe. « Serrez-vous ! »", "cour", cam([0.0, 6.0, 15.6], [0.0, 5.8, 14.6], [0, 3.9, -1], None, 48), [p("heros", 0.0, -1.0, 4, "idle", "content", reaction={"a": 0.64, "anim": "calin-D", "expression": "rire"}), p("kevin", 2.35, -1.0, -4, "idle", "neutre", reaction={"a": 0.72, "expression": "peur"})],
     r=CLASSE, texteEcran="PLAN A", flash=True, pauseApres=0.4, sons=[son("clic", 0.88, 0.6)])
plan("Kevin est parti se mettre tout au bout.", "cour", cam([0.6, 5.6, 15.4], [3.9, 5.4, 15.4], [0.8, 3.8, -1], [4.0, 3.7, -1], 48), [p("heros", 0.0, -1.0, 24, "calin-D", "surpris", reaction={"a": 0.5, "expression": "triste"}), p("kevin", 2.35, 0.9, 40, "idle", "gene", deplacement=vers(6.3, -0.6, 0.02, 0.62), reaction={"a": 0.68, "expression": "fier"})],
     r=CLASSE, sons=[son("pas-beton", 0.1, 0.5)])
plan("Plan B : trébucher devant lui. Il m'a regardé tomber.", "rue-jour", cam([0.9, 5.6, 14.6], [0.8, 5.2, 13.4], [0.3, 3.3, 0], None, 50),
     [p("heros", -8.0, 1.4, 90, "court", "content", rotationFixe=True, deplacement=vers(-3.3, 1.4, 0, 0.3, "court"), reaction={"a": 0.3, "anim": "s-etale", "expression": "choque"}), p("kevin", 2.7, 0.0, -38, "idle", "neutre", reaction={"a": 0.6, "expression": "confus"})],
     texteEcran="PLAN B", flash=True, sons=[son("whoosh", 0.28, 0.5), son("choc-sourd", 0.34, 0.6)])
plan("Il restait toujours à un mètre. La longueur exacte de mes bras.", "cour", cam([-0.2, 5.0, 16.4], [-0.2, 4.8, 15.4], [-0.2, 3.7, 0], None, 48), [p("heros", -3.15, 0, 72, "tend", "triste"), p("kevin", 2.75, 0, -40, "mains-hanches", "malicieux")], [ob("metre", 0.35, 4.95, 0.4, 0, taille=0.82)], r=NUM, sons=[son("tic", 0.5, 0.5)])
HT = 5.05                                                   # il est debout sur le 4e barreau
plan("Plan C : par le haut.", "mur", ce((-1.8, 4.6, 18.4), (-1.4, 5.0, 17.0), (-0.3, 6.7, 0), None, 55), [p("heros", 0, 0.85, 0, "mains-hanches", "malicieux", y=HT, sur="echelle"), pe("kevin", -6.4, 3.0, 70, "marche", "neutre", deplacement={"vers": E(1.6, 0, 2.6), "debut": 0, "fin": 1, "anim": "marche"})],
     r={"echelle": {"penche": 0}}, texteEcran="PLAN C", flash=True, pauseApres=0.5)
plan("Sauf que l'échelle a glissé.", "mur", ce((0.4, 7.2, 12.0), (1.6, 6.4, 11.4), (0.3, 7.4, 0), (1.6, 6.6, 0), 54), [p("heros", 0, 0.85, 0, "bras-leves", "malicieux", y=HT, sur="echelle", reaction={"a": 0.36, "anim": "victoire", "expression": "terrifie"})],
     r={"echelle": {"penche": {"de": 0, "a": 0.34, "u": [0.36, 1.0], "mode": "chute"}}}, pauseApres=0.3, sons=[son("grince", 0.3, 0.7), son("whoosh", 0.66, 0.5)])
FIXE = {"echelle": {"penche": 0.34}}
plan("J'ai fermé les yeux.", "mur", ce((3.0, 9.2, 8.6), (3.0, 9.1, 7.6), (2.95, 8.6, 0), None, 46), [p("heros", 0, 0.85, 0, "frissonne", "crispe", y=HT, sur="echelle")], r=FIXE, sons=[son("vent", 0.05, 0.4)])
plan("Et rien.", "mur", ce((3.1, 9.1, 7.2), (3.1, 9.0, 6.6), (3.05, 8.75, 0), None, 46), [p("heros", 0, 0.85, 0, "frissonne", "crispe", y=HT, sur="echelle", reaction={"a": 0.5, "anim": "idle", "expression": "surpris"})], r=FIXE, pauseApres=1.0, sons=[son("tictac-lent", 0.35, 0.4)])
KX, KZ = 4.35, -1.1                                         # Kevin, les mains sur le montant de droite
plan("Kevin tenait l'échelle. À deux mains.", "mur", ce((3.6, 11.4, 13.0), (3.2, 5.4, 15.4), (2.9, 10.4, 0), (2.7, 5.1, 0), 50), [p("heros", 0, 0.85, 0, "idle", "surpris", y=HT, sur="echelle"), pe("kevin", KX, KZ, -62, "tend", "crispe")], r=FIXE, sons=[son("choc-bois", 0.35, 0.6)], pauseApres=0.3)
plan("Il aurait pu me rattraper, moi. Il a rattrapé l'échelle.", "mur", ce((4.6, 4.6, 12.4), (4.3, 4.6, 11.2), (3.0, 5.0, 0), None, 48), [pe("kevin", KX, KZ, -50, "tend", "crispe", reaction={"a": 0.55, "expression": "gene"}), p("heros", 0, 0.85, 0, "idle", "confus", y=HT, sur="echelle")], r=FIXE)
plan("T'es malade ? T'aurais pu te tuer !", "mur", ce((3.7, 4.9, 7.4), (3.65, 4.85, 6.4), (3.75, 4.0, -1.0), None, 46), [pe("kevin", KX, KZ, -28, "tend", "peur")], r=FIXE, parlant="kevin", emotion=0.8, pauseApres=0.3)
SOL = {}
plan("Pour une fois, il ne se moquait pas.", "mur", cam([0.7, 5.1, -4.8], [0.5, 5.0, -5.8], [0, 4.1, -12], None, 44), [p("kevin", 0, -12.0, 6, "idle", "gene")], r=SOL, flash=True, pauseApres=0.3)
plan("Alors je lui ai demandé : « Kevin… t'es mon frère ? »", "mur", cam([0.1, 5.2, -1.2], [0.05, 5.0, -2.6], [0, 3.9, -12], None, 48), [p("heros", -1.95, -12.0, 42, "idle", "gene"), p("kevin", 1.95, -12.0, -30, "idle", "confus", reaction={"a": 0.72, "expression": "surpris"})], r=SOL, pauseApres=1.0, sons=[son("tictac-lent", 0.8, 0.4)])
# ---------------------------------------------------------------- 4. le papier
plan("Attends-moi là.", "mur", cam([0.6, 5.1, -3.8], [0.5, 5.0, -4.6], [0.1, 4.0, -12], None, 46), [p("kevin", 0, -12.0, 4, "idle", "gene", deplacement=vers(7.0, -9.0, 0.56, 1.12, "court"))], r=SOL, parlant="kevin", pauseApres=0.5)
plan("Il est revenu avec son acte de naissance.", "mur", cam([-0.4, 5.0, -0.6], [-0.2, 4.9, -1.8], [0.1, 3.7, -12], None, 50), [p("heros", -2.2, -12.4, 40, "idle", "surpris"), p("kevin", 9.0, -10.0, -20, "tend", "gene", tient="acte-main", deplacement=vers(1.25, -11.2, 0.0, 0.5, "court"))], r=SOL, flash=True, pauseApres=0.5, sons=[son("page", 0.55, 0.6)])
ACTE = ob("acte-pouce", 0, 6.3, -12.0)
CL = {"lampe": [-2.5, 9.0, -4.0, 16, "#fff4e0"]}
plan("« Kevin. Premier enfant. Fils du maire. »", "mur", cam([0.15, 6.0, -4.6], [0.1, 6.05, -5.8], [0.12, 5.8, -12], [0.1, 5.85, -12], 46), (), [ACTE], r=CL, sons=[son("page", 0.02, 0.5)], pauseApres=0.8)
plan("T'es content ? Maintenant, lâche-moi.", "mur", cam([-0.6, 5.1, -3.9], [-0.4, 5.0, -5.0], [0, 4.0, -12], None, 46), [p("kevin", 0, -12.0, -6, "idle", "colere", regard=0.5, reaction={"a": 0.6, "expression": "triste"})], r=SOL, parlant="kevin", emotion=0.5)
plan("C'était signé. Tamponné. Officiel.", "mur", cam([-0.55, 5.4, -8.2], [0.55, 5.2, -8.0], [-0.55, 5.0, -12], [0.5, 4.95, -12], 46), (), [ACTE], r=CL, sons=[son("stylo", 0.12, 0.5), son("coup", 0.4, 0.7), son("coup", 0.72, 0.8)])
SANS = {"barres": {"prof": -1}, "jour": "J-8", "decroche": {"kevin": 0}}
plan("Sarah a décroché sa photo. Il en restait trois.", "enquete", cam([-0.1, 7.9, 13.0], [-0.1, 7.5, 11.8], [0, 6.2, -5], None, 54), [p("sarah", 0.1, 0.9, -4, "tend", "triste", tient="polaroid-kevin-main")], r=SANS, flash=True, sons=[son("page", 0.1, 0.5)])
plan("Et toi, tu l'aurais décrochée ?", "enquete", cam([-0.6, 7.7, 8.2], [-0.7, 7.8, 7.0], [-0.8, 7.5, -6], None, 48), (), [ob("polaroid-kevin", 0.35, 6.0, -1.0, -6, taille=0.9)], r=SANS, pauseApres=1.0, sons=[son("question", 0.55, 0.3)])
# ---------------------------------------------------------------- 5. la photo
plan("Cette nuit-là, on a encore sonné à la porte.", "rue-nuit", cam([-1.7, 6.0, 1.6], [-1.4, 5.6, -0.4], [0.1, 3.4, -13], None, 50), [p("heros-nuit", 0.0, -17.0, 0, "marche", "gene", deplacement=vers(0.0, -12.6, 0.4, 0.85), reaction={"a": 0.86, "expression": "surpris"})],
     [ob("seuil", 0, 0, -13.2, 180), ob("entree", 0, 0, -13.5), ob("paquet", 1.0, 0.02, -10.4, -16, taille=0.95)], r={"appoint": [[0.4, 6.2, -7.6, 16, "#ffd9a0"], [0.0, 5.8, -16.4, 10, "#ffd9a0"]]}, flash=True, sons=[son("sonnerie-courte", 0.35, 0.6)])
LU = {"affiches": False, "appoint": [[-2.5, 6.8, 6.6, 24, "#ffe3b8"]]}
plan("Un deuxième paquet. Dedans, une moitié de photo.", "chambre-nuit", cam([0.4, 5.5, 9.6], [0.2, 5.1, 7.4], [0, 3.7, 0], None, 46), [p("heros-nuit", 0, -0.6, 0, "tend", "surpris", tient="demi-photo-main")], [ob("paquet", 2.7, 0, -1.2, -20)], r=LU, sons=[son("page", 0.5, 0.6)])
PHOTO = ob("demi-photo", 0, 4.75, 0)
plan("Ma mère, toute jeune. Un bébé dans les bras. Un 1 sur la poitrine.", "chambre-nuit", cam([0.0, 4.6, 6.6], [0.05, 4.35, 4.8], [0.05, 4.35, 0], [0.05, 4.2, 0], 46), (), [PHOTO], r=LU, sons=[son("tictac-lent", 0.65, 0.4)])
plan("Son visage était sur l'autre moitié.", "chambre-nuit", cam([0.2, 4.35, 4.6], [1.0, 4.25, 4.0], [0.35, 4.25, 0], [1.05, 4.2, 0], 44), (), [PHOTO], r=LU, pauseApres=0.5, sons=[son("faux", 0.5, 0.25)])
plan("Derrière, une phrase : « Le reste est à la mairie. Viens la nuit. »", "chambre-nuit", cam([0.0, 4.6, 6.4], [0.0, 4.5, 5.3], [0, 4.3, 0], None, 46), (), [ob("demi-verso", 0, 4.75, 0)], r=LU, pauseApres=2.4, noir=[0.67, 0.74], texteEcran="J-7", texteEcranA=0.76, sons=[son("page", 0.03, 0.6), son("bong", 0.75, 0.6)])

# lecture guidée (sous-titres inchangés) : répliques mal entendues à la 1re prise
for deb, lu in {"Plan B": "Plan B. Trébucher devant lui. Il m'a regardé tomber.", "Kevin tenait": "Kevin tenait l'échelle, à deux mains.",
                "Derrière": "Derrière, une phrase. Le reste est à la mairie. Viens, la nuit."}.items():
    next(q for q in plans if q["texte"].startswith(deb))["prononciation"] = lu

amb = lambda s, a, b, v: {"fichier": f"sons/{s}.wav", "dePlan": a, "aPlan": b, "volume": v, "boucle": True}
n = lambda t: next(i for i, q in enumerate(plans, 1) if q["texte"].startswith(t))
script = {"titre": "Et si mon numéro 1, c'était celui qui se moque de moi ? PARTIE 3", "sousTitres": "groupes", "echantillons": 4, "personnages": persos, "plans": plans,
          "ambiances": [amb("nuit", n("Et hier soir"), n("Sous son lit"), 0.08), amb("nuit", n("Cette nuit-là"), n("Son visage"), 0.10)]}
(RACINE / "scripts" / "numero2-ep3.json").write_text(json.dumps(script, ensure_ascii=False, indent=1))
# textes identiques au script validé
md = (RACINE / "scripts" / "brouillons" / "serie-numero-2.md").read_text().split("# SCRIPT DE L'ÉPISODE 3")[1].split("## Publication")[0]
voulu = [re.sub(r"\s*\*\(.*?\)\*", "", re.sub(r"^\d+\. (?:(?:Sarah|Kevin|Mère) : )?", "", l)).strip() for l in md.splitlines() if re.match(r"\d+\. ", l)]
assert [q["texte"] for q in plans] == voulu, [(a["texte"], b) for a, b in zip(plans, voulu) if a["texte"] != b][:3]
print(len(plans), "plans,", sum(len(q["texte"]) for q in plans), "caractères, textes identiques au script validé")
