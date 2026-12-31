"""Écrit scripts/passant-ep2.json (les 39 plans de l'épisode 2 de « Ma vie dans un jeu », version A) et scripts/passant-ep2-b.json (les 2 plans propres à la version B : 4 et 39).
  python blender/ecrire_passant_ep2.py
Script validé le 30/12 : scripts/brouillons/serie-mmorpg.md. Les plans d'essai validés le 31/12 viennent tels quels de controle/mine/faire_controle.py (E["n"]).
Version B : seulement ces deux plans à lire et à rendre, puis à monter à la place des plans 4 et 39 (sans refaire les 37 autres).
Lumière : la mine en bleu (1 à 3, 9 à 30), le matin dehors (4 à 8), la forge le soir (31 à 38), le village le soir (39).
Couleur du héros : 0,5 -> 0,65 quand l'épée vient (27) ; il garde 0,65 jusqu'à la fin.
Tons de voix (`ton`, voir TONS) : tendu, joie, emu (narrateur), emu (héros), surexcite (Kevin), trouble (forgeron) ; sans `ton` = voix habituelle.
Coupes : champ "coupes" d'un plan = deuxième image sur la même réplique (voir timeline.vues). Leurs instants sont CALÉS sur la voix du 31/12 (branches voix/passant-ep2 et voix/passant-ep2-b) : à revoir si une réplique est relue."""
import copy
import importlib.util
import json
import re
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
_s = importlib.util.spec_from_file_location("controle_mine", RACINE / "blender" / "controle" / "mine" / "faire_controle.py")
M = importlib.util.module_from_spec(_s)
_s.loader.exec_module(M)
p, cam, ob, T, H = M.p, M.cam, M.ob, M.F.T, M.H

E = {n: q for n, q in zip(M.ORDRE, M.plans)}
persos = copy.deepcopy(M.persos)
persos["apprenti"] = T("#f6d2b8", "#7fa6c9", "#c9772c", "bol", "tablier-#d08a4c", taille=0.72, mot="Apprenti")
# le ton de chaque réplique ; les numéros absents = voix habituelle
TONS = {**{n: "tendu" for n in (10, 14, 19, 25, 26, 28)}, **{n: "joie" for n in (20, 30)}, **{n: "emu" for n in (23, 24, 27, 35, 36, 38)}, 16: "surexcite", 37: "trouble"}
plans = []


def son(nom, a=0.0, volume=0.6):
    return {"son": nom, "a": a, "volume": volume}


def vers(x, z, debut, fin, anim="marche", y=0):
    return {"vers": [x, y, z], "debut": debut, "fin": fin, "anim": anim}


def coupe(a, camera, personnages=(), objets=(), r=None, **k):
    return {"a": a, "camera": camera, "personnages": list(personnages), "objets": list(objets), "reglagesDecor": r or {}, **k}


def plan(texte, decor, camera, personnages=(), objets=(), r=None, **k):
    q = {"texte": texte, "decor": decor, "cadrage": "large", "mouvement": "avant", "camera": camera, "personnages": list(personnages), "reglagesDecor": r or {}, "flash": False, "halo": 0.3}
    if objets:
        q["objets"] = list(objets)
    plans.append({**q, **k})


def essai(n, **k):
    """Plan d'essai validé, repris tel quel ; k = texte complet, sons, pauses et mouvement."""
    q = {c: v for c, v in copy.deepcopy(E[n]).items() if c != "n"}
    plans.append({**q, **k})


def vue(n, a, **k):
    """Plan d'essai validé utilisé comme deuxième image d'une réplique."""
    q = {c: v for c, v in copy.deepcopy(E[n]).items() if c not in ("n", "texte", "cadrage", "mouvement", "flash", "halo")}
    return {"a": a, "objets": [], **q, **k}


H2 = lambda *a, **k: H(*a, **{"couleur": 0.65, **k})          # après l'épée
BOND = lambda d, h=1.7: {"bonds": [h, 17, d]}                # un joueur saute raide, sans raison
SALLE = "mine-salle"
TERRE = {"pose": "terre", "yeux": 0}
COUCHE = {"geant": TERRE, "lampe": [2, 20, 16, 160, "#ffe6c8"]}
# ---------------------------------------------------------------- le départ
essai("1", sons=[son("vent", 0.0, 0.35), son("bois-grince", 0.35, 0.3)])
plan("Ton métier est écrit au-dessus de ta tête. Moi, c'est « Passant ».", "mine-gouffre", cam([0.5, 5.2, 9.6], [0.2, 5.7, 7.2], [0, 4.6, 0], [0, 4.4, 0], 46),
     [H(0, 0, 0, "regarde-haut", "neutre", tient="lanterne-mine", reaction={"a": 0.65, "anim": "idle", "expression": "gene"})], r={"lampe": [2, 7, 8, 90, "#ffe0b0"]}, sons=[son("bong", 0.78, 0.3)])
plan("Zéro pouvoir. Et on voit à travers moi.", "mine-gouffre", cam([2.8, 4.9, 11.6], [3.0, 4.8, 10.6], [3.6, 3.9, 0], None, 46), [H(3.6, 0, 0, "tend", "determine", mot="", reaction={"a": 0.34, "anim": "idle", "expression": "gene"}, opaciteMin=0.78)],
     [ob("chauve-souris", -1.6, 2.9, -2.6, 0, taille=1.15, bat=0.3, deplacement={"vers": [9.5, 3.5, -2.6], "debut": 0.36, "fin": 1.0, "droit": True})], r={"lampe": [[4.5, 5.5, 9, 150, "#ffe0b0"], [3.6, 3.6, -5, 60, "#7fb4ff"]]}, sons=[son("faux", 0.24, 0.3), son("whoosh", 0.55, 0.25)])
essai("4", personnages=[H(-0.6, 9.0, 180, "marche", "gene", deplacement=vers(-0.6, 5.5, 0, 0.7))], sons=[son("pas-herbe", 0.05, 0.4), son("pas-herbe", 0.4, 0.4)])
plan("Une pierre bleue. Une seule. Et ne meurs pas, ça fait désordre.", "village", cam([-3.4, 5.3, 6.6], [-3.8, 5.2, 5.4], [-6.2, 4.3, -8], None, 48),
     [p("forgeron", -7.2, -7.2, 38, "tend", "neutre", tient="avis-pierre", reaction={"a": 0.55, "expression": "gene"}), H(-3.0, -4.2, 222, "idle", "gene", mot="")], parlant="forgeron", sons=[son("choc-metal", 0.0, 0.25)])
essai("6")
MORT = cam([1.6, 5.6, 17.2], [1.6, 5.5, 16.6], [1.6, 3.4, 2], None, 50)
plan("Un joueur qui meurt recommence. Moi, je préfère ne pas essayer.", "mine-entree", MORT, [p("chevalier", 1.2, -0.6, 14, "s-etale", "ko")],
     coupes=[coupe(0.21, MORT, [p("chevalier", 1.2, 3.2, 10, "idle", "fier", **BOND(0))]), coupe(0.5, cam([-1.0, 4.7, 11.8], [-0.8, 4.6, 10.8], [0.2, 4.0, 1], None, 46), [H(0, 2.0, -6, "haussement", "gene")])],
     sons=[son("choc-metal", 0.02, 0.5), son("pop", 0.21, 0.5), son("boing", 0.24, 0.25)])
essai("8", sons=[son("tissu", 0.45, 0.4)])
# ---------------------------------------------------------------- la descente
essai("9", personnages=[H(-0.9, 6.0, 190, "marche", "surpris", tient="lanterne-mine", deplacement=vers(-0.9, 3.6, 0, 0.45))], reglagesDecor={"chauves": {"de": 0.0, "a": 0.4, "u": [0.35, 1.0]}, "lampe": [[0.4, 3.6, 2.4, 60, "#ffb45e"], [2.5, 7, 10, 60, "#ffe0b8"]]},
      sons=[son("pas-bois", 0.05, 0.4), son("whoosh", 0.5, 0.35), son("whoosh", 0.75, 0.5)])
plan("Trois. Deux. Un. J'ai soufflé ma lanterne.", "mine-couloir", cam([0.7, 4.9, 12.0], [0.5, 4.7, 10.2], [0, 4.1, 0], None, 50), [H(0, 3.4, 0, "idle", "peur", tient="lanterne-mine", mot="", opaciteMin=0.95)],
     r={"chauves": {"de": 0.2, "a": 0.36, "u": [0, 1]}, "lampe": [[1.2, 3.4, 6.2, 30, "#ffb45e"], [1.5, 6, 10, 50, "#ffe0b8"]]},
     coupes=[vue("10", 0.56, reglagesDecor={"noir": True, "chauves": {"de": 0.36, "a": 0.72, "u": [0.2, 1.0]}, "lampe": [1.5, 5, 9, 30, "#9fb6ff"]})],
     sons=[son("tic", 0.02, 0.5), son("tic", 0.15, 0.5), son("tic", 0.26, 0.5), son("whoosh", 0.56, 0.4), son("whoosh", 0.78, 0.6)], pauseApres=0.8)
essai("11", refaire=1, texte="Deuxième couloir : les flèches. La dalle de gauche est piégée. J'y suis mort quatre fois.",
      coupes=[coupe(0.69, cam([-1.6, 7.0, 9.6], [-1.8, 6.4, 8.2], [-2.4, 0.9, 1.4], None, 48), (), [ob("casque-bleu", x, 0.42, z, a, taille=0.86) for x, z, a in ((-3.6, 2.7, -20), (-1.3, 2.6, 25), (-3.5, 0.3, 40), (-1.4, 0.2, -50))],
                    r={"genre": "dalles", "lampe": [-1, 6, 8, 50, "#ffe6c8"]})], sons=[son("pierre", 0.4, 0.3), son("choc-metal", 0.71, 0.35)])
plan("J'ai sauté à droite.", "mine-couloir", cam([4.4, 8.2, 13.4], [4.4, 8.0, 12.9], [0.8, 2.6, 2.4], None, 50), [H(-0.8, 3.4, 20, "bras-leves", "determine", y=0.9, mot="", rotationFixe=True, deplacement=vers(2.4, 1.2, 0.0, 1.0, "bras-leves", 1.5))], r={"genre": "dalles", "lampe": [3, 4, 8, 40, "#ffe6c8"]},
     coupes=[vue("12", 0.4)], sons=[son("whoosh", 0.05, 0.4), son("clic", 0.42, 0.9)], pauseApres=1.0)
FLECHES = {"genre": "dalles", "fleches": {"devant": -6.0}, "lampe": [[1.5, 6, 9, 60, "#ffe6c8"], [1.0, 6, -1, 40, "#ffe6c8"]]}
plan("Il y avait eu une mise à jour.", "mine-couloir", cam([0.5, 4.8, 9.6], [0.6, 4.4, 11.6], [-0.2, 3.9, -7], [0, 3.8, -2], 38), [H(-0.2, -5.6, 0, "court", "terrifie", y=0.42, tient="fromage", deplacement=vers(-0.2, -1.0, 0, 1.0, "court", 0.42))], r=FLECHES,
     coupes=[vue("13", 0.5, personnages=[H(-0.2, 0.4, 0, "court", "terrifie", y=0.42, tient="fromage-fleche", deplacement=vers(-0.2, 3.6, 0, 1.0, "court", 0.42))], reglagesDecor={"genre": "dalles", "fleches": {"devant": -1.0}, "lampe": [1.5, 6, 9, 60, "#ffe6c8"]}, camera=cam([0.6, 4.4, 10.2], [0.5, 4.3, 14.0], [0, 3.8, -2.2], [0, 3.8, 1.4], 50))],
     sons=[son("whoosh", 0.05, 0.4), son("whoosh", 0.25, 0.4), son("choc-bois", 0.5, 0.7), son("whoosh", 0.7, 0.4)], pauseApres=0.6)
# ---------------------------------------------------------------- le Géant
G14 = E["14"]["reglagesDecor"]["geant"]
essai("14", personnages=[H(3.4, 22.6, 190, "accroupi", "peur", mot="")], reglagesDecor={"geant": {**G14, "pose": {"de": "debout", "a": "menace", "u": [0.1, 0.85], "souple": True}}, "lampe": E["14"]["reglagesDecor"]["lampe"]},
      coupes=[coupe(0.51, cam([3.0, 9.0, 32.5], [2.8, 8.4, 31.0], [-0.6, 7.6, 0], None, 58), [p("chevalier", -3.4, 12.0, 40, "s-etale", "ko", mot="")], [ob("eboulis", 4.6, 0, 8.4, 0, visible=[0.33, 1.1])],
                    r={"geant": {"pose": {"de": "menace", "a": "frappe", "u": [0.0, 0.34], "souple": "chute"}, "pos": [-1.5, -8.6], "rot": 0}, "lampe": [2, 9, 26, 90, "#ffd9b0"]}, mouvement="choc")],
      sons=[son("grogne", 0.05, 0.14), son("choc-sourd", 0.68, 1.0), son("pierre", 0.71, 0.6)], pauseApres=0.4)
CACHE = [ob("rocher", 3.0, 0, 19.2, 0)]
plan("Moi, je ne peux pas le battre. Mais je sais qui vient tous les jours à cette heure-ci.", SALLE, cam([1.2, 6.6, 11.4], [1.5, 6.3, 12.4], [3.2, 4.3, 22], None, 46), [H(3.3, 22.6, 190, "idle", "peur", reaction={"a": 0.4, "anim": "regarde-poignet", "expression": "malicieux"})], CACHE,
     r={"lampe": [[1, 9, 15, 230, "#ffe6c8"]]}, sons=[son("tictac", 0.5, 0.35)])
EQUIPE = lambda z, f=1: [p("kevin", 0.2, z, 180, "bras-leves", "rire", tient="epee-main", **BOND(0, 1.2)), p("joueur-rouge", 3.6, z + 3.4, 188, "idle", "content", mot="", **BOND(5)), p("joueur-violet", -3.4, z + 3.2, 172, "idle", "content", mot="", **BOND(9)),
                         p("joueur-orange", 1.9, z + 6.6, 184, "idle", "content", mot="", **BOND(13)), p("joueur-rose", -1.8, z + 6.4, 176, "idle", "content", mot="", **BOND(3))]
plan("On le tape, on prend l'or, on danse !", SALLE, cam([-1.2, 7.8, 9.4], [-0.9, 7.6, 10.6], [0.1, 4.7, 24], None, 50), EQUIPE(22.4), r={"lampe": [[0, 9, 13, 110, "#ffe6c8"]]}, parlant="kevin",
     sons=[son("choc-metal", 0.02, 0.5), son("boing", 0.25, 0.25), son("boing", 0.6, 0.25)])
D17 = E["17"]["personnages"]
essai("17", texte="En deux minutes, le Géant était par terre. Ils ont dansé sur lui. Ils sont partis.", camera=cam([7, 9.0, 32.0], [6.4, 8.6, 30.6], [0, 15.0, -2], [0, 8.4, 0], 68), objets=[], mouvement="avant",
      personnages=[p("kevin", 1.4, 15.5, 184, "lance", "determine", tient="epee-main", mot=""), p("joueur-rouge", -5.4, 13.0, 160, "victoire", "content", mot=""), p("joueur-violet", 6.2, 14.8, 205, "victoire", "content", mot="")],
      reglagesDecor={"geant": {"pose": {"de": "debout", "a": "terre", "u": [0.12, 0.8]}, "yeux": {"de": 1, "a": 0, "u": [0.1, 0.5]}, "humeur": 0.4, "epee": False}, "lampe": [2, 14, 24, 160, "#ffe6c8"]},
      coupes=[vue("17", 0.51, camera=cam([7.3, 17.9, 32.6], [6.8, 17.2, 31.2], [0, 7.2, 2], None, 53)), coupe(0.79, cam([3.4, 6.2, 17.4], [3.2, 6.0, 18.6], [0, 4.6, 34], None, 48), [p(i, x, z, 0, "court", "content", mot="", deplacement=vers(x * 0.4, z + 12, 0, 1.0, "court")) for i, x, z in (("kevin", 0.4, 27.5), ("joueur-rouge", -3.4, 25.4), ("joueur-violet", 3.2, 25.0))],
                                       r={**COUCHE, "lampe": [0, 9, 20, 90, "#ffe6c8"]})],
      sons=[son("choc-metal", 0.05, 0.5), son("pierre", 0.2, 0.7), son("choc-sourd", 0.36, 0.9), son("boing", 0.55, 0.25), son("boing", 0.68, 0.25), son("pas-beton", 0.84, 0.4)])
plan("Et ça aussi, je le sais : il se relève au bout d'une minute.", SALLE, cam([5.8, 6.0, 28.6], [5.2, 5.8, 27.6], [0.6, 3.5, 10], None, 52), [H(4.6, 20.8, 18, "regarde-poignet", "malicieux", mot="", reaction={"a": 0.45, "anim": "idle", "expression": "determine"})],
     r={**COUCHE, "lampe": [[2, 12, 24, 80, "#ffe6c8"], [3, 14, 15, 60, "#ffe6c8"]]}, sons=[son("tictac", 0.45, 0.5)])
plan("Une minute, pour attraper une pierre bleue.", SALLE, cam([-4.6, 6.6, 7.6], [-7.0, 6.2, 8.6], [-4.0, 4.6, 24], [-8.4, 4.0, 24], 54), [H(0.2, 23.6, 0, "court", "determine", mot="", deplacement=vers(-7.6, 20.4, 0, 0.9, "court"))],
     r={"lampe": [[-4, 9, 14, 100, "#ffe6c8"]]}, texteEcran="60", sons=[son("tictac", 0.0, 0.6), son("pas-beton", 0.2, 0.35), son("pas-beton", 0.6, 0.35)])
essai("20", sons=[son("verre", 0.02, 0.5), son("vrai", 0.35, 0.35)], pauseApres=0.3)
# ---------------------------------------------------------------- l'épée
plan("Et là, j'ai vu son dos. Une épée était restée plantée dedans.", SALLE, cam([-9.6, 5.3, 8.6], [-9.0, 5.2, 9.6], [-7.6, 4.5, 20], None, 44), [H(-7.9, 17.4, 170, "idle", "content", mot="", tient="pierre-bleue", reaction={"a": 0.45, "expression": "surpris"})], r={"vides": True, "lampe": [[-9, 7, 11, 60, "#ffe6c8"]]},
     coupes=[vue("21", 0.4)], sons=[son("bong", 0.42, 0.35)])
essai("22")
plan("Tomber quarante fois par jour, pour que les autres soient des héros.", SALLE, cam([-7, 8.0, 32], [-6.4, 7.6, 30.6], [0, 15.4, -2], [0, 8.0, 0], 68), (), r={"geant": {"pose": {"de": "debout", "a": "terre", "u": [0.0, 0.85]}, "yeux": {"de": 0.8, "a": 0, "u": [0.0, 0.5]}, "humeur": 0}, "lampe": [2, 14, 24, 140, "#ffe6c8"]},
     coupes=[coupe(0.47, cam([5.4, 6.0, 31.0], [4.8, 6.2, 30.0], [0.2, 9.0, 6], None, 54), [p("joueur-orange", -3.6, 2.6, 6, "victoire", "fier", y=8.6), p("joueur-rose", 3.2, 2.2, -6, "bras-leves", "rire", y=8.6, tient="epee-main")], r={"geant": {**TERRE, "humeur": 0}, "lampe": [[2, 20, 16, 150, "#ffe6c8"], [2, 7, 24, 40, "#ffe6c8"]]})],
     sons=[son("choc-sourd", 0.36, 0.7), son("applaudissements", 0.55, 0.2)])
plan("Moi aussi, je l'avais battu. Moi aussi, j'avais dansé.", SALLE, cam([3.6, 13.6, 19.4], [3.2, 13.2, 17.8], [0.1, 12.4, 2], None, 48), [p("chevalier", 0.1, 2.6, 6, "danse", "rire", y=8.7)], r={"geant": {**TERRE, "epee": False}, "lampe": [2, 20, 16, 160, "#ffe6c8"]}, flash=True,
     coupes=[coupe(0.52, cam([-7.6, 5.0, 28.6], [-7.4, 4.9, 27.6], [-5.6, 4.4, 18], None, 44), [H(-6.0, 18.6, 10, "idle", "neutre", mot="", reaction={"a": 0.35, "expression": "triste"})], r={"geant": {**TERRE, "humeur": 0}, "lampe": [[-7, 7, 26, 60, "#ffe6c8"], [-2, 14, 20, 60, "#ffe6c8"]]})], pauseApres=0.5)
plan("Vingt secondes. J'ai grimpé. J'ai tiré.", SALLE, cam([3.0, 6.6, 6.0], [2.4, 6.5, 7.0], [-3.0, 4.6, 34], None, 52), [H(-1.6, 18.0, 0, "idle", "gene", mot="", reaction={"a": 0.35, "anim": "regarde-derriere", "expression": "determine"})], r={"vides": True, "lampe": [[0, 8, 10, 80, "#ffe6c8"]]},
     coupes=[coupe(0.29, cam([19.6, 6.4, -9.0], [19.0, 7.0, -8.0], [6.0, 4.8, -1], [6.0, 6.0, -1], 50), [H(8.7, -1.6, -90, "grimpe", "crispe", y=1.4, mot="", rotationFixe=True, deplacement=vers(8.7, -1.6, 0, 1.0, "grimpe", 5.6))], r={"geant": TERRE, "lampe": [[15, 9, -6, 260, "#ffe6c8"]]}), vue("25", 0.535)],
     sons=[son("tictac", 0.0, 0.6), son("pierre", 0.35, 0.4), son("grince", 0.6, 0.4)], pauseApres=0.8)
plan("Trois. Deux. Un.", SALLE, cam([4.6, 13.8, -6.6], [3.9, 13.6, -5.4], [0.0, 12.2, 3.4], None, 48), [H(-0.1, 4.2, 180, "tire", "crispe", y=8.75, mot="")], r={"geant": TERRE, "lampe": [[4, 18, -5, 130, "#ffe6c8"]]},
     coupes=[coupe(0.515, cam([5.6, 14.4, -9.6], [5.8, 14.6, -10.4], [0.0, 12.6, 5], None, 52), [H(-0.1, 3.2, 180, "trebuche", "surpris", y=8.75, mot="")],
                   [ob("epee-sol", -0.4, 13.0, 1.2, 90, taille=0.8, tourne={"de": 0, "a": 540, "u": [0.0, 1.0]}, deplacement={"vers": [1.5, 16.0, 0.2], "debut": 0.0, "fin": 1.0})], r={"geant": {**TERRE, "epee": False}, "lampe": [[4, 18, -5, 130, "#ffe6c8"]]})],
     sons=[son("tic", 0.025, 0.6), son("tic", 0.217, 0.6), son("tic", 0.433, 0.6), son("choc-metal", 0.515, 0.9), son("whoosh", 0.53, 0.5)], pauseApres=1.3)            # la pause laisse voir la chute entière (~1,3 s) : caler la coupe juste après « Un »
plan("Mes couleurs sont revenues. Même un monstre, c'est quelqu'un.", SALLE, cam([1.9, 13.4, 14.6], [1.6, 13.2, 13.0], [0, 12.6, 3], None, 46), [H(0, 3.4, 4, "regarde-bas", "surpris", y=8.75, couleur={"de": 0.5, "a": 0.65, "u": [0.1, 0.5]}, opaciteMin=0.9, reaction={"a": 0.42, "anim": "idle", "expression": "content"})],
     r={"geant": {**TERRE, "epee": False}, "lampe": [[3, 19, 14, 110, "#ffe6c8"]]},
     coupes=[coupe(0.47, cam([3.4, 6.6, 33.0], [2.8, 6.4, 31.6], [-1.4, 5.4, 10], None, 52), [H2(-1.5, 21.4, 40, "idle", "content", mot="")], [ob("epee-sol", -8.4, 0, 21.6, 40, taille=0.8)], r={"geant": {**TERRE, "epee": False, "humeur": 0, "mot": True, "motHaut": 6.4}, "lampe": [[3, 12, 24, 70, "#ffe6c8"]]}, tailleMots=1.3)],
     sons=[son("vrai", 0.12, 0.4)])
G28 = E["28"]["reglagesDecor"]
essai("28", personnages=[H(-5.4, 21.0, 140, "idle", "surpris", couleur=0.65, mot="")], reglagesDecor={**G28, "geant": {**G28["geant"], "yeux": {"de": 0.0, "a": 0.85, "u": [0.08, 0.3]}}}, sons=[son("pierre", 0.1, 0.5)], pauseApres=1.4)
plan("Et il m'a couru après. C'est son métier.", SALLE, cam([-3.4, 5.4, 31.6], [-3.0, 5.4, 31.0], [-0.6, 9.0, 2], [-0.6, 14.0, -2], 60), [H2(-4.2, 23.6, 150, "idle", "surpris", mot="", reaction={"a": 0.45, "expression": "terrifie"})],
     r={"geant": {"pose": {"de": "terre", "a": "debout", "u": [0.0, 0.95]}, "yeux": 1, "humeur": {"de": 0, "a": 1, "u": [0.3, 0.9]}, "epee": False}, "lampe": [2, 10, 26, 70, "#ffd9b0"]},
     coupes=[coupe(0.31, cam([-3.2, 4.4, 27.0], [-3.0, 4.2, 32.6], [-0.8, 6.8, 6], [-0.6, 7.4, 12], 64), [H2(-2.6, 17.0, 0, "court", "terrifie", mot="", deplacement=vers(-2.4, 23.4, 0, 1.0, "court"))], r={"vides": True, "geant": {"pose": "court", "pos": {"de": [-0.6, -20], "a": [-0.6, -6], "u": [0, 1]}, "epee": False}, "lampe": [1, 8, 28, 50, "#ffd9b0"]}),
             vue("29", 0.66)],
     sons=[son("pierre", 0.05, 0.6), son("grogne", 0.22, 0.16), son("choc-sourd", 0.36, 0.6), son("choc-sourd", 0.51, 0.7), son("choc-sourd", 0.67, 1.0)], pauseApres=1.0)
essai("30", texte="Heureusement, la porte est trop petite pour lui. Ça, je le savais.", sons=[son("choc-sourd", 0.05, 0.9), son("grogne", 0.35, 0.13)],
      coupes=[coupe(0.61, cam([1.0, 4.4, 57.6], [0.9, 4.2, 56.4], [0.0, 3.3, 40], None, 46), [H2(-0.3, 46.4, 6, "assis-sol", "malicieux", mot="")], r={**E["30"]["reglagesDecor"], "lampe": [2, 7, 53, 60, "#ffd9b0"]})])
# ---------------------------------------------------------------- le petit tablier
FOYER = cam([3.2, 5.4, 13.0], [2.9, 5.3, 12.0], [-3.6, 4.6, 0], None, 48)
plan("Tu as battu le Géant ?", "forge-mur", FOYER, [p("forgeron", -4.7, -0.4, 40, "forge", "surpris", tient="marteau", reaction={"a": 0.3, "anim": "idle"}), H2(-0.6, 3.0, 225, "tend", "content", tient="pierre-bleue", mot="")], parlant="forgeron", prononciation="Tu as battu le Géant ?!", sons=[son("choc-metal", 0.02, 0.5)], flash=True)
plan("Non. J'ai couru.", "forge-mur", cam([3.4, 5.1, 10.6], [3.1, 5.0, 9.8], [-0.7, 4.2, 0.6], None, 46), [H2(-0.4, 1.8, 18, "essouffle", "gene", mot="", reaction={"a": 0.3, "anim": "idle"})], parlant="heros", pauseApres=0.3)
plan("Il m'a donné dix pièces. Et là, sur son mur, j'ai vu deux tabliers.", "forge-mur", FOYER, [p("forgeron", -4.7, 0.2, 60, "tend", "content", tient="bourse", mot=""), H2(-0.9, 2.2, 240, "idle", "content", mot="")],
     coupes=[coupe(0.35, cam([-1.0, 6.4, 13.6], [-0.6, 6.4, 12.2], [1.0, 5.4, -4], None, 50), [H2(-1.7, 4.4, 165, "idle", "surpris", mot="")])], sons=[son("pieces", 0.1, 0.6)])
essai("34", sons=[son("bong", 0.55, 0.35)], pauseApres=0.4)
plan("Je m'en souvenais, moi. Il avait un apprenti. Un gamin qui chantait faux.", "forge-mur", cam([1.9, 5.1, 9.4], [1.7, 5.0, 8.6], [0.1, 4.2, 1], None, 44), [H2(0, 2.0, 12, "idle", "triste", mot="")],
     coupes=[coupe(0.34, cam([-1.0, 5.3, 15.6], [-0.9, 5.1, 14.6], [-1.7, 4.4, 0], None, 50), [p("apprenti", 0.4, 2.0, -6, "bras-leves", "rire", parle=True), p("forgeron", -4.7, -0.6, 40, "forge", "content", tient="marteau")], r={"petit": False, "lampe": [2, 8, 9, 70, "#fff0d0"]})],
     sons=[son("faux", 0.89, 0.4), son("choc-metal", 0.45, 0.3)], pauseApres=0.3)
plan("Il est à qui, le petit ?", "forge-mur", cam([-0.6, 6.2, 13.8], [-0.4, 6.1, 13.0], [0.7, 5.2, -2], None, 52), [H2(-1.1, 2.6, 105, "montre", "gene", mot="")], parlant="heros")
essai("37", personnages=[p("forgeron", 1.8, 0.6, -14, "tend", "confus", tient="tablier-petit-tenu"), H2(-2.2, 1.6, 40, "idle", "triste")], parlant="forgeron", pauseApres=1.2)
plan("Et toi, tu lui dirais ?", "forge-mur", cam([-0.4, 5.2, 14.4], [-0.5, 5.0, 13.0], [0.1, 4.3, 1], None, 48), [H2(-1.5, 3.6, 4, "idle", "triste", mot=""), p("forgeron", 2.1, -1.0, -20, "tend", "confus", tient="tablier-petit-tenu", mot="")], r={"petit": False}, pauseApres=1.4, sons=[son("question", 0.55, 0.3)])
SOIR = {"heure": "soir", "lampe": [0, 6, 8, 26, "#ffd9a0"]}
plan("Demain, je pars en forêt.", "village", cam([0.4, 6.4, 20.4], [0.3, 6.2, 19.0], [0.3, 6.0, 0], None, 50), [H2(-0.9, 1.2, 30, "idle", "determine")], [ob("panneau-chemins", 0.6, 0, -1.6)], r=SOIR,
     pauseApres=2.4, noir=[0.45, 0.58], texteEcran="DEMAIN : LA FORÊT", texteEcranTaille=88, texteEcranA=0.62, sons=[son("vent", 0.1, 0.3), son("bong", 0.62, 0.5)])

# ---------------------------------------------------------------- version B : les deux plans qui changent
A = plans
B4 = vue("4", 0.69, personnages=[H(-0.6, 9.0, 180, "marche", "gene", deplacement=vers(-0.6, 5.5, 0, 0.7))])
plans = []
plan("Un jour de marche, tout seul : j'ai repâli. Restait la mine.", "village-champ", cam([-3.4, 5.4, 17.6], [-2.6, 5.2, 16.8], [-1.6, 4.6, 0], [-0.4, 4.6, 0], 50), [H(-4.0, 5.2, 90, "marche", "triste", couleur={"de": 0.65, "a": 0.5, "u": [0.35, 0.95]}, deplacement=vers(0.6, 5.2, 0, 1.0))], r={"heure": "soir", "mot": False}, coupes=[B4], sons=[son("pas-herbe", 0.1, 0.35), son("pas-herbe", 0.4, 0.35)])
plan("Et demain ? Des épées à livrer au champ de bataille, ou une potion au château. Tu choisis.", "village", cam([0, 5.4, 14.8], [0, 5.3, 13.8], [0, 4.3, 0], None, 48), [H2(0, 1.6, 0, "haussement", "gene")], r=SOIR,
     coupes=[coupe(0.127, cam([-3.0, 5.0, 11.8], [-2.8, 4.9, 11.0], [0, 3.9, 0], None, 46), [p("forgeron", 0.6, 0.4, -12, "salut", "content")], [ob("caisse", -2.4, 0, 2.4, 14, taille=1.3)] + [ob("epee-main", -2.8 + 0.42 * i, 1.7, 2.3, 12 * i, taille=0.95) for i in range(3)], r=SOIR),
             coupe(0.45, cam([2.2, 5.0, 12.4], [2.0, 4.9, 11.6], [0, 4.2, 0], None, 46), [p("sorciere", 0, 0, 10, "tend", "malicieux", tient="potion")], r=SOIR),
             coupe(0.69, cam([0, 6.4, 21.6], [0, 6.3, 20.4], [0, 6.5, 0], None, 50), [H2(0, 1.2, 0, "haussement", "gene")], [ob("panneau-guerre", 0, 0, -1.6)], r=SOIR)],
     texteEcran="BATAILLE ou CHÂTEAU ?", texteEcranTaille=76, texteEcranA=0.69, pauseApres=1.2, sons=[son("choc-metal", 0.16, 0.4), son("verre", 0.5, 0.3), son("question", 0.71, 0.3)])
persos["sorciere"] = {**T("#e6c3a4", "#5c4a86", "#d9d6e0", "longue", "chapeau-sorciere-#9ad14f"), "bas": "#3a2f55", "mot": "Sorcière", "motHaut": 1.7}
B = plans

for i, q in enumerate(A, 1):
    if i in TONS:
        q["ton"] = TONS[i]
amb = lambda s, a, b, v: {"fichier": f"sons/{s}.wav", "dePlan": a, "aPlan": b, "volume": v, "boucle": True}
base = {"sousTitres": "groupes", "echantillons": 4, "personnages": persos}
for nom, titre, pl, am in (("passant-ep2", "Je n'ai pas d'épée. Lui, il fait dix mètres.", A, [amb("vent", 1, 3, 0.05), amb("vent", 9, 30, 0.05), amb("nuit", 39, 39, 0.08)]), ("passant-ep2-b", "Épisode 2, version B : plans 4 et 39 seulement", B, [amb("nuit", 2, 2, 0.08)])):
    (RACINE / "scripts" / f"{nom}.json").write_text(json.dumps({"titre": titre, **base, "plans": pl, "ambiances": am}, ensure_ascii=False, indent=1))
# textes et voix identiques au script validé
md = (RACINE / "scripts" / "brouillons" / "serie-mmorpg.md").read_text().split("# SCRIPT DE L'ÉPISODE 2")[1].split("## Publication")[0]
net = lambda t: re.sub(r"\s*\*\(.*?\)\*", "", t).strip()
QUI = {"Héros": "heros", "Kevin": "kevin", "Forgeron": "forgeron"}
va, vb = [], []
for l in md.splitlines():
    m = re.match(r"\d+\. (.*)", l)
    if not m:
        continue
    t = m[1]
    if t.startswith("**[A]**") and "/ **[B]**" in t:
        a, b = t.split("/ **[B]**")
        va.append((net(a.replace("**[A]**", "")), None)), vb.append((net(b), None))
    elif t.startswith("**[A]**"):
        va.append((net(t.replace("**[A]**", "")), None))
    elif t.startswith("**[B]**"):
        vb.append((net(t.replace("**[B]**", "")), None))
    else:
        q = re.match(r"(Héros|Kevin|Forgeron) : (.*)", t)
        va.append((net(q[2]), QUI[q[1]]) if q else (net(t), None))
for pl, voulu in ((A, va), (B, vb)):
    assert [(q["texte"], q.get("parlant")) for q in pl] == voulu, [(q["texte"], v) for q, v in zip(pl, voulu) if (q["texte"], q.get("parlant")) != v][:3]
for q in A:                                                    # chaque ton demandé existe bien
    if q.get("ton"):
        assert (RACINE / "voix" / "personnages" / f"{q.get('parlant', 'narrateur')}-{q['ton']}.wav").exists(), q["texte"]
print(len(A), "plans (A) +", len(B), "(B),", sum(len(q["texte"]) for q in A), "caractères,", len(TONS), "répliques avec un ton ; textes identiques au script validé")
