"""
Décor « falaises » (vidéo « le fil rouge ») : une ville sur deux falaises face à face, séparées par le Grand Vide.

Repère three.js. Le Vide suit l'axe z : falaise gauche x < -BORD, falaise droite x > BORD, sommet à y = 0.
De chaque côté : promenade (8,5 de large), rangée de maisons, puis deux terrasses plus hautes avec leurs maisons.
À gauche, vers z = 0, pas de maisons au premier rang : c'est la PLACE du héros (file qui tire sur le fil).
En bas : brume d'altitude (geo.regler_brouillard haut/bas) + nappe de nuages.

Réglages (champ `reglagesDecor` d'un plan) :
  habitants : figurants sur les promenades (28)          nb_fils  : fils qui traversent le Vide (150)
  linge     : cordes à linge sur les fils proches (True)  zone_libre : [z0, z1] sans figurant près du bord gauche
  fil_kevin : un fil caché qui descend dans la brume (False ; plan 1 seulement)
  zone_fils : [z0, z1] sans aucun fil du décor (zone de jeu devant la caméra ; [24, 60] pour un plan large)
  zone_droite : [z0, z1] sans figurant sur la falaise droite (None)
  brume     : [décalage de départ, vitesse] de la nappe de brume, en unités et unités/s ([0, 0])
  pas       : écart entre habitants le long du Vide (5,2)
  lampe     : [x, y, z, intensité] lampe d'appoint (None)
  panneau   : texte de la pancarte au bord du Vide (None)
  nuages_haut : nuages au-dessus de la place, pour le fil qui monte (False)
  humeur    : expression imposée aux figurants
"""
import math

import numpy as np
import bpy

import geo
from geo import T, R, S
from hasard import random
import briques as B
from briques import choisir
import objets
import decors
import fils

BORD = 9.0           # demi-largeur du Grand Vide
FRONT = 17.5         # façade du premier rang de maisons
PLACE = (-10.0, 12.0)  # z de la place du héros (falaise gauche)
Z0, Z1 = 34.0, -150.0
ROCHES = ["#cfa57f", "#c39670", "#d9b48f", "#b98b67", "#c99e78"]
RANGS = ((FRONT, 0.0), (FRONT + 9.5, 7.5), (FRONT + 19, 15.0))  # (x de la façade, hauteur de la terrasse)
FORETS = ["#86b56c", "#94c27a", "#769f5e"]


def _instance(col, ob, m):
    o = bpy.data.objects.new(ob.name, ob.data)
    col.objects.link(o)
    o.matrix_world = geo.vers_blender(m)
    return o


def _modele(col, nom, dessin):
    """Construit un modèle (caché) à l'origine : ses copies partagent le même maillage."""
    lot = geo.Lot(nom)
    dessin(B.Briques(lot))
    ob = lot.objet(col)
    ob.hide_render = True
    return ob


def _paroi(b, v, L=23.0):
    """Tranche de falaise gauche : bord à x = 0, le rocher part vers x < 0, z de -L/2 à L/2."""
    y = -0.45
    for r in range(11):
        h = 2.6 + random(f"fh{v}{r}") * 2.6 if r else 2.2
        z = -L / 2
        i = 0
        while z < L / 2 - 0.1:
            l = min(3.0 + random(f"fl{v}{r}{i}") * 4.0, L / 2 - z)
            if L / 2 - z - l < 1.5:
                l = L / 2 - z
            # le rocher rentre et ressort ; jamais au-delà du bord pour la première couche
            sort = (random(f"fs{v}{r}{i}") - 0.55) * 1.9 if r else -0.25 * random(f"fs{v}{i}")
            sort = min(sort, 0.75)  # un fil qui pend à BORD - 1,2 ne touche pas la roche
            c = choisir(ROCHES, f"fc{v}{r}{i}")
            b.bloc((6, h + 0.15, l + 0.12), (-3 + sort, y - h / 2, z + l / 2), c, r=0.35, rug=0.95)
            if r and sort > 0.4 and random(f"fg{v}{r}{i}") > 0.35:
                b.bloc((1.5, 0.35, l * 0.8), (sort - 0.7, y + 0.12, z + l / 2), choisir(FORETS, f"fgc{v}{r}{i}"), r=0.16)
            z += l
            i += 1
        y -= h


def _bordure(b, v, L=23.0):
    """Rebord : dalles claires, herbe qui déborde par endroits."""
    z, i = -L / 2, 0
    while z < L / 2 - 0.05:
        l = min(2.3, L / 2 - z)
        b.bloc((1.5, 0.55, l - 0.06), (-0.62, -0.22, z + l / 2), "#e9dfcd" if i % 2 else "#dfd3be", r=0.1)
        if random(f"bh{v}{i}") > 0.55:
            b.bloc((0.5, 0.5 + random(f"bk{v}{i}") * 1.1, l * 0.75), (0.02, -0.75, z + l / 2), choisir(FORETS, f"bc{v}{i}"), r=0.2)
        z += l
        i += 1


def _balcon(b, v, nuit):
    """Maison accrochée à la paroi (falaise gauche) : plancher, poutres, garde-corps ; façade vers +x."""
    b.bloc((7.5, 0.4, 9.4), (-0.6, -0.2, 0), "#9b6a3f", r=0.06)
    for z in (-3.6, 0, 3.6):
        b.bloc((0.4, 5.2, 0.4), (0.9, -2.2, z), "#7a5030", r=0.08, rot=(0, 0, -0.75))
    for z in (-4.5, -2.25, 0, 2.25, 4.5):
        b.bloc((0.18, 1.5, 0.18), (3.0, 0.7, z), "#7a5030", r=0.04)
    b.bloc((0.2, 0.18, 9.2), (3.0, 1.45, 0), "#9b6a3f", r=0.05)
    with b.groupe((-1.9, 0, 0)):
        _maison(b, f"bal{v}", nuit)


def _pignon(l, prof, haut):
    """Prisme triangulaire (comble) : longueur l en x, base `prof` en z, hauteur `haut`."""
    V, N, F = [], [], []
    for s in (-1, 1):
        n = len(V)
        V += [[s * l / 2, 0, -prof / 2], [s * l / 2, 0, prof / 2], [s * l / 2, haut, 0]]
        N += [[s, 0, 0]] * 3
        F.append([n, n + 2, n + 1] if s == 1 else [n, n + 1, n + 2])
    return np.array(V, float), np.array(N, float), F


def _maison(b, seed, nuit):
    """maison() de decors.py (façade vers +x) avec combles fermés et fenêtres sur les côtés, visibles ici de profil."""
    decors.maison(b, 0, 0, seed, nuit, -1)
    etages = 2 + int(random(f"e{seed}") * 2)
    H = etages * 3 + 0.6
    facade, volet = choisir(decors.FACADES, f"f{seed}"), choisir(decors.VOLETS, f"v{seed}")
    with b.groupe((0, 0, 0), (0, math.pi / 2, 0)):
        b.maille(_pignon(7.36, 6.2, 1.72), (0, H + 0.1, 0), c=facade, rug=0.85)
        for s in (-1, 1):
            for e in range(etages):
                if random(f"cote{seed}{s}{e}") > 0.3:
                    with b.groupe((s * 3.72, 1.9 + e * 3, 0.2), (0, s * math.pi / 2, 0)):
                        decors.fenetre(b, (0, 0, 0), volet, nuit and random(f"cl{seed}{s}{e}") > 0.5, nuit)


def falaises(scene, collection, nuit=False, habitants=28, nb_fils=150, linge=True, zone_libre=(-11, 14),
             zone_fils=(-14, 60),
             fil_kevin=False, humeur=None, soir=False, zone_droite=None, brume=(0, 0), panneau=None,
             nuages_haut=False, pas=5.2, lampe=None, **_):
    d = decors.Decor(scene, collection, nuit)
    b = d.b
    libre = lambda a, q: max(a[2], q[2]) < zone_fils[0] or min(a[2], q[2]) > zone_fils[1]
    if nuit:
        B.lumiere_nuit(scene, collection, "#0a1030", "#33437e")
        B.point(collection, (-17, 9, 7), 60, "#cfd9ff", 34, portee_typique=9)
        geo.regler_brouillard("#33437e", 55, 170, haut=-9, bas=-34)
        fond = "#33437e"
    elif soir:
        # fin de journée : soleil rasant orangé depuis le large, brume dorée
        B.ciel(scene, "#5a6fc0", "#ffd2a6", sol_hemi="#a8958e", ciel_hemi="#efe2f2", force_hemi=1.3)
        B.soleil(collection, (8, 13, 22), 3.0, "#ffc596", 3.0)
        geo.regler_brouillard("#f7cfae", 75, 230, haut=-9, bas=-36)
        fond = "#f7cfae"
    else:
        B.ciel(scene, "#4d9fea", "#dcecf6", force_hemi=1.25)
        B.soleil(collection, (16, 22, 17), 2.7, "#fff0d8", 3.0)
        geo.regler_brouillard("#dcecf6", 75, 230, haut=-9, bas=-36)
        fond = "#dcecf6"

    def sol(x, z):
        """Hauteur du sol des promenades (None au-dessus du Vide) : les fils s'y posent."""
        return 0.06 if abs(x) >= BORD - 0.05 else None
    d.hauteur_sol = sol

    # --- fond du Vide : sol uni couleur de brume + nuages
    b.plan_sol((420, 420), (0, -48, -60), fond)
    nappe = geo.Lot("nappe")
    for i in range(46):
        x = (random(f"nx{i}") - 0.5) * 24
        z = 30 - random(f"nz{i}") * 170
        t = 3.5 + random(f"nt{i}") * 4
        nappe.ajouter(geo.sphere(1, 20, 12), T(x, -27.5 - random(f"ny{i}") * 5, z) @ S(t, t * 0.42, t * 1.15),
                      geo.matiere("#6f82bd" if nuit else "#ffe9d6" if soir else "#ffffff", 0.9))
    nappe = nappe.objet(collection)
    nappe.visible_shadow = False
    if nuages_haut:
        for i in range(16):
            t = 3 + random(f"ht{i}") * 4
            b.maille(geo.sphere(1, 20, 12), (-12.5 + (random(f"hx{i}") - 0.5) * 20, 44 + random(f"hy{i}") * 7, -3 + (random(f"hz3{i}") - 0.5) * 20),
                     c="#ffffff", echelle=(t, t * 0.5, t), ombre=False)
    if lampe:  # lampe d'appoint [x, y, z, intensité] pour éclairer des visages la nuit
        B.point(collection, tuple(lampe[:3]), lampe[3], "#ffe6c8", 30, portee_typique=6)
    if panneau:
        with b.groupe((-BORD - 1.5, 0, -4.6), (0, 0.55, 0)):
            b.bloc((0.22, 3.2, 0.22), (0, 1.6, -0.12), "#7a5030", r=0.05)
        B.panneau(d, panneau, (3.4, 1.7), T(-BORD - 1.5, 3.3, -4.6) @ R(0, 0.55, 0), fond="#fff4d6", couleur="#c62828", bord="#7a5030")

    # --- falaises, bordures, sols
    parois = [_modele(collection, f"paroi{v}", lambda b_, v=v: _paroi(b_, v)) for v in range(4)]
    bords = [_modele(collection, f"bord{v}", lambda b_, v=v: _bordure(b_, v)) for v in range(3)]
    paves = B.texture_paves("#7f86a0" if nuit else "#d3c8b4")
    for s in (-1, 1):
        lacet = 0 if s == -1 else math.pi
        for i in range(8):
            m = T(s * BORD, 0, Z0 - 11.5 - i * 23) @ R(0, lacet, 0)
            _instance(collection, parois[int(random(f"pv{s}{i}") * 4)], m)
            _instance(collection, bords[(i + (s > 0)) % 3], m)
        B.sol(collection, (60, Z0 - Z1), (s * (BORD + 1.3 + 30), 0.0, (Z0 + Z1) / 2), paves, (14, 14 * (Z0 - Z1) / 60))
        for (x0, h0), (x1, h1) in zip(RANGS, RANGS[1:] + ((FRONT + 28.5, 22.0),)):
            # mur de la terrasse suivante, derrière chaque rang
            b.bloc((26, h1, Z0 - Z1), (s * (x1 - 2.2 + 13), h1 / 2, (Z0 + Z1) / 2), "#c7a988", r=0.2, rug=0.95)
            b.bloc((26.3, 0.5, Z0 - Z1), (s * (x1 - 2.2 + 13), h1 - 0.1, (Z0 + Z1) / 2), "#7cc266" if not nuit else "#3f7a52", r=0.15)

    # --- maisons (copies de modèles)
    modeles = [_modele(collection, f"maison{v}", lambda b_, v=v: _maison(b_, f"fal{v}", nuit)) for v in range(14)]
    ancres = {-1: [], 1: []}
    for s in (-1, 1):
        lacet = 0 if s == -1 else math.pi
        for r, (xf, h) in enumerate(RANGS):
            n = 0
            z = 26.0 - r * 3.1 - (2.0 if s == 1 else 0)
            while z > -140:
                if not (s == -1 and r == 0 and PLACE[0] - 4 < z < PLACE[1] + 4):
                    v = int(random(f"mv{s}{r}{n}") * len(modeles))
                    recul = random(f"mr{s}{r}{n}") * 1.0
                    _instance(collection, modeles[v], T(s * (xf + 3 + recul), h, z) @ R(0, lacet, 0))
                    # fenêtres du 1er étage : départs de fils
                    if z > -120:
                        for dz in (-1.85, 1.85):
                            ancres[s].append((s * (xf + recul - 0.15), h + 4.6, z + dz))
                z -= 8.4 + random(f"mz{s}{r}{n}") * 1.8
                n += 1
    balcons = [_modele(collection, f"balcon{v}", lambda b_, v=v: _balcon(b_, v, nuit)) for v in range(3)]
    for i, (s, y, z) in enumerate(((-1, -12.5, -27), (1, -11.5, -15), (1, -13, -44), (-1, -11.5, -58), (1, -12, -78), (-1, -13, -92))):
        _instance(collection, balcons[i % 3], T(s * BORD, y, z) @ R(0, 0 if s == -1 else math.pi, 0))
        ancres[s].append((s * (BORD - 1.2), y + 4.6, z + 1.85))

    # --- mobilier des promenades
    for s in (-1, 1):
        for i in range(8):
            z = 18.0 - i * 15 - (6 if s == 1 else 0)
            if not (s == -1 and PLACE[0] < z < PLACE[1]):
                B.lampadaire(b, (s * (BORD + 2.6), 0, z), nuit, s, collection if i < 4 else None)
                B.arbre(b, (s * (FRONT - 3.4), 0, z - 7), 20 + i * 2 + (s > 0))
    B.lampadaire(b, (-FRONT - 1, 0, -8.5), nuit, 1, collection)
    B.arbre(b, (-FRONT - 3.5, 0, 9.5), 61)
    B.arbre(b, (-FRONT - 3.5, 0, -6.5), 62)
    B.banc(b, (-FRONT - 3.6, 0, 1.5), math.pi / 2)
    B.buisson(b, (-FRONT - 3.8, 0, 5.2))
    B.banc(b, (BORD + 4.5, 0, -3), -math.pi / 2)

    # --- habitants au bord, face au Vide
    gens = []
    for i in range(habitants):
        s = -1 if i % 2 else 1
        z = 12 - (i // 2) * pas + (random(f"hz{i}") - 0.5) * 3
        if s == -1 and zone_libre and zone_libre[0] < z < zone_libre[1]:
            z = zone_libre[0] - 2 - random(f"hz2{i}") * 60
        if s == 1 and zone_droite and zone_droite[0] < z < zone_droite[1]:
            z = zone_droite[0] - 2 - random(f"hz2{i}") * 60
        x = s * (BORD + 1.4 + random(f"hx{i}") ** 2 * 7)
        gens.append({
            "tenue": dict(decors.figurant(700 + i)), "pos": (x, 0, z),
            "rot": -s * math.pi / 2 + (random(f"hr{i}") - 0.5) * 0.9, "graine": i,
            "expr": humeur or choisir(["content", "content", "rire", "neutre"], f"he{i}"),
            "anim": "salut" if random(f"ha{i}") > 0.72 else "idle"})
        gens[-1]["tenue"]["accessoires"] = gens[-1]["tenue"]["accessoires"] + ["fil-G"]
    decors.ecarter(gens, 1.9)
    for g in gens:  # l'écartement ne doit pousser personne dans le Vide
        x, y, z = g["pos"]
        g["pos"] = (math.copysign(max(abs(x), BORD + 1.2), x), y, z)
    d.gens = gens

    # --- fils qui traversent : fenêtre à fenêtre
    monde = fils.FilsMonde(collection, nuit)
    d.monde = monde
    for i in range(nb_fils):
        a = choisir(ancres[-1], f"ga{i}")
        # l'autre bout : une fenêtre d'en face, pas trop loin le long du Vide
        proches = [q for q in ancres[1] if abs(q[2] - a[2]) < 20]
        if not proches:
            continue
        q = choisir(proches, f"gb{i}")
        if not libre(a, q):
            continue
        lg = math.dist(a, q)
        monde.ajouter(a, q, lg * (0.035 + 0.07 * random(f"gc{i}")), i * 1.7)
    if fil_kevin:
        monde.ajouter((-BORD + 0.3, 0.1, -12), (-BORD + 2.2, -46, -12), 0.0, 0.3)

    # --- linge : cordes tendues entre les deux bords, au-dessus du Vide
    if linge:
        lot = b.lot
        couleurs = ["#e74c3c", "#3498db", "#f1c40f", "#2ecc71", "#ffffff", "#ff7fa8", "#9b59b6", "#e67e22"]
        for j, (z, y) in enumerate(((-17, 7.2), (-33, 5.6), (-52, 7.5))):
            a, q = (-FRONT, y + 1.5, z), (FRONT, y + 1.8, z - 3)
            creux = 2.6
            monde.ajouter(a, q, creux, 0.0)
            for k in range(11):
                u = 0.27 + k * 0.046
                t = ("linge-tshirt", "linge-drap", "linge-chaussette", "linge-tshirt")[int(random(f"lt{j}{k}") * 4)]
                p = [a[n] + (q[n] - a[n]) * u for n in range(3)]
                p[1] -= creux * 4 * u * (1 - u)
                objets.construire(lot, t, choisir(couleurs, f"lk{j}{k}"), T(*p) @ R(0, 0.06, (random(f"lr{j}{k}") - 0.5) * 0.12))

    # fils tenus au poignet par les habitants (posés après la foule)
    poser_base = d.poser
    coul_brume, dist_brume = fond, (55, 170) if nuit else (75, 230)

    def poser(frame):
        poser_base(frame)
        dy = brume[0] + brume[1] * frame / 30
        if dy or frame == 0:
            geo.regler_brouillard(coul_brume, *dist_brume, haut=-9 + dy, bas=(-34 if nuit else -36) + dy)
            nappe.location.z = dy
        if d.foule and monde.ob is None:
            for i, p in enumerate(d.foule.persos):
                a = p.point("G")
                if a[0] < 0:
                    droite = [q for q in d.foule.persos if q.point("G")[0] > 0 and abs(q.point("G")[2] - a[2]) < 25]
                    if droite:
                        q = droite[int(random(f"hl{i}") * len(droite))].point("G")
                        if libre(a, q):
                            monde.ajouter(tuple(a), tuple(q), 1.2 + random(f"hc{i}") * 1.5, i * 0.9)
        monde.poser(frame)
    d.poser = poser
    return d
