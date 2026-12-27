"""Écrit scripts/soleil-bloque.json (tous les plans de « une dispute bloque le soleil »). `python blender/ecrire_soleil.py`
Repère et réglages : voir l'en-tête de decors_soleil.py. Script : scripts/brouillons/soleil-bloque.md.
Caméra tournée vers la mairie (+z) : x > 0 est à GAUCHE de l'image. Vers le soleil (-z) : x > 0 est à droite."""
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
essais = json.loads((RACINE / "blender" / "controle" / "soleil" / "controle-soleil.json").read_text())
persos = essais["personnages"]
JUM = {"peau": "#f0c9a8", "typeHaut": "pyjama", "cheveux": "#d98a3a", "coiffure": "boucles", "taille": 0.86}
persos["jumeau-a"] = {**JUM, "haut": "#7fa8e0", "bas": "#7fa8e0"}
persos["jumeau-b"] = {**JUM, "haut": "#f0cf78", "bas": "#f0cf78"}
persos["dame"] = {"peau": "#8d5a3c", "haut": "#e7b23c", "typeHaut": "chemise", "bas": "#3b4a6b", "cheveux": "#1a1a1a", "coiffure": "longue"}
persos["facteur"] = {"peau": "#eab892", "haut": "#4f8fc4", "typeHaut": "chemise", "bas": "#2c3e50", "cheveux": "#5a3a22", "coiffure": "courte", "accessoires": ["moustache"]}
plans = []


def p(id, x, z, rot, anim="idle", expr="neutre", y=0, **k):
    return {"id": id, "position": [x, y, z], "rotationY": rot, "anim": anim, "expression": expr, **k}


def cam(de, a, vers, vers2=None, fov=50):
    return {"de": [de, a], "vers": [vers, vers2 or vers], "fov": fov}


def va(de, a, u=(0, 1), mode=None):
    return {"de": de, "a": a, "u": list(u), **({"mode": mode} if mode else {})}


def son(nom, a=0.0, volume=0.6):
    return {"son": nom, "a": a, "volume": volume}


def foule(x, z, n, rayon, vers, expr=None, **k):
    return {"centre": [x, z], "n": n, "rayon": rayon, "vers": list(vers), **({"expr": expr} if expr else {}), **k}


def plan(texte, camera, personnages=(), objets=(), decor="soleil", r=None, **k):
    q = {"texte": texte, "decor": decor, "cadrage": "large", "mouvement": "avant", "camera": camera,
         "personnages": list(personnages), "reglagesDecor": r or {}, "flash": False}
    if objets:
        q["objets"] = list(objets)
    plans.append({**q, **k})


def essai(nom, avance=0.05):
    """Plan d'essai validé : même cadre au départ, puis la caméra avance un peu (part de la distance)."""
    q = json.loads(json.dumps(next(q for q in essais["plans"] if q["nom"].startswith(nom))))
    c = q["camera"]
    c["de"] = [c["de"], [round(a + (b - a) * avance, 2) for a, b in zip(c["de"], c["vers"])]]
    c["vers"] = [c["vers"], c["vers"]]
    return q["camera"], q["personnages"], q["objets"], q["reglagesDecor"]


AVANT = {"craie": False}                              # avant le plan 8 : pas encore de ligne
PASSE = {"craie": False, "draps": False}              # il y a onze jours : pas de couvertures aux fenêtres
# ---------------------------------------------------------------- 1. le monde
c, q, o, r = essai("01", 0.03)
plan("Dans cette ville, une dispute bloque le soleil.", c, q, r=r)
plan("Tant que deux personnes sont fâchées, il ne se couche pas.", cam([2.7, 3.0, 8.4], [2.4, 3.0, 7.0], [-0.95, 5.0, -7.2], None, 56),
     [p("heros", -3.5, -6.4, 292, "bras-croises", "furieux"), p("sarah", 1.6, -7.8, 58, "bras-croises", "furieux")], r=AVANT)
c, q, o, r = essai("03")
plan("D'habitude, on fait la paix avant le dîner.", c, q, o, r=PASSE)
plan("Mais là, il fait jour depuis onze jours.", cam([-1.7, 2.3, -3.7], [-2.2, 2.65, -5.7], [-5.0, 5.35, -17], None, 46), r=AVANT, texteEcran="JOUR 11", sons=[son("tictac-lent", 0, 0.5)], pauseApres=0.2)
plan("Kevin a bronzé en dormant. D'un seul côté.", cam([1.2, 5.4, -14.6], [1.2, 5.2, -13.6], [1.0, 3.0, 2], None, 50),
     [p("kevin-bronze", -0.2, 0.2, 176, "idle", "neutre", reaction={"a": 0.55, "expression": "gene", "anim": "haussement"})],
     [{"type": "transat", "position": [3.7, 0, 5.6], "rotationY": 200}], r=AVANT)
plan("Hugo est en retenue jusqu'à ce soir. Depuis onze jours.", cam([0.2, 6.4, 12.6], [0.2, 6.1, 11.2], [0, 3.9, -6], None, 52),
     [p("hugo", 2.9, -4.6, 350, "idle", "triste", tient="baton-craie", reaction={"a": 0.6, "expression": "endormi"})], decor="classe", texteDecor=" ", r={"eleves": False, "batons": 11}, sons=[son("craie", 0.1, 0.4)])
plan("Et plus on est fatigués, plus on se dispute.", cam([0.4, 6.0, -17.0], [0.3, 5.7, -15.6], [0, 3.2, 1], None, 50),
     [p("dame", 2.7, -0.4, 262, "pointe", "furieux"), p("facteur", -2.7, -0.4, 98, "pointe", "furieux")],
     r={**AVANT, "foules": [foule(5, 9, 4, 3.0, (-6, 9), "colere", anim="bras-croises"), foule(-5, 9, 4, 3.0, (6, 9), "colere", anim="bras-croises")]}, sons=[son("grogne", 0.2, 0.4)])
# ---------------------------------------------------------------- 2. le maire
c, q, o, r = essai("08")
plan("Alors le maire a tracé une ligne au bord d'une ombre.", c, q, r=r, sons=[son("craie", 0.1, 0.6), son("craie", 0.5, 0.6)])
plan("Si l'ombre bouge, on est sauvés !", cam([2.6, 5.4, -3.6], [2.5, 5.0, -2.6], [2.4, 3.0, 7], None, 52), [p("maire", 3.4, 7.2, 196, "bras-leves", "content")],
     r={"foules": [foule(-4.6, 13, 5, 3.0, (1, 7)), foule(6.6, 14.5, 4, 2.6, (1, 7))]}, parlant="maire", emotion=0.6)
plan("Et il a réconcilié tout le monde. De force.", cam([0.9, 5.8, -17.6], [0.8, 5.5, -16.6], [0.8, 3.0, 0], None, 52),
     [p("maire", 5.8, 0, 270, "pousse", "determine", rotationFixe=True, deplacement={"vers": [3.5, 0, 0], "debut": 0, "fin": 0.75, "anim": "pousse"}),
      p("dame", 3.1, 0, 270, "bras-croises", "colere", rotationFixe=True, deplacement={"vers": [0.8, 0, 0], "debut": 0, "fin": 0.75, "anim": "bras-croises"}),
      p("facteur", -2.4, 0, 90, "bras-croises", "colere", reaction={"a": 0.7, "expression": "gene"})], sons=[son("pierre", 0.05, 0.4)])
# recul : les voisins, puis les jumeaux, puis le monsieur et son chat entrent dans l'image, deux par deux
plan("Les voisins. Les jumeaux. Même un monsieur et son chat.", cam([0.2, 4.8, 0.8], [0.2, 6.8, -17.2], [0.1, 3.4, 10], [0.1, 2.9, 0], 52),
     [p("voisin", 1.75, 9.5, 262, "tend", "gene"), p("voisine", -1.75, 9.5, 98, "tend", "gene"),
      p("jumeau-a", 2.5, 3.2, 215, "bras-croises", "colere"), p("jumeau-b", -2.5, 3.2, 145, "bras-croises", "colere"),
      p("monsieur", 2.9, -2.4, 215, "bras-croises", "colere"), p("maire", 0, 13.5, 180, "applaudit", "content")],
     [{"type": "chat", "position": [-2.7, 0, -2.4], "rotationY": 150, "taille": 1.4}])
plan("Deux cents réconciliations. L'ombre n'a pas bougé.", cam([4.2, 6.6, 17.6], [3.6, 5.6, 16.2], [-0.1, 1.5, 5.4], None, 52),
     [p("maire", -2.5, 4.6, 62, "regarde-bas", "triste")], sons=[son("faux", 0.75, 0.35)], pauseApres=0.3)
c, q, o, r = essai("13")
q[1].update(position=[5.6, 0, 13.5], deplacement={"vers": [-6.6, 0, 13.5], "debut": 0, "fin": 1, "anim": "marche"})
plan("Le maire grignotait des biscottes. Il disait que c'était un régime.", c, q, r=r)
plan("Sur sa liste, il restait deux noms. Sarah. Et moi.", cam([0.2, 5.6, -9.6], [0.1, 5.4, -8.4], [0, 3.8, 3], None, 50),
     [p("maire", 0, 0, 182, "lit", "confus", tient="liste"), p("sarah", 3.4, 11.0, 120, "bras-croises", "furieux"), p("heros", -3.4, 11.0, 240, "bras-croises", "furieux")], pauseApres=0.3)
# ---------------------------------------------------------------- 3. le secret
plan("Sarah, c'était ma meilleure amie.", cam([0.3, 5.4, -15.6], [0.2, 5.1, -14.4], [0, 3.4, 0], None, 48),
     [p("heros", 1.9, 0, 205, "idle", "rire"), p("sarah", -1.9, 0, 155, "idle", "content")], r=PASSE, flash=True)
plan("Il y a onze jours, à la boulangerie, je lui ai confié un secret.", cam([0.2, 5.9, 18.4], [0.1, 5.6, 17.0], [0, 3.6, 0], None, 50),
     [p("heros", -2.6, 2.4, 66, "idle", "gene"), p("sarah", 2.6, 2.4, 294, "idle", "neutre"), p("boulangere", -0.5, -5.0, 180, "idle", "neutre")], decor="boulangerie")
plan("J'ai peur du noir.", cam([0.8, 5.1, 10.6], [0.6, 5.0, 9.8], [-1.45, 4.1, 2], None, 46),
     [p("heros", -2.6, 2.4, 40, "idle", "gene"), p("boulangere", -0.5, -5.0, 180, "idle", "neutre")], decor="boulangerie", pauseApres=0.4)
plan("Une heure après, toute la ville le savait.", cam([0.4, 8.6, -14.4], [0.3, 7.6, -12.8], [0, 3.0, 1], None, 54), [p("heros", 0, -2.4, 180, "idle", "triste")],
     r={**PASSE, "foules": [foule(0, 5.4, 11, 6.0, (0, -2.4), ["rire", "rire", "content"], pyjama=False, anim="moque", aplat=0.6)]}, flash=True)
plan("Ce n'est pas moi !", cam([3.2, 5.4, -8.8], [2.7, 5.2, -8.0], [-0.9, 3.9, 0], None, 44), [p("sarah", -1.3, 0, 150, "idle", "triste"), p("heros", 3.0, -3.2, 318, "idle", "colere")],
     r=PASSE, parlant="sarah", emotion=0.6)
plan("Je ne l'ai pas crue. Elle était la seule à savoir.", cam([0, 5.5, -15.0], [0, 5.3, -13.8], [-0.2, 3.5, 0], None, 48),
     [p("heros", 1.6, -3.2, 192, "bras-croises", "colere"), p("sarah", -2.4, 4.4, 165, "idle", "triste")], r=PASSE)
# ---------------------------------------------------------------- 4. le pardon
BALCON = (15.0, 0.0)
FENETRE = foule(4.2, -5.6, 13, 5.2, BALCON, ["endormi", "triste", "colere", "gene"])
plan("Ce matin, toute la ville est venue sous ma fenêtre. En pyjama.", cam([17.0, 14.4, 11.4], [16.6, 14.0, 10.6], [10.6, 5.6, -3], None, 62),
     [p("heros", 14.7, 0.4, 250, "idle", "gene", y=6.4), p("maire", 9.2, -2.2, 72, "tend", "triste")], r={"foules": [FENETRE], "sans_arbre": 1}, flash=True)
plan("Il le fait exprès ! Il a peur de la nuit !", cam([13.6, 6.0, -6.2], [13.0, 5.8, -5.4], [7.4, 3.9, 1.0], None, 46), [p("kevin-nuit", 8.0, 0.4, 128, "pointe", "colere", parle=True)],
     r={"foules": [foule(2.6, 6.0, 7, 4.0, BALCON, ["colere", "endormi", "triste"])]}, parlant="kevin", emotion=0.6)
plan("Pardonne-lui, qu'on dorme !", cam([14.0, 6.6, -5.0], [13.4, 6.3, -4.4], [8.6, 3.7, 0.6], None, 46), [p("maire", 9.0, 0.2, 132, "tend", "triste")],
     r={"foules": [foule(3.0, 6.0, 7, 4.2, BALCON, ["endormi", "triste", "gene"])]}, parlant="maire", emotion=0.6)
plan("Mais elle ne s'était même pas excusée.", cam([7.4, 8.6, -6.6], [8.2, 8.8, -5.8], [15.0, 10.0, 0], None, 44), [p("heros", 14.7, 0, 232, "bras-croises", "colere", y=6.4)])
plan("Tu pardonnerais, toi ?", cam([4.0, 4.9, -13.4], [4.0, 4.8, -12.2], [4.0, 4.1, -6], None, 40), [p("sarah", 4.0, -6.0, 180, "idle", "triste")],
     r={"foules": [foule(4, 7, 7, 4.6, (4, -6), ["triste", "gene", "endormi"])]}, pauseApres=1.0)
FACE = {"foules": [foule(6.4, 9.6, 5, 3.2, (0.6, 0), ["triste", "gene", "endormi"]), foule(-6.0, 9.6, 5, 3.2, (0.6, 0), ["triste", "gene", "endormi"])]}
plan("Moi, j'ai triché.", cam([-0.6, 5.0, -7.4], [-0.3, 4.9, -6.6], [2.2, 4.1, 0], None, 40), [p("heros", 2.4, 0, 205, "idle", "malicieux")], r=FACE)
plan("C'est bon, je te pardonne.", cam([0.2, 5.6, -16.4], [0.1, 5.4, -15.2], [0, 3.4, 0], None, 50),
     [p("heros", 2.4, 0, 240, "tend", "content"), p("sarah", -2.4, 0, 120, "bras-croises", "confus")], r=FACE, parlant="heros")
c, q, o, r = essai("28")
r["foules"][1]["centre"] = [-10.0, 1.6]              # plus à gauche : aucune ombre de figurant ne doit dépasser la craie
q[0]["position"] = [-4.8, 0, 8.6]
plan("Tout le monde a regardé l'ombre.", c, q, r=r, pauseApres=0.9)
plan("Rien. On ne ment pas au soleil.", cam([1.4, 3.6, 2.6], [1.0, 3.6, 1.2], [-2.2, 5.6, -13], None, 56), [p("heros", -0.9, -8.0, 192, "idle", "gene")], pauseApres=0.3)
# ---------------------------------------------------------------- 5. la cave (gardée telle quelle)
c, q, o, r = essai("31")
plan("Alors le maire nous a enfermés dans sa cave. Le seul endroit noir de la ville.", cam([-0.4, 5.6, 13.4], [-0.3, 5.4, 12.2], [0.5, 3.8, -3], None, 56),
     [p("heros", -2.6, -0.6, 128, "idle", "peur"), p("sarah", 2.0, 0.2, 165, "idle", "gene")], decor="cave", r={"porte": va(1, 0, (0.15, 0.5), "chute")}, sons=[son("grince", 0.12, 0.4), son("porte-ferme", 0.48, 0.9), son("loquet", 0.56, 0.6)])
q[0].update(anim="frissonne", reaction={"a": 0.55, "anim": "donne-main-D", "expression": "surpris"})
q[1].update(anim="idle", reaction={"a": 0.5, "anim": "donne-main-G"})
plan("Je tremblais. Et une main a pris la mienne.", c, q, decor="cave", pauseApres=0.4)
plan("Moi aussi, j'ai peur du noir.", cam([0.0, 5.0, 7.0], [0.3, 4.9, 6.2], [1.6, 3.9, -1.2], None, 48),
     [p("heros", -2.2, -1.2, 40, "donne-main-D", "surpris"), p("sarah", 2.0, -1.2, -12, "donne-main-G", "gene")], decor="cave", parlant="sarah", emotion=0.4, pauseApres=0.3)
plan("Tu crois vraiment que je l'aurais répété ?", cam([-4.6, 5.3, 6.0], [-4.1, 5.2, 5.4], [1.4, 3.9, -1.2], None, 48),
     [p("heros", -2.2, -1.2, 62, "idle", "gene"), p("sarah", 2.0, -1.2, 318, "idle", "triste")], decor="cave", parlant="sarah", pauseApres=0.4)
plan("Quand on est sortis, on n'était plus fâchés.", cam([-6.2, 5.6, 2.6], [-6.4, 5.4, 1.8], [-7.6, 3.5, 20], None, 52),
     [p("heros", -9.1, 21.6, 180, "marche-main-G", "content", deplacement={"vers": [-9.1, 0, 14.6], "debut": 0, "fin": 1, "anim": "marche-main-G"}),
      p("sarah", -4.9, 21.6, 180, "marche-main-D", "content", deplacement={"vers": [-4.9, 0, 14.6], "debut": 0, "fin": 1, "anim": "marche-main-D"})])
plan("Et l'ombre n'avait pas bougé.", cam([0.6, 13.0, 26.0], [0.6, 12.2, 24.4], [0.6, 1.6, 5], None, 54),
     [p("heros", -1.5, 13.5, 180, "donne-main-G", "surpris"), p("sarah", 2.7, 13.5, 180, "donne-main-D", "surpris"), p("maire", 5.4, 5.6, 340, "idle", "triste")],
     r={"foules": [foule(-6.2, 2.0, 6, 3.4, (0.6, 14)), foule(7.6, -0.6, 6, 3.4, (0.6, 14))]}, pauseApres=0.8)
# ---------------------------------------------------------------- 6. les biscottes
plan("Donc quelqu'un d'autre était fâché.", cam([0.4, 5.4, -13.6], [0.3, 5.2, -12.4], [0, 3.6, 3], None, 46),
     [p("sarah", 1.7, -1.0, 236, "idle", "confus"), p("maire", -2.4, 6.6, 172, "grignote", "gene", tient="biscotte")], pauseApres=0.3)
plan("Pourquoi vous n'achetez plus de pain ?", cam([0.2, 5.7, -16.0], [0.1, 5.5, -14.8], [0, 3.4, 0.6], None, 50),
     [p("sarah", 2.5, 0, 240, "pointe", "colere"), p("maire", -2.4, 0.8, 140, "grignote", "gene", tient="biscotte", reaction={"a": 0.6, "expression": "peur"})], parlant="sarah")
plan("J'ai entendu ton secret, petit. Je ne l'ai dit qu'à lui.", cam([4.4, 5.5, -8.6], [3.8, 5.3, -7.8], [-0.9, 3.8, 1], None, 44),
     [p("boulangere", -1.3, 1.0, 152, "idle", "gene", tient="baguette", reaction={"a": 0.5, "expression": "triste"}), p("heros", 3.4, -2.4, 318, "idle", "surpris")], parlant="boulangere")
plan("Il avait juré de se taire.", cam([-0.2, 5.4, -13.6], [-0.2, 5.2, -12.4], [0, 3.6, 2], None, 48),
     [p("boulangere", 1.9, 0, 215, "idle", "colere", tient="baguette"), p("maire", -2.5, 5.4, 195, "idle", "gene")], parlant="boulangere")
plan("Le maire avait fait dire pardon à deux cents personnes. Lui, il ne l'avait jamais dit.", cam([0.4, 13.5, -15.5], [0.3, 8.0, -9.5], [0, 2.6, 2], [0, 3.6, 2], 52),
     [p("maire", 0, 0, 180, "idle", "triste")], r={"foules": [foule(0, 7.6, 13, 7.0, (0, 0), ["neutre", "triste", "colere"], aplat=0.6)]})
c, q, o, r = essai("41")
c = cam([0.8, 5.7, -9.4], [0.7, 5.4, -8.0], [0.4, 3.3, 6.6], None, 50)
q[1].update(anim="idle", expression="triste", reaction={"a": 0.55, "anim": "tend", "expression": "content"})
plan("Pardon.", c, q, r=r, parlant="maire", pauseApres=1.4)
plan("J'aurais pu leur en vouloir. Mais j'avais trop sommeil.", cam([0.2, 5.4, -14.4], [0.1, 5.2, -13.2], [0, 3.6, 0], None, 48),
     [p("heros", 1.9, 0, 190, "idle", "neutre", reaction={"a": 0.55, "expression": "endormi"}), p("sarah", -1.9, 0, 165, "idle", "content")])
c, q, o, r = essai("43")
plan("Et l'ombre a dépassé la ligne.", c, r={"haut": va(1, 0.9, (0.1, 0.9))}, sons=[son("vrai", 0.8, 0.3)], pauseApres=0.8)
# ---------------------------------------------------------------- 7. la nuit
c, q, o, r = essai("44")
plan("Le soleil s'est couché. Toute la ville s'est endormie sur place.", c, q, r={**r, "haut": va(0.62, 0.02, (0, 0.9))}, pauseApres=0.4)
c, q, o, r = essai("45")
plan("Sauf nous deux. Il faisait noir. Elle n'a pas lâché ma main.", c, q, r=r, pauseApres=0.6)
c, q, o, r = essai("46")
plan("Et de l'autre côté de la Terre, le soleil s'est levé.", c, decor="soleil-enface", r={**r, "haut": va(0.22, 0.68)}, flash=True, pauseApres=0.2)
plan("Ça faisait onze jours qu'ils attendaient qu'on se parle.", cam([0.4, 7.6, -19.0], [0.3, 7.0, -17.4], [0, 3.0, 0], None, 50),
     [p("loin1", 0, -4.6, 182, "ebloui", "content"), p("loin0", 3.3, 0.2, 192, "idle", "surpris", tient="lanterne"), p("loin2", -3.3, 0.2, 168, "idle", "content", tient="lanterne"),
      p("loin3", 1.9, 4.8, 186, "idle", "surpris"), p("loin4", -1.9, 4.8, 174, "ebloui", "content")], decor="soleil-enface", r={"craie": False, "haut": va(0.68, 0.76)}, pauseApres=1.8)

amb = lambda s, a, b, v: {"fichier": f"sons/{s}.wav", "dePlan": a, "aPlan": b, "volume": v, "boucle": True}
n = lambda t: next(i for i, q in enumerate(plans, 1) if q["texte"].startswith(t))
script = {
    "titre": "Dans cette ville, le soleil ne se couche pas tant que deux personnes sont fâchées. Tu pardonnerais sans excuses, toi ? ☀️",
    "sousTitres": "groupes", "echantillons": 4, "personnages": persos, "plans": plans,
    "ambiances": [amb("vagues", 1, 4, 0.06), amb("vent", n("Alors le maire a"), n("Rien."), 0.04), amb("nuit", n("Le soleil s'est"), n("Sauf"), 0.12)],
}
(RACINE / "scripts" / "soleil-bloque.json").write_text(json.dumps(script, ensure_ascii=False, indent=1))
print(len(plans), "plans,", sum(len(q["texte"]) for q in plans), "caractères")
