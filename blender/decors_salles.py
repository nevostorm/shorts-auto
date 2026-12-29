"""
Décors école, sport et intérieurs : portage de src/decors/Ecole.tsx, Sport.tsx et Interieurs.tsx.
Repère three.js, mêmes conventions que decors.py.
"""
import math

import geo
from geo import T
from hasard import random
import briques as B
from decors import Decor, figurant, ciel_exterieur


# =====================================================================================
# salle de classe
# =====================================================================================
def pupitre(d, p, seed, eleve):
    b = d.b
    with b.groupe(p):
        B.table(b, (0, 0, 0), (2.2, 1.4), 1.85, "#d9b07a", pieds="#3a3d45")
        B.chaise(b, (0, 0, 1.2), math.pi, ["#2f6fb5", "#e0533d", "#3f9a5a"][seed % 3])
        b.bloc((0.8, 0.04, 0.6), (-0.3, 1.95, 0), "#fafafa", r=0.01, ombre=False)
        b.bloc((0.6, 0.18, 0.22), (0.55, 2.0, -0.2), ["#e74c3c", "#9b59b6", "#f1c40f"][seed % 3], r=0.06)
        if eleve:
            d.figurant(figurant(seed), (0, -0.9, 1.2), math.pi, "neutre" if random(f"ex{seed}") > 0.5 else "content")


def classe(scene, collection, texte=None, eleves=True, batons=0, **_):
    """`eleves` : False = classe vide ; `batons` : n bâtons à la craie au tableau, par paquets de cinq (retenue de Hugo)."""
    texte = texte or "Leçon du jour"
    d = Decor(scene, collection)
    b = d.b
    B.piece(d, "#7fb59a", B.texture_parquet(), (5, 7), mur_haut="#f3ecd9")
    B.lumiere_interieur(scene, collection, d.fond, soleil_p=(-16, 13, 6))
    with b.groupe((0, 4.6, -6.9)):
        b.bloc((9.4, 3.9, 0.2), c="#8a5a33", r=0.06)
        B.panneau(d, texte, (9, 3.5), b.m @ T(0, 0, 0.12), fond="#2f5b46", couleur="#f4f4ea", craie=True, epaisseur=0.04)
        b.bloc((9, 0.18, 0.4), (0, -2.0, 0.25), "#8a5a33", r=0.04)
        blanc = geo.matiere("#ffffff", 1.0, 0.0, "#ffffff", 0.35)
        for i in range(batons):
            g, k = divmod(i, 5)
            x = -4.0 + g * 2.55
            if k == 4:
                b.maille(geo.boite((2.3, 0.13, 0.03)), (x + 0.75, 0, 0.2), (0, 0, 0.42), mat=blanc, ombre=False)
            else:
                b.maille(geo.boite((0.13, 1.7, 0.03)), (x + k * 0.5, 0, 0.2), (0, 0, 0.08 * (random(f"bt{i}") - 0.5)), mat=blanc, ombre=False)
    B.horloge(b, (7.2, 6.6, -6.85))
    B.affiche(b, (-7.2, 5.6, -6.9), 1)
    B.affiche(b, (-9.9, 5.4, -2), 2, rot=(0, math.pi / 2, 0))
    for z in (0, 6):
        B.fenetre_mur(b, (-9.9, 4.8, z), (0, math.pi / 2, 0))
    B.etagere(b, (9.4, 0, -1), 3, rot=(0, -math.pi / 2, 0), l=4)
    B.table(b, (-5.4, 0, -4.2), (3.4, 1.7), 2.1, "#a0693d")
    b.bloc((0.9, 0.5, 0.7), (-6.2, 2.45, -4.2), "#e74c3c", r=0.05)
    B.plante(b, (8.6, 0, -6))
    for i, x in enumerate((-6.5, -3.6, 3.6, 6.5)):
        for j, z in enumerate((-1.2, 2.6, 6.4)):
            pupitre(d, (x, 0, z), i * 3 + j, eleves and random(f"el{i}{j}") > 0.35)
    for x in (-4, 0, 4):
        for z in (0, 7):
            B.plafonnier(b, (x, 8.4, z))
    return d


# =====================================================================================
# cour de récréation
# =====================================================================================
def panier_cour(b, p, rotY=0.0):
    with b.groupe(p, (0, rotY, 0)):
        b.bloc((0.3, 7, 0.3), (0, 3.5, 0), "#30343c", r=0.08, metal=0.4, rug=0.4)
        b.bloc((2.6, 1.7, 0.12), (0, 7.2, 0.4), "#fafafa", r=0.04)
        b.bloc((1.0, 0.7, 0.05), (0, 6.9, 0.48), "#e74c3c", r=0.02, ombre=False)
        b.maille(geo.tore(0.42, 0.04, 8, 32), (0, 6.55, 0.95), (math.pi / 2, 0, 0), "#ff6a2b", ombre=False)


def grillage(b, x):
    with b.groupe((x, 0, 0)):
        for i in range(9):
            b.bloc((0.14, 2.6, 0.14), (0, 1.3, 14 - i * 4.5), "#2e7d4f", r=0.04)
        b.bloc((0.06, 2.3, 36), (0, 1.3, -4), "#3f9a5a", r=0.02)
        b.bloc((0.12, 0.12, 36), (0, 2.6, -4), "#2e7d4f", r=0.04)


def cour(scene, collection, texte=None, foule=0, **_):
    texte = texte or "ÉCOLE"
    d = Decor(scene, collection)
    b = d.b
    ciel_exterieur(d, False)
    B.sol(collection, (80, 80), (0, 0, -10), B.texture_bitume(), (20, 20), rug=0.95)
    b.maille(geo.anneau(3.2, 3.45, 64), (0, 0.01, -2), (-math.pi / 2, 0, 0), "#f5f5f0", ombre=False)
    for i, c in enumerate(("#f1c40f", "#e74c3c", "#3498db", "#2ecc71", "#9b59b6")):
        b.bloc((1.3, 0.02, 1.3), (-7, 0.01, 4 - i * 1.45), c, r=0.01, ombre=False)
    with b.groupe((0, 0, -16)):
        b.bloc((34, 9, 6), (0, 4.5, 0), "#f1e3c6", r=0.08)
        b.bloc((34.4, 0.5, 6.4), (0, 9.1, 0), "#a24b3a", r=0.06)
        b.bloc((34.1, 0.8, 6.1), (0, 0.4, 0), "#c2b49a", r=0.05)
        for x in (-13, -8, -3, 3, 8, 13):
            for y in (2.7, 6.6):
                with b.groupe((x, y, 3.05)):
                    b.bloc((2.8, 2.4, 0.14), c="#fafafa", r=0.04)
                    b.bloc((2.5, 2.1, 0.06), (0, 0, 0.06), "#5e88b3", r=0.02, rug=0.15, metal=0.2, ombre=False)
                    b.bloc((0.08, 2.1, 0.04), (0, 0, 0.1), "#fafafa", r=0.01, ombre=False)
        b.bloc((3.2, 4.2, 0.3), (0, 2.1, 3.0), "#2f6fb5", r=0.05)
        B.panneau(d, texte, (6, 1.3), b.m @ T(0, 5.0, 3.2), fond="#2f6fb5", couleur="#ffffff")
        b.bloc((5, 0.25, 2), (0, 0.12, 4), "#c9c4bc", r=0.04)
    grillage(b, -15)
    grillage(b, 15)
    panier_cour(b, (11, 0, -6), -0.5)
    B.arbre(b, (-11, 0, -8), 5)
    B.arbre(b, (12, 0, 6), 6)
    B.banc(b, (-12.5, 0, 2), math.pi / 2)
    B.banc(b, (12.5, 0, -1), -math.pi / 2)
    for i in range(foule):
        a = -1.15 + (2.3 * i) / max(1, foule - 1) + (random(f"ca{i}") - 0.5) * 0.1
        r = 7.5 + random(f"cr{i}") * 4
        d.figurant(figurant(400 + i), (math.sin(a) * r, 0, -math.cos(a) * r + 1), -a,
                   ["surpris", "choque", "surpris", "content"][int(random(f"ce{i}") * 4)], graine=i)
    for i, (x, z) in enumerate(((-6, -9), (-4.6, -9.6), (6, -10), (7.5, -8.5), (9, 2))):
        d.figurant(figurant(20 + i), (x, 0, z), (random(f"rc{i}") - 0.5) * 2.4, "rire" if i % 2 else "content",
                   "saute" if i == 4 else "idle")
    return d


# =====================================================================================
# cantine
# =====================================================================================
def plateau(b, p, seed):
    with b.groupe(p):
        b.bloc((1.3, 0.06, 0.9), c="#e0d6c4", r=0.02, ombre=False)
        b.maille(geo.cylindre(0.3, 0.26, 0.1, 24), (-0.25, 0.08, 0), c="#ffffff", rug=1.0, ombre=False)
        b.bloc((0.35, 0.12, 0.3), (-0.25, 0.16, 0), ["#e67e22", "#c0392b", "#27ae60"][seed % 3], r=0.05, ombre=False)
        b.bloc((0.25, 0.3, 0.25), (0.4, 0.18, 0.15), "#d8f0ff", r=0.05, rug=0.1)
        b.bloc((0.3, 0.1, 0.3), (0.35, 0.08, -0.22), "#f1c40f", r=0.04, ombre=False)


ASSISE = 0.95                                               # hauteur d'un élève assis sur un banc de la cantine


def cantine(scene, collection, texte=None, service=0.0, attables=False, **_):
    """`attables` : élèves assis sur les bancs du fond des tables, face à l'allée ; tables rapprochées. `service` : avance le comptoir (z = -5,6 + service) pour que la cantinière tienne debout derrière (1,9 suffit)."""
    texte = texte or "MENU\nFrites - Poisson"
    d = Decor(scene, collection)
    b = d.b
    B.piece(d, "#f2d5a3", B.texture_carrelage("#e3ddd2"), (8, 10), mur_haut="#fbf6ec", plinthe="#d99a4e")
    B.lumiere_interieur(scene, collection, d.fond, soleil_p=(16, 13, 8))
    with b.groupe((0, 0, -5.6 + service)):
        b.bloc((14, 2.2, 1.6), (0, 1.1, 0), "#c0c7cf", r=0.06, metal=0.5, rug=0.3)
        b.bloc((14.2, 0.12, 1.8), (0, 2.25, 0), "#9aa3ad", r=0.03, metal=0.6, rug=0.25)
        for i, x in enumerate((-5, -2.5, 0, 2.5, 5)):
            b.bloc((1.9, 0.35, 1.0), (x, 2.4, 0), ["#e67e22", "#27ae60", "#c0392b", "#f1c40f", "#8e5a33"][i], r=0.08)
        if not service:
            b.bloc((14, 0.1, 1.2), (0, 3.8, 0.1), "#d6eaf8", r=0.02, rug=0.05, metal=0.1)
    B.panneau(d, texte, (5, 2.4), T(0, 6.4, -6.9), fond="#2d3436", couleur="#ffeaa7", craie=True)
    B.horloge(b, (-6.5, 6.4, -6.85))
    for z in (0, 7):
        B.fenetre_mur(b, (9.9, 4.8, z), (0, -math.pi / 2, 0))
    for i, x in enumerate((-4.6, 4.6) if attables else (-6.2, 6.2)):
        B.table(b, (x, 0, 2), (2.6, 9), 1.8, "#e9e3d6", pieds="#7f8c8d")
        b.bloc((0.9, 0.15, 9), (x - 1.9, 1.1, 2), "#e67e22", r=0.04)
        b.bloc((0.9, 0.15, 9), (x + 1.9, 1.1, 2), "#e67e22", r=0.04)
        for j, z in enumerate((-1, 1.2, 3.4, 5.6)):
            plateau(b, (x + (0.6 if j % 2 else -0.6), 1.92, z), i * 4 + j)
            if attables:
                s = 1 if x > 0 else -1
                d.figurant(figurant(700 + i * 4 + j), (s * 6.7, ASSISE, z), -s * math.pi / 2, ["rire", "content", "neutre", "content"][(i + j) % 4], "assis-blesse", graine=70 + i * 4 + j)
    for x in (-4, 0, 4):
        for z in (-1, 6):
            B.plafonnier(b, (x, 8.4, z))
    return d


# =====================================================================================
# sport : gymnase, stade
# =====================================================================================
def _filet_cylindre(b, p, r_haut, r_bas, h, seg, opacite, ep=0.015):
    """Cylindre ouvert en fil de fer (comme wireframe de three : verticales, cercles et diagonales)."""
    haut = [(r_haut * math.sin(2 * math.pi * j / seg), h / 2, r_haut * math.cos(2 * math.pi * j / seg)) for j in range(seg + 1)]
    bas = [(r_bas * math.sin(2 * math.pi * j / seg), -h / 2, r_bas * math.cos(2 * math.pi * j / seg)) for j in range(seg + 1)]
    V = haut + bas
    n = seg + 1
    aretes = []
    for j in range(seg):
        aretes += [(j, n + j), (n + j, j + 1), (j, j + 1), (n + j, n + j + 1)]
    with b.groupe(p):
        B.fil_de_fer(b, V, aretes, ep, B.matiere_alpha("#ffffff", opacite, 0.8))


def _filet_boite(b, p, t, opacite, ep=0.02):
    x, y, z = t[0] / 2, t[1] / 2, t[2] / 2
    V = [(sx * x, sy * y, sz * z) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    idx = {v: i for i, v in enumerate(V)}
    aretes = set()
    for i, a in enumerate(V):
        for j, c in enumerate(V):
            if i < j and sum(1 for k in range(3) if a[k] != c[k]) == 1:
                aretes.add((i, j))
    # une diagonale par face (triangulation de BoxGeometry)
    for axe in range(3):
        for s in (-1, 1):
            coins = [v for v in V if (v[axe] > 0) == (s > 0)]
            a = coins[0]
            opp = next(c for c in coins if sum(1 for k in range(3) if a[k] != c[k]) == 2)
            aretes.add((idx[a], idx[opp]))
    with b.groupe(p):
        B.fil_de_fer(b, V, sorted(aretes), ep, B.matiere_alpha("#ffffff", opacite, 0.8))


def panier_basket(b, p, rotY=0.0):
    with b.groupe(p, (0, rotY, 0)):
        b.bloc((3.4, 2.2, 0.15), (0, 6.4, 0), "#fafafa", r=0.04)
        b.bloc((1.3, 0.9, 0.05), (0, 6.1, 0.1), "#e74c3c", r=0.02, ombre=False)
        b.bloc((1.1, 0.7, 0.06), (0, 6.1, 0.12), "#fafafa", r=0.02, ombre=False)
        b.maille(geo.tore(0.5, 0.045, 8, 32), (0, 5.45, 0.75), (math.pi / 2, 0, 0), "#ff6a2b", ombre=False)
        _filet_cylindre(b, (0, 5.0, 0.75), 0.5, 0.3, 0.9, 16, 0.7)


def cage(b, p):
    with b.groupe(p):
        b.bloc((0.25, 4.2, 0.25), (-6, 2.1, 0), "#fafafa", r=0.08)
        b.bloc((0.25, 4.2, 0.25), (6, 2.1, 0), "#fafafa", r=0.08)
        b.bloc((12.25, 0.25, 0.25), (0, 4.2, 0), "#fafafa", r=0.08)
        _filet_boite(b, (0, 2.1, -1.5), (12, 4.2, 3), 0.35)


def gradins(d, p, rotY=0.0, rangs=4, largeur=18, graine=0, spectateurs=True):
    b = d.b
    with b.groupe(p, (0, rotY, 0)):
        for r in range(rangs):
            b.bloc((largeur, 0.8 * (r + 1), 1.6), (0, 0.4 * (r + 1), -r * 1.6), "#3a6fb5" if r % 2 else "#2f5f9e", r=0.05)
            if not spectateurs:
                continue
            for i in range(int(largeur // 2)):
                if random(f"gr{graine}{r}{i}") > 0.35:
                    d.figurant(figurant(500 + graine * 50 + r * 10 + i), (-largeur / 2 + 1 + i * 2, 0.8 * (r + 1) - 0.95, -r * 1.6),
                               0, "content" if random(f"ge{graine}{r}{i}") > 0.5 else "surpris",
                               "applaudit" if random(f"ga{graine}{r}{i}") > 0.8 else "idle", graine=r * 10 + i)


def gymnase(scene, collection, texte=None, **_):
    texte = texte or "GYMNASE"
    d = Decor(scene, collection)
    b = d.b
    B.piece(d, "#4a78b8", B.texture_parquet("#d9a86a"), (6, 8), mur_haut="#f3ead2", plinthe="#2f5f9e", plafond="#d9d2c4",
            demi_largeur=12, fond=8, hauteur=11)
    B.lumiere_interieur(scene, collection, d.fond, True, (-14, 16, 8), 1.1)
    b.maille(geo.anneau(2.6, 2.75, 64), (0, 0.012, 2), (-math.pi / 2, 0, 0), "#ffffff", ombre=False)
    for s in (-1, 1):
        b.plan_sol((0.15, 22), (s * 9.5, 0.012, 3), "#ffffff")
    b.plan_sol((6, 5.5), (0, 0.011, -5.2), "#c0392b", 0.9)
    panier_basket(b, (0, 0, -7.9))
    B.panneau(d, texte, (6, 1.1), T(0, 9.6, -7.85), fond="#2f5f9e", couleur="#ffffff", police="800")
    B.horloge(b, (7.5, 8.5, -7.85), r=0.6)
    gradins(d, (-10.5, 0, 6), math.pi / 2, 3, 14, 1)
    for x in (-6, 6):
        B.fenetre_mur(b, (x, 9, -7.9), t=(3.4, 1.6))
    b.bloc((3, 0.35, 2), (8.6, 0.17, -5.5), "#2e86de", r=0.12)
    b.bloc((3, 0.35, 2), (8.6, 0.52, -5.4), "#e84393", r=0.12)
    for i in (-2, -1, 0, 1):
        b.maille(geo.cylindre(0, 0.25, 0.6, 16), (7 + i * 0.8, 0.3, 4), c="#ff9f1a", ombre=False)
    for x in (-6, 0, 6):
        for z in (-3, 5):
            B.plafonnier(b, (x, 10.9, z), (3, 1))
    return d


def stade(scene, collection, texte=None, **_):
    texte = texte or "STADE MUNICIPAL"
    d = Decor(scene, collection)
    b = d.b
    ciel_exterieur(d, False, jour=("#4d9fea", "#d4ebfa", 60, 160))
    pelouse = B.texture_pelouse()
    B.sol(collection, (80, 50), (0, 0, -22), pelouse, (6, 12), rug=1)
    B.sol(collection, (80, 7), (0, 0.005, 6), B.texture_tartan(), (20, 2), rug=0.9)
    B.sol(collection, (80, 30), (0, -0.01, 24), pelouse, (6, 12), rug=1)
    for z in (3.1, 4.8, 6.5, 8.2):
        b.plan_sol((80, 0.1), (0, 0.012, z), "#ffffff")
    b.plan_sol((60, 0.18), (0, 0.01, -2), "#ffffff")
    b.plan_sol((24, 0.18), (0, 0.01, -16), "#ffffff")
    cage(b, (0, 0, -20))
    gradins(d, (0, 0, -26), 0, 4, 30, 2)
    B.panneau(d, texte, (10, 1.4), T(0, 6.4, -33), fond="#1b3b6f", couleur="#ffffff", police="800")
    for x in (-18, 18):
        with b.groupe((x, 0, -24)):
            b.bloc((0.5, 16, 0.5), (0, 8, 0), "#9aa3ad", r=0.1, metal=0.5)
            b.bloc((3.5, 2, 0.6), (0, 16.5, 0.3), "#e8e8e8", emissif="#ffffff", r=0.1)
    B.lampadaire(b, (-12, 0, 11), False, 1)
    return d


# =====================================================================================
# bibliothèque
# =====================================================================================
def lampe_banquier(d, p):
    b = d.b
    with b.groupe(p):
        b.bloc((0.5, 0.1, 0.35), c="#c9a15a", r=0.03, metal=0.6)
        b.bloc((0.06, 0.6, 0.06), (0, 0.3, 0), "#c9a15a", r=0.02, metal=0.6)
        b.maille(geo.cylindre(0.18, 0.18, 0.8, 16, theta=math.pi), (0, 0.65, 0.05), (0, 0, math.pi / 2), "#1e7a4c",
                 emissif="#0d3b24", force=1.0, ombre=False)
        pt = b.m @ T(0, 0.5, 0)
        B.point(d.col, tuple(pt.translation), 4, "#ffe6a8", 3, portee_typique=1.0)


def bibliotheque(scene, collection, texte=None, **_):
    texte = texte or "BIBLIOTHÈQUE"
    d = Decor(scene, collection)
    b = d.b
    B.piece(d, "#8a5a33", B.texture_parquet("#9b6a3f"), (5, 7), mur_haut="#efe3c8", plinthe="#5e3820", plafond="#d8ccb4")
    B.lumiere_interieur(scene, collection, d.fond, True, (-14, 13, 6), 0.95)
    B.panneau(d, texte, (6, 1), T(0, 7.6, -6.85), fond="#5e3820", couleur="#f3e6c8", police="800")
    for i, x in enumerate((-7, -3.5, 3.5, 7)):
        B.etagere(b, (x, 0, -6.4), 60 + i, l=3.2)
    b.bloc((2.6, 1.1, 0.06), (0, 5.2, -6.3), "#fffbe6", r=0.03, ombre=False)
    B.panneau(d, "SILENCE", (2.2, 0.7), T(0, 5.3, -6.25), fond="#c0392b", couleur="#ffffff")
    B.etagere(b, (-9.4, 0, 1), 70, rot=(0, math.pi / 2, 0), l=4)
    B.etagere(b, (9.4, 0, 1), 71, rot=(0, -math.pi / 2, 0), l=4)
    for i, x in enumerate((-5.5, 5.5)):
        B.table(b, (x, 0, -2), (3.4, 2), 2.0, "#7a4a2a")
        lampe_banquier(d, (x - 0.8, 2.1, -2.4))
        for k in range(3):
            b.bloc((0.9, 0.2, 0.65), (x + 0.7, 2.18 + k * 0.21, -1.9), ["#c0392b", "#2980b9", "#27ae60"][(k + i) % 3],
                   rot=(0, k * 0.2, 0), r=0.03)
    B.plante(b, (8.6, 0, 5))
    B.horloge(b, (-8.5, 6.8, -6.85), r=0.5)
    B.affiche(b, (9.9, 5.6, -3), 33, rot=(0, -math.pi / 2, 0))
    B.fenetre_mur(b, (-9.9, 5, 6), (0, math.pi / 2, 0))
    for x in (-4, 4):
        for z in (-1, 6):
            B.plafonnier(b, (x, 8.4, z))
    return d


# =====================================================================================
# chambre, salon
# =====================================================================================
def lit(b, p, rotY=0.0, couette="#3d7cc9"):
    with b.groupe(p, (0, rotY, 0)):
        b.bloc((3.4, 0.9, 6), (0, 0.45, 0), "#9b6a3f", r=0.06)
        b.bloc((3.2, 0.5, 5.8), (0, 1.15, 0), "#f4f4f4", r=0.15)
        b.bloc((3.3, 0.35, 4), (0, 1.5, 0.85), couette, r=0.15)
        b.bloc((2.2, 0.45, 1.0), (0, 1.6, -2.3), "#ffffff", r=0.2)
        b.bloc((3.4, 2.4, 0.3), (0, 1.2, -3), "#8a5a33", r=0.06)


def bureau(b, p, rotY=0.0, nuit=False):
    with b.groupe(p, (0, rotY, 0)):
        B.table(b, (0, 0, 0), (3.6, 1.6), 2.0, "#ececec", pieds="#3a3d45")
        b.bloc((1.9, 1.15, 0.12), (0, 3.0, -0.4), "#1b1b1f", r=0.05)
        b.bloc((1.75, 1.0, 0.02), (0, 3.0, -0.33), "#3b82f6", emissif="#2f6fe0" if nuit else "#1e4fae", r=0.01, ombre=False)
        b.bloc((0.15, 0.5, 0.15), (0, 2.3, -0.45), "#1b1b1f", r=0.03)
        b.bloc((1.3, 0.06, 0.45), (0, 2.1, 0.2), "#2b2b30", r=0.02, ombre=False)
        b.bloc((0.25, 0.06, 0.35), (1.0, 2.1, 0.25), "#2b2b30", r=0.05, ombre=False)
        B.chaise(b, (0, 0, 1.3), math.pi, "#e0533d")


def chambre(scene, collection, nuit=False, affiches=True, veilleuse=(-6, 3.5, -3), **_):
    d = Decor(scene, collection)
    b = d.b
    B.piece(d, "#8fb8de", B.texture_parquet("#b98a5e"), (5, 7), plafond="#c9d3de")
    B.lumiere_interieur(scene, collection, d.fond, chaude=nuit, soleil_p=(8, 14, -4), intensite=0.55 if nuit else 1)
    if nuit:
        B.point(collection, tuple(veilleuse), 25, "#ffb86b", 12, portee_typique=4)
    B.fenetre_mur(b, (4, 4.8, -6.9), nuit=nuit, t=(3.4, 3))
    b.bloc((0.9, 4.4, 0.15), (1.6, 4.6, -6.75), "#e0533d", r=0.08)
    b.bloc((0.9, 4.4, 0.15), (6.4, 4.6, -6.75), "#e0533d", r=0.08)
    lit(b, (-7, 0, -3.5), math.pi / 2)
    bureau(b, (7.6, 0, 0.5), -math.pi / 2, nuit)
    if affiches:
        B.affiche(b, (-4, 5.6, -6.9), 11, t=(2, 2.8))
        B.affiche(b, (-1, 6, -6.9), 12)
    B.affiche(b, (9.9, 5.6, -3), 13, rot=(0, -math.pi / 2, 0))
    B.etagere(b, (-9.4, 0, 4), 14, rot=(0, math.pi / 2, 0), l=3)
    b.maille(geo.disque(3, 48), (0, 0.02, 1), (-math.pi / 2, 0, 0), "#f2c14e", 1.0, ombre=False)
    b.bloc((1, 1.4, 1), (-8.6, 0.7, 0.2), "#9b6a3f", r=0.05)
    b.maille(geo.cylindre(0.3, 0.45, 0.6, 20), (-8.6, 2.0, 0.2), c="#fff1d0", rug=1.0,
             emissif="#ffb35c" if nuit else None, force=1.5)
    b.maille(geo.sphere(0.5, 24, 16), (3.2, 0.5, 3), c="#fafafa", rug=0.6)
    return d


def canape(b, p, c="#5b7fa6"):
    with b.groupe(p):
        b.bloc((7, 1.1, 2.4), (0, 0.8, 0), c, r=0.2)
        b.bloc((7, 2.0, 0.7), (0, 2.0, -0.9), c, r=0.25)
        b.bloc((0.8, 1.7, 2.4), (-3.4, 1.2, 0), c, r=0.25)
        b.bloc((0.8, 1.7, 2.4), (3.4, 1.2, 0), c, r=0.25)
        b.bloc((1.2, 1.0, 0.4), (-2, 1.85, -0.4), "#f2c14e", r=0.2, rot=(0, 0, 0.2))
        b.bloc((1.2, 1.0, 0.4), (2, 1.85, -0.4), "#e0533d", r=0.2, rot=(0, 0, -0.2))


def salon(scene, collection, nuit=False, **_):
    d = Decor(scene, collection)
    b = d.b
    B.piece(d, "#e9d9c4", B.texture_parquet("#a7744a"), (5, 7), mur_haut="#f6efe4", plinthe="#ffffff")
    B.lumiere_interieur(scene, collection, d.fond, soleil_p=(14, 13, 8), intensite=0.6 if nuit else 1)
    if nuit:
        B.point(collection, (7, 4, -4), 30, "#ffb86b", 14, portee_typique=5)
    canape(b, (0, 0, -5.2))
    for i, x in enumerate((-2.4, 0, 2.4)):
        with b.groupe((x, 5.8, -6.92)):
            b.bloc((1.8, 1.4, 0.1), c="#3a2a1d", r=0.02)
            b.bloc((1.5, 1.1, 0.04), (0, 0, 0.06), ["#7fb3d5", "#f5b041", "#82e0aa"][i], r=0.01, ombre=False)
    b.plan_sol((9, 5.5), (0, 0.02, -1), "#c0504d", 1.0)
    B.table(b, (0, 0, -1.6), (3.4, 1.6), 0.9, "#6b4a35")
    b.bloc((0.5, 0.5, 0.5), (0.8, 1.2, -1.6), "#ffffff", r=0.1)
    with b.groupe((7, 0, -4.5)):
        b.bloc((0.8, 0.15, 0.8), (0, 0.07, 0), "#2b2b30", r=0.05)
        b.bloc((0.12, 5, 0.12), (0, 2.5, 0), "#2b2b30", r=0.04)
        b.maille(geo.cylindre(0.6, 0.9, 1, 24), (0, 5.3, 0), c="#fff1d0", rug=1.0,
                 emissif="#ffb35c" if nuit else None, force=1.5)
    B.plante(b, (-7.5, 0, -5), 1.3)
    B.fenetre_mur(b, (-9.9, 4.8, 1), (0, math.pi / 2, 0), (3.6, 3.6), nuit)
    B.etagere(b, (9.4, 0, 2), 21, rot=(0, -math.pi / 2, 0), l=4)
    B.horloge(b, (-6, 6.5, -6.88), r=0.55)
    return d


# =====================================================================================
# cinéma (salle vue de l'écran / écran vu de la salle)
# =====================================================================================
def fauteuil(d, p, occupe=None, rotY=0.0, humeur="peur"):
    b = d.b
    with b.groupe(p, (0, rotY, 0)):
        b.bloc((1.3, 0.5, 1.2), (0, 0.9, 0), "#b3202e", r=0.12)
        b.bloc((1.3, 1.9, 0.35), (0, 1.7, -0.6), "#b3202e", r=0.12)
        b.bloc((0.15, 0.9, 1.1), (-0.72, 1.0, 0), "#3a1b1f", r=0.04)
        if occupe is not None:
            d.figurant(figurant(occupe), (0, -0.95, -0.05), 0, humeur, "tremble" if humeur == "peur" else "idle")


def salle_cinema(d):
    B.piece(d, "#2a1418", B.texture_moquette("#5a1e25"), (10, 12), mur_haut="#3a1d22", plafond="#1c0f12", plinthe="#1a0c0e")


def cinema(scene, collection, humeur="peur", **_):
    d = Decor(scene, collection, True)
    b = d.b
    salle_cinema(d)
    B.ciel(scene, d.fond, d.fond, sol_hemi="#100808", ciel_hemi="#4a4a6a", force_hemi=0.6)
    B.point(collection, (0, 6, 14), 320, "#bcd0ff", 45, portee_typique=16)
    B.soleil(collection, (2, 9, 16), 2.0, "#cfe0ff", 4.0)
    for r in range(4):
        for i, x in enumerate((-7.4, -5.9, -4.4, -2.9, 2.9, 4.4, 5.9, 7.4)):
            with b.groupe((0, r * 0.6, 0)):
                b.bloc((1.5, r * 0.6 + 0.01, 2.4), (x, -r * 0.3, -1.5 - r * 2.4), "#3a1b1f", r=0.02, ombre=False)
                fauteuil(d, (x, 0, -1.5 - r * 2.4), 200 + r * 8 + i if random(f"ci{r}{i}") > 0.3 else None, humeur=humeur)
    b.bloc((1.5, 8, 0.6), (-9.3, 4, 6), "#8e1b28", r=0.2)
    b.bloc((1.5, 8, 0.6), (9.3, 4, 6), "#8e1b28", r=0.2)
    for z in (-1.5, -3.9, -6.3):
        b.bloc((0.3, 0.15, 0.3), (-2.1, 0.1, z), "#ffd27a", emissif="#ffb84d", r=0.04, ombre=False)
    return d


def cinema_ecran(scene, collection, texte=None, **_):
    texte = texte or "FILM D'HORREUR"
    d = Decor(scene, collection, True)
    b = d.b
    salle_cinema(d)
    B.ciel(scene, d.fond, d.fond, sol_hemi="#100808", ciel_hemi="#4a3a5a", force_hemi=0.5)
    B.point(collection, (0, 5, -2), 60, "#bcd0ff", 24, portee_typique=7)
    B.point(collection, (0, 6, 10), 50, "#d8c8ff", 26, portee_typique=9)
    B.panneau(d, texte, (11, 5), T(0, 4.8, -6.85), fond="#0d0d12", couleur="#e8e8f0", emissif=True, police="900")
    b.bloc((2, 8, 0.4), (-6.8, 4, -6.6), "#8e1b28", r=0.2)
    b.bloc((2, 8, 0.4), (6.8, 4, -6.6), "#8e1b28", r=0.2)
    for r in range(2):
        for i, x in enumerate((-7.4, -5.9, -4.4, -2.9, 2.9, 4.4, 5.9, 7.4)):
            with b.groupe((0, r * 0.45, 0)):
                fauteuil(d, (x, 0, -0.5 + r * 2.6), 240 + r * 8 + i if random(f"ce{r}{i}") > 0.5 else None, math.pi)
    return d


# =====================================================================================
# maternité
# =====================================================================================
def lit_hopital(b, p, rotY=0.0):
    with b.groupe(p, (0, rotY, 0)):
        b.bloc((3.2, 0.5, 6), (0, 1.4, 0), "#dfe6ec", r=0.08, metal=0.3, rug=0.4)
        b.bloc((3.0, 0.45, 5.8), (0, 1.85, 0), "#ffffff", r=0.15)
        b.bloc((3.1, 0.3, 3.6), (0, 2.15, 1), "#9fd3e8", r=0.12)
        b.bloc((2.0, 0.45, 1.0), (0, 2.25, -2.3), "#ffffff", r=0.2)
        b.bloc((3.2, 2.2, 0.2), (0, 2.2, -3), "#c8d3dc", r=0.06)
        for sx in (-1, 1):
            for sz in (-1, 1):
                b.bloc((0.15, 1.2, 0.15), (sx * 1.4, 0.6, sz * 2.7), "#9aa3ad", r=0.04, metal=0.5, rug=0.3)
        b.bloc((0.1, 0.5, 3), (1.6, 2.5, 0.6), "#b8c2cc", r=0.03, metal=0.5, rug=0.3)


def berceau(b, p):
    with b.groupe(p):
        for sx in (-1, 1):
            for sz in (-1, 1):
                b.bloc((0.12, 1.6, 0.12), (sx * 0.8, 0.8, sz * 1.1), "#9aa3ad", r=0.04, metal=0.5, rug=0.3)
        b.bloc((1.8, 0.1, 2.4), (0, 1.6, 0), "#9aa3ad", r=0.03)
        b.boite((1.7, 1.0, 2.3), (0, 2.1, 0), mat=B.matiere_alpha("#e8f6ff", 0.25), ombre=False)
        b.bloc((1.6, 0.18, 2.2), (0, 1.72, 0), "#ffd6e7", r=0.06)


def maternite(scene, collection, texte=None, **_):
    texte = texte or "MATERNITÉ"
    d = Decor(scene, collection)
    b = d.b
    B.piece(d, "#bfe0ef", B.texture_carrelage("#eef3f6"), (8, 10), mur_haut="#f4f9fc", plinthe="#8fbfd6", plafond="#dfe8ee")
    B.lumiere_interieur(scene, collection, d.fond, chaude=False, soleil_p=(-14, 14, 8))
    B.panneau(d, texte, (6, 1.1), T(0, 7.4, -6.85), fond="#ffffff", couleur="#3a8fc2", police="800")
    lit_hopital(b, (-6, 0, -3.2))
    berceau(b, (3.2, 0, -3.4))
    with b.groupe((-8.6, 0, -5.6)):
        b.bloc((0.15, 4.5, 0.15), (0, 2.25, 0), "#9aa3ad", r=0.04, metal=0.4)
        b.bloc((1.4, 1.0, 0.3), (0, 4.6, 0), "#2b2f36", r=0.06)
        b.bloc((1.2, 0.8, 0.02), (0, 4.6, 0.16), "#0f2a1f", emissif="#0b3b26", r=0.02, ombre=False)
    for i, (c, x) in enumerate((("#ff8fb3", -0.5), ("#8fd3ff", 0.4), ("#ffe08f", 0))):
        with b.groupe((6.4 + x, 5.6 + i * 0.5, -5.8)):
            b.maille(geo.sphere(0.55, 20, 16), c=c, rug=0.3)
            b.bloc((0.02, 2.4, 0.02), (0, -1.7, 0), "#ffffff", r=0.005, ombre=False)
    B.plante(b, (8.6, 0, -6))
    B.fenetre_mur(b, (-9.9, 4.8, 1.5), (0, math.pi / 2, 0))
    B.horloge(b, (1.2, 6.6, -6.88), r=0.5, heure=3, minute=20)
    for x in (-4, 4):
        for z in (-1, 6):
            B.plafonnier(b, (x, 8.4, z))
    return d
