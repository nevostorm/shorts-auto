"""« Ma vie dans un jeu », épisode 2 (la mine) : plans d'essai du décor et des objets (images fixes à valider par Pierre).
  python blender/controle/mine/faire_controle.py            écrit controle-mine.json
  python blender/images_fixes.py blender/controle/mine/controle-mine.json 0 1 <dossier> --ech 8 [--plans 1,3]
  python blender/controle/mine/planche.py <dossier> <sortie.jpg> <colonnes> <n° d'essai,…>
Numéros entre crochets = numéros des plans dans le script. Ces plans seront repris tels quels dans ecrire_passant_ep2.py."""
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent / "passant"))
import importlib.util  # noqa: E402
_s = importlib.util.spec_from_file_location("controle_passant", ICI.parent / "passant" / "faire_controle.py")
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)
p, cam, ob = F.p, F.cam, F.ob
JOUEUR = lambda haut, pseudo, peau, cheveux: {**F.persos["kevin"], "peau": peau, "haut": haut, "cheveux": cheveux, "accessoires": [f"heaume-{haut}"], "mot": pseudo}
persos = {**F.persos, "joueur-rouge": JOUEUR("#d8483a", "MaxiBoum", "#8d5a3b", "#1a1a1a"), "joueur-violet": JOUEUR("#8a5bd0", "Zouzou77", "#f6d2b8", "#c9a15a"),
          "joueur-orange": JOUEUR("#e58a2c", "TartineDuSoir", "#d9a27c", "#2a1c14"), "joueur-rose": JOUEUR("#e06a9c", "PatateDouce", "#eab892", "#a0442b")}
ORDRE, plans = [], []


def plan(n, texte, decor, camera, personnages=(), objets=(), r=None, **k):
    ORDRE.append(n)
    q = {"n": n, "texte": texte, "decor": decor, "cadrage": "large", "mouvement": "avant", "camera": camera, "personnages": list(personnages), "reglagesDecor": r or {}, "flash": False, "halo": 0.3}
    if objets:
        q["objets"] = list(objets)
    plans.append({**q, **k})


C = 0.5                                                      # couleur du héros à l'épisode 2 : 0,5 puis 0,65
H = lambda x, z, rot=0, anim="idle", expr="neutre", y=0, **k: p("heros", x, z, rot, anim, expr, y, **{"couleur": C, "opaciteMin": 0.86, **k})
# ------------------------------------------------- le départ
plan("1", "Dans ce jeu, si tu ne sers à rien, tu t'effaces.", "mine-gouffre", cam([0, 13.5, 21], [0, 12.4, 18.6], [0, -5.5, -3], None, 60), [H(0, 0, 0, "idle", "gene", tient="lanterne-mine")], r={"lampe": [1, 9, 9, 260, "#ffe0b0"]})
plan("4", "Vous avez choisi la mine.", "mine-entree", cam([-1.4, 6.6, 24], [-1.2, 6.4, 22.4], [0.4, 7.4, -7], None, 50), [H(-0.6, 5.5, 180, "idle", "gene")])
plan("6", "Cette mine, je la connais par cœur. En tant que joueur, j'y suis mort douze fois.", "mine-entree", cam([2.2, 4.3, 16.6], [2.5, 4.2, 15.6], [3.6, 3.6, -1], None, 50), [H(1.7, 3.0, 25, "haussement", "gene")])
plan("8", "Alors j'ai pris une lanterne, un fromage, et mes souvenirs.", "mine-entree", cam([0.2, 5.0, 12.2], [0.2, 4.9, 11.4], [0, 4.2, 0], None, 46), [H(0, 0.6, 0, "idle", "determine", tient="lanterne-mine")], [ob("fromage", -1.72, 1.15, 1.15, 60, taille=0.72)])
# ------------------------------------------------- la descente
plan("9", "Premier couloir : les chauves-souris. Elles foncent sur la lumière.", "mine-couloir", cam([0.9, 6.0, 15.0], [0.8, 5.8, 14.0], [-0.1, 4.9, -12], None, 54), [H(-0.9, 3.6, 196, "idle", "surpris", tient="lanterne-mine")], r={"chauves": 0.34, "lampe": [[0.4, 3.6, 2.4, 60, "#ffb45e"], [2.5, 7, 10, 60, "#ffe0b8"]]})
plan("10", "Trois. Deux. Un. J'ai soufflé ma lanterne.", "mine-couloir", cam([0.6, 4.4, 12.6], [0.5, 4.3, 11.8], [0, 4.2, 0], None, 50), [H(0, 3.4, 0, "accroupi", "crispe", tient="lanterne-eteinte", opaciteMin=0.97, mot="")], r={"noir": True, "chauves": 0.36, "lampe": [1.5, 5, 9, 30, "#9fb6ff"]})
plan("11", "Deuxième couloir : les flèches. La dalle de gauche est piégée.", "mine-couloir", cam([0.6, 7.6, 17.0], [0.4, 7.2, 15.6], [0, 3.4, -4], None, 52), [H(0, 8.6, 180, "idle", "neutre", y=0.42)], r={"genre": "dalles"})
plan("12", "J'ai sauté à droite.", "mine-couloir", cam([4.4, 8.2, 12.4], [4.0, 7.8, 11.4], [1.8, 2.0, 1.2], None, 46), [H(2.4, 1.2, 0, "idle", "surpris", y=0.18, mot="")], r={"genre": "dalles", "enfonce": "droite", "lampe": [3, 4, 8, 40, "#ffe6c8"]})
plan("13", "Il y avait eu une mise à jour.", "mine-couloir", cam([0.6, 4.4, 12.4], [0.5, 4.3, 13.0], [0, 3.8, 0], None, 50), [H(-0.2, 2.6, 0, "court", "terrifie", y=0.42, tient="fromage-fleche")], r={"genre": "dalles", "fleches": True, "lampe": [1.5, 6, 9, 60, "#ffe6c8"]})
# ------------------------------------------------- le Géant
plan("14", "Tout au fond, il y a le Géant de pierre. Un coup de poing, et c'est fini.", "mine-salle", cam([3.4, 5.6, 31.5], [3.0, 5.2, 30.5], [-0.6, 15.8, -6], None, 63), [H(3.4, 22.6, 190, "accroupi", "peur")], [ob("rocher", 3.0, 0, 19.2, 0)],
     r={"geant": {"pose": "menace", "pos": [-1.5, -7], "rot": 6, "mot": True, "motHaut": 11.2}, "lampe": [2, 8, 28, 60, "#ffd9b0"]})
plan("17", "En deux minutes, le Géant était par terre. Ils ont dansé sur lui.", "mine-salle", cam([8, 18.5, 35], [7.2, 17.6, 32.5], [0, 7.2, 2], None, 50),
     [p("kevin", 0.2, 2.2, 10, "danse", "content", y=8.7, motHaut=1.75), p("joueur-rouge", -5.0, -0.4, 25, "danse", "content", y=8.6), p("joueur-violet", 4.8, -1.8, -10, "danse", "content", y=8.6)],
     r={"geant": {"pose": "terre", "yeux": 0, "epee": False}, "lampe": [2, 20, 16, 160, "#ffe6c8"]})
plan("20", "À trente, je l'avais.", "mine-salle", cam([-10.8, 5.6, 7.0], [-10.4, 5.5, 8.0], [-4.4, 5.4, 26], None, 56), [H(-7.9, 16.4, 196, "tend", "content", tient="pierre-bleue")], r={"vides": True, "lampe": [[-9, 5, 12.4, 14, "#9fd0ff"], [-6, 9, 10, 90, "#ffe6c8"]]})
plan("21", "Et là, j'ai vu son dos. Une épée était restée plantée dedans.", "mine-salle", cam([-13.5, 18.5, 25], [-12.6, 17.6, 23.2], [0.4, 7.0, 0.5], None, 50), (), r={"geant": {"pose": "terre", "yeux": 0}, "lampe": [-3, 20, 12, 130, "#ffe6c8"]})
plan("22", "Au-dessus de sa tête, c'était écrit : « Monstre ». C'est son métier.", "mine-salle", cam([3.0, 7.6, 32], [2.6, 7.2, 30], [0.6, 5.6, 12], None, 46), (), r={"geant": {"pose": "terre", "yeux": 0, "humeur": 0, "mot": True, "motHaut": 6.6}, "lampe": [3, 12, 24, 60, "#ffe6c8"]}, tailleMots=1.5)
plan("25", "J'ai grimpé. J'ai tiré.", "mine-salle", cam([9.4, 14.8, 14.4], [8.8, 14.4, 13.2], [-0.2, 11.4, 2.6], None, 48), [H(-0.1, 4.2, 180, "tire", "crispe", y=8.75)], r={"geant": {"pose": "terre", "yeux": 0}, "lampe": [5, 19, 12, 80, "#ffe6c8"]})
plan("28", "Le Géant a ouvert les yeux. Il m'a regardé. Longtemps.", "mine-salle", cam([-7.0, 6.8, 31.5], [-6.4, 6.5, 30.2], [-1.6, 4.3, 14], None, 54), [H(-5.4, 21.0, 140, "idle", "surpris", couleur=0.65)], [ob("epee-sol", -8.2, 0, 21.6, 40, taille=0.8)],
     r={"geant": {"pose": "terre", "yeux": 0.85, "humeur": 0, "regard": [-0.7, 0.2], "epee": False}, "lampe": [-2, 9, 23, 34, "#ffe6c8"]})
plan("29", "Et il m'a couru après. C'est son métier.", "mine-salle", cam([-1.4, 3.6, 31.6], [-1.4, 3.4, 32.4], [0.0, 8.6, 6], None, 62), [H(-2.4, 22.4, 0, "court", "terrifie", couleur=0.65)], [ob("eboulis", 5.6, 0, 11.0, 0)],
     r={"vides": True, "geant": {"pose": "frappe", "pos": [-0.6, -6.0], "rot": 0, "epee": False}, "lampe": [1, 6, 30, 26, "#ffd9b0"]})
plan("30", "Heureusement, la porte est trop petite pour lui.", "mine-salle", cam([1.6, 6.6, 61], [1.4, 6.4, 59.8], [0, 3.4, 40], None, 48), [H(-0.2, 43.2, 0, "s-etale", "terrifie", couleur=0.65, mot="")],
     r={"geant": {"pose": "oeil", "pos": [0.0, 20.5], "rot": 0, "epee": False, "regard": [0, -0.2]}, "lampe": [2, 8, 48, 60, "#ffd9b0"]})
# ------------------------------------------------- le petit tablier
plan("34", "Un grand. Et un tout petit.", "forge-mur", cam([1.3, 6.4, 9.6], [1.3, 6.3, 8.4], [1.3, 5.9, -4], None, 46))
plan("37", "Quel petit ?", "forge-mur", cam([0.2, 5.4, 14.6], [0.2, 5.3, 13.6], [-0.1, 5.0, 0], None, 55), [p("forgeron", 1.8, 0.6, -14, "tend", "confus", tient="tablier-petit-tenu"), H(-2.2, 1.6, 40, "idle", "triste", couleur=0.65)], r={"petit": False})

if __name__ == "__main__":
    (ICI / "controle-mine.json").write_text(json.dumps({"titre": "La mine : essais", "echantillons": 4, "personnages": persos, "plans": plans}, ensure_ascii=False, indent=1))
    print(len(plans), "plans :", " ".join(f"{i}={n}" for i, n in enumerate(ORDRE, 1)))
