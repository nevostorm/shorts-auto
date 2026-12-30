"""Série « Passant », épisode 1 : plans d'essai de la chambre et du village (images fixes à valider par Pierre).
  python blender/controle/passant/faire_controle.py            écrit controle-passant.json
  python blender/controle/passant/images_ecran.py              refait les images du jeu affichées sur l'écran (blender/images/passant)
  python blender/images_fixes.py blender/controle/passant/controle-passant.json 0 1 <dossier>
Numéros entre crochets = numéros des plans dans le script. Ces plans seront repris tels quels dans ecrire_passant_ep1.py."""
import json
import math
from pathlib import Path

ICI = Path(__file__).resolve().parent
ORDRE = []
H = {"peau": "#eab892", "haut": "#348ed7", "typeHaut": "sweat", "bas": "#23283c", "cheveux": "#5a3a22", "coiffure": "boucles"}
T = lambda peau, haut, cheveux, coiffure, *acc, **k: {"peau": peau, "haut": haut, "typeHaut": "tunique", "bas": "#5b4632", "chaussures": "#4a3020", "cheveux": cheveux, "coiffure": coiffure, "accessoires": list(acc), **k}
persos = {
    "heros": {**H, "mot": "Passant"},
    "heros-chambre": {**H, "accessoires": ["casque"]},
    "ancien": T("#d9a27c", "#8d8d4a", "#7a4a26", "bol", mot="Passant"),
    "forgeron": T("#eab892", "#d9c08a", "#2a1c14", "aucune", "moustache", "tablier-#8a5534", mot="Forgeron", taille=1.12),
    "garde": {**T("#b97a56", "#5a6fa0", "#2a1c14", "courte", "casque-fer", "moustache"), "typeHaut": "armure", "liseré": "#5a6fa0", "mot": "Garde", "motHaut": 0.1},
    "boulangere": T("#f6d2b8", "#c96f5e", "#c9a15a", "chignon", "tablier-#f3ead9", mot="Boulangère"),
    "passante": T("#eab892", "#4d8288", "#a0442b", "aucune", "coiffe-#f3ead9", mot="Couturière"),
    "meunier": T("#f6d2b8", "#b98a3e", "#e2c27a", "courte", "chapeau-paille-#5a6fa0", mot="Meunier"),
    "bucheron": T("#8d5a3b", "#9c4a3c", "#1a1a1a", "courte", "capuche-#5d6b3a", mot="Bûcheron"),
    "kevin": {"peau": "#eab892", "haut": "#1f9d57", "typeHaut": "armure", "bas": "#4a4f66", "chaussures": "#5c6270", "cheveux": "#3b2a1a", "coiffure": "courte", "accessoires": ["heaume-#1f9d57"],
              "mot": "DarkKevin", "motJoueur": True, "motHaut": 0.45},
    "chevalier": {"peau": "#eab892", "haut": "#348ed7", "typeHaut": "armure", "bas": "#3a4668", "chaussures": "#5c6270", "cheveux": "#5a3a22", "coiffure": "courte", "accessoires": ["heaume-#348ed7"],
                  "mot": "SirPoulet", "motJoueur": True, "motHaut": 0.45},
}
plans = []


def p(id, x, z, rot=0, anim="idle", expr="neutre", y=0, **k):
    return {"id": id, "position": [x, y, z], "rotationY": rot, "anim": anim, "expression": expr, **k}


def cam(de, a, vers, vers2=None, fov=50):
    return {"de": [de, a], "vers": [vers, vers2 or vers], "fov": fov}


def ob(type_, x, y, z, rot=0, **k):
    return {"type": type_, "position": [x, y, z], "rotationY": rot, **k}


def plan(n, texte, decor, camera, personnages=(), objets=(), r=None, **k):
    ORDRE.append(n)
    q = {"n": n, "texte": texte, "decor": decor, "cadrage": "large", "mouvement": "avant", "camera": camera, "personnages": list(personnages), "reglagesDecor": r or {}, "flash": False}
    if objets:
        q["objets"] = list(objets)
    plans.append({**q, **k})


# plan 1 et plan 16 : MÊME cadrage ; l'écran de la chambre montre aussi cette vue
VUE1 = cam([0, 8.6, 27.5], [0, 8.0, 24.5], [0, 7.4, -8], None, 50)
VILLAGE = [p("forgeron", -6.5, -5.6, 30, "forge", "content", tient="marteau"), p("boulangere", 3.95, 3.2, -28, "salut", "content"), p("meunier", -3.75, 4.2, 30, "salut", "content")]
ANCIEN = p("ancien", 0, 0.6, 8, "balaie", "triste", tient="balai", couleur=0.42, motOpacite=0.05)
plan("1", "Dans ce jeu, si tu ne sers à rien, tu t'effaces.", "village", VUE1, VILLAGE + [ANCIEN])
plan("2", "Le forgeron répare les épées. On le voit très bien.", "village", cam([-3.2, 5.4, 4.8], [-3.7, 5.2, 3.6], [-7.0, 4.0, -8], None, 48), [p("forgeron", -6.9, -8.1, 35, "forge", "content", tient="marteau")])
plan("3", "Le garde ouvre la porte. Puis il la referme. Il est très demandé.", "village", cam([1.2, 5.6, -28.5], [0.9, 5.4, -30.5], [0, 5.6, -50], None, 50), [p("garde", -1.9, -43.5, 14, "idle", "fier", tient="hallebarde")],
     r={"porte": {"de": 0, "a": 1, "u": [0.05, 0.45]}, "lampe": [3.5, 8, -36, 55, "#ffe6c0"]})
CORB = [ob("corbeau", -2.6, 6.4, 0.6, -40, taille=0.95), ob("corbeau", 2.4, 8.3, -1.0, 60, taille=0.9), ob("corbeau", 1.3, 10.6, -2.0, 25, taille=0.85)]
plan("4", "Même l'épouvantail a du travail.", "village-champ", cam([1.4, 4.4, 14.6], [1.1, 4.3, 13.2], [0, 5.2, 0], None, 50), (), CORB)
plan("5", "Mais chaque soir, la cloche sonne.", "village", cam([4.6, 14.8, -13.5], [5.2, 16.4, -15], [9.2, 21.0, -27], None, 50), (), r={"heure": "soir", "cloche": True})
plan("7", "Au bout de quelques soirs, il ne reste rien.", "village", cam([0.5, 4.8, 12.4], [0.4, 4.6, 11.2], [0, 3.7, 0], None, 48), [p("ancien", 0, 0.4, 6, "balaie", "triste", motOpacite=0, couleur={"de": 0.42, "a": 0.0, "u": [0.1, 0.9]})],
     [ob("balai-sol", 0.7, 0, 2.2, 62)], r={"heure": "soir", "cloche": True})
plan("8", "Et le lendemain, personne ne se souvient de toi.", "village", cam([0.6, 3.4, 11.6], [0.4, 3.2, 10.4], [0, 3.3, 0], None, 50), [p("passante", 0.2, 0.6, 62, "marche", "content")], [ob("balai-sol", 0.5, 0, 1.6, 74)])
# ------------------------------------------------- la chambre
plan("9", "Ce jeu, j'y joue tous les soirs depuis six ans.", "chambre-joueur", cam([0, 5.3, -1.45], [1.5, 6.7, 8.6], [0, 5.3, -5.3], [0.0, 4.4, -5.3], 50), [p("heros-chambre", 0, -1.9, 180, "clavier", "content")], r={"ecran": "coup-de-pied"})
plan("10", "J'ai battu tous les monstres. Certains, vingt fois.", "chambre-joueur", cam([1.5, 4.7, -4.75], [1.2, 4.65, -4.6], [-0.15, 3.75, 0.2], None, 62), [p("heros-chambre", 0, -0.6, 180, "clavier", "fier")], r={"recul": 1.3})
plan("11", "Ce soir-là, je m'ennuyais.", "chambre-joueur", cam([3.0, 4.7, -4.9], [2.8, 4.65, -4.7], [-0.25, 3.75, -1.2], None, 62), [p("heros-chambre", 0, -1.2, 180, "menton", "endormi", reaction={"a": 0.35, "expression": "fier"})], r={"ecran": "ennui", "recul": 0.7})
plan("12", "Et dans le menu, j'ai vu une option que je n'avais jamais vue.", "chambre-joueur", cam([0.0, 6.15, 2.2], [0.0, 6.05, 1.4], [0, 5.05, -5.3], None, 50), [p("heros-chambre", 0, -1.9, 180, "assis-droit", "surpris")], r={"ecran": "option"})
plan("13", "« Entrer pour de vrai. »", "chambre-joueur", cam([0, 5.3, 1.0], [0, 5.3, -0.4], [0, 5.3, -5.3], None, 50), (), r={"ecran": "seule"})
plan("14", "J'ai cru à une blague. J'ai cliqué.", "chambre-joueur", cam([1.5, 5.0, 6.2], [1.2, 5.0, 5.2], [0.1, 4.7, -3.0], None, 54), [p("heros-chambre", 0, -5.5, 0, "aspire", "terrifie", y=4.3)], r={"ecran": "blanc", "aspire": True, "chaise": 140, "recul": 1.6, "decale": -2.2, "lampe": [1.5, 6.5, 3.5, 14, "#fff0d0"]}, halo=0.35)
plan("15", "Dans ma chambre, il n'y avait plus personne.", "chambre-joueur", cam([2.7, 5.0, 8.6], [2.4, 4.7, 7.4], [0.35, 3.3, -4], None, 50), (), r={"ecran": "village", "chaise": {"de": 60, "a": 330, "u": [0, 1]}, "recul": 1.2, "decale": -0.9, "casque": "pendu", "lampe": [2.6, 3.0, 1.0, 8, "#ffe3c0"]})
SOL = [p("heros", 0, 0.4, 0, "assis-sol", "confus", couleur=0.6)]
POULE = [ob("poule-regarde", 0.02, 1.02, 1.62, 0, taille=0.95)]
plan("16a", "Moi, j'étais dans l'écran.", "chambre-joueur", cam([0.4, 5.6, 3.4], [0, 5.3, -1.45], [0, 5.1, -5.3], [0, 5.3, -5.3], 50), (), r={"ecran": "poule", "chaise": 40, "recul": 1.8})
plan("16b", "Moi, j'étais dans l'écran.", "village", VUE1, VILLAGE + SOL, POULE)
# ------------------------------------------------- le Passant
plan("19", "C'était écrit : « Passant ».", "village", cam([0.0, 4.8, 9.6], [0.0, 5.4, 7.0], [0, 4.9, 0], [0, 5.7, 0], 46), [p("heros", 0, 0, 0, "idle", "triste", couleur=0.6)])
plan("21", "Et on voyait déjà à travers moi.", "village", cam([0.3, 4.7, 11.2], [0.2, 4.6, 10.0], [0, 3.5, 0], None, 46), [p("heros", 0, 0, 0, "regarde-bas", "gene", couleur=0.6)], [ob("poule-regarde", 1.75, 0, 1.9, -30, taille=1.05), ob("poule", -2.3, 0, 1.2, 40, taille=1.0, couleur="#d98a45")])
plan("25", "Passer. Passer. Passer.", "village", cam([-0.6, 5.2, 16.0], [-0.4, 5.1, 15.0], [0.1, 4.7, 0], None, 50), [p("heros", -2.5, -0.3, 40, "tend", "surpris", couleur=0.6), p("kevin", 1.7, 0.4, 10, "saute", "malicieux", y=0.9, tient="epee-main")])
plan("28", "Il m'en restait un.", "village", cam([0, 9.4, 23], [0, 8.8, 20.5], [0, 5.6, -5], None, 50), [p("heros", 0, 0.8, 0, "idle", "triste", couleur=0.3)], r={"heure": "soir"})
E_ = (5.6, -2.6)
plan("35", "Une pièce.", "village", cam([2.7, 5.0, 13.4], [2.8, 4.9, 12.2], [4.1, 4.2, -3], None, 50), [p("heros", 6.1, -4.5, -18, "tend", "content", couleur=0.5), p("kevin", 1.3, 1.2, 118, "tend", "content")], r={"etal": "plumes", "lampe": [4.6, 4.3, 0.2, 9, "#ffe3b8"]})
plan("40", "Sous la table, il restait une pomme.", "village", cam([7.3, 1.75, -7.8], [7.0, 1.5, -6.9], [5.85, 0.75, -2.4], None, 46), (), r={"pomme": True, "heure": "soir", "lampe": [6.6, 2.0, -5.4, 11, "#ffe3b8"]})
plan("44", "La mine, ou la forêt ? Tu choisis. Je pars demain.", "village", cam([0, 5.6, 17.6], [0, 5.4, 16.2], [0, 5.3, 0], None, 50), [p("heros", 0, 0.8, 0, "haussement", "gene", couleur=0.5)], [ob("panneau-chemins", 0, 0, -1.6)], r={"heure": "soir", "lampe": [0, 7, 8, 14, "#ffd9a0"]})

if __name__ == "__main__":
    (ICI / "controle-passant.json").write_text(json.dumps({"titre": "Passant : essais", "echantillons": 4, "personnages": persos, "plans": plans}, ensure_ascii=False, indent=1))
    print(len(plans), "plans :", " ".join(f"{i}={n}" for i, n in enumerate(ORDRE, 1)))
