"""Écrit scripts/numero2-ep2.json (tous les plans de l'épisode 2 du « Numéro 2 », « L'écriture »). `python blender/ecrire_numero2_ep2.py`
Script validé le 29/12 : scripts/brouillons/serie-numero-2.md. Repères : en-têtes de decors_mur.py, decors_numero2.py et decors_numero2_ep2.py.
Lumière : tout de jour, sauf le souvenir de la nuit (5) et la fin (38 à 44, le soir dans la chambre).
Numéros : jamais `bras-croises`, poitrines au-dessus de 63 % de la hauteur (sous-titres de 67 à 72 %).
Indices semés : Kevin rend une feuille blanche et détourne les yeux (16, 17) ; le prof, un 1, a écrit « c'était pas moi » (20)."""
import json
import math
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
persos = json.loads((RACINE / "scripts" / "numero2-ep1.json").read_text())["personnages"]
P = persos
persos.update({
    "heros-veste": {**P["heros"], "haut": "#c98a2c", "typeHaut": "veste-tricot"},
    "eleve1": {"peau": "#8d5a3b", "haut": "#1f7ab0", "typeHaut": "sweat", "bas": "#23283c", "cheveux": "#1a1a1a", "coiffure": "courte", "numero": 1},
    "eleve2": {"peau": "#f6d2b8", "haut": "#c0567f", "typeHaut": "tshirt", "bas": "#2c3e50", "cheveux": "#c9a15a", "coiffure": "longue", "taille": 0.95, "numero": 4},
    "eleve3": {"peau": "#b97a56", "haut": "#d9742b", "typeHaut": "sweat", "bas": "#2c3e50", "cheveux": "#1a1a1a", "coiffure": "boucles", "taille": 0.92, "numero": 3},
    "oublie": {"peau": "#f0c9a8", "haut": "#1f7a6b", "typeHaut": "sweat", "bas": "#2c3e50", "cheveux": "#7a4a26", "coiffure": "bol", "taille": 0.72, "numero": 3},
    "maman-courses": {"peau": "#f0c9a8", "haut": "#c96f5e", "typeHaut": "chemise", "bas": "#4a4560", "cheveux": "#e2c27a", "coiffure": "longue", "taille": 1.02, "numero": 2},
})
# les quatorze petits frères du prof, numéros 2 à 15 : même peau, même blond, de plus en plus petits
HAUTS = ["#2c5aa0", "#1f7a6b", "#7a4fb0", "#d9742b", "#c0567f", "#1f7ab0", "#3f7d4f"]
for n in range(2, 16):
    persos[f"petit-{n}"] = {"peau": P["prof"]["peau"], "haut": HAUTS[n % 7], "typeHaut": ["tshirt", "sweat"][n % 2], "bas": ["#23283c", "#2c3e50", "#5d4a3a"][n % 3], "cheveux": P["prof"]["cheveux"],
                            "coiffure": ["courte", "bol", "boucles"][n % 3], "taille": round(0.80 - 0.030 * (n - 2), 2), "numero": n}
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


NUM = {"numeros": True}


def stade(x, z, force=70):
    """Match : lampe claire près de la caméra, sinon la pelouse verdit les visages."""
    return {**NUM, "appoint": [[x, 6.5, z, force, "#ffeadf"]]}


# ---------------------------------------------------------------- 1. le mot
# familles qui descendent la rue, chacune dans l'ordre de ses numéros
MATIN = [[-3.0, 2.2, 4], [0.1, 3.4, 0], [3.1, 2.0, -4], [-5.6, -2.0, 6], [-1.9, -1.6, 2], [1.9, -2.2, -2], [5.5, -1.8, -6], [-3.8, -6.2, 3], [0.2, -6.0, 0], [3.9, -6.6, -3], [-5.8, -10.4, 5], [-2.0, -10.6, 0], [1.7, -10.2, 0], [5.7, -10.8, -5],
         [-3.9, -15, 0], [0.0, -15.4, 0], [3.8, -15, 0], [-1.9, -20, 0], [2.0, -20.4, 0]]
plan("Dans cette ville, on naît avec un numéro.", "rue-jour", cam([0, 8.2, 18.6], [0, 7.4, 17.6], [0, 3.6, -8], None, 54), (),
     r={"passants": [{"places": MATIN, "numeros": [1, 2, 3, 2, 1, 3, 1, 4, 1, 2, 3, 2, 1, 2, 1, 3, 2, 1, 5], "anim": "marche", "va": [0, 4.5], "graine": 20}]}, sons=[son("cloche", 0.05, 0.25)])
plan("Le 1, c'est l'aîné. Le 2, c'est le suivant.", "rue-jour", cam([0.1, 4.6, 9.6], [0.1, 4.4, 8.4], [0, 3.35, -2], None, 50),
     [p("aine", -1.75, -1.6, 8, "mains-hanches", "fier"), p("gros-pull", 1.75, -1.0, -8, "salut", "content")], r={"passants": [{"places": [[-5.4, -9, 10], [5.6, -10, -8]], "numeros": [2, 1], "graine": 60}]})
plan("Moi, je suis fils unique. Et j'ai le numéro 2.", "mur", cam([1.6, 5.4, -9.4], [1.1, 5.0, -11.4], [0.5, 4.5, -23], [0.9, 4.0, -20], 52), [p("heros", 1.95, -17.4, -2, "idle", "gene")], flash=True, sons=[son("bong", 0.62, 0.3)])
plan("Dans neuf jours, j'ai seize ans. Sans mon numéro 1, on me chasse de la ville.", "porte-ville", cam([-3.4, 2.6, 6.8], [-2.6, 2.7, 5.6], [-0.4, 4.5, -8], None, 60),
     [p("heros", 0.4, -2.6, -14, "idle", "triste", tient="valise-main")], r={"grille": {"de": 1, "a": 0, "u": [0.55, 0.78], "mode": "chute"}}, texteEcran="J-9", sons=[son("choc-metal", 0.76, 0.8)])
plan("Cette nuit, il a laissé une veste devant ma porte, et un mot.", "rue-nuit", cam([0.6, 4.4, -1.6], [0.4, 4.5, -3.2], [0.0, 3.7, -13], None, 50), [p("heros-nuit", 0, -12.0, 0, "tend", "surpris", tient="veste-mot")],
     [ob("seuil", 0, 0, -13.2, 180), ob("paquet", 2.1, 0.02, -10.6, -20, taille=0.8)], r={"appoint": [[0.4, 6.2, -7.6, 16, "#ffd9a0"]]}, flash=True, sons=[son("tissu", 0.3, 0.4)])
LIEGE = {"vide": True, "appoint": [[-1.5, 9.5, 1.5, 22, "#fff1e0"]]}   # papiers bien blancs
plan("« Ne dis rien à maman. »", "enquete", cam([0, 6.4, 4.8], [0, 6.4, 3.7], [0, 6.0, -6.5], None, 40), (), [ob("mot-penche", 0, 6.7, -6.42, taille=1.28)], r=LIEGE, flash=True, sons=[son("page", 0.05, 0.5)], pauseApres=0.3)
plan("Pas de nom. Mais une écriture.", "enquete", cam([-0.6, 6.5, 0.2], [0.5, 6.4, -1.3], [-0.5, 6.4, -6.5], [0.5, 6.2, -6.5], 42), (),
     [ob("mot-penche", 0, 6.7, -6.42, taille=1.45), ob("loupe", -1.7, 7.4, -5.3, deplacement={"vers": [0.95, 6.15, -5.3], "debut": 0.2, "fin": 0.85})], r=LIEGE)
plan("Alors on va comparer avec toute la ville.", "enquete", cam([0.2, 6.6, 8.6], [0.1, 6.4, 7.4], [0, 5.0, -5], None, 50),
     [p("sarah", 1.55, -2.6, -16, "idle", "malicieux"), p("heros", -1.7, -3.0, 40, "idle", "surpris")], [ob("mot-penche", 0, 8.4, -6.42, 0, taille=1.2)], r=LIEGE, parlant="sarah")
# ---------------------------------------------------------------- 2. le concours
plan("On a inventé un concours : « Écris un mot à ta maman. »", "cour", cam([0.1, 5.9, 14.2], [0.1, 5.7, 12.9], [0, 5.0, 0], None, 50),
     [p("sarah", -1.75, 0.8, 8, "bras-leves", "rire"), p("heros", 1.75, 0.8, -8, "bras-leves", "content")], [ob("affiche-concours", 0, 8.05, 0.9, taille=1.12)], r=NUM, flash=True, sons=[son("vrai", 0.1, 0.4)])
plan("À gagner : des frites à vie.", "rue-jour", cam([0.6, 8.6, 19.0], [0.4, 10.0, 19.4], [0.1, 3.0, -2], [0.0, 3.0, -9], 54), [p("heros", -3.5, 4.6, 120, "idle", "surpris"), p("sarah", 3.6, 4.4, 235, "idle", "content")],
     [ob("table-concours", 0, 0, 4.0)], r={"passants": [{"places": {"file": [0.2, 0.6, 2.6, 24]}, "serpente": 1.5, "numeros": [4, 1, 2, 3, 1, 2, 1, 3], "expr": ["content", "rire", "content", "surpris"], "anim": ["idle", "idle", "salut", "saute"], "graine": 130}]})
HAUT = 6.95                                                 # feuille tenue à bout de bras au-dessus de la tête : visage et numéro restent visibles
plan("Les 1 ont écrit : « Maman, c'était pas moi. »", "salon", cam([0.1, 5.7, 13.0], [0.1, 5.6, 11.8], [0, 4.75, 0], None, 46), [p("aine", 0, 0, 0, "bras-leves", "gene")],
     [ob("concours-1", 0, HAUT, 0.35, taille=1.25), ob("kit:food/plate-broken", 1.5, 0.03, 1.2, 20, taille=1.9)], flash=True, sons=[son("casse", 0.0, 0.35)])
plan("Les 2 : « Maman, je veux des habits NEUFS. »", "chambre", cam([-0.1, 5.4, 12.6], [-0.1, 5.3, 11.4], [0, 4.4, 0], None, 46), [p("gros-pull", 0, 0, 0, "bras-leves", "furieux")],
     [ob("concours-2", 0, 6.35, 0.35, taille=1.25)], r={"affiches": False}, prononciation="Les deux : Maman, je veux des habits neufs.")
plan("Les 3 : « Maman, tu m'as oublié au supermarché. »", "supermarche", cam([0.1, 5.4, 13.8], [0.1, 4.9, 11.6], [0, 4.1, 0], None, 46), [p("oublie", 0, 1.0, 0, "bras-leves", "triste")],
     [ob("concours-3", 0, 5.5, 1.35, taille=1.25)], sons=[son("vent", 0.05, 0.2)])
plan("Et les petits derniers : « Maman, achète. »", "supermarche", cam([-0.1, 7.6, 14.2], [-0.1, 7.4, 13.0], [0, 5.0, 1.0], None, 48),
     [p("dernier", 0, 0.7, 0, "bras-leves", "rire", y=2.75), p("maman-courses", 2.35, -2.2, -14, "idle", "etourdi")], [ob("concours-5", 0, 7.6, 1.05, taille=1.25), ob("caddie-plein", 0, 0, 1.2, 0, taille=1.15)], sons=[son("pieces", 0.35, 0.5)])
plan("Et toi, t'écrirais quoi ?", "enquete", cam([0, 6.5, 3.4], [0, 6.45, 2.4], [0, 6.1, -6.5], None, 44), (), [ob("feuille-toi", 0, 6.5, -6.42, taille=1.12), ob("crayon-geant", 0.45, 6.55, -6.1, taille=1.0)], r=LIEGE, pauseApres=1.0, sons=[son("stylo", 0.15, 0.6)])
plan("Kevin, lui, a rendu une feuille blanche.", "cour", cam([0.9, 6.0, 11.0], [0.7, 5.8, 9.8], [0.0, 3.8, 0], None, 46),
     [p("kevin", 0, 0.4, 6, "tend", "gene", tient="feuille-blanche"), p("copain1", -2.5, -4.2, 14, "idle", "content"), p("copain2", 2.6, -4.4, -10, "idle", "neutre")], r=NUM, flash=True)
plan("J'ai rien à dire à ma mère.", "cour", cam([0.4, 5.0, 8.2], [0.3, 4.95, 7.4], [0.0, 4.0, 0], None, 44), [p("kevin", 0, 0.4, -16, "idle", "gene", regard=-1)], r=NUM, parlant="kevin", pauseApres=0.6)
TAS = [ob("tas-mots", x, 0, z, a, couleur=c, taille=t) for x, z, a, c, t in ((-3.5, 1.4, 10, "a", 1.0), (3.4, 1.8, 60, "b", 1.1), (-4.0, -3.2, 130, "c", 1.35), (4.0, -3.6, 200, "d", 1.4), (0.2, 3.6, 40, "e", 0.75), (0.0, -4.6, 300, "f", 1.5))]
plan("On a tout comparé. Quatre cents mots doux.", "enquete", cam([0.3, 9.4, 13.6], [0.2, 8.6, 12.0], [0, 3.4, -1.5], None, 50),
     [p("sarah", 1.75, -0.7, -10, "lit", "confus", tient="concours-2", couleurObjet="#fff"), p("heros", -1.75, -0.7, 10, "lit", "etourdi", tient="concours-1", couleurObjet="#fff")], TAS, r=LIEGE, texteEcran="400", flash=True, sons=[son("page", 0.1, 0.5), son("page", 0.5, 0.5)])
plan("Attends. Celui-là.", "enquete", cam([0.4, 5.5, 10.0], [0.3, 5.3, 8.8], [0.1, 3.8, 0], None, 46), [p("sarah", 0.3, -0.6, -8, "tend", "surpris", tient="mot-prof")], TAS, r=LIEGE, parlant="sarah", sons=[son("whoosh", 0.05, 0.3)])
plan("La même écriture penchée. Les mêmes « m ».", "enquete", cam([0, 6.75, 4.2], [0, 6.75, 3.1], [0, 6.1, -6.5], None, 44), (),
     [ob("mot-penche-m", -0.05, 8.3, -6.42, taille=1.27), ob("mot-prof-m", 0.05, 5.5, -6.40, taille=1.27)], r=LIEGE, sons=[son("stylo", 0.55, 0.6)])
plan("C'était celui du prof de sport.", "stade", cam([1.3, 2.7, 10.6], [1.0, 2.9, 9.2], [0, 4.0, 0], None, 50), [p("prof", 0, 0.8, 6, "mains-hanches", "determine")], r=stade(1.0, 9.2), flash=True, sons=[son("bong", 0.35, 0.45)])
# ---------------------------------------------------------------- 3. le match
plan("Un numéro 1. Et hier, il a refusé mon câlin.", "portes", cam([3.6, 11.9, 12.6], [3.7, 11.6, 11.4], [3.1, 11.1, 0], None, 48), [p("heros", 1.0, 2.2, 135, "calin-D", "content", y=7.6), p("prof", 3.1, -1.9, -8, "idle", "colere", y=7.6)],
     r={"claque": [-9, -9, 0.72, -9, -9]}, sons=[son("porte-ferme", 0.7, 0.8)], flash=True)
plan("Entre frères, quand on se serre dans les bras, les numéros s'allument.", "chambre", cam([0.1, 4.2, 9.2], [0.05, 4.1, 7.8], [0, 3.3, 0], None, 48),
     [p("aine", -1.3, 0, 20, "idle", "neutre", reaction={"a": 0.35, "anim": "calin-D", "expression": "content"}, allume={"de": 0, "a": 1, "u": [0.66, 0.82]}),
      p("gros-pull", 1.3, 0.2, -20, "idle", "neutre", reaction={"a": 0.35, "anim": "calin-G", "expression": "rire"}, allume={"de": 0, "a": 1, "u": [0.66, 0.82]})], r={"affiches": False}, sons=[son("vrai", 0.69, 0.5)])
CAGE = -20.0
plan("Mais lui, il ne serre personne. Sauf quand son équipe marque un but.", "stade", cam([0.5, 5.4, -4.4], [0.4, 5.1, -5.8], [0, 3.6, -16], None, 50),
     [p("prof", -1.3, -14.6, 20, "idle", "colere", rotationFixe=True, reaction={"a": 0.54, "anim": "calin-D", "expression": "rire"}), p("eleve1", 1.3, -14.4, -20, "idle", "neutre", reaction={"a": 0.54, "anim": "calin-G", "expression": "surpris"}),
      p("eleve2", -2.8, -18.9, 14, "idle", "neutre", reaction={"a": 0.52, "anim": "victoire", "expression": "rire"}), p("eleve3", 2.8, -19.0, -12, "idle", "neutre", reaction={"a": 0.52, "anim": "saute", "expression": "rire"})],
     [ob("ballon-foot", 0.4, 0.55, -20.9)], r=stade(0.4, -5.8), sons=[son("applaudissements", 0.52, 0.5)])
plan("Problème : je n'ai jamais marqué de ma vie.", "stade", cam([0.2, 3.4, 5.4], [0.2, 3.5, 4.0], [0, 3.6, -6], None, 50), [p("heros", 0, -5.0, 0, "idle", "gene")], [ob("ballon-foot", 1.35, 0.55, -3.8)], r=stade(0.2, 4.0))
plan("Première mi-temps : j'ai raté le ballon.", "stade", cam([5.6, 3.6, 2.4], [5.4, 3.5, 2.4], [0.5, 2.4, -7.5], [-0.5, 2.3, -7.5], 54),
     [p("heros", -5.6, -7.0, 90, "court", "determine", rotationFixe=True, deplacement=vers(1.5, -7.2, 0, 0.34, "court"), reaction={"a": 0.34, "anim": "trebuche", "expression": "choque"})],
     [ob("ballon-foot", 2.5, 0.55, -5.7)], r=stade(5.2, 1.6), sons=[son("whoosh", 0.4, 0.5), son("choc-sourd", 0.68, 0.6)])
plan("Deuxième mi-temps : lui, il ne m'a pas raté.", "stade", cam([3.4, 4.6, 3.4], [2.9, 4.5, 2.2], [0.2, 3.7, -7], None, 50),
     [p("heros", -0.6, -7.0, 40, "idle", "peur", reaction={"a": 0.68, "anim": "tombe", "expression": "ko"})],
     [ob("ballon-foot", 6.4, 1.6, 4.0, deplacement={"vers": [0.15, 4.75, -6.1], "debut": 0.54, "fin": 0.68, "droit": True, "puis": {"vers": [2.6, 0.55, -8.6], "fin": 0.96, "bond": 2.2}})], r=stade(2.9, 2.2), sons=[son("boing", 0.68, 0.6), son("choc-sourd", 0.80, 0.5)], pauseApres=0.4)
plan("Dernière minute. Dans les buts d'en face, il y avait Sarah.", "stade", cam([1.4, 5.8, 1.4], [0.9, 5.5, -1.0], [-0.1, 2.9, -20], None, 50), [p("heros", -0.9, -8.6, 172, "idle", "gene"), p("sarah", 0.8, -18.9, 0, "bras-leves", "determine")],
     [ob("ballon-foot", 0.2, 0.55, -10.2)], r=stade(0.9, -1.0))
plan("Oh ! Un papillon !", "stade", cam([-0.4, 4.0, -9.6], [-0.2, 4.0, -10.2], [0.3, 3.5, -19], [1.7, 3.6, -19], 52), [p("sarah", -1.0, -18.8, 14, "montre", "surpris", deplacement=vers(5.6, -17.6, 0.5, 1.0), reaction={"a": 0.35, "expression": "content"})],
     [ob("papillon", 0.3, 5.7, -17.4, 0, taille=0.95, bat=True, deplacement={"vers": [3.9, 6.0, -17.2], "debut": 0.2, "fin": 1.0})], r=stade(-0.2, -10.2), parlant="sarah", emotion=0.8, pauseApres=1.0)
plan("J'ai tiré. Le ballon a roulé. Très lentement.", "stade", cam([3.3, 2.6, -3.4], [2.2, 1.5, -12.0], [-0.1, 1.6, -17], [-0.1, 1.5, -21], 52), [p("heros", -0.8, -10.0, 178, "idle", "neutre")],
     [ob("ballon-foot", 0.0, 0.55, -11.4, roule=0.55, deplacement={"vers": [0.0, 0.55, -17.6], "debut": 0.12, "fin": 1.0, "droit": True})], r=stade(2.2, -12.0), pauseApres=0.8, sons=[son("coup", 0.1, 0.5), son("tictac-lent", 0.45, 0.4)])
plan("But !", "stade", cam([0.6, 3.0, -24.9], [0.5, 3.0, -24.5], [0.0, 2.7, -12], None, 58), [p("heros", -0.6, -14.2, 178, "idle", "surpris", reaction={"a": 0.35, "anim": "victoire", "expression": "surpris"}), p("eleve1", -3.5, -10.2, 168, "victoire", "rire"), p("eleve2", 3.3, -10.0, 192, "victoire", "rire")],
     [ob("ballon-foot", 0.9, 0.55, -18.0, roule=0.55, deplacement={"vers": [0.8, 0.55, -20.2], "debut": 0, "fin": 0.5, "droit": True})], sons=[son("applaudissements", 0.25, 0.7)], r=stade(0.5, -24.5), flash=True, pauseApres=0.5)
plan("Le prof a couru. Et il m'a serré dans ses bras.", "stade", cam([0.6, 5.0, -2.8], [0.4, 4.6, -4.6], [0, 3.6, -14], None, 50),
     [p("heros", 1.25, -13.4, -20, "idle", "surpris", reaction={"a": 0.64, "anim": "calin-G"}), p("prof", -9.0, -15.6, 20, "court", "rire", deplacement=vers(-1.25, -13.6, 0.0, 0.58, "court"), reaction={"a": 0.58, "anim": "calin-D"})],
     r=stade(0.4, -4.6), sons=[son("pas-herbe", 0.1, 0.6), son("choc-sourd", 0.60, 0.4)])
plan("J'ai regardé nos numéros.", "stade", cam([0.2, 4.6, -4.9], [0.15, 4.4, -5.9], [0.1, 3.75, -14], None, 46), [p("heros", 1.25, -13.4, -20, "calin-G", "surpris", reaction={"a": 0.55, "expression": "gene"}), p("prof", -1.25, -13.6, 20, "calin-D", "rire")], r=stade(0.15, -5.9), pauseApres=1.0, sons=[son("tictac-lent", 0.3, 0.4)])
plan("Rien.", "stade", cam([0.15, 4.2, -5.7], [0.15, 4.0, -6.4], [0.1, 3.6, -14], None, 44), [p("heros", 1.25, -13.4, -20, "calin-G", "triste"), p("prof", -1.25, -13.6, 20, "calin-D", "confus")], r=stade(0.15, -6.4), pauseApres=0.7, sons=[son("faux", 0.1, 0.35)])
# les quatorze : accrochés partout (x, y, z, rotation, geste)
GRAPPE = {2: (-3.75, 0, -1.8, 14, "calin-D"), 3: (3.75, 0, -1.8, -14, "calin-G"), 4: (-1.95, 0, 0.2, 14, "calin-D"), 5: (1.95, 0, 0.2, -14, "calin-G"), 6: (-3.3, 3.0, -5.3, 6, "salut"), 7: (3.3, 3.0, -5.3, -6, "bras-leves"),
          8: (-1.6, 3.75, 0.0, 12, "assis"), 9: (1.6, 3.75, 0.0, -12, "assis"), 10: (-1.2, 0, 3.0, 5, "idle"), 11: (1.2, 0, 3.0, -5, "idle"), 12: (-2.8, 0, 2.6, 10, "salut"), 13: (2.8, 0, 2.6, -10, "idle"), 14: (0.0, 5.05, 0.0, 0, "assis"), 15: (0.0, 0, 4.4, 0, "salut")}
plan("Ce n'était pas lui. Lui, il a quatorze petits frères. Les câlins, il n'en peut plus.", "salon", cam([0.1, 7.0, 16.6], [0.1, 6.8, 15.0], [0, 3.3, 0], None, 48),
     [p("prof", 0, 0, 0, "idle", "etourdi")] + [p(f"petit-{n}", x, z, r, a, ["rire", "content"][n % 2], y=y) for n, (x, y, z, r, a) in GRAPPE.items()], flash=True, sons=[son("boing", 0.32, 0.4)])
plan("Il en reste quatre.", "enquete", cam([-0.3, 8.0, 10.2], [-0.2, 7.8, 9.0], [0.1, 5.3, -5], None, 52), [p("sarah", 2.0, -2.0, -14, "idle", "determine")], r={"barres": {"prof": 0.12}, "jour": "J-9"}, parlant="sarah", sons=[son("stylo", 0.12, 0.7)], flash=True)
NOMS = {"kevin": 0.005, "factrice": 0.136, "fleuriste": 0.323, "hugo": 0.462}   # calés sur la voix du 29/12 (début de chaque nom / durée du plan)
plan("Kevin. La factrice. La fleuriste. Hugo. À ton avis, c'est qui ?", "enquete", cam([0, 6.4, 12.2], [0, 6.4, 11.4], [0, 6.0, -6.7], None, 47), (),
     r={"barres": {"prof": -1}, "jour": "J-9", "vedettes": NOMS}, sons=[son("coup", u, 0.4) for u in NOMS.values()] + [son("question", 0.625, 0.3)], pauseApres=1.0)
# ---------------------------------------------------------------- 4. la veste
SOIR = {"affiches": False, "veilleuse": [-4.5, 6.2, 3.6], "appoint": [[3.4, 7.0, 7.5, 16, "#ffe3b8"]]}
plan("Le soir, j'ai enfilé la veste.", "chambre-nuit", cam([0.3, 5.0, 11.4], [0.2, 4.7, 9.8], [0, 3.5, 0], None, 46), [p("heros-veste", 0, 0, 0, "idle", "neutre")], r=SOIR, flash=True, sons=[son("tissu", 0.3, 0.6)])
plan("Les 2 portent les vieux habits des 1. Pour la première fois, moi aussi.", "chambre-nuit", cam([0.9, 4.8, 8.4], [0.5, 4.7, 6.6], [0, 3.8, 0], [0, 4.0, 0], 46), [p("heros-veste", 0, 0, 4, "mains-hanches", "neutre", reaction={"a": 0.55, "expression": "content"})], r=SOIR, pauseApres=0.4)
plan("Je n'ai pas entendu ma mère rentrer.", "chambre-nuit", cam([1.7, 5.0, 10.2], [1.5, 4.9, 9.4], [-0.1, 3.9, -2], None, 50), [p("heros-veste", -0.75, 1.2, 6, "idle", "content"), p("mere", 7.6, -5.0, -22, "marche", "neutre", deplacement=vers(2.3, -4.0, 0, 0.62), reaction={"a": 0.66, "expression": "surpris"})], r=SOIR, sons=[son("porte-ouvre", 0.0, 0.35)])
plan("Où tu as trouvé ça ?", "chambre-nuit", cam([0.5, 5.1, 6.6], [0.4, 5.0, 5.6], [0.1, 4.2, -1], None, 44), [p("mere", 0.2, -0.8, -6, "idle", "surpris")], r=SOIR, parlant="mere", emotion=0.45, pauseApres=0.4)
plan("Je n'ai rien dit.", "chambre-nuit", cam([-0.6, 5.0, 5.6], [-0.4, 4.95, 4.9], [0, 4.3, -1], None, 42), [p("heros-veste", 0, -0.6, -6, "idle", "gene", regard=1)], r=SOIR, pauseApres=0.5)
COL = ob("col-brode", 0, 4.42, 0.72)
plan("Elle a retourné le col. Dessous, il y avait un petit 1, brodé à la main.", "chambre-nuit", cam([1.0, 5.9, 12.4], [0.05, 4.6, 4.1], [0.5, 4.2, 0], [0.0, 4.4, 0.7], 42), [p("heros-veste", 0, 0, 180, "idle", "gene"), p("mere", 2.2, 0.7, -112, "tend", "triste")], [COL], r=SOIR, sons=[son("tissu", 0.1, 0.6)])
plan("C'est moi qui l'ai tricotée.", "chambre-nuit", cam([0.4, 5.2, 7.2], [0.3, 5.1, 5.2], [0, 4.2, 0], [0, 4.35, 0], 44), [p("mere", 0.1, -0.4, -4, "idle", "triste")], r=SOIR, parlant="mere", emotion=0.45, pauseApres=2.4, noir=[0.62, 0.72], texteEcran="J-8", texteEcranA=0.74, sons=[son("bong", 0.73, 0.6)])

amb = lambda s, a, b, v: {"fichier": f"sons/{s}.wav", "dePlan": a, "aPlan": b, "volume": v, "boucle": True}
n = lambda t: next(i for i, q in enumerate(plans, 1) if q["texte"].startswith(t))
script = {"titre": "Il m'a laissé un mot… mais qui l'a écrit ? PARTIE 2", "sousTitres": "groupes", "echantillons": 4, "personnages": persos, "plans": plans,
          "ambiances": [amb("nuit", n("Cette nuit"), n("Cette nuit"), 0.10), amb("nuit", n("Le soir"), n("Je n'ai rien"), 0.08)]}
(RACINE / "scripts" / "numero2-ep2.json").write_text(json.dumps(script, ensure_ascii=False, indent=1))
# textes identiques au script validé
import re
md = (RACINE / "scripts" / "brouillons" / "serie-numero-2.md").read_text().split("# SCRIPT DE L'ÉPISODE 2")[1].split("## Publication")[0]
voulu = [re.sub(r"\s*\*\(.*?\)\*", "", re.sub(r"^\d+\. (?:(?:Sarah|Kevin|Mère) : )?", "", l)).strip() for l in md.splitlines() if re.match(r"\d+\. ", l)]
assert [q["texte"] for q in plans] == voulu, [(a["texte"], b) for a, b in zip(plans, voulu) if a["texte"] != b][:3]
print(len(plans), "plans,", sum(len(q["texte"]) for q in plans), "caractères, textes identiques au script validé")
