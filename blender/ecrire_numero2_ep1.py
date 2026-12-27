"""Écrit scripts/numero2-ep1.json (tous les plans de l'épisode 1 du « Numéro 2 »). `python blender/ecrire_numero2_ep1.py`
Script validé : scripts/brouillons/serie-numero-2.md. Repères : en-têtes de decors_mur.py et decors_numero2.py.
Lumière : présentation du monde AU SOIR (plans 1, 2, 7 à 9), l'histoire DE JOUR (10 à 34), puis le soir (35 à 38) et la nuit (39 à 47).
Numéros : jamais `bras-croises` (cache le chiffre), poitrines au-dessus de 63 % de la hauteur (sous-titres de 67 à 72 %).
Indices semés : la mère sourit à Kevin (18), Kevin gêné par la double ration (18), Kevin recule (17)."""
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
essais = json.loads((RACINE / "blender" / "controle" / "numero2" / "controle-numero2.json").read_text())
persos = essais["personnages"]
P = persos
persos.update({
    "heros-nuit": {**P["heros"], "haut": "#5f8fd0", "bas": "#5f8fd0", "typeHaut": "pyjama"},
    "mere-cantine": {**P["mere"], "accessoires": ["tablier-#f4f1ea"], "numero": 3},
    "pere": {"peau": "#d9a27c", "haut": "#34495e", "typeHaut": "chemise", "bas": "#5d6d7e", "cheveux": "#2a1c14", "coiffure": "courte", "accessoires": ["moustache"], "taille": 1.12, "numero": 2},
    "petit4": {**P["frere3"], "haut": "#c0567f", "taille": 0.56, "numero": 4},
    "gros-pull": {**P["frere2"], "typeHaut": "vieux-pull", "haut": "#a8514a", "taille": 0.86},
    "aine": {**P["frere1"], "haut": "#1f7ab0", "typeHaut": "sweat", "chaussures": "#e8483a", "taille": 1.0},
    "dernier": {"peau": "#f0c9a8", "haut": "#7a4fb0", "typeHaut": "tshirt", "bas": "#2c5aa0", "cheveux": "#e2c27a", "coiffure": "bol", "taille": 0.7, "numero": 5},
    "inconnu1": {"peau": "#f6d2b8", "haut": "#1f7a6b", "typeHaut": "chemise", "bas": "#5d4a3a", "cheveux": "#c9a15a", "coiffure": "courte", "accessoires": ["lunettes"], "numero": 1},
    "inconnu2": {"peau": "#6b4430", "haut": "#c0392b", "typeHaut": "tshirt", "bas": "#23283c", "cheveux": "#1a1a1a", "coiffure": "chignon", "numero": 2},
    "copain1": {"peau": "#b97a56", "haut": "#d9742b", "typeHaut": "sweat", "bas": "#2c3e50", "cheveux": "#1a1a1a", "coiffure": "courte", "numero": 2},
    "copain2": {"peau": "#f6d2b8", "haut": "#7a4fb0", "typeHaut": "tshirt", "bas": "#3b3b3b", "cheveux": "#c9a15a", "coiffure": "longue", "numero": 4},
    "ado3": {"peau": "#8d5a3b", "haut": "#d9742b", "typeHaut": "chemise", "bas": "#23283c", "cheveux": "#1a1a1a", "coiffure": "boucles", "numero": 3},
    "ado2": {"peau": "#8d5a3b", "haut": "#1f7a6b", "typeHaut": "tshirt", "bas": "#2c3e50", "cheveux": "#1a1a1a", "coiffure": "longue", "taille": 1.04, "numero": 2},
    "ado1": {"peau": "#8d5a3b", "haut": "#7a2f55", "typeHaut": "costume", "bas": "#7a2f55", "cheveux": "#1a1a1a", "coiffure": "courte", "taille": 1.1, "numero": 1},
    "exile": {"peau": "#f0c9a8", "haut": "#7b5e8b", "typeHaut": "sweat", "bas": "#2c3e50", "cheveux": "#7a4a26", "coiffure": "courte", "numero": 3},
    "pere-s": {"peau": "#f0c9a8", "haut": "#2c5aa0", "typeHaut": "chemise", "bas": "#5d6d7e", "cheveux": "#a0442b", "coiffure": "courte", "accessoires": ["lunettes"], "taille": 1.1, "numero": 1},
    "mere-s": {"peau": "#f0c9a8", "haut": "#1f7a6b", "typeHaut": "tshirt", "bas": "#4a4560", "cheveux": "#8a3a24", "coiffure": "chignon", "taille": 1.05, "numero": 2},
    "soeur1": {"peau": "#f0c9a8", "haut": "#c0392b", "typeHaut": "sweat", "bas": "#2c3e50", "cheveux": "#a0442b", "coiffure": "boucles", "numero": 1},
    "soeur2": {"peau": "#f0c9a8", "haut": "#d9742b", "typeHaut": "tshirt", "bas": "#2c3e50", "cheveux": "#a0442b", "coiffure": "courte", "taille": 0.94, "numero": 2},
    "soeur4": {"peau": "#f0c9a8", "haut": "#c0567f", "typeHaut": "tshirt", "bas": "#3b4a6b", "cheveux": "#a0442b", "coiffure": "longue", "taille": 0.62, "numero": 4},
    "treizieme": {"peau": "#eab892", "haut": "#8a3f8f", "typeHaut": "chemise", "bas": "#3b3b3b", "cheveux": "#d9d9d9", "coiffure": "chignon", "accessoires": ["lunettes"], "numero": 4},
    "ombre": {"peau": "#07090f", "haut": "#0a0d16", "typeHaut": "sweat", "bas": "#07090f", "chaussures": "#07090f", "cheveux": "#07090f", "coiffure": "bol"},
})
FILE = [("#b97a56", "#c0392b", "sweat", "#1a1a1a", "courte", 1.0, ()), ("#f6d2b8", "#2c5aa0", "chemise", "#d9d9d9", "courte", 1.02, ("moustache",)), ("#6b4430", "#d9742b", "tshirt", "#1a1a1a", "chignon", 1.0, ()),
        ("#f0c9a8", "#1f7a6b", "tshirt", "#e2c27a", "longue", 0.72, ()), ("#d9a27c", "#7a4fb0", "costume", "#2a1c14", "courte", 1.12, ("lunettes",)), ("#eab892", "#c0567f", "chemise", "#d9d9d9", "chignon", 0.94, ("lunettes",)),
        ("#8d5a3b", "#1f7ab0", "sweat", "#1a1a1a", "boucles", 1.05, ()), ("#f6d2b8", "#a8322c", "tshirt", "#a0442b", "bol", 0.66, ()), ("#b97a56", "#34495e", "costume", "#1a1a1a", "longue", 1.0, ()),
        ("#eab892", "#3f7d4f", "sweat", "#7a4a26", "courte", 1.1, ("casquette",)), ("#f0c9a8", "#7b5e3b", "chemise", "#4a2f1d", "courte", 0.98, ("moustache",)), ("#6b4430", "#c0392b", "tshirt", "#2a1c14", "boucles", 0.9, ())]
for i, (peau, haut, t, ch, co, ta, acc) in enumerate(FILE):
    persos[f"un{i + 1}"] = {"peau": peau, "haut": haut, "typeHaut": t, "bas": ["#23283c", "#5d6d7e", "#2c3e50"][i % 3], "cheveux": ch, "coiffure": co, "taille": ta, "accessoires": list(acc), "numero": 1}
plans = []


def p(id, x, z, rot, anim="idle", expr="neutre", y=0, **k):
    return {"id": id, "position": [x, y, z], "rotationY": rot, "anim": anim, "expression": expr, **k}


def cam(de, a, vers, vers2=None, fov=50):
    return {"de": [de, a], "vers": [vers, vers2 or vers], "fov": fov}


def va(de, a, u=(0, 1), mode=None):
    return {"de": de, "a": a, "u": list(u), **({"mode": mode} if mode else {})}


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


def essai(nom, avance=0.05):
    q = json.loads(json.dumps(next(q for q in essais["plans"] if q["nom"].startswith(nom))))
    c = q["camera"]
    return cam(c["de"], [round(a + (b - a) * avance, 2) for a, b in zip(c["de"], c["vers"])], c["vers"], None, c["fov"]), q["personnages"], q["objets"], q["reglagesDecor"]


# ---------------------------------------------------------------- 1. le monde (au soir)
c, q, o, r = essai("01-soir", 0.06)
FOULE = r["foules"]
plan("Dans cette ville, on naît avec un numéro.", "mur-soir", c, q, r=r)
c, q, o, r = essai("02")
plan("Le premier enfant, c'est le 1. Le deuxième, le 2. Le troisième, le 3.", "mur-soir", c, q)
plan("Les 1 se font gronder pour tout le monde.", "salon", cam([0.6, 5.6, 17.8], [0.5, 5.4, 16.6], [0.3, 3.1, 0], None, 50),
     [p("pere", -3.0, 1.2, 62, "pointe", "furieux"), p("frere1", -0.1, 1.2, 330, "idle", "triste", taille=0.98), p("frere2", 2.5, -0.8, -8, "idle", "rire", taille=0.76),
      p("frere3", 3.75, 1.7, -16, "idle", "rire", taille=0.62), p("petit4", 1.9, 3.8, -6, "idle", "rire", taille=0.5)],
     [ob("kit:food/plate-broken", -1.3, 0.03, 3.6, 20, taille=2.0)], sons=[son("casse", 0, 0.4)])
plan("Les 2 portent les vieux habits des 1.", "chambre", cam([0.1, 5.0, 13.6], [0.1, 4.8, 12.4], [0, 3.2, 0], None, 48),
     [p("aine", -2.1, -0.6, 14, "mains-hanches", "fier"), p("gros-pull", 1.9, 0.3, -10, "idle", "triste")])
plan("Les 3 n'ont aucune photo d'eux bébés.", "salon", cam([0.1, 8.0, 11.4], [0.1, 7.7, 10.4], [0.05, 2.7, 0.4], None, 48),
     [p("frere3", 0.05, -1.2, 0, "idle", "triste", taille=0.96)],
     [ob("grande-table", 0, 0, 1.6), ob("album-1", -1.95, 2.55, 1.7, 8, taille=0.8), ob("album-2", 0, 2.55, 1.9, 0, taille=0.8), ob("album-3", 1.95, 2.55, 1.7, -8, taille=0.8)], sons=[son("page", 0.1, 0.5)])
plan("Et le petit dernier a le droit à tout.", "bureau-maire", cam([0.3, 5.6, 9.4], [0.2, 5.4, 8.2], [0, 4.2, -2.6], None, 48),
     [p("dernier", 0, -2.0, 0, "assis", "rire", y=2.0, tient="cornet")])
plan("Toi, t'es lequel ?", "mur-soir", cam([0.2, 7.6, 17.0], [0.2, 7.0, 15.0], [0, 2.4, 0], None, 58), (),
     r={"foules": [{**FOULE[0], "centre": [0, -3.5], "vers": [0, 13], "expr": "neutre", "tourne": [0.25, 0.7]}]}, pauseApres=1.0, sons=[son("whoosh", 0.3, 0.3)])
c, q, o, r = essai("08", 0.12)
for x, g in zip(q, ("calin-D", "calin-G")):
    x.update(anim="idle", reaction={"a": 0.2, "anim": g, "expression": "content" if g == "calin-D" else "rire"}, expression="neutre", allume=va(0, 1, (0.38, 0.6)))
plan("Quand deux frères se serrent dans les bras, leurs numéros s'allument.", "mur-soir", c, q, sons=[son("vrai", 0.42, 0.5)])
plan("Un numéro ne se trompe jamais.", "mur-soir", cam([0, 3.6, 6.6], [0, 3.5, 5.8], [0, 3.1, -5], None, 52),
     [p("inconnu1", -1.3, -5.0, 20, "calin-D", "confus", reaction={"a": 0.55, "expression": "gene"}), p("inconnu2", 1.25, -4.9, -20, "calin-G", "content", reaction={"a": 0.55, "expression": "confus"})], sons=[son("faux", 0.55, 0.3)])
# ---------------------------------------------------------------- 2. le problème (de jour)
plan("Moi, je suis fils unique.", "mur", cam([0.4, 6.2, 5.6], [0.3, 6.6, 2.0], [0, 7.4, -22], [0, 7.6, -22], 60), [p("heros", 0, -5.4, 180, "marche", "neutre", deplacement=vers(0, -9.4, 0, 1))], flash=True)
plan("Et j'ai le numéro 2.", "mur", cam([0.25, 5.0, -1.6], [0.0, 3.9, 2.4], [0.0, 4.95, -5], [0.0, 3.3, -5], 48), [p("heros", 0, -5.0, 0, "idle", "gene")], pauseApres=0.8, sons=[son("bong", 0.4, 0.35)])
c, q, o, r = essai("12-trou")
plan("Sur le mur des familles, dans notre cadre, il y a un trou.", "mur", cam([2.2, 5.6, -5.6], [0.7, 5.75, -16.2], [-0.4, 4.3, -23], [0.0, 5.45, -23.5], 52), q)
c, q, o, r = essai("13")
plan("C'est une erreur. Ça arrive.", "mur", c, q, parlant="mere", pauseApres=0.2)
plan("En trois cents ans, ce n'est jamais arrivé.", "mur", cam([-1.4, 5.0, -8.6], [-1.0, 10.5, -3.0], [0.4, 6.2, -23], [0.6, 17.5, -23], 58), [p("heros", -1.6, -17.0, 172, "regarde-haut", "triste")], texteEcran="300 ANS")
plan("Au collège, on m'appelle « le numéro 2 de personne ».", "cour-foule", cam([0.2, 6.0, 15.4], [0.2, 5.5, 13.8], [0, 3.6, 0], None, 50),
     [p("heros", 0, 2.6, 0, "idle", "triste"), p("copain1", -3.3, -0.6, 58, "moque", "rire"), p("copain2", 3.3, -0.6, -58, "moque", "rire")], r={"numeros": True, "humeur_foule": {"expr": ["rire", "rire", "content"], "anim": ["idle", "moque"]}}, flash=True)
plan("C'est Kevin qui a trouvé le surnom. Le fils du maire.", "cour", cam([1.5, 3.3, 10.6], [1.2, 3.4, 9.2], [-0.1, 3.7, 0], None, 46),
     [p("kevin", 0, 0.6, 8, "mains-hanches", "malicieux"), p("copain1", -3.2, -2.4, 24, "idle", "rire"), p("copain2", 3.0, -2.4, -16, "idle", "rire")], r={"numeros": True})
plan("Même ton numéro 1, il t'a fui !", "cour", cam([0.4, 5.5, 14.6], [0.4, 5.3, 13.6], [0.2, 3.5, 0], None, 50),
     [p("kevin", 1.3, 0.2, 322, "idle", "malicieux", rotationFixe=True, deplacement=vers(2.7, 0.0, 0.8, 0.96), reaction={"a": 0.78, "expression": "peur"}), p("heros", -2.9, 0.4, 62, "idle", "colere", rotationFixe=True, deplacement=vers(-1.5, 0.3, 0.62, 0.8))],
     r={"numeros": True}, parlant="kevin", emotion=0.6, pauseApres=0.7)
FRITES = {"service": 2.0, "numeros": True}
plan("Et ma mère, à la cantine, lui sert toujours double ration de frites.", "cantine", cam([-0.8, 6.3, 9.6], [-0.7, 6.0, 8.2], [0.2, 3.7, -4], None, 50),
     [p("mere-cantine", -1.3, -5.5, 18, "tend", "content"), p("kevin", 2.5, -1.2, 224, "tend", "gene")], [ob("plateau-frites", 0.1, 2.62, -3.3, 12, taille=0.9)], r=FRITES, flash=True)
plan("À lui.", "cantine", cam([0, 6.9, 7.4], [0, 6.7, 6.4], [0, 4.0, 0], None, 44), [p("kevin", 0, 0, 0, "tend", "fier", tient="plateau-frites")], r=FRITES, sons=[son("boing", 0.1, 0.3)])
plan("Moi, j'ai des haricots.", "cantine", cam([0, 6.6, 6.7], [0, 6.4, 5.8], [0, 3.95, 0], None, 44), [p("heros", 0, 0, 0, "tend", "triste", tient="plateau-haricots")], r=FRITES, pauseApres=0.4)
# ---------------------------------------------------------------- 3. dix jours
plan("Mais cette année, c'est grave.", "mairie", cam([1.7, 3.0, 11.0], [1.4, 3.2, 9.6], [-0.3, 4.3, 0], None, 54), [p("heros", -0.3, 2.0, 8, "idle", "gene")], flash=True, sons=[son("bong", 0.1, 0.4)])
plan("À seize ans, tu te présentes à la mairie avec tous ceux qui sont nés avant toi.", "mairie", cam([0.2, 6.0, 15.0], [0.2, 5.6, 13.2], [0, 4.2, -3], None, 54),
     [p("ado3", 0, 1.6, 0, "idle", "content"), p("ado2", 2.6, -0.8, -8, "idle", "neutre"), p("ado1", -2.6, -0.8, 8, "mains-hanches", "fier")])
plan("S'il en manque un, tu quittes la ville.", "porte-ville", cam([0.5, 4.4, 14.4], [0.4, 4.3, 16.6], [0, 4.9, -8], None, 58),
     [p("exile", -0.4, 0.6, 0, "marche", "triste", tient="valise-main", deplacement=vers(-0.4, 4.6, 0, 1))], r={"grille": va(1, 0, (0.3, 0.62), "chute")}, sons=[son("choc-metal", 0.6, 0.9)], pauseApres=0.5)
CAL = [ob("calendrier", -2.0, 5.0, -6.8, taille=1.25)]
NU = {"affiches": False}
plan("J'ai seize ans dans dix jours.", "chambre", cam([1.3, 5.7, 5.2], [0.6, 5.6, 3.0], [-1.4, 4.9, -6.8], [-1.8, 5.1, -6.8], 52), [p("heros", 0.5, -2.9, 212, "idle", "gene")], CAL, r=NU, texteEcran="J-10", flash=True, sons=[son("tictac-lent", 0.1, 0.5)])
plan("Alors on a dix jours pour le trouver.", "chambre", cam([0.2, 5.4, 12.6], [0.3, 5.2, 11.2], [0, 3.6, -1], None, 48),
     [p("sarah", 1.9, -0.8, -24, "idle", "content"), p("heros", -2.0, -1.4, 40, "idle", "surpris")], CAL, r=NU, parlant="sarah")
plan("Sarah, c'est un 3. Chez elle, personne ne remarque quand elle disparaît.", "salon", cam([0, 5.6, 17.2], [0, 5.4, 16.2], [0, 3.3, 0], None, 48),
     [p("pere-s", -1.7, 0.4, 6, "idle", "content"), p("mere-s", 1.7, 0.4, -6, "idle", "content"), p("soeur1", -3.4, 2.6, 10, "idle", "rire"), p("soeur2", 3.2, 2.6, -10, "idle", "content"), p("soeur4", 0.0, 3.0, 0, "salut", "rire"),
      p("sarah", 0.1, 5.4, 4, "idle", "neutre", deplacement=vers(7.4, 5.8, 0.42, 0.85), reaction={"a": 0.2, "expression": "malicieux"})], sons=[son("clic", 0.95, 0.6)])
c, q, o, r = essai("27")
q[0]["position"][0] = 1.55                                  # affiche entière dans l'image
plan("On a collé des affiches partout.", "mur", c, q, o, r=r, flash=True)
QUEUE = [p(f"un{i + 1}", 0.9 + 0.55 * (-1) ** i, -0.6 - 2.35 * i, 0 - 6 * (-1) ** i, "salut" if i == 3 else "idle", ["content", "neutre", "fier", "rire", "neutre", "content"][i % 6]) for i in range(12)]
plan("Douze numéros 1 sont venus.", "rue-jour", cam([-2.6, 9.0, 11.4], [-2.4, 10.4, 11.4], [0.3, 2.9, -5], [0.4, 2.7, -8], 52), [p("heros", -2.4, 3.6, 150, "idle", "surpris")] + QUEUE, texteEcran="12")
plan("Je les ai tous serrés dans mes bras. Rien ne s'est allumé.", "rue-jour", cam([0.1, 4.0, 8.2], [0.1, 3.9, 7.2], [0, 3.4, -2], None, 50),
     [p("heros", -1.25, -1.6, 20, "calin-D", "content", reaction={"a": 0.6, "expression": "triste"}), p("un2", 1.25, -1.5, -20, "calin-G", "content"), p("un1", -3.4, -6.0, 20, "idle", "neutre"), p("un3", 3.2, -6.2, -20, "idle", "neutre")], pauseApres=0.3)
plan("La treizième n'était même pas un 1. Elle voulait juste un câlin.", "rue-jour", cam([-0.4, 3.9, 6.6], [-0.3, 3.8, 5.7], [0.1, 3.5, -2], None, 50),
     [p("heros", 1.2, -1.6, -20, "calin-G", "gene"), p("treizieme", -1.25, -1.5, 20, "calin-D", "rire")], sons=[son("boing", 0.5, 0.25)])
CLAQUE = [0.28, 0.41, 0.54, 0.67, 0.8]
ORDRE = (("kevin", "colere"), ("factrice", "gene"), ("prof", "colere"), ("fleuriste", "gene"), ("hugo", "triste"))
plan("Mais cinq autres ont refusé.", "portes", cam([0, 11.4, 25.4], [0, 11.4, 24.6], [0, 11.4, 0], None, 52),
     [p(n, x, -1.9, 0, "idle", e, y=y) for (n, e), (x, y) in zip(ORDRE, ((0, 15.2), (-3.1, 7.6), (3.1, 7.6), (-3.1, 0), (3.1, 0)))],
     r={"claque": CLAQUE}, sons=[son("porte-ferme", u - 0.02, 0.8) for u in CLAQUE], pauseApres=0.9, flash=True)
TABLEAU = cam([0, 5.6, 12.6], [0, 5.7, 12.0], [0, 5.6, -6.7], [0, 5.7, -6.7], 45)
NOMS = [0.03, 0.141, 0.316, 0.53, 0.745]  # calés sur la voix du 27/12 (début de chaque nom / durée du plan)
plan("Kevin. La factrice. Le prof de sport. La fleuriste. Et Hugo, mon meilleur ami.", "enquete", TABLEAU, (), r={"epingles": NOMS}, sons=[son("coup", u, 0.5) for u in NOMS])
plan("L'un des cinq te cache quelque chose.", "enquete", cam([-0.3, 8.0, 10.2], [-0.2, 7.8, 9.0], [0.1, 5.3, -5], None, 52), [p("sarah", 2.0, -2.0, -14, "idle", "confus")], parlant="sarah")
plan("À ton avis, c'est qui ?", "enquete", cam([0, 6.4, 9.8], [0, 6.4, 8.6], [0, 6.35, -6.7], None, 47), pauseApres=1.0, sons=[son("question", 0.5, 0.3)])
# ---------------------------------------------------------------- 4. le mot
SOIR = {"affiches": "arrachees"}
plan("Le soir, ma mère a vu les affiches. Elle les a toutes arrachées.", "mur-soir", cam([2.4, 5.9, -4.6], [2.0, 5.7, -6.0], [0.2, 3.2, -18], None, 54), [p("mere", 0.5, -15.4, 16, "tend", "triste", tient="affiche-dechiree")],
     [ob("affiche-morceaux", 0.4, 0, -12.8), ob("affiche-morceaux", -4.0, 0, -16.0, 130)], r=SOIR, flash=True, sons=[son("tissu", 0.55, 0.6)])
plan("Arrête de chercher. S'il te plaît.", "mur-soir", cam([-0.7, 5.0, -8.2], [-0.6, 4.95, -9.0], [0.45, 4.2, -15], None, 46), [p("mere", 1.0, -15.0, -10, "idle", "triste")], r=SOIR, parlant="mere", emotion=0.4, pauseApres=0.4)
plan("Elle n'a pas dit : « Il n'existe pas. »", "mur-soir", cam([-0.9, 5.0, -5.4], [-0.6, 4.9, -6.2], [0.1, 4.4, -12], None, 42), [p("heros", 0.1, -12.0, -10, "idle", "confus")], r=SOIR, refaire=1)
plan("Elle a dit : « Arrête. »", "mur-soir", cam([-2.6, 6.4, -17.2], [-2.3, 6.2, -15.8], [0.4, 3.4, 4], None, 54), [p("heros", -1.6, -9.0, 10, "idle", "triste"), p("mere", 1.9, -3.0, 0, "marche", "triste", deplacement=vers(2.6, 5.0, 0, 1))], r=SOIR, pauseApres=0.8, refaire=1)
plan("Cette nuit-là, on a sonné à la porte.", "chambre-nuit", cam([-2.0, 6.2, 5.8], [-2.6, 5.9, 4.6], [-5.8, 3.3, -3.4], None, 50), [p("heros-nuit", -7.2, -3.2, 52, "assis", "endormi", y=1.15, reaction={"a": 0.45, "expression": "surpris"})],
     r={**NU, "veilleuse": [-3.6, 6.4, 1.2]}, flash=True, sons=[son("sonnerie-courte", 0.42, 0.6)])
plan("Personne. Juste un paquet.", "rue-nuit", cam([0.9, 6.6, 12.0], [0.7, 6.3, 10.4], [0.2, 2.5, -2], [0.3, 2.0, -2], 54), [p("heros-nuit", -1.5, 3.2, 160, "idle", "confus")], [ob("seuil", 0, 0, 3.6), ob("paquet", 1.0, 0.02, 0.2, 14)], r={"appoint": [[1.4, 5.2, 0.8, 9, "#ffd9a0"]]})
plan("Dedans, une vieille veste. Usée aux coudes.", "chambre-nuit", cam([0.3, 5.4, 8.8], [0.2, 5.0, 7.0], [0, 3.6, 0], None, 46), [p("heros-nuit", 0, -0.6, 0, "tend", "confus", tient="veste")], [ob("paquet", 3.0, 0, -1.4, -20)], r=NU, sons=[son("tissu", 0.15, 0.6)])
plan("Les 2 portent toujours les vieux habits des 1.", "chambre-nuit", cam([0.9, 5.7, 6.4], [0.5, 5.5, 4.8], [0, 4.4, 0], [0, 4.7, 0], 44), [p("heros-nuit", 0, -0.6, 4, "tend", "triste", tient="veste", reaction={"a": 0.6, "expression": "surpris"})], r=NU, pauseApres=0.4)
plan("Mon numéro 1 était vivant. Et il savait où j'habitais.", "rue-nuit", cam([-1.5, 6.9, 9.8], [-1.2, 6.6, 8.2], [-0.2, 3.3, -12], None, 46), [p("ombre", -2.7, -3.4, 165, "idle", "neutre"), p("heros-nuit", 1.0, -11.2, -14, "idle", "gene")],
     [ob("seuil", 1.0, 0, -13.2, 180)], sons=[son("vent", 0.1, 0.25)])
plan("Dans la poche, il y avait un mot.", "chambre-nuit", cam([1.1, 4.2, 5.4], [0.9, 3.7, 4.0], [0.25, 3.2, 1.2], [0.4, 2.7, 1.4], 42), [p("heros-nuit", 0, -0.6, 0, "tend", "confus", tient="veste-mot")], r=NU, sons=[son("page", 0.4, 0.6)])
LU = {**NU, "appoint": [[-2.5, 6.5, 6.0, 14, "#ffe3b8"]]}
MOT = ob("mot", 0, 4.6, 0.6)
plan("« Ne dis rien à maman. »", "chambre-nuit", cam([0.0, 4.5, 8.4], [0.0, 4.5, 7.9], [0.0, 4.2, 0.6], None, 42), (), [MOT], r=LU, pauseApres=0.4, refaire=1)
plan("Pas « ta maman ».", "chambre-nuit", cam([0.5, 4.95, 3.6], [0.35, 4.9, 3.0], [0, 4.72, -0.6], None, 40), [p("heros-nuit", 0, -0.6, 6, "idle", "gene")], r=NU, pauseApres=0.8, refaire=1)
plan("« Maman ».", "chambre-nuit", cam([0.1, 4.4, 6.6], [0.32, 4.2, 4.3], [0.1, 4.2, 0.6], [0.32, 4.1, 0.6], 42), (), [MOT], r=LU, pauseApres=2.2, noir=[0.42, 0.56], texteEcran="J-9", texteEcranA=0.6, sons=[son("bong", 0.6, 0.6)])

amb = lambda s, a, b, v: {"fichier": f"sons/{s}.wav", "dePlan": a, "aPlan": b, "volume": v, "boucle": True}
n = lambda t: next(i for i, q in enumerate(plans, 1) if q["texte"].startswith(t))
script = {"titre": "Je suis fils unique… et j'ai le numéro 2. PARTIE 1. C'est qui, à ton avis ? 👇", "sousTitres": "groupes", "echantillons": 4, "personnages": persos, "plans": plans,
          "ambiances": [amb("vent", n("Le soir, ma"), n("Elle a dit"), 0.05), amb("nuit", n("Cette nuit"), n("Pas «"), 0.10)]}
(RACINE / "scripts" / "numero2-ep1.json").write_text(json.dumps(script, ensure_ascii=False, indent=1))
print(len(plans), "plans,", sum(len(q["texte"]) for q in plans), "caractères")
