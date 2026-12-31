"""Écrit scripts/passant-ep1.json (les 44 plans de l'épisode 1 de « Ma vie dans un jeu »). `python blender/ecrire_passant_ep1.py`
Script validé le 30/12 : scripts/brouillons/serie-mmorpg.md. Les plans d'essai validés par Pierre viennent tels quels de controle/passant/faire_controle.py (E["n"]).
Lumière : le jeu au matin (1 à 4, 8), la cloche au soir (5 à 7), la chambre la nuit (9 à 16), Passant le matin (16 à 26), deux soirs (27, 28), un jour (29 à 36), le dernier soir (37 à 44).
Couleur du héros : 0,6 (16 à 27) -> 0,45 -> 0,3 (27, 28 et suivants) -> 0,4 à la première pièce (36) -> 0,5 (37 à 44).
Coupes : champ "coupes" d'un plan = deuxième image sur la même réplique (voir timeline.vues).
Indices semés : l'ancien Passant (1, 7) est aussi celui à qui le joueur ne répond pas (26) ; jamais dit."""
import copy
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "blender" / "controle" / "passant"))
import faire_controle as F  # noqa: E402
from faire_controle import p, cam, ob, T, H  # noqa: E402

E = {n: q for n, q in zip(F.ORDRE, F.plans)}
persos = copy.deepcopy(F.persos)
JOUEUR = lambda haut, pseudo, peau, cheveux: {**F.persos["kevin"], "peau": peau, "haut": haut, "cheveux": cheveux, "accessoires": [f"heaume-{haut}"], "mot": pseudo}
persos.update({
    "joueur-rouge": JOUEUR("#d8483a", "MaxiBoum", "#8d5a3b", "#1a1a1a"),
    "joueur-violet": JOUEUR("#8a5bd0", "Zouzou77", "#f6d2b8", "#c9a15a"),
    "joueur-orange": JOUEUR("#e58a2c", "TartineDuSoir", "#d9a27c", "#2a1c14"),
    "joueur-rose": JOUEUR("#e06a9c", "PatateDouce", "#eab892", "#a0442b"),
    "potier": T("#d9a27c", "#c0683a", "#3b2a1a", "boucles", "tablier-#e6d3ae", mot="Potier"),
    "marchande": T("#f6d2b8", "#5f9a4a", "#a0442b", "longue", "coiffe-#e8504a", mot="Marchande"),
    "sorciere": {**T("#e6c3a4", "#5c4a86", "#d9d6e0", "longue", "chapeau-sorciere-#9ad14f"), "bas": "#3a2f55", "mot": "Sorcière", "motHaut": 1.7},
})
plans = []


def son(nom, a=0.0, volume=0.6):
    return {"son": nom, "a": a, "volume": volume}


def vers(x, z, debut, fin, anim="marche", y=0):
    return {"vers": [x, y, z], "debut": debut, "fin": fin, "anim": anim}


def coupe(a, camera, personnages=(), objets=(), r=None, **k):
    return {"a": a, "camera": camera, "personnages": list(personnages), "objets": list(objets), "reglagesDecor": r or {}, **k}


def plan(texte, decor, camera, personnages=(), objets=(), r=None, **k):
    q = {"texte": texte, "decor": decor, "cadrage": "large", "mouvement": "avant", "camera": camera, "personnages": list(personnages), "reglagesDecor": r or {}, "flash": False}
    if objets:
        q["objets"] = list(objets)
    plans.append({**q, **k})


def essai(n, **k):
    """Plan d'essai validé, repris tel quel ; k = sons, pauses et petites corrections."""
    q = {c: v for c, v in copy.deepcopy(E[n]).items() if c != "n"}
    plans.append({**q, **k})


SOIR = {"heure": "soir"}
hero = lambda x, z, rot, anim="idle", expr="neutre", c=0.6, **k: p("heros", x, z, rot, anim, expr, couleur=c, **({"opaciteMin": {0.3: 0.58, 0.5: 0.7}[c]} if c in (0.3, 0.5) else {}), **k)
BOND = lambda d, h=1.7: {"bonds": [h, 17, d]}                # un joueur saute raide, sans raison
# ---------------------------------------------------------------- le jeu
essai("1", sons=[son("pas-herbe", 0.05, 0.2)])
essai("2", sons=[son("choc-metal", 0.2, 0.35), son("choc-metal", 0.55, 0.35)])
essai("3", reglagesDecor={"porte": {"de": 0, "a": 1, "u": [0.05, 0.6]}, "lampe": [3.5, 8, -36, 55, "#ffe6c0"]},
      coupes=[coupe(0.34, E["3"]["camera"], [{**E["3"]["personnages"][0], "expression": "endormi"}], r={"porte": {"de": 1, "a": 0, "u": [0.05, 0.4]}, "lampe": [3.5, 8, -36, 55, "#ffe6c0"]})],
      sons=[son("porte-ouvre", 0.04, 0.5), son("porte-ferme", 0.6, 0.6)])
CORB = [ob("corbeau", -2.0, 5.6, 1.0, -60, taille=0.95, bat=0.3, deplacement={"vers": [-8.5, 11.5, 4.0], "debut": 0.12, "fin": 1.0}),
        ob("corbeau", 1.9, 6.6, 0.2, 70, taille=0.9, bat=0.3, deplacement={"vers": [8.5, 13.5, 2.0], "debut": 0.18, "fin": 1.0}),
        ob("corbeau", 0.9, 8.9, -1.2, 25, taille=0.85, bat=0.3, deplacement={"vers": [3.5, 17.0, 3.0], "debut": 0.08, "fin": 0.95})]
essai("4", objets=CORB, sons=[son("whoosh", 0.12, 0.3)])
essai("5", sons=[son("cloche", 0.1, 0.8), son("cloche", 0.55, 0.8)])
plan("Et si tu n'as servi à personne, tu perds un peu de couleur.", "village", cam([-3.6, 5.4, 11.6], [-2.9, 5.1, 10.2], [0.3, 4.2, 0], None, 48),
     [p("potier", 0, 0.4, -10, "idle", "content", couleur={"de": 1.0, "a": 0.7, "u": [0.58, 0.88]}, opaciteMin=0.93, reaction={"a": 0.64, "anim": "regarde-bas", "expression": "gene"}),
      p("meunier", -5.6, -7.4, 90, "marche", "content", deplacement=vers(5.4, -8.6, 0, 1.0), mot="")], r={**SOIR, "cloche": True}, sons=[son("cloche", 0.05, 0.4)])
essai("7", personnages=[p("ancien", 0, 0.4, 6, "balaie", "triste", motOpacite=0, couleur={"de": 0.42, "a": 0.0, "u": [0.05, 0.62]})],
      objets=[ob("balai", 0.75, 0, 1.7, 0, chute={"u": [0.6, 0.76], "angle": -58, "haut": 2.15})], sons=[son("choc-bois", 0.75, 0.7)], pauseApres=0.4)
essai("8", personnages=[p("passante", -3.0, -0.4, 62, "marche", "content", deplacement=vers(3.2, 1.7, 0, 1.0))], sons=[son("pas-beton", 0.1, 0.35), son("pas-beton", 0.55, 0.35)])
# ---------------------------------------------------------------- la chambre
essai("9", sons=[son("clic", 0.3, 0.3), son("clic", 0.45, 0.3), son("clic", 0.55, 0.3)], flash=False)
essai("10", sons=[son("clic", 0.2, 0.25), son("clic", 0.6, 0.25)])
essai("11", sons=[son("tictac-lent", 0.0, 0.4)])
q12 = {c: v for c, v in copy.deepcopy(E["12"]).items() if c not in ("n", "texte", "decor", "cadrage", "mouvement", "flash")}
plan(E["12"]["texte"], "chambre-joueur", cam([1.9, 4.75, -5.0], [1.5, 4.75, -4.9], [-0.15, 3.35, -0.4], None, 62),
     [p("heros-chambre", 0, -1.0, 180, "menton", "endormi", reaction={"a": 0.45, "anim": "assis-droit", "expression": "surpris"})], r={"ecran": "option", "recul": 0.9},
     coupes=[{"a": 0.42, **q12}], sons=[son("clic", 0.08, 0.3), son("vrai", 0.44, 0.45)])
essai("13", pauseApres=0.9, sons=[son("bong", 0.1, 0.4)])
q14 = {c: v for c, v in copy.deepcopy(E["14"]).items() if c not in ("n", "texte", "decor", "cadrage", "mouvement", "flash")}
q14["personnages"] = [p("heros-chambre", 0, -3.4, 0, "aspire", "terrifie", y=4.3, rotationFixe=True, deplacement=vers(0.0, -10.4, 0.12, 1.0, "aspire", 4.7))]
plan(E["14"]["texte"], "chambre-joueur", cam([2.9, 5.6, 0.9], [2.6, 5.3, 0.3], [0.6, 3.75, -4.6], None, 56), [p("heros-chambre", 0, -1.9, 180, "clic", "malicieux")], r={"ecran": "seule", "lampe": [2.8, 4.2, -4.8, 5, "#ffe3b8"]},
     coupes=[{"a": 0.6, **q14}], sons=[son("clic", 0.52, 0.9), son("whoosh", 0.62, 0.8)], pauseApres=1.1)
essai("15", sons=[son("grince", 0.05, 0.3), son("roulement", 0.1, 0.2)], pauseApres=0.3)
q16 = {c: v for c, v in copy.deepcopy(E["16b"]).items() if c not in ("n", "texte", "cadrage", "mouvement", "flash")}
essai("16a", coupes=[{"a": 0.5, **q16}], pauseApres=0.8, sons=[son("whoosh", 0.25, 0.4), son("pop", 0.5, 0.5)])
# ---------------------------------------------------------------- Passant
plan("J'ai cherché mon épée, mon armure, mon or. Rien.", "village", cam([0.8, 4.4, 10.6], [0.6, 4.3, 9.4], [0, 3.35, 0], None, 46),
     [hero(0, 0, 0, "regarde-bas", "confus", mot="", reaction={"a": 0.76, "anim": "haussement", "expression": "gene"})], sons=[son("tissu", 0.12, 0.5), son("tissu", 0.4, 0.5), son("faux", 0.8, 0.25)])
plan("J'ai levé les yeux pour lire mon métier. J'espérais « Chevalier ».", "village", cam([1.4, 9.2, 5.6], [1.0, 9.3, 5.0], [0, 4.4, 0], None, 46), [hero(0, 0, 12, "regarde-haut", "content", mot="")])
essai("19", pauseApres=1.0, sons=[son("bong", 0.5, 0.4)])
plan("Le type que tu bouscules sans t'excuser.", "village", cam([0.8, 5.3, 16.8], [0.6, 5.0, 15.6], [-0.2, 3.9, 0], [1.1, 3.7, 0], 50),
     [hero(-0.9, 0.2, -48, "idle", "neutre", reaction={"a": 0.4, "anim": "trebuche", "expression": "surpris"}), p("joueur-rouge", -9.0, 1.9, 90, "court", "fier", motHaut=1.35, deplacement=vers(9.5, 2.3, 0.05, 0.85, "court"))],
     sons=[son("pas-beton", 0.12, 0.4), son("choc-sourd", 0.4, 0.7)])
essai("21", objets=[ob("poule-regarde", 1.75, 0, 1.9, 0, taille=1.05, tourne={"de": -72, "a": -150, "u": [0.5, 0.62]}), ob("poule", -2.3, 0, 1.2, 40, taille=1.0, couleur="#d98a45")], pauseApres=0.3)
# ---------------------------------------------------------------- servir à quelqu'un
plan("J'ai voulu aider un joueur.", "village", cam([-1.2, 5.0, 12.6], [-1.0, 4.9, 11.4], [0.3, 4.1, 0], None, 48),
     [hero(-0.95, 1.6, 10, "salut", "content"), p("kevin", 2.0, -2.2, -20, "idle", "malicieux", **BOND(5))])
plan("Les joueurs, tu les reconnais. Ils sautent. Sans raison.", "village", cam([0, 5.8, 17.4], [0, 5.7, 16.2], [0, 5.2, 0], None, 50),
     [p("kevin", 0.1, 1.6, 0, "idle", "malicieux", **BOND(0)), p("joueur-violet", -3.0, -1.2, 14, "idle", "content", **BOND(6)), p("joueur-rouge", 3.1, -1.4, -14, "idle", "rire", **BOND(11))],
     sons=[son("boing", 0.46, 0.3), son("boing", 0.61, 0.3), son("boing", 0.76, 0.3)])
plan("Bonjour ! Pour la grotte, il faut…", "village", cam([1.9, 5.5, 9.6], [1.7, 5.4, 8.9], [-0.9, 4.3, 0], None, 48), [hero(-2.0, -0.3, 30, "salut", "content", reaction={"a": 0.4, "anim": "idle"}), p("kevin", 1.35, 2.0, 215, "idle", "neutre", mot="")], parlant="heros")
essai("25", personnages=[hero(-2.5, -0.3, 40, "tend", "surpris", reaction={"a": 0.6, "expression": "triste"}), p("kevin", 1.7, 0.4, -4, "idle", "malicieux", tient="epee-main", deplacement=vers(7.2, 3.6, 0.6, 1.1, "idle"), **BOND(3, 1.4))],
      parlant="kevin", sons=[son("boing", 0.03, 0.3), son("boing", 0.31, 0.3), son("boing", 0.62, 0.3)])
plan("Il a passé mon dialogue. Pendant six ans, j'ai fait pareil.", "village", cam([0.2, 4.9, 8.6], [0.1, 4.85, 7.6], [0, 4.0, 0], None, 44), [hero(0, 0, 6, "idle", "confus", reaction={"a": 0.6, "expression": "gene"})],
     coupes=[coupe(0.43, cam([0.2, 5.6, 16.4], [0.1, 5.4, 15.2], [0, 4.4, 0], None, 50),
                   [p("ancien", -1.9, 0.0, 30, "tend", "triste", couleur=0.6, motOpacite=0.05), p("chevalier", -4.4, 2.0, 80, "idle", "fier", deplacement=vers(6.0, 3.0, 0, 1.0, "idle"), **BOND(4))])])
plan("Deux soirs. Deux coups de cloche.", "village", cam([-0.6, 4.7, 11.4], [-0.5, 4.6, 10.6], [0.4, 4.6, 0], None, 50), [hero(0, 0, -4, "idle", "peur", {"de": 0.6, "a": 0.45, "u": [0.25, 0.75]})], r={**SOIR, "cloche": True},
     coupes=[coupe(0.45, cam([1.5, 5.0, 8.4], [1.3, 5.0, 7.4], [0.1, 4.3, 0], None, 46), [hero(0, 0, 10, "idle", "gene", {"de": 0.45, "a": 0.3, "u": [0.2, 0.75]})], r={**SOIR, "cloche": True})],
     pauseApres=0.6, sons=[son("cloche", 0.03, 0.7), son("cloche", 0.46, 0.8)])
essai("28", pauseApres=0.7, sons=[son("vent", 0.0, 0.4)])
# ---------------------------------------------------------------- la plume
JOUR = {"heure": "jour"}
plan("Alors j'ai réfléchi comme un joueur.", "village", cam([-0.8, 4.9, 9.0], [-0.6, 4.8, 8.0], [0, 4.05, 0], None, 46), [hero(0, 0, -6, "reflechit", "determine", 0.3)], r=JOUR)
plan("Dans ce jeu, pour finir une potion, il manque toujours une plume.", "village", cam([0.0, 5.6, 13.6], [0.0, 5.3, 12.4], [0, 4.7, 0], [0, 4.6, 0], 50), (), [ob("recette", 0, 6.0, 0)], r={**JOUR, "etal": None, "lampe": [-2.5, 9, 6, 14, "#fff0d0"]},
     sons=[son("bip", 0.35, 0.3), son("erreur", 0.72, 0.4)])
POULES = [(5.4, -0.6), (7.1, -1.2), (4.1, -2.6), (5.9, -3.2), (7.7, -3.6), (4.6, -5.0), (6.4, -5.6), (8.3, -6.0), (3.9, -7.4), (5.6, -8.0), (7.3, -8.2), (4.8, -10.2)]
TEINTES = ["#ffffff", "#d98a45", "#fbf1dc"]
plan("Et derrière le moulin, il y avait un poulailler.", "village-champ", cam([5.6, 5.6, 8.6], [5.7, 4.6, 6.4], [5.9, 2.4, -5], None, 50), (),
     [ob("poule", x, 0, z, 0, couleur=TEINTES[i % 3], taille=1.1, tourne={"de": 150 + (i * 67) % 90, "a": 360 - 2 * (x - 5.7), "u": [0.68, 0.74]}) for i, (x, z) in enumerate(POULES)],
     r={**JOUR, "mot": False}, pauseApres=0.8, sons=[son("faux", 0.72, 0.35)])
MEUTE = [(3.1, 0.2), (8.0, 0.0), (2.6, -2.0), (8.6, -2.2), (4.2, -2.6), (7.0, -2.8), (5.6, -3.4), (3.0, -4.6), (8.2, -4.8), (4.7, -5.4), (6.6, -5.6), (5.6, -7.6)]   # en V autour de lui : on les voit de chaque côté
NET = {"opaciteMin": 0.85}                                      # plan 32 : le décor chargé (poules, champ) mangeait le héros
plan("J'ai ramassé les plumes. Les poules m'ont ramassé, moi.", "village-champ", cam([7.0, 5.2, 5.6], [6.8, 4.9, 4.6], [5.5, 2.3, -5], None, 48), [hero(5.4, -4.4, 20, "agenouille", "content", 0.3, tient="plume") | NET],
     [ob("plume", 7.0, 0.25, -2.6, 20, taille=0.9), ob("plume", 4.3, 0.25, -2.4, -40, taille=0.9), ob("poule", 7.9, 0, -8.6, -30, taille=1.1), ob("poule", 4.0, 0, -9.4, 25, taille=1.1, couleur="#d98a45")], r={**JOUR, "mot": False},
     coupes=[coupe(0.45, cam([5.6, 7.6, 7.4], [5.6, 7.8, 17.8], [5.6, 2.9, -5], [5.6, 2.9, 4], 52), [hero(5.4, -5.2, 0, "court", "terrifie", 0.3, tient="plume", deplacement=vers(5.4, 6.6, 0, 1.0, "court")) | NET],
                   [ob("poule", x, 0, z - 8.6, 0, couleur=TEINTES[i % 3], taille=1.2, deplacement={"vers": [x, 0, z + 3.9], "debut": 0, "fin": 1.0, "sautille": 0.45}) for i, (x, z) in enumerate(MEUTE)], r={**JOUR, "mot": False})],
     sons=[son("tissu", 0.1, 0.4), son("pas-herbe", 0.5, 0.5), son("pas-herbe", 0.7, 0.5)])
PLUMES = {**JOUR, "etal": "plumes", "lampe": [[4.6, 4.3, 0.2, 9, "#ffe3b8"], [5.0, 4.9, -2.2, 9, "#fff0d6"]]}
plan("J'ai trouvé un étal vide, devant le puits. Et j'ai attendu.", "village", cam([1.6, 5.8, 11.8], [2.0, 5.6, 10.6], [4.6, 4.2, -3.4], None, 50), [{**hero(6.1, -4.5, -18, "idle", "neutre", 0.3), "opaciteMin": 0.66}], r=PLUMES, pauseApres=0.3, sons=[son("tictac-lent", 0.64, 0.4)])
plan("Une plume ! Il me manque une plume !", "village", cam([6.9, 5.6, 9.6], [6.7, 5.4, 8.6], [3.6, 4.2, 0.6], None, 46), [p("kevin", 3.4, 1.0, 34, "bras-leves", "surpris")], r=PLUMES, parlant="kevin", emotion=0.7)
essai("35", personnages=[{**hero(6.1, -4.5, -18, "tend", "content", 0.3), "opaciteMin": 0.66}, p("kevin", 2.1, 1.2, 118, "tend", "content")], reglagesDecor=PLUMES, camera=cam([2.7, 5.2, 14.6], [2.8, 5.1, 13.4], [4.0, 4.2, -3], None, 50), parlant="heros", pauseApres=0.3)
plan("Ma première pièce.", "village", cam([0.9, 4.9, 9.4], [0.6, 4.6, 7.8], [0.0, 3.75, 0.4], [0, 3.6, 0.6], 44), [hero(0, 0, 0, "tend", "surpris", {"de": 0.3, "a": 0.6, "u": [0.25, 0.75]}, reaction={"a": 0.4, "expression": "content"})],
     [ob("piece", 0, 3.35, 2.35, 0, taille=0.85, tourne={"de": 0, "a": 720, "u": [0.0, 0.8]})], r=JOUR, pauseApres=0.6, sons=[son("pieces", 0.12, 0.6), son("vrai", 0.4, 0.35)])
plan("J'en ai vendu trois. La cloche a sonné. Et je n'ai rien perdu.", "village", cam([3.9, 5.4, 11.4], [4.1, 5.3, 10.0], [5.6, 4.3, -4], None, 50), [hero(6.0, -4.5, -14, "idle", "peur", 0.5, reaction={"a": 0.72, "expression": "rire"})],
     [ob("piece", 4.7, 2.55, -1.8, -18, taille=0.8), ob("piece", 5.55, 2.55, -1.75, -18, taille=0.8), ob("piece", 6.4, 2.55, -1.95, -18, taille=0.8)], r={**SOIR, "cloche": True, "lampe": [4.6, 4.6, 0.6, 12, "#ffe3b8"]},
     sons=[son("pieces", 0.1, 0.5), son("cloche", 0.33, 0.8), son("vrai", 0.8, 0.3)])
# ---------------------------------------------------------------- l'étal
plan("Mais avant, à cet étal, il y avait une marchande de pommes. J'y allais à chaque partie.", "village", cam([1.6, 5.7, 15.4], [2.0, 5.5, 14.0], [4.0, 4.5, -3], None, 50),
     [p("marchande", 6.1, -4.5, -18, "salut", "content"), p("chevalier", 1.5, 1.2, 118, "tend", "content", tient="pomme")],
     [ob("caisse-pommes", 4.6, 2.4, -2.5, -18, taille=0.95), ob("caisse-pommes", 6.4, 2.4, -3.0, -18, taille=0.95)], r={"lampe": [5.0, 4.9, -2.2, 16, "#fff0d6"]}, flash=True)
plan("J'ai demandé à tout le village. Personne ne l'a jamais vue.", "village", cam([0.2, 6.0, 16.6], [0.1, 5.8, 15.4], [0, 4.5, 0], None, 50),
     [p("boulangere", -2.9, -1.6, 22, "haussement", "confus"), p("bucheron", 2.9, -1.6, -22, "haussement", "confus"), hero(0, 1.6, 0, "regarde-derriere", "surpris", 0.5, mot="")], r={**SOIR, "lampe": [0, 7, 8, 14, "#ffd9a0"]}, flash=True)
essai("40", pauseApres=1.0, sons=[son("bong", 0.6, 0.35)])
# ---------------------------------------------------------------- le choix
CHOIX = {**SOIR, "lampe": [0, 6, 8, 26, "#ffd9a0"]}
plan("Le soir, deux personnes sont venues me voir. Moi.", "village", cam([0, 6.2, 19.4], [0, 5.9, 18.0], [0, 4.7, 0], None, 50),
     [hero(0, 1.2, 0, "idle", "surpris", 0.5), p("forgeron", -6.2, -6.0, 60, "marche", "neutre", deplacement=vers(-3.0, -0.4, 0, 0.6)), p("sorciere", 6.2, -6.0, -60, "marche", "neutre", deplacement=vers(3.0, -0.4, 0, 0.6))], r=CHOIX)
plan("Le forgeron veut une pierre bleue. Au fond de la mine. Les joueurs y vont à cinq, en armure.", "village", cam([0.5, 5.0, 12.8], [0.4, 4.9, 11.8], [0, 3.85, 0], None, 46), [p("forgeron", 0, 0, 0, "tend", "neutre", tient="avis-pierre")], r=CHOIX,
     coupes=[coupe(0.58, cam([-1.6, 6.4, 18.4], [-1.2, 6.2, 17.2], [0, 4.6, 0], None, 50),
                   [p("kevin", 0.0, 2.6, 0, "marche", "determine", tient="epee-main"), p("joueur-rouge", -2.7, 0.6, 0, "marche", "determine", mot=""), p("joueur-violet", 2.7, 0.6, 0, "marche", "determine", mot=""),
                    p("joueur-orange", -1.5, -2.2, 0, "marche", "neutre", mot=""), p("joueur-rose", 1.7, -2.2, 0, "marche", "neutre", mot="")], r=CHOIX)], sons=[son("pierre", 0.1, 0.4), son("choc-metal", 0.6, 0.3)])
plan("La sorcière veut une herbe de lune. Au cœur de la forêt. Aucun joueur ne l'a jamais eue.", "village", cam([-0.6, 4.9, 14.4], [-0.5, 4.8, 13.2], [0, 4.25, 0], None, 46), [p("sorciere", 0, 0, 0, "tend", "malicieux", tient="avis-herbe")], r=CHOIX, sons=[son("vent", 0.1, 0.3)])
essai("44", reglagesDecor=CHOIX, camera=cam([0, 6.4, 21.6], [0, 6.3, 20.4], [0, 6.5, 0], None, 50), texteEcran="MINE ou FORÊT ?", texteEcranTaille=105, texteEcranA=0.05, pauseApres=1.2, sons=[son("question", 0.28, 0.3)])

amb = lambda s, a, b, v: {"fichier": f"sons/{s}.wav", "dePlan": a, "aPlan": b, "volume": v, "boucle": True}
script = {"titre": "Réveillé dans mon jeu préféré… en Passant. PARTIE 1", "sousTitres": "groupes", "echantillons": 4, "personnages": persos, "plans": plans,
          "ambiances": [amb("nuit", 9, 15, 0.07), amb("nuit", 37, 44, 0.08)]}
(RACINE / "scripts" / "passant-ep1.json").write_text(json.dumps(script, ensure_ascii=False, indent=1))
# textes identiques au script validé
md = (RACINE / "scripts" / "brouillons" / "serie-mmorpg.md").read_text().split("# SCRIPT DE L'ÉPISODE 1")[1].split("## Publication")[0]
voulu = [re.sub(r"\s*\*\(.*?\)\*", "", re.sub(r"^\d+\. (?:(?:Héros|Kevin) : )?", "", l)).strip() for l in md.splitlines() if re.match(r"\d+\. ", l)]
assert [q["texte"] for q in plans] == voulu, [(a["texte"], b) for a, b in zip(plans, voulu) if a["texte"] != b][:3]
print(len(plans), "plans,", sum(len(q["texte"]) for q in plans), "caractères, textes identiques au script validé")
