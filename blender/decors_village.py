"""
Série « Passant » (MMORPG), épisode 1 : le village médiéval.

Décors : `village` (place, puits, forge, étal, beffroi, porte du village, moulin et château au loin) et
         `village-champ` (derrière le village : blé, épouvantail, moulin tout près, poulailler).
Repères du village (personnages : 5,4 de haut) : le puits est en (0, -6) ; la place de l'homme au balai, puis du héros, est juste devant, en (0, 0) ;
  étal vide en ETAL, face à +z ; forge en FORGE (enclume devant) ; rue vers le fond ; porte du village en z = PORTE_Z, le garde devant ; beffroi en BEFFROI, cloche à CLOCHE_Y.
Champ : épouvantail en (0, 0) ; moulin en (-9, -24) ; poulailler en (7, -9).

Réglages (`reglagesDecor`) :
  heure    : "matin" (lever du soleil, défaut), "jour", "soir" (la cloche : ciel violet et orange, fenêtres allumées)
  habitants: [{"pos": [x, z], "rot": degrés, "mot": "Meunier", "tenue": {...} ou numéro, "anim", "expr", "joueur": True}] : figurants, tenue médiévale tirée du numéro
  cloche   : True = elle sonne (elle se balance)      ailes : vitesse du moulin (1)
  porte    : ouverture des deux battants, 0 (fermée) à 1, nombre ou {"de", "a", "u"}
  etal     : "vide" (défaut), "plumes" (trois plumes et une pièce), None (pas d'étal)      pomme : True = la pomme oubliée sous la table
  forge    : False pour l'enlever      lampe : [x, y, z, intensité, couleur] ou liste
Objets (`objets` d'un plan) : balai, balai-sol, poule, poule-regarde, corbeau, epouvantail, plume, piece, marteau, pomme, brouette-foin, tonneau, caisse-pommes, panneau-chemins, casque-pendu, crayon,
  recette (la potion à qui il manque une plume), avis-pierre et avis-herbe (dessins tenus par le forgeron et la sorcière), caisse-pommes.
"""
import math

import numpy as np

import geo
from geo import T, R, S
from hasard import random
import briques as B
from briques import choisir
import decors
from decors_falaises import _modele, _instance, _pignon
from decors_numero2 import valeur

BOIS, BOIS2, BOIS3 = "#6b4226", "#8a5a34", "#b07c48"
PIERRES = ["#b9b0a2", "#a89f92", "#c7bfb1", "#9b9388", "#b3a896"]
CHAUX = ["#f6e8c8", "#f1dcb4", "#efe3d2", "#f3d9bb", "#e9e2c9"]
TUILES = [["#b4513a", "#c2603f", "#a24634"], ["#8a5140", "#9b5d46", "#7a4537"], ["#5f7183", "#6d8194", "#536475"], ["#c07a3a", "#cf8a45", "#ac6a30"]]
VOLETS = ["#3f7d6b", "#b5473c", "#3d6ea5", "#d9a13b", "#7a5a9b"]
FLEURS = ["#e8504a", "#ffd24d", "#ff8fb0", "#ffffff"]
VERTS = ["#6fb04a", "#5fa044", "#7dbb52", "#549640"]
FORGE, ETAL, BEFFROI, CLOCHE_Y, PORTE_Z = (-8.2, -9.5), (5.6, -2.6), (9.2, -27.0), 21.2, -50.0

HABITS = ["#9c4a3c", "#4f7a5a", "#5a6fa0", "#b98a3e", "#7a5a86", "#a8643a", "#4d8288", "#8d8d4a"]


def tenue_medievale(g, **k):
    """Habitant n° g : tunique, coiffe, chapeau de paille ou capuche."""
    c = choisir(HABITS, f"vh{g}")
    u = random(f"va{g}")
    acc = [f"chapeau-paille-{choisir(HABITS, f'vk{g}')}"] if u < 0.28 else [f"coiffe-{choisir(['#f3ead9', '#d9c7a0', '#c96f5e'], f'vc{g}')}"] if u < 0.52 else [f"capuche-{choisir(['#5d6b3a', '#7b4a32', '#45587a'], f'vd{g}')}"] if u < 0.72 else []
    t = {"peau": choisir(decors.PEAUX, f"vp{g}"), "haut": c, "typeHaut": "tunique", "bas": choisir(["#5b4632", "#4a4a55", "#6e5a3c", "#3f3a35"], f"vb{g}"), "chaussures": "#4a3020",
         "cheveux": choisir(decors.CHEVEUX, f"vq{g}"), "coiffure": choisir(["courte", "longue", "boucles", "chignon", "bol"], f"vf{g}"), "accessoires": acc}
    return {**t, **k}


# =====================================================================================
# petits éléments
# =====================================================================================
def _pierres(b, l, h, prof, cle, p=(0, 0, 0), pas=1.0, tons=PIERRES, coeur=True):
    """Mur de pierres apparentes (l x h, face vers +z, posé à y = 0) : un bloc plein et des pierres qui dépassent."""
    with b.groupe(p):
        if coeur:                                           # faces confondues = taches noires : un seul bloc plein par tour
            b.bloc((l, h, prof), (0, h / 2, 0), geo.assombrir(tons[1], 0.8), r=0.05, rug=0.95)
        n = max(1, round(h / (0.62 * pas)))
        for i in range(n):
            y, x, j = (i + 0.5) * h / n, -l / 2, 0
            while x < l / 2 - 0.05:
                w = min((0.7 + 0.8 * random(f"{cle}w{i}{j}")) * pas, l / 2 - x)
                if l / 2 - x - w < 0.35 * pas:
                    w = l / 2 - x
                if random(f"{cle}s{i}{j}") > 0.3:
                    b.bloc((w - 0.07, h / n - 0.07, 0.16), (x + w / 2, y, prof / 2), choisir(tons, f"{cle}c{i}{j}"), r=0.07, rug=0.95)
                x += w
                j += 1


def _toit(b, l, prof, haut, tons, cle, rangs=6, debord=0.55):
    """Toit à deux pans, faîte selon z (pignon vers +z), base y = 0, largeur l ; rangs de tuiles irréguliers."""
    pente = math.hypot(l / 2 + debord, haut * (1 + 2 * debord / l))
    a = math.atan2(haut, l / 2)
    for s in (-1, 1):
        for i in range(rangs):
            u = (i + 0.5) / rangs                       # 0 = bas, 1 = faîte
            x, y = s * (l / 2 + debord) * (1 - u), haut - (haut * (1 + 2 * debord / l)) * (1 - u)
            nz = max(2, round((prof + 0.9) / 1.25))
            for j in range(nz):
                z = (j + 0.5) / nz * (prof + 0.9) - (prof + 0.9) / 2
                b.bloc((pente / rangs + 0.14, 0.2, (prof + 0.9) / nz + 0.02), (x, y + 0.12 + 0.03 * random(f"{cle}{s}{i}{j}"), z), choisir(tons, f"{cle}t{s}{i}{j}"), r=0.06,
                       rot=(0, 0, -s * a + s * 0.05), rug=0.9)
    b.bloc((0.5, 0.36, prof + 1.1), (0, haut + 0.24, 0), geo.assombrir(tons[0], 0.8), r=0.12)


def _fenetre(b, p, soir, volet, fleurs=None, t=(1.25, 1.5)):
    with b.groupe(p):
        b.bloc((t[0] + 0.3, t[1] + 0.3, 0.2), (0, 0, 0), BOIS, r=0.05)
        b.bloc((t[0], t[1], 0.1), (0, 0, 0.08), "#ffd98a" if soir else "#8fb7cf", r=0.02, emissif="#ffb64d" if soir else None, rug=0.3)
        b.bloc((0.09, t[1], 0.08), (0, 0, 0.14), BOIS, r=0.02)
        b.bloc((t[0], 0.09, 0.08), (0, 0.1, 0.14), BOIS, r=0.02)
        for s in (-1, 1):
            b.bloc((0.62, t[1] + 0.2, 0.1), (s * (t[0] / 2 + 0.48), 0, 0.1), volet, r=0.03, rot=(0, -s * 0.25, 0))
            for y in (-0.45, 0.45):
                b.bloc((0.62, 0.1, 0.05), (s * (t[0] / 2 + 0.48), y, 0.17), geo.assombrir(volet, 0.8), r=0.02, rot=(0, -s * 0.25, 0))
        if fleurs:
            b.bloc((t[0] + 0.5, 0.34, 0.42), (0, -t[1] / 2 - 0.3, 0.3), BOIS2, r=0.05)
            for i in range(5):
                x = (i - 2) * (t[0] + 0.3) / 5
                b.bloc((0.4, 0.36, 0.4), (x, -t[1] / 2 - 0.02, 0.32), VERTS[i % 4], r=0.12)
                b.bloc((0.22, 0.22, 0.22), (x + 0.05, -t[1] / 2 + 0.17, 0.42), fleurs if i % 2 else "#fff3d6", r=0.08)


def _porte(b, p, c, t=(1.7, 2.9)):
    with b.groupe(p):
        b.bloc((t[0] + 0.4, t[1] + 0.25, 0.22), (0, t[1] / 2, 0), BOIS, r=0.08)
        for i in range(4):
            b.bloc((t[0] / 4 - 0.03, t[1] - 0.08, 0.14), ((i - 1.5) * t[0] / 4, t[1] / 2 - 0.04, 0.1), c if i % 2 else geo.assombrir(c, 0.9), r=0.03)
        for y in (0.6, t[1] - 0.7):
            b.bloc((t[0] - 0.1, 0.14, 0.05), (0, y, 0.19), "#33363d", r=0.02, rug=0.5, metal=0.4)
        b.maille(geo.tore(0.13, 0.035, 6, 14), (t[0] * 0.3, t[1] * 0.46, 0.22), c="#d9a93a", rug=0.4, metal=0.5)
        b.bloc((t[0] + 0.8, 0.22, 0.7), (0, 0.1, 0.3), PIERRES[2], r=0.06)


def maison(v, soir, l=7.4, prof=7.5):
    """Maison à colombages, pignon vers +z, posée en y = 0, centrée en x et z."""
    def dessin(b):
        b.seg = 2
        cle, chaux, tons, volet = f"mv{v}", CHAUX[v % 5], TUILES[v % 4], VOLETS[v % 5]
        rdc, h1 = 3.7, 3.7
        _pierres(b, l, rdc, prof, cle, pas=1.1)
        _porte(b, ((-1.7 if v % 2 else 1.7), 0, prof / 2 + 0.08), choisir(["#8a5a34", "#3f7d6b", "#a8483a", "#466a96"], cle))
        _fenetre(b, ((1.7 if v % 2 else -1.7), 2.1, prof / 2 + 0.1), soir, volet, FLEURS[v % 4])
        z1 = prof / 2 + 0.55                                 # l'étage dépasse au-dessus de la rue
        for i in range(5):
            b.bloc((0.34, 0.34, 1.0), ((i - 2) * l / 4.4, rdc + 0.05, prof / 2 + 0.3), BOIS, r=0.05)
        with b.groupe((0, rdc + 0.2, 0.25)):
            b.bloc((l + 0.3, h1, prof + 0.5), (0, h1 / 2, 0), chaux, r=0.05, rug=0.95)
            zf = prof / 2 + 0.28
            for y in (0.12, h1 - 0.1):
                b.bloc((l + 0.5, 0.36, 0.2), (0, y, zf), BOIS, r=0.05)
            for x in (-l / 2, -l / 4.2, l / 4.2, l / 2):
                b.bloc((0.32, h1, 0.2), (x, h1 / 2, zf), BOIS, r=0.05)
            for s in (-1, 1):
                b.bloc((0.24, 2.4, 0.16), (s * l * 0.37, h1 / 2, zf), BOIS, r=0.04, rot=(0, 0, s * (0.55 if v % 3 else -0.55)))
            for s in (-1, 1):                                # côtés visibles depuis la rue
                for z in (-prof / 2, 0, prof / 2):
                    b.bloc((0.2, h1, 0.3), (s * (l / 2 + 0.14), h1 / 2, z), BOIS, r=0.05)
                b.bloc((0.2, 0.34, prof + 0.5), (s * (l / 2 + 0.14), 0.14, 0), BOIS, r=0.05)
                b.bloc((0.2, 0.34, prof + 0.5), (s * (l / 2 + 0.14), h1 - 0.1, 0), BOIS, r=0.05)
            _fenetre(b, (0, h1 / 2 + 0.05, zf + 0.02), soir and v % 3 != 1, volet, FLEURS[(v + 1) % 4], (1.5, 1.6))
            ht = 4.6 + 0.8 * (v % 3)
            with b.groupe((0, h1, 0)):
                b.maille(_pignon(prof + 0.4, l + 0.2, ht), (0, 0, 0), (0, math.pi / 2, 0), chaux, 0.95)
                for x, h in ((0, ht - 0.7), (-l / 4.2, ht * 0.46), (l / 4.2, ht * 0.46)):
                    b.bloc((0.28, h, 0.18), (x, h / 2, zf - 0.03), BOIS, r=0.04)
                b.bloc((l * 0.55, 0.28, 0.2), (0, ht * 0.44, zf - 0.02), BOIS, r=0.04)
                a = math.atan2(ht, l / 2)
                for s in (-1, 1):
                    b.bloc((math.hypot(ht, l / 2) + 0.4, 0.34, 0.24), (s * l / 4, ht / 2 - 0.12, zf + 0.12), BOIS2, r=0.05, rot=(0, 0, -s * a))
                b.bloc((0.95, 1.0, 0.12), (0, ht * 0.24, zf + 0.02), "#ffd98a" if soir else "#7fa6bf", r=0.05, emissif="#ffb64d" if soir else None)
                _toit(b, l + 0.4, prof + 0.6, ht, tons, cle, 6)
                x = l * 0.27 * (1 if v % 2 else -1)
                _c = PIERRES[3]
                b.bloc((1.1, 3.6, 1.1), (x, ht * 0.7, -prof * 0.2), _c, r=0.08)
                b.bloc((1.4, 0.35, 1.4), (x, ht * 0.7 + 1.85, -prof * 0.2), PIERRES[1], r=0.08)
    return dessin


def enseigne(b, p, dessin, rot=0.0):
    """Enseigne pendue à une potence : "epee", "pain", "chope"."""
    with b.groupe(p, (0, rot, 0)):
        b.bloc((0.14, 0.14, 1.7), (0, 0.85, 0.75), "#2f3138", r=0.04, metal=0.4, rug=0.5)
        for z in (0.45, 1.35):
            b.bloc((0.05, 0.4, 0.05), (0, 0.62, z), "#2f3138", r=0.02)
        b.bloc((0.14, 1.15, 1.35), (0, -0.05, 0.9), BOIS2, r=0.1)
        for s in (-1, 1):
            with b.groupe((s * 0.09, -0.05, 0.9), (0, s * math.pi / 2, 0)):
                if dessin == "epee":
                    b.bloc((0.12, 0.7, 0.05), (0, 0.1, 0), "#eef2f6", r=0.02)
                    b.bloc((0.42, 0.1, 0.06), (0, -0.24, 0), "#e2b23c", r=0.02)
                    b.bloc((0.1, 0.22, 0.06), (0, -0.38, 0), "#5b3a22", r=0.02)
                else:
                    b.bloc((0.8, 0.42, 0.06), (0, 0, 0), "#e6a24b", r=0.02)
                    for x in (-0.2, 0, 0.2):
                        b.bloc((0.06, 0.3, 0.07), (x, 0.02, 0.01), "#fbe3b0", r=0.01, rot=(0, 0, -0.4))


def puits(b, p):
    with b.groupe(p):
        for k in range(2):
            for i in range(12):
                a = (i + 0.5 * k) * math.pi / 6
                b.bloc((1.02, 0.78, 0.62), (1.75 * math.sin(a), 0.4 + 0.78 * k, 1.75 * math.cos(a)), choisir(PIERRES, f"pu{k}{i}"), r=0.12, rot=(0, a, 0), rug=0.95)
        for i in range(12):
            a = i * math.pi / 6
            b.bloc((1.06, 0.26, 0.82), (1.76 * math.sin(a), 1.68, 1.76 * math.cos(a)), PIERRES[2], r=0.08, rot=(0, a, 0))
        b.maille(geo.disque(1.5, 28), (0, 1.15, 0), (-math.pi / 2, 0, 0), "#2f6f95", 0.15)
        for s in (-1, 1):
            b.bloc((0.36, 4.6, 0.36), (s * 1.85, 2.9, 0), BOIS, r=0.08)
            b.bloc((0.22, 1.1, 0.22), (s * 1.5, 4.6, 0), BOIS, r=0.05, rot=(0, 0, s * 0.75))
        b.maille(geo.cylindre(0.2, 0.2, 3.7, 14), (0, 3.7, 0), (0, 0, math.pi / 2), BOIS3, 0.9)
        b.maille(geo.cylindre(0.27, 0.27, 0.9, 14), (0, 3.7, 0), (0, 0, math.pi / 2), "#d8c49a", 1.0)
        b.bloc((0.07, 1.1, 0.07), (0, 3.1, 0.2), "#d8c49a", r=0.02)
        b.maille(geo.cylindre(0.42, 0.34, 0.66, 16), (0, 2.35, 0.2), c=BOIS2, rug=0.8)
        for y in (2.15, 2.55):
            b.maille(geo.tore(0.41, 0.035, 6, 18), (0, y, 0.2), (math.pi / 2, 0, 0), "#3c4048", 0.5)
        with b.groupe((0, 5.15, 0), (0, math.pi / 2, 0)):
            _toit(b, 3.4, 4.1, 1.7, TUILES[0], "pt", 4, 0.4)


def etal(b, p, garni="vide", pomme=False, rot=0.0):
    """Étal de marché, face à +z : table, toile rayée. Plateau à y = 2,35 ; le vendeur se tient derrière (z - 1,9)."""
    with b.groupe(p, (0, rot, 0)):
        for s in (-1, 1):
            for z, h in ((-1.0, 6.9), (1.0, 6.2)):
                b.bloc((0.24, h, 0.24), (s * 2.45, h / 2, z), BOIS2, r=0.06)
        for i in range(5):
            b.bloc((0.98, 0.18, 2.1), ((i - 2) * 1.0, 2.3, 0), BOIS3 if i % 2 else "#a5713f", r=0.04)
        for i in range(6):
            b.bloc((0.8, 1.5, 0.12), ((i - 2.5) * 0.84, 1.4, 1.0), BOIS2 if i % 2 else "#96633a", r=0.04)
        a = math.atan2(0.7, 2.9)
        for i in range(8):
            c = "#d8483a" if i % 2 else "#fbf1dc"
            b.bloc((0.7, 0.1, 3.3), ((i - 3.5) * 0.69, 6.65, 0.1), c, r=0.04, rot=(a, 0, 0), rug=0.95)
            b.bloc((0.68, 0.5, 0.1), ((i - 3.5) * 0.69, 6.02, 1.7), c, r=0.1, rug=0.95)
        if garni == "plumes":
            for i in range(3):
                plume(b.lot, b.m @ T(-1.1 + i * 1.0, 2.5, 0.35) @ R(-1.25, 0, 0.25 - 0.2 * i) @ S(1.15))
        for x in (-1.75, 1.75):                              # paniers vides : on voit que quelqu'un vendait ici
            b.maille(geo.cylindre(0.52, 0.4, 0.42, 16), (x, 2.6, -0.1 if garni != "plumes" else -0.45), c="#c48a4c", rug=0.95)
            b.maille(geo.disque(0.44, 16), (x, 2.815, -0.1 if garni != "plumes" else -0.45), (-math.pi / 2, 0, 0), "#5d3a1e", 1.0)
            b.maille(geo.tore(0.5, 0.06, 6, 18), (x, 2.8, -0.1 if garni != "plumes" else -0.45), (math.pi / 2, 0, 0), "#9a6432", 0.9)
        if pomme:
            pomme_(b.lot, b.m @ T(0.4, 0.42, 0.2))


def forge(b, d, p, soir, rot=0.55):
    """Auvent ouvert vers +z : foyer rouge, soufflet, râtelier d'épées ; l'enclume est devant, en (0,6 ; 2,4) dans son repère."""
    with b.groupe((p[0], 0, p[1]), (0, rot, 0)):
        for x, z in ((-3.4, 2.2), (3.4, 2.2)):
            b.bloc((0.42, 5.4, 0.42), (x, 2.7, z), BOIS, r=0.08)
        _pierres(b, 7.4, 5.6, 0.7, "fo", (0, 0, -2.6), 1.1)
        with b.groupe((0, 5.4, -0.2)):
            _toit(b, 7.8, 6.2, 2.6, TUILES[2], "ft", 5)
            b.maille(_pignon(5.4, 7.6, 2.5), (0, 0, 0.2), (0, math.pi / 2, 0), BOIS2, 0.9)
        with b.groupe((-1.7, 0, -1.5)):                     # foyer
            _pierres(b, 2.8, 1.9, 1.7, "ff", pas=0.9)
            b.bloc((2.0, 0.3, 1.2), (0, 1.95, 0), "#ff7a1f", r=0.1, emissif="#ff6a12")
            for i in range(9):
                b.bloc((0.36, 0.3, 0.36), (-0.8 + 0.2 * i, 2.1 + 0.08 * random(f"br{i}"), 0.4 * (random(f"bz{i}") - 0.5)), ["#ffc14a", "#3a2018", "#ff5a1a"][i % 3], r=0.08,
                       emissif=["#ffb030", None, "#ff4a0a"][i % 3])
            b.bloc((2.7, 1.7, 1.6), (0, 4.4, 0), PIERRES[3], r=0.2)
            b.bloc((1.3, 5.6, 1.3), (0, 7.6, 0), PIERRES[1], r=0.12)
            q = (b.m @ T(0, 2.7, 1.1)).translation
            B.point(d.col, tuple(q), 26 if soir else 16, "#ff8a3a", rayon=0.4)
        with b.groupe((2.0, 0, -2.0)):                      # râtelier
            b.bloc((2.4, 0.2, 0.3), (0, 3.3, 0), BOIS, r=0.05)
            b.bloc((2.4, 0.2, 0.3), (0, 1.0, 0), BOIS, r=0.05)
            for i in range(4):
                epee(b.lot, b.m @ T(-0.9 + i * 0.6, 2.35, 0.22) @ S(0.95))
    with b.groupe((p[0], 0, p[1]), (0, rot, 0)):
        with b.groupe((0.6, 0, 2.4)):
            b.maille(geo.cylindre(0.62, 0.7, 1.35, 14), (0, 0.67, 0), c=BOIS2, rug=0.95)
            b.bloc((0.8, 0.5, 0.6), (0, 1.6, 0), "#4a4f5a", r=0.08, metal=0.5, rug=0.4)
            b.bloc((1.7, 0.42, 0.78), (0, 2.02, 0), "#5c6270", r=0.1, metal=0.5, rug=0.35)
            b.bloc((0.7, 0.26, 0.4), (-1.1, 2.06, 0), "#5c6270", r=0.12, metal=0.5, rug=0.35)
            b.bloc((1.5, 0.12, 0.24), (0.3, 2.29, 0.05), "#ff9a3d", r=0.04, emissif="#ff7a1a", rot=(0, 0.35, 0))


def beffroi(b, d, p, soir, sonne):
    x, z = p
    with b.groupe((x, 0, z)):
        b.seg = 2
        for i, (l, h, y) in enumerate(((6.4, 10.0, 0), (5.8, 8.2, 10.0))):
            with b.groupe((0, y, 0)):
                _pierres(b, l, h, l, f"be{i}", pas=1.35)
                for s in (-1, 1):
                    with b.groupe((0, 0, 0), (0, s * math.pi / 2, 0)):
                        _pierres(b, l, h, l, f"bs{i}{s}", pas=1.35, coeur=False)
                b.bloc((l + 0.5, 0.5, l + 0.5), (0, h, 0), PIERRES[2], r=0.1)
        b.bloc((1.2, 2.4, 0.3), (0, 13.6, 2.95), "#3a3140", r=0.1)
        b.maille(geo.disque(1.35, 28), (0, 7.6, 3.32), c="#f7ecd2", rug=0.8)        # cadran solaire
        b.maille(geo.tore(1.35, 0.13, 6, 28), (0, 7.6, 3.32), c="#d9a93a", rug=0.4, metal=0.4)
        b.bloc((0.1, 0.9, 0.5), (0, 7.9, 3.5), "#5b3a22", r=0.03, rot=(0.5, 0, 0.5))
        for sx in (-1, 1):
            for sz in (-1, 1):
                b.bloc((0.8, 5.6, 0.8), (sx * 2.35, 21.2, sz * 2.35), PIERRES[0], r=0.1)
        b.bloc((6.2, 0.6, 6.2), (0, 24.0, 0), PIERRES[2], r=0.12)
        b.bloc((5.0, 0.36, 0.4), (0, 23.4, 0), BOIS, r=0.06)
        for i in range(6):
            w = 6.4 * (1 - i / 6) + 0.2
            b.bloc((w, 1.05, w), (0, 24.8 + i * 1.0, 0), TUILES[2][i % 3], r=0.12, rot=(0, 0.0, 0))
        b.bloc((0.16, 1.8, 0.16), (0, 31.2, 0), "#d9a93a", r=0.04, metal=0.5, rug=0.4)
        b.seg = 3
    lot = geo.Lot("cloche")                                 # la cloche pivote sur sa poutre
    q = B.Briques(lot)
    for (r0, r1, h, y) in ((0.55, 0.85, 0.7, -0.75), (0.85, 1.05, 0.8, -1.5), (1.05, 1.5, 0.6, -2.2)):
        q.maille(geo.cylindre(r0, r1, h, 28), (0, y, 0), c="#e0a93a", rug=0.3, metal=0.6)
    q.maille(geo.tore(1.45, 0.14, 8, 28), (0, -2.48, 0), (math.pi / 2, 0, 0), "#f0bd4a", 0.3, 0.6)
    q.maille(geo.sphere(0.6, 20, 10), (0, -0.42, 0), c="#e0a93a", rug=0.3, metal=0.6)
    q.maille(geo.sphere(0.32, 14, 10), (0, -2.75, 0), c="#5c6270", rug=0.4, metal=0.5)
    ob = lot.objet(d.col)
    if soir:
        B.point(d.col, (x, 20.2, z + 3.4), 45, "#ffd08a", rayon=0.5)
    return lambda f: setattr(ob, "matrix_world", geo.vers_blender(T(x, 23.3, z) @ R(0, 0, 0.5 * math.sin(f * 0.16 + 0.9) if sonne else 0)))


def moulin(b, d, p, e=1.0, vitesse=1.0, rot=0.0):
    """Moulin à vent, ailes vers +z ; e = échelle. Rend la fonction qui fait tourner les ailes."""
    m = T(*p) @ R(0, rot, 0) @ S(e)
    b.pile.append(m)
    for i in range(7):
        r0, r1 = 3.6 - 0.2 * i, 3.6 - 0.2 * (i + 1)
        b.maille(geo.cylindre(r1, r0, 1.6, 12), (0, 0.8 + 1.6 * i, 0), c=CHAUX[0] if i % 2 else CHAUX[2], rug=0.95)
    b.maille(geo.cylindre(3.9, 4.0, 1.0, 12), (0, 0.5, 0), c=PIERRES[1], rug=0.95)
    b.maille(geo.cylindre(0.1, 2.9, 3.4, 12), (0, 12.9, 0), c=TUILES[0][0], rug=0.9)
    _porte(b, (0, 0.9, 3.55), "#8a5a34")
    _fenetre(b, (0, 6.2, 2.95), False, VOLETS[0])
    b.maille(geo.cylindre(0.35, 0.35, 1.8, 12), (0, 10.4, 2.7), (math.pi / 2, 0, 0), BOIS, 0.8)
    b.pile.pop()
    lot = geo.Lot("ailes")
    q = B.Briques(lot)
    q.maille(geo.sphere(0.6, 14, 10), c=BOIS)
    for k in range(4):
        with q.groupe((0, 0, 0), (0, 0, k * math.pi / 2)):
            q.bloc((0.3, 7.6, 0.24), (0, 3.9, 0), BOIS, r=0.05)
            for j in range(6):
                q.bloc((1.9, 0.13, 0.12), (0.7, 2.0 + j * 1.05, 0.05), BOIS2, r=0.03)
            q.bloc((1.55, 5.5, 0.07), (0.82, 4.6, -0.03), "#fbf1dc", r=0.03, rug=0.95)
            q.bloc((0.13, 5.5, 0.12), (1.62, 4.6, 0.05), BOIS2, r=0.03)
    ob = lot.objet(d.col)
    return lambda f: setattr(ob, "matrix_world", geo.vers_blender(m @ T(0, 10.4, 3.7) @ R(0, 0, 0.35 - f * 0.018 * vitesse)))


def chateau(b, p, e=1.0):
    """Château au loin, sur son rocher (silhouette, brume)."""
    b.seg = 1
    with b.groupe(p, echelle=e):
        for i, (l, h, y) in enumerate(((34, 12, -18), (27, 10, -9), (20, 9, -1))):
            for j in range(5):
                a = j * 1.26 + i
                b.bloc((l * 0.6, h, l * 0.6), (l * 0.24 * math.cos(a), y, l * 0.24 * math.sin(a)), ["#7f8f6a", "#8d9a80", "#a3a296"][i], r=1.6, rot=(0, a, 0))
        mur, toit = "#e9dcc6", "#4f6fa3"
        b.bloc((17, 6, 11), (0, 6, 0), mur, r=0.2)
        for x in range(-4, 5):
            b.bloc((1.1, 1.1, 11.4), (x * 2, 9.4, 0), mur, r=0.1)
        for x, z, h, r in ((-8.5, 4, 12, 2.1), (8.5, 4, 12, 2.1), (-4.2, -2, 18, 2.0), (4.6, -2, 20, 2.2), (0, -3, 27, 2.8)):
            b.maille(geo.cylindre(r, r, h, 14), (x, 3 + h / 2, z), c=mur, rug=0.95)
            b.maille(geo.cylindre(r + 0.4, r + 0.2, 1.2, 14), (x, 3 + h, z), c="#d6c7ac", rug=0.95)
            b.maille(geo.cylindre(0.05, r + 0.7, r * 2.3, 14), (x, 3.6 + h + r * 1.15, z), c=toit, rug=0.8)
            b.bloc((0.12, 1.8, 0.12), (x, 4 + h + r * 2.4, z), "#d9a93a", r=0.03)
            b.bloc((1.5, 0.8, 0.08), (x + 0.8, 4.4 + h + r * 2.4, z), "#d8483a", r=0.03)
            for y in (0.45, 0.75):
                b.bloc((0.5, 1.2, 0.2), (x, 3 + h * y, z + r), "#5a5f78", r=0.05)
        b.bloc((3.4, 4.6, 0.5), (0, 4.6, 5.6), "#5b3a22", r=0.3)
    b.seg = 3


def rempart(b, d, z, ouverture, soir):
    """Mur du village et sa porte (deux battants), en travers de la rue."""
    with b.groupe((0, 0, z)):
        b.seg = 2
        for s in (-1, 1):
            for k in range(4):
                _pierres(b, 8.0, 9.0, 1.8, f"re{s}{k}", (s * (9.2 + k * 8.0), 0, 0), 1.6)
                for i in range(4):
                    b.bloc((1.15, 1.2, 1.9), (s * (6.2 + k * 8.0 + i * 2.0), 9.6, 0), choisir(PIERRES, f"cr{s}{k}{i}"), r=0.12)
            with b.groupe((s * 5.0, 0, 0.4)):                # tours
                _pierres(b, 4.4, 13.5, 4.4, f"to{s}", pas=1.45)
                with b.groupe((0, 0, 0), (0, -s * math.pi / 2, 0)):
                    _pierres(b, 4.4, 13.5, 4.4, f"tp{s}", pas=1.45, coeur=False)
                b.bloc((5.2, 0.7, 5.2), (0, 13.6, 0), PIERRES[2], r=0.12)
                for i in range(6):
                    w = 5.6 * (1 - i / 6) + 0.2
                    b.bloc((w, 0.95, w), (0, 14.4 + i * 0.9, 0), TUILES[0][i % 3], r=0.12)
                b.bloc((0.8, 1.9, 0.3), (0, 9.4, 2.25), "#ffd98a" if soir else "#3a3140", r=0.1, emissif="#ffb64d" if soir else None)
                b.bloc((1.7, 4.4, 0.12), (0, 5.0, 2.36), "#b5473c", r=0.04, rug=0.95)             # bannière
                b.bloc((1.72, 0.5, 0.13), (0, 6.4, 2.37), "#e2b23c", r=0.04)
                b.maille(geo.octaedre(0.42), (0, 4.9, 2.45), c="#e2b23c", rug=0.5)
        b.bloc((6.2, 3.4, 2.4), (0, 10.6, 0.2), PIERRES[0], r=0.12)
        for i in range(7):                                  # arc
            a = math.pi * (i + 0.5) / 7
            b.bloc((1.35, 0.95, 2.7), (3.1 * math.cos(a), 6.2 + 2.6 * math.sin(a), 0.2), choisir(PIERRES, f"ar{i}"), r=0.12, rot=(0, 0, a - math.pi / 2))
        for i in range(4):
            b.bloc((1.0, 1.0, 2.5), (-2.4 + i * 1.6, 12.8, 0.2), PIERRES[i % 5], r=0.12)
        B.panneau(d, "VILLAGE", (3.8, 1.0), b.m @ T(0, 10.6, 1.46), BOIS2, "#fff1cf", bord="#5b3a22")
        b.seg = 3
    obs = []
    for s in (-1, 1):
        lot = geo.Lot(f"battant{s}")
        q = B.Briques(lot)
        for i in range(4):
            q.bloc((0.66, 7.2 + 0.4 * i, 0.34), (-s * (0.35 + i * 0.68), (7.2 + 0.4 * i) / 2, 0), BOIS2 if i % 2 else "#96633a", r=0.05)
        for y in (1.4, 4.6):
            q.bloc((2.6, 0.34, 0.46), (-s * 1.36, y, 0), "#3a3d45", r=0.05, metal=0.4, rug=0.5)
        q.maille(geo.tore(0.34, 0.07, 8, 18), (-s * 2.3, 3.4, 0.3), c="#d9a93a", rug=0.4, metal=0.5)
        obs.append((s, lot.objet(d.col)))

    def poser(f):
        o = valeur(ouverture, f / max(1, getattr(d, "duree", 1)))
        for s, ob in obs:
            ob.matrix_world = geo.vers_blender(T(s * 2.78, 0, z + 0.2) @ R(0, s * 1.75 * o, 0))
    return poser


# =====================================================================================
# objets
# =====================================================================================
def _o(lot, t, m, c, r=0.05, rug=0.8, metal=0.0, emission=None):
    lot.ajouter(geo.bloc_arrondi(t, min(r, min(t) / 2 - 0.001), 3), m, geo.matiere(c, rug, metal, emission, 1.4 if emission else 0.0))


def plume(lot, m):
    """Plume blanche, pointe vers le haut (hauteur 1,3)."""
    for i in range(6):
        w = [0.2, 0.32, 0.38, 0.36, 0.28, 0.14][i]
        for s in (-1, 1):
            _o(lot, (w, 0.24, 0.05), m @ T(s * w * 0.42 + 0.03 * i, -0.3 + i * 0.19, 0) @ R(0, 0, s * 0.5), "#ffffff" if (i + s) % 3 else "#e8eef6", 0.02, 0.95)
    _o(lot, (0.05, 1.5, 0.06), m @ T(0.05, 0, 0.0) @ R(0, 0, -0.08), "#f0d9a0", 0.02)


def pomme_(lot, m, c="#d9322b"):
    lot.ajouter(geo.sphere(0.4, 24, 16), m @ S(1.05, 0.95, 1.05), geo.matiere(c, 0.35))
    _o(lot, (0.07, 0.26, 0.07), m @ T(0, 0.46, 0) @ R(0, 0, 0.2), "#5b3a22", 0.02)
    _o(lot, (0.3, 0.05, 0.16), m @ T(0.18, 0.48, 0) @ R(0, 0, 0.35), "#5fa044", 0.02)


def epee(lot, m):
    """Épée, pointe vers le bas, garde à y = 0,6."""
    _o(lot, (0.2, 1.7, 0.07), m @ T(0, -0.35, 0), "#dfe6ee", 0.03, 0.25, 0.6)
    _o(lot, (0.68, 0.14, 0.16), m @ T(0, 0.55, 0), "#e2b23c", 0.04, 0.4, 0.5)
    _o(lot, (0.14, 0.5, 0.14), m @ T(0, 0.85, 0), "#5b3a22", 0.04)
    lot.ajouter(geo.sphere(0.13, 12, 8), m @ T(0, 1.15, 0), geo.matiere("#e2b23c", 0.4, 0.5))


def balai(lot, m):
    """Balai, brosse en bas ; origine à mi-manche (longueur 4,2)."""
    _o(lot, (0.17, 3.3, 0.17), m @ T(0, 0.45, 0), BOIS3, 0.05)
    _o(lot, (0.6, 0.24, 0.36), m @ T(0, -1.2, 0), "#b5473c", 0.06)
    for i in range(7):
        _o(lot, (0.16, 0.95, 0.3), m @ T((i - 3) * 0.12, -1.72, 0) @ R(0, 0, (i - 3) * 0.055), "#e3bd62" if i % 2 else "#d1a84c", 0.03, 0.95)


def poule(lot, m, c="#ffffff", tete=0.0):
    """Poule, face à +z, 1,55 de haut ; tete = angle de la tête (radians)."""
    f = geo.assombrir(c, 0.9)
    _o(lot, (0.95, 0.85, 1.2), m @ T(0, 0.78, 0), c, 0.24, 0.95)
    _o(lot, (0.6, 0.55, 0.5), m @ T(0, 1.0, -0.62) @ R(-0.6, 0, 0), f, 0.14, 0.95)
    for s in (-1, 1):
        _o(lot, (0.16, 0.5, 0.75), m @ T(s * 0.5, 0.82, -0.05) @ R(0.15, 0, 0), f, 0.07, 0.95)
        _o(lot, (0.1, 0.42, 0.1), m @ T(s * 0.22, 0.2, 0.05), "#f0a030", 0.03)
        _o(lot, (0.28, 0.08, 0.4), m @ T(s * 0.22, 0.05, 0.14), "#f0a030", 0.03)
    h = m @ T(0, 1.3, 0.42) @ R(0, tete, 0)
    _o(lot, (0.56, 0.78, 0.54), h @ T(0, 0.1, 0), c, 0.16, 0.95)
    for i in range(3):
        _o(lot, (0.14, 0.26 - 0.04 * abs(i - 1), 0.2), h @ T(0, 0.58, 0.18 - i * 0.18), "#e03a30", 0.05)
    _o(lot, (0.24, 0.16, 0.3), h @ T(0, 0.1, 0.38), "#f5a623", 0.04)
    _o(lot, (0.16, 0.24, 0.1), h @ T(0, -0.1, 0.32), "#e03a30", 0.04)
    for s in (-1, 1):
        lot.ajouter(geo.disque(0.115, 16), h @ T(s * 0.17, 0.24, 0.276), geo.matiere("#ffffff", 0.6))
        lot.ajouter(geo.disque(0.06, 12), h @ T(s * 0.15, 0.24, 0.282), geo.matiere("#1d1a22", 0.6))


def corbeau(lot, m, vol=True):
    n = "#2a2a35"
    _o(lot, (0.5, 0.45, 1.0), m, n, 0.15)
    _o(lot, (0.42, 0.42, 0.42), m @ T(0, 0.22, 0.6), n, 0.13)
    _o(lot, (0.16, 0.14, 0.36), m @ T(0, 0.18, 0.92), "#f0a030", 0.04)
    _o(lot, (0.4, 0.1, 0.5), m @ T(0, 0.02, -0.65), n, 0.04)
    for s in (-1, 1):
        lot.ajouter(geo.disque(0.08, 12), m @ T(s * 0.215, 0.28, 0.66) @ R(0, s * math.pi / 2, 0), geo.matiere("#ffffff", 0.6))
        if vol:
            _o(lot, (1.1, 0.1, 0.66), m @ T(s * 0.72, 0.28, 0) @ R(0, 0, s * 0.5), n, 0.05)
            _o(lot, (0.8, 0.08, 0.5), m @ T(s * 1.5, 0.52, -0.08) @ R(0, s * 0.15, s * 0.12), "#383846", 0.04)
        else:
            _o(lot, (0.1, 0.34, 0.8), m @ T(s * 0.27, 0.02, -0.1), "#383846", 0.04)


def epouvantail(lot, m):
    """Épouvantail souriant, bras en croix, face à +z, 6,2 de haut."""
    paille = "#e3bd62"
    _o(lot, (0.34, 6.0, 0.34), m @ T(0, 2.6, -0.3), BOIS2, 0.08)
    _o(lot, (6.0, 0.28, 0.28), m @ T(0, 3.95, -0.3), BOIS2, 0.07)
    _o(lot, (2.05, 2.2, 1.0), m @ T(0, 3.1, 0), "#5a6fa0", 0.18, 0.95)
    _o(lot, (2.15, 0.26, 1.08), m @ T(0, 2.25, 0), "#d1a84c", 0.06, 0.95)
    for (x, y, c, a) in ((-0.5, 2.8, "#b5473c", 0.2), (0.55, 3.5, "#e8cf9a", -0.15)):
        _o(lot, (0.62, 0.6, 0.06), m @ T(x, y, 0.51) @ R(0, 0, a), c, 0.03, 0.95)
    for s in (-1, 1):
        _o(lot, (1.75, 0.82, 0.82), m @ T(s * 1.75, 3.95, -0.1), "#5a6fa0", 0.16, 0.95)
        _o(lot, (0.8, 1.7, 0.8), m @ T(s * 0.48, 1.25, 0), "#6e5a3c", 0.14, 0.95)
        for i in range(7):
            a = (i - 3) * 0.25
            _o(lot, (0.75, 0.1, 0.1), m @ T(s * 2.85, 3.95 + 0.4 * math.sin(a), -0.1 + 0.14 * (i % 3 - 1)) @ R(0, 0, s * a), paille, 0.03, 0.95)
            _o(lot, (0.1, 0.6, 0.1), m @ T(s * 0.48 + (i - 3) * 0.11, 0.25, 0.1 * (i % 3 - 1)) @ R(0, 0, (i - 3) * 0.06), paille, 0.03, 0.95)
    h = m @ T(0, 5.05, 0) @ R(0, 0, 0.07)
    _o(lot, (1.36, 1.3, 1.26), h, "#ead2a2", 0.24, 0.98)
    for s in (-1, 1):                                       # yeux en boutons, sourire cousu, joues
        lot.ajouter(geo.disque(0.16, 20), h @ T(s * 0.28, 0.14, 0.645), geo.matiere("#3a2415", 0.5))
        for q in (-0.05, 0.05):
            lot.ajouter(geo.disque(0.03, 8), h @ T(s * 0.28 + q, 0.16, 0.65), geo.matiere("#ead2a2", 0.8))
        lot.ajouter(geo.disque(0.13, 18), h @ T(s * 0.44, -0.16, 0.642), geo.matiere("#e8856a", 0.95))
    for i in range(9):
        a = -math.pi / 2 + (i - 4) * 0.27
        _o(lot, (0.11, 0.07, 0.05), h @ T(0.34 * math.cos(a), -0.02 + 0.34 * math.sin(a), 0.64) @ R(0, 0, a + math.pi / 2), "#3a2415", 0.02)
    _o(lot, (2.5, 0.14, 2.3), h @ T(0, 0.62, 0), "#b98a3e", 0.05, 0.95)
    _o(lot, (1.35, 0.72, 1.3), h @ T(0, 0.95, 0), "#c99a48", 0.2, 0.95)
    _o(lot, (1.4, 0.2, 1.36), h @ T(0, 0.74, 0), "#b5473c", 0.05, 0.95)


def objet(lot, type_, c, base):
    """Objets de la série appelés par objets.py."""
    if type_ == "balai":
        balai(lot, base)
    elif type_ == "balai-sol":
        balai(lot, base @ T(0, 0.2, 0) @ R(math.pi / 2, 0, 0))
    elif type_ in ("poule", "poule-regarde"):
        poule(lot, base, c or "#ffffff", 0.75 if type_ == "poule-regarde" else 0.0)
    elif type_ == "corbeau":
        corbeau(lot, base)
    elif type_ == "epouvantail":
        epouvantail(lot, base)
    elif type_ == "plume":
        plume(lot, base)
    elif type_ == "pomme":
        pomme_(lot, base)
    elif type_ == "piece":
        lot.ajouter(geo.cylindre(0.42, 0.42, 0.1, 28), base @ R(math.pi / 2, 0, 0), geo.matiere("#ffc83a", 0.3, 0.5))
        lot.ajouter(geo.tore(0.34, 0.04, 6, 24), base @ T(0, 0, 0.05), geo.matiere("#e09a1c", 0.35, 0.5))
        lot.ajouter(geo.octaedre(0.2), base @ T(0, 0, 0.03) @ S(1, 1, 0.4), geo.matiere("#e09a1c", 0.35, 0.5))
    elif type_ == "marteau":
        _o(lot, (0.2, 1.7, 0.2), base @ T(0, 0.45, 0), BOIS2, 0.05)
        _o(lot, (1.15, 0.6, 0.6), base @ T(0, 1.3, 0), "#5c6270", 0.1, 0.4, 0.5)
    elif type_ == "hallebarde":
        _o(lot, (0.17, 6.6, 0.17), base @ T(0, 1.0, 0), BOIS2, 0.05)
        _o(lot, (0.95, 0.85, 0.1), base @ T(0.45, 3.75, 0), "#c3ccd8", 0.04, 0.3, 0.55)
        _o(lot, (0.24, 1.2, 0.12), base @ T(0, 4.65, 0), "#dfe6ee", 0.05, 0.3, 0.55)
    elif type_ == "epee-main":
        epee(lot, base @ T(0, 0.75, 0.2) @ R(math.pi, 0, 0) @ S(1.5) @ T(0, -0.85, 0))
    elif type_ == "tonneau":
        for i, r in enumerate((0.78, 0.9, 0.92, 0.9, 0.78)):
            lot.ajouter(geo.cylindre(r, r, 0.42, 18), base @ T(0, 0.21 + i * 0.42, 0), geo.matiere(BOIS2 if i % 2 else BOIS3, 0.9))
        for y in (0.42, 1.68):
            lot.ajouter(geo.tore(0.9, 0.06, 6, 24), base @ T(0, y, 0) @ R(math.pi / 2, 0, 0), geo.matiere("#3c4048", 0.5, 0.4))
    elif type_ == "caisse":
        _o(lot, (1.5, 1.1, 1.5), base @ T(0, 0.55, 0), BOIS3, 0.05, 0.95)
        for y in (0.2, 0.9):
            _o(lot, (1.6, 0.22, 1.6), base @ T(0, y, 0), BOIS2, 0.04, 0.95)
    elif type_ == "foin":
        _o(lot, (2.4, 1.5, 1.6), base @ T(0, 0.75, 0), "#e3bd62", 0.2, 1.0)
        for x in (-0.6, 0.6):
            _o(lot, (0.12, 1.54, 1.64), base @ T(x, 0.75, 0), "#b5473c", 0.04, 1.0)
    elif type_ == "potion":                                # fiole violette bouchée, tenue à la main ou posée (origine au goulot)
        lot.ajouter(geo.sphere(0.62, 24, 16), base @ T(0, -0.75, 0), geo.matiere("#a45ae0", 0.18, 0.0, "#a45ae0", 0.5))
        _o(lot, (0.34, 0.6, 0.34), base @ T(0, -0.1, 0), "#d9c4f2", 0.08, 0.2)
        _o(lot, (0.44, 0.24, 0.44), base @ T(0, 0.28, 0), BOIS3, 0.06)
    elif type_ in ("panneau-chemins", "panneau-guerre"):   # MINE à gauche, FORÊT à droite (épisode 1) ; BATAILLE et CHÂTEAU (épisode 2 ou 3, version B)
        import mots  # noqa: F401
        _o(lot, (0.4, 10.4, 0.4), base @ T(0, 5.2, 0), BOIS, 0.08)
        for s, y, t in ((-1, 9.6, "MINE"), (1, 8.3, "FORÊT")) if type_ == "panneau-chemins" else ((-1, 9.6, "BATAILLE"), (1, 8.3, "CHÂTEAU")):
            q = base @ T(s * 1.35, y, 0.25)
            _o(lot, (3.0, 1.0, 0.2), q, BOIS3, 0.06, 0.95)
            _o(lot, (0.72, 0.72, 0.19), q @ T(s * 1.5, 0, 0) @ R(0, 0, math.pi / 4), BOIS3, 0.05, 0.95)
            _texte(lot, q @ T(0, 0, 0.115), t, 2.5, 0.8)
    elif type_ == "casque-pendu":                          # casque audio au bout de son fil ; origine = point d'accroche en haut
        for i in range(3):
            _o(lot, (0.07, 0.36, 0.07), base @ T(0.07 * math.sin(i * 0.7), -0.16 - i * 0.3, 0) @ R(0, 0, 0.2 * math.cos(i * 0.7)), "#23262e", 0.03)
        q = base @ T(0.1, -1.35, 0) @ R(0, 0.3, 0.25)
        _o(lot, (1.62, 0.16, 0.34), q @ T(0, 0.5, 0), "#23262e", 0.07)
        for x in (-1, 1):
            _o(lot, (0.16, 0.95, 0.3), q @ T(x * 0.78, 0.06, 0), "#23262e", 0.06)
            _o(lot, (0.34, 0.78, 0.78), q @ T(x * 0.82, -0.36, 0), "#e2382c", 0.14)
            _o(lot, (0.12, 0.5, 0.5), q @ T(x * 1.0, -0.36, 0), "#23262e", 0.05)
    elif type_ == "recette":                               # l'inventaire d'une potion : deux cases pleines, la troisième (la plume) vide ; face à +z, 5,2 x 6,6
        _o(lot, (5.2, 6.7, 0.2), base, BOIS2, 0.12)
        _o(lot, (4.8, 6.3, 0.22), base @ T(0, 0, 0.02), "#4a2f1d", 0.1)
        for i, y in enumerate((2.05, 0.0, -2.05)):
            _o(lot, (4.3, 1.8, 0.2), base @ T(0, y, 0.08), "#ecd9ae" if i < 2 else "#8a6a48", 0.1, 0.95)
            _o(lot, (1.0, 1.0, 0.1), base @ T(1.35, y, 0.2), "#4fae4a" if i < 2 else "#d8483a", 0.08)
            if i < 2:                                       # coche
                _o(lot, (0.16, 0.36, 0.06), base @ T(1.17, y - 0.1, 0.27) @ R(0, 0, 0.75), "#ffffff", 0.02)
                _o(lot, (0.16, 0.68, 0.06), base @ T(1.45, y + 0.02, 0.27) @ R(0, 0, -0.6), "#ffffff", 0.02)
            else:                                           # croix
                for a in (-1, 1):
                    _o(lot, (0.17, 0.76, 0.06), base @ T(1.35, y, 0.27) @ R(0, 0, a * math.pi / 4), "#ffffff", 0.02)
        q = base @ T(-0.8, 2.05, 0.45)                      # champignon rouge
        _o(lot, (0.4, 0.75, 0.3), q @ T(0, -0.35, 0), "#fbf1dc", 0.1)
        _o(lot, (1.3, 0.62, 0.45), q @ T(0, 0.2, 0), "#d8342c", 0.2)
        for x, y in ((-0.35, 0.18), (0.05, 0.33), (0.38, 0.12)):
            lot.ajouter(geo.disque(0.11, 16), q @ T(x, y, 0.235), geo.matiere("#ffffff", 0.8))
        q = base @ T(-0.8, 0.0, 0.45)                       # fiole verte
        lot.ajouter(geo.sphere(0.56, 24, 16), q @ T(0, -0.15, 0) @ S(1, 1, 0.6), geo.matiere("#58c85a", 0.2))
        _o(lot, (0.3, 0.5, 0.26), q @ T(0, 0.45, 0), "#bfe9c2", 0.06, 0.2)
        _o(lot, (0.36, 0.2, 0.32), q @ T(0, 0.72, 0), BOIS3, 0.05)
        q = base @ T(-0.8, -2.05, 0.22) @ R(0, 0, -0.5) @ S(1.15)   # silhouette de la plume qui manque
        for i, w in enumerate((0.2, 0.32, 0.38, 0.36, 0.28, 0.14)):
            for s in (-1, 1):
                _o(lot, (w, 0.24, 0.04), q @ T(s * w * 0.42 + 0.03 * i, -0.3 + i * 0.19, 0) @ R(0, 0, s * 0.5), "#4a2f1d", 0.02, 0.95)
        _o(lot, (0.05, 1.5, 0.05), q @ T(0.05, 0, 0) @ R(0, 0, -0.08), "#4a2f1d", 0.02)
    elif type_ in ("avis-pierre", "avis-herbe"):            # le dessin de ce qu'on lui demande, tenu à deux mains ; face à +z, 1,9 x 2,3
        base = base @ T(0, -0.72, 0) @ S(0.85)               # tenu par le haut : le visage reste libre
        _o(lot, (1.9, 2.3, 0.05), base, "#f3e2b8", 0.02, 0.95)
        _o(lot, (2.05, 0.2, 0.18), base @ T(0, 1.15, 0.02), "#dcc48c", 0.08, 0.95)
        _o(lot, (2.05, 0.2, 0.18), base @ T(0, -1.15, 0.02), "#dcc48c", 0.08, 0.95)
        if type_ == "avis-pierre":
            for x, y, h, a, k in ((0, 0.0, 1.35, 0, "#3f8df0"), (-0.4, -0.18, 0.9, 0.35, "#63b1ff"), (0.4, -0.18, 0.95, -0.35, "#2f6fd6")):
                _o(lot, (0.42, h, 0.1), base @ T(x, y, 0.06) @ R(0, 0, a), k, 0.04, 0.3, 0.0, k)
                _o(lot, (0.3, 0.3, 0.1), base @ T(x, y, 0.06) @ R(0, 0, a) @ T(0, h / 2, 0) @ R(0, 0, math.pi / 4), k, 0.03, 0.3, 0.0, k)
            _o(lot, (1.4, 0.28, 0.1), base @ T(0, -0.68, 0.06), "#6d6a72", 0.05)
        else:
            _o(lot, (0.09, 1.0, 0.06), base @ T(0, -0.42, 0.05), "#3f8a4a", 0.02)
            for s in (-1, 1):
                _o(lot, (0.55, 0.2, 0.06), base @ T(s * 0.3, -0.5, 0.05) @ R(0, 0, s * 0.6), "#4fa85a", 0.03)
            for i in range(8):
                _o(lot, (0.22, 0.62, 0.05), base @ T(0, 0.32, 0.06 + 0.004 * (i % 2)) @ R(0, 0, i * math.pi / 4) @ T(0, 0.36, 0), "#aebfe8" if i % 2 else "#dfe8ff", 0.02, 0.4, 0.0, "#aebfe8" if i % 2 else "#cfdcff")
            lot.ajouter(geo.disque(0.17, 20), base @ T(0, 0.32, 0.1), geo.matiere("#ffd75a", 0.5))
    elif type_ == "caisse-pommes":                          # origine posée ; 1,7 x 1,2
        _o(lot, (1.7, 0.55, 1.2), base @ T(0, 0.28, 0), BOIS3, 0.05, 0.95)
        for i in range(8):
            pomme_(lot, base @ T(-0.6 + (i % 4) * 0.4, 0.66, -0.25 + 0.5 * (i // 4)) @ S(0.62), "#d9322b" if i % 3 else "#e8a13a")
    elif type_ == "crayon":
        k = c or "#ffcf3f"
        _o(lot, (0.13, 1.0, 0.13), base, k, 0.03)
        lot.ajouter(geo.cylindre(0.0, 0.085, 0.24, 8), base @ T(0, 0.62, 0), geo.matiere("#ead2a2", 0.9))
        _o(lot, (0.14, 0.14, 0.14), base @ T(0, -0.55, 0), "#ff8fb0", 0.04)
    else:
        raise ValueError(f"objet inconnu : {type_}")




def _texte(lot, m, texte, l, h, couleur="#3a2415", fond=BOIS3):
    """Texte peint sur un objet (plan texturé dans le même lot)."""
    cle = ("texte", texte, couleur, fond)
    if cle not in B._speciales:
        B._speciales[cle] = B._matiere_image(f"texte-{texte}", B.image_bpy(f"texte-{texte}-{couleur}", B.image_panneau(texte, (l, h), fond, couleur, None, "900", False)), 0.95)
    mat = B._speciales[cle]
    lot.ajouter(geo.plan(l, h), m, mat, None, lambda nl, Vf: (mat, [(v[0] / l + 0.5, v[1] / h + 0.5) for v in Vf]))


# =====================================================================================
# décors
# =====================================================================================
def _lumiere(d, heure, portee=(90, 460)):
    s, c = d.scene, d.col
    if heure == "matin":
        B.ciel(s, "#4f8fe2", "#ffdcae", sol_hemi="#b39a7c", ciel_hemi="#dfe8ff", force_hemi=1.25)
        B.soleil(c, (15, 13, 17), 3.4, "#ffdca8", 2.5)
        geo.regler_brouillard("#ffdcb4", *portee)
    elif heure == "jour":
        B.ciel(s, "#3f97ea", "#d8edfb", sol_hemi="#a99a80", force_hemi=1.3)
        B.soleil(c, (12, 24, 18), 2.9, "#fff0d6", 2.5)
        geo.regler_brouillard("#d8edfb", *portee)
    else:
        B.ciel(s, "#3a2f86", "#ff9a63", sol_hemi="#8a6c84", ciel_hemi="#b9a6f0", force_hemi=1.75)
        B.soleil(c, (-15, 13, 18), 2.7, "#ffae70", 3.0)
        geo.regler_brouillard("#f49a78", *portee)


def _collines(b, z0=-75):
    b.seg = 1
    for i in range(22):
        x = (i - 10.5) * 13 + 6 * (random(f"cx{i}") - 0.5)
        h = 7 + 9 * random(f"ch{i}")
        z = z0 - 28 * random(f"cz{i}")
        if abs(x) < 24 and z0 > -80:                        # dégagé derrière la porte du village
            z, h = -128 - 12 * random(f"cz{i}"), 5 + 3 * random(f"ch{i}")
        b.bloc((26, h * 2, 22), (x, 0, z), choisir(VERTS, f"cc{i}"), r=4.5, rot=(0, random(f"cr{i}") * 1.2, 0), rug=1.0)
        for j in range(3):                                  # arbres en boule
            q = (x + 14 * (random(f"tx{i}{j}") - 0.5), h - 0.6, z + 7 * (random(f"tz{i}{j}") - 0.2))
            b.bloc((0.7, 2.4, 0.7), (q[0], q[1] + 1, q[2]), BOIS, r=0.1)
            b.bloc((3.6, 3.6, 3.6), (q[0], q[1] + 3.4, q[2]), choisir(["#4f9440", "#5ea34a", "#437f3a"], f"tc{i}{j}"), r=1.0)
    for i in range(9):                                      # montagnes bleutées
        x = (i - 4) * 42 + 14 * (random(f"mx{i}") - 0.5)
        h = 34 + 26 * random(f"mh{i}")
        b.maille(geo.cylindre(1.5, 34, h, 6), (x, h / 2 - 4, -230 - 25 * random(f"mz{i}")), (0, random(f"mr{i}"), 0), "#8fa3c4", 1.0)
    b.seg = 3


def _herbes(b, cle, zone, n):
    x0, x1, z0, z1 = zone
    for i in range(n):
        x, z = x0 + (x1 - x0) * random(f"{cle}x{i}"), z0 + (z1 - z0) * random(f"{cle}z{i}")
        c = choisir(VERTS, f"{cle}c{i}")
        for k in range(3):
            b.bloc((0.12, 0.5 + 0.3 * random(f"{cle}h{i}{k}"), 0.12), (x + (k - 1) * 0.16, 0.22, z), c, r=0.04, rot=(0, 0, (1 - k) * 0.25))
        if random(f"{cle}f{i}") > 0.6:
            b.bloc((0.26, 0.2, 0.26), (x + 0.1, 0.62, z), choisir(FLEURS, f"{cle}g{i}"), r=0.08)


def _lampes(d, lampe):
    for q in ([lampe] if lampe and not isinstance(lampe[0], (list, tuple)) else lampe or []):
        B.point(d.col, tuple(q[:3]), q[3], q[4] if len(q) > 4 else "#ffe3b8", rayon=0.8)


def _peupler(d, habitants):
    for i, h in enumerate(habitants or ()):
        t = h.get("tenue", i)
        t = dict(t) if isinstance(t, dict) else tenue_medievale(t)
        t.update(h.get("plus", {}))
        if h.get("mot"):
            t["mot"], t["motJoueur"] = h["mot"], h.get("joueur", False)
        d.gens.append({"tenue": t, "pos": (h["pos"][0], h.get("y", 0), h["pos"][1]), "rot": math.radians(h.get("rot", 0)), "expr": h.get("expr", "content"),
                       "anim": h.get("anim", "idle"), "graine": h.get("graine", 7 * i + 3)})


def _animer(d, fonctions):
    base = d.poser

    def poser(f):
        base(f)
        for g in fonctions:
            g(f)
    d.poser = poser


def village(scene, collection, heure="matin", habitants=(), cloche=False, ailes=1.0, porte=0.0, etal_="vide", pomme=False, forge_=True, lampe=None, texte=None, **k):
    d = decors.Decor(scene, collection, False)
    d.portee = 600
    d.arbre_lumieres = False
    etal_, forge_ = k.get("etal", etal_), k.get("forge", forge_)
    b, col, soir = d.b, d.col, heure == "soir"
    _lumiere(d, heure)
    _lampes(d, lampe)
    # --- sols : herbe, place pavée, rue
    b.plan_sol((400, 400), (0, -0.06, -60), "#74b04e")
    B.sol(col, (30, 34), (0, 0.0, 3), B.texture_paves("#cdb992"), (8, 9))
    B.sol(col, (9.4, 60), (0, 0.01, -38), B.texture_paves("#c7b088"), (3, 17))
    b.plan_sol((6.4, 62), (0, -0.02, -98), "#d9bd85")
    for i in range(46):                                     # bord de la place : dalles irrégulières
        a = i * 2 * math.pi / 46
        b.bloc((1.5, 0.2, 1.1), (15.2 * math.cos(a), 0.0, 2 + 16.5 * math.sin(a)), choisir(PIERRES, f"bp{i}"), r=0.08, rot=(0, -a + math.pi / 2, 0))
    for i in range(4):
        b.maille(geo.anneau(3.2 + i * 0.02, 3.5, 48), (0, 0.02, -6), (-math.pi / 2, 0, 0), "#e8d8b4", ombre=False)
    # --- maisons
    mods = {v: _modele(col, f"vm{v}", maison(v, soir)) for v in range(8)}
    for s in (-1, 1):
        for i, (x, z, r) in enumerate(((17.5, 9.5, 1.45), (17.8, 0.4, 1.52), (14.6 if s < 0 else 13.4, -10.6 if s > 0 else -16.0, 1.05), (9.7, -25.5, 1.5), (9.5, -34.2, 1.55), (9.6, -43.0, 1.52))):
            if s > 0 and i == 3:
                continue                                    # la place du beffroi
            _instance(col, mods[(i * 3 + (s > 0) * 2) % 8], T(s * x, 0, z) @ R(0, -s * r, 0))
        for i in range(3):                                  # rang de derrière : toits
            _instance(col, mods[(i * 2 + 1 + (s > 0)) % 8], T(s * (21 + i * 1.5), 0, -19 - i * 10.5) @ R(0, -s * 0.5, 0))
        for i in range(3):                                  # côté caméra (plans vers +z)
            _instance(col, mods[(i + 4 * (s > 0)) % 8], T(s * (4.4 + i * 8.8), 0, 38 - i * 1.5) @ R(0, math.pi + s * 0.12 * i, 0))
    fonctions = [beffroi(b, d, BEFFROI, soir, cloche), rempart(b, d, PORTE_Z, porte, soir)]
    puits(b, (0, 0, -6))
    if forge_:
        forge(b, d, FORGE, soir)
        with b.groupe((FORGE[0], 0, FORGE[1]), (0, 0.55, 0)):
            enseigne(b, (3.6, 4.0, 1.6), "epee", 0.4)
    if etal_:
        etal(b, (ETAL[0], 0, ETAL[1]), etal_, pomme, -0.32)
    # --- vie : tonneaux, foin, charrette, fanions
    for (t, x, z, r, e) in (("tonneau", -12.2, -3.4, 0, 1.0), ("tonneau", -11.0, -2.2, 0, 0.9), ("caisse", -12.6, -1.0, 0.4, 1.0), ("foin", 11.6, 4.2, 0.5, 1.0), ("foin", 12.4, 5.9, 0.2, 0.95),
                            ("tonneau", 9.3, -8.2, 0, 1.0), ("caisse", 10.6, -6.6, 0.3, 1.0), ("caisse", -5.6, -21.4, 0.2, 1.0), ("tonneau", 5.6, -21.6, 0, 1.0)):
        objet(b.lot, t, None, T(x, 0, z) @ R(0, r, 0) @ S(e))
    for z, y in ((-20.5, 10.6), (-31.0, 10.4)):
        B.fanions(b, (-6.6, y, z), (6.6, y + 0.3, z), 12)
    # --- au loin
    _collines(b)
    fonctions.append(moulin(b, d, (-17.5, 13.5, -84), 1.75, ailes, 0.25))
    chateau(b, (17, 45, -200), 1.35)
    _herbes(b, "vh", (-34, -19, -10, 24), 30)
    _herbes(b, "vi", (19, 34, -10, 24), 30)
    _peupler(d, habitants)
    _animer(d, fonctions)
    return d


def champ(scene, collection, heure="matin", habitants=(), ailes=1.0, mot=True, poules=0, lampe=None, texte=None, **_):
    d = decors.Decor(scene, collection, False)
    d.portee = 600
    d.arbre_lumieres = False
    b, col, soir = d.b, d.col, heure == "soir"
    _lumiere(d, heure)
    _lampes(d, lampe)
    b.plan_sol((400, 400), (0, -0.05, -60), "#74b04e")
    B.sol(col, (4.4, 60), (5.4, 0.0, -6), B.texture_paves("#c9a873"), (2, 24))
    # blé : touffes en rangs, un modèle répété, trouée autour de l'épouvantail
    def touffe(q):
        q.seg = 1
        for i in range(7):
            x, z = 0.75 * (random(f"bx{i}") - 0.5), 0.75 * (random(f"by{i}") - 0.5)
            h = 1.7 + 0.5 * random(f"bh{i}")
            q.bloc((0.09, h, 0.09), (x, h / 2, z), "#d9b04a", r=0.02, rot=(0.1 * z, 0, -0.14 * x))
            q.bloc((0.19, 0.62, 0.19), (x, h + 0.2, z), "#f0c95c", r=0.06)
    m = _modele(col, "ble", touffe)
    for i in range(17):
        for j in range(20):
            x, z = -14.6 + i * 1.0 + 0.3 * (random(f"tx{i}{j}") - 0.5), 9 - j * 1.35 + 0.3 * (random(f"tz{i}{j}") - 0.5)
            if x < 2.6 and not (abs(x) < 2.5 and -1.6 < z < 14):
                _instance(col, m, T(x, 0, z) @ R(0, 6.28 * random(f"tr{i}{j}"), 0) @ S(0.9 + 0.3 * random(f"ts{i}{j}")))
    epouvantail(b.lot, T(0, 0, -0.6))
    if mot:
        d.mots = [("Épouvantail", (0, 7.6, -0.6), False)]
    fonctions = [moulin(b, d, (-7.5, 0, -30), 1.5, ailes, 0.25)]
    # poulailler
    with b.groupe((9.6, 0, -9), (0, -0.35, 0)):
        for x in (-1.6, 1.6):
            for z in (-1.2, 1.2):
                b.bloc((0.26, 1.4, 0.26), (x, 0.7, z), BOIS, r=0.05)
        for i in range(5):
            b.bloc((4.0, 0.56, 3.0), (0, 1.6 + i * 0.52, 0), "#b5473c" if i % 2 else "#c4553f", r=0.05)
        b.bloc((1.0, 1.3, 0.1), (-0.8, 2.3, 1.55), "#3a2415", r=0.1)
        _fenetre(b, (1.0, 2.7, 1.52), soir, "#fbf1dc", t=(0.8, 0.8))
        with b.groupe((0, 4.1, 0)):
            b.maille(_pignon(2.9, 4.0, 1.9), (0, 0, 0), (0, math.pi / 2, 0), "#c4553f", 0.95)
            _toit(b, 4.2, 3.4, 1.9, TUILES[3], "pl", 4, 0.4)
        for i in range(5):
            b.bloc((0.9, 0.1, 0.2), (-0.8, 1.35 - i * 0.28, 1.9 + i * 0.42), BOIS3, r=0.03)
        b.bloc((0.9, 0.08, 2.4), (-0.8, 0.72, 2.75), BOIS2, r=0.03, rot=(0.58, 0, 0))
    for i in range(12):                                     # clôture le long du chemin
        for x, z in ((2.9, 9 - i * 2.4),):
            b.bloc((0.26, 1.7, 0.26), (x, 0.85, z), BOIS2, r=0.05)
            for y in (0.7, 1.3):
                b.bloc((0.14, 0.18, 2.4), (x, y, z - 1.2), BOIS3, r=0.04)
    for i in range(poules):
        a, r = i * 2.4, 1.0 + 0.62 * i ** 0.72
        poule(b.lot, T(7.4 + r * math.cos(a) * 0.9, 0, -2.6 + r * math.sin(a)) @ R(0, 2.2 * (random(f"po{i}") - 0.5), 0), ["#ffffff", "#d98a45", "#fbf1dc"][i % 3])
    mods = {v: _modele(col, f"cm{v}", maison(v, soir)) for v in range(4)}
    for i, (x, z, r) in enumerate(((16, -34, -0.6), (9, -44, -0.2), (24, -42, -0.5), (0, -52, 0.1), (17, -53, 0))):
        _instance(col, mods[i % 4], T(x, 0, z) @ R(0, r, 0))
    _collines(b, -85)
    chateau(b, (26, 45, -200), 1.35)
    _herbes(b, "ch", (3.4, 16, -16, 12), 46)
    _peupler(d, habitants)
    _animer(d, fonctions)
    return d
