"""
Décor « horloge » : une ville bâtie sur les trois aiguilles d'une horloge géante couchée au-dessus des nuages.

Aiguilles empilées comme dans une vraie montre, avec assez de hauteur pour que les maisons passent dessous :
  cadran y = 0  <  petite (riches) y = 5  <  grande y = 17,5  <  trotteuse y = 30. Moyeu central = bouton doré.
La trotteuse dépasse du cadran : son bout (maison du héros) est au-dessus des nuages.
Arrêts de saut : un escalier pend sous la trotteuse (rayon 50-67) jusqu'à la place vide de la grande ; un autre sous
la grande (rayon 42-57) jusqu'au bout de la petite. Rien ne doit être construit dans ces deux zones.

Repère local d'une aiguille : plancher à y = 0, elle pointe vers -z, elle avance vers +x (sens horaire vu de dessus).

Réglages (`reglagesDecor` d'un plan) ; un réglage noté * accepte une valeur fixe ou [départ, vitesse par seconde] :
              ou {"de": a, "a": b, "u": [début, fin], "mode": "lisse|chute|choc"} (u = fractions 0..1 du plan)
              ou, pour un angle, {"croise": angle, "u": 0.5, "v": 6} : l'aiguille passe par cet angle au milieu du plan
  repere    : "cadran" (défaut), "petite", "grande" ou "trotteuse". L'aiguille choisie reste IMMOBILE, pointée vers -z,
              plancher à y = 0 : personnages et caméra se placent dessus normalement, et c'est le reste qui tourne.
  petite, grande, trotteuse : angle* en degrés depuis midi (207 ; 40 ; [150, 6]). Vitesses toujours positives (règle du monde).
  habitants : {"petite": n, "grande": n, "trotteuse": n}
  libre     : [z0, z1] sans habitant sur l'aiguille du repère
  fissure   : largeur de la fissure de la trotteuse au rayon PLI (0 = aucune)
  pli       : angle* dont le bout de la trotteuse plie vers le bas (degrés)
  penchees  : inclinaison* des trois dernières maisons (degrés) ; chacune ne tient plus que par un clou
  glisse    : décalage* de la dernière maison vers le vide
  lampadaire: {"de": [x, y, z], "vitesse": [vx, vy, vz], "rot": [départ, degrés/s]} lampadaire qui tombe (repère trotteuse)
  chaines   : True (petite aiguille retenue) / False (absentes) / {"lache": u} (elles sautent à la fraction u du plan)
  goupille  : déplacement* de la goupille quand on la tire (0 = en place)
  bache     : True (le 7 est caché) / False (on voit le 7 et la cloche) / {"tombe": [u0, u1]} (elle glisse dans les nuages)
  ombre     : 0..1* ombre du géant sur toute la ville
  main      : hauteur* de la main géante au-dessus du bouton (None = absente ; 0 = appuyé)
  lampe     : [x, y, z, intensité] lumière d'appoint (repère de la scène), pour les visages à l'ombre d'une aiguille
  humeur    : expression imposée aux habitants
"""
import math

import numpy as np
import bpy

import geo
from geo import T, R, S
from hasard import random
import briques as B
from briques import choisir
import decors
from decors_falaises import _maison

RC = 125.0                                   # rayon du cadran
H = {"cadran": 0.0, "petite": 5.0, "grande": 17.5, "trotteuse": 30.0}
LONG = {"petite": 60.0, "grande": 92.0, "trotteuse": 150.0}
LARG = {"petite": 30.0, "grande": 22.0, "trotteuse": 14.0}
TON = {"petite": "#d8a634", "grande": "#2f4468", "trotteuse": "#dd3b2f"}
PLI = 106.0                                  # rayon où la trotteuse casse
RN = 103.0                                   # rayon du centre des chiffres
A7 = math.radians(210)


def _val(v, t, duree=90):
    if isinstance(v, dict):
        if "croise" in v:  # passe par l'angle `croise` à la fraction `u` du plan, à `v` degrés par seconde
            return v["croise"] + v["v"] * (t - v["u"] * duree / 30)
        a, b = v.get("u", [0, 1])
        k = max(0.0, min(1.0, (t * 30 / duree - a) / max(1e-6, b - a)))
        k = {"chute": k * k, "choc": 1 - (1 - k) ** 3 * math.cos(k * 9)}.get(v.get("mode"), k * k * (3 - 2 * k))
        return v["de"] + (v["a"] - v["de"]) * k
    return v[0] + v[1] * t if isinstance(v, (list, tuple)) else v


def extrusion(poly, h):
    """Polygone (x, z) extrudé : dessus à y = 0, dessous à y = -h."""
    P = [np.array(p, float) for p in poly]
    aire = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1]))
    if aire > 0:
        P = P[::-1]  # sens tel que la face du dessus regarde +y
    V, N, F = [], [], []
    n = len(P)
    for y, s in ((0, 1), (-h, -1)):
        k = len(V)
        V += [[p[0], y, p[1]] for p in P]
        N += [[0, s, 0]] * n
        F.append(list(range(k, k + n)) if s == 1 else list(range(k, k + n))[::-1])
    for a, b in zip(P, P[1:] + P[:1]):
        d = b - a
        nn = np.array([-d[1], 0, d[0]]) / (np.linalg.norm(d) or 1)
        k = len(V)
        V += [[a[0], 0, a[1]], [b[0], 0, b[1]], [b[0], -h, b[1]], [a[0], -h, a[1]]]
        N += [nn] * 4
        F.append([k, k + 3, k + 2, k + 1])
    return np.array(V, float), np.array(N, float), F


def _surface(fx, x0, x1, z0, z1, nx, nz):
    """Champ de hauteur y = fx(x, z), normales calculées."""
    X, Z = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(z0, z1, nz))
    Y = fx(X, Z)
    dz, dx = np.gradient(Y, (z1 - z0) / (nz - 1), (x1 - x0) / (nx - 1))
    N = np.stack([-dx, np.ones_like(Y), -dz], -1).reshape(-1, 3)
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    F = [[j * nx + i, (j + 1) * nx + i, (j + 1) * nx + i + 1, j * nx + i + 1] for j in range(nz - 1) for i in range(nx - 1)
         if max(Y[j, i], Y[j + 1, i], Y[j + 1, i + 1], Y[j, i + 1]) > 0.0]
    return np.stack([X, Y, Z], -1).reshape(-1, 3), N, F


def _escalier(b, x, z0, chute, course, palier=5.0):
    """Escalier suspendu sous une aiguille : part du bord (x, 0, z0), descend vers -z, finit par un palier."""
    n = 16
    for i in range(n):
        b.bloc((3.6, 0.22, course / n + 0.12), (x, -chute * (i + 0.5) / n, z0 - course * (i + 0.5) / n), "#e9dfcd", r=0.05)
    for s in (-1, 1):
        lg = math.hypot(chute, course)
        for dy, ep in ((-0.35, 0.4), (2.3, 0.2)):
            b.bloc((0.22, ep, lg), (x + s * 1.9, -chute / 2 + dy, z0 - course / 2), "#2c3038", r=0.05, rot=(-math.atan2(chute, course), 0, 0), metal=0.3, rug=0.5)
        for i in range(0, n + 1, 4):
            b.bloc((0.16, 2.5, 0.16), (x + s * 1.9, -chute * i / n + 1.1, z0 - course * i / n), "#2c3038", r=0.04, metal=0.3, rug=0.5)
    zp = z0 - course - palier / 2
    b.bloc((4.6, 0.4, palier), (x, -chute - 0.2, zp), "#f4c430", r=0.1)
    for i in range(5):  # bandes de bord « attention »
        b.bloc((0.5, 0.05, 0.5), (x + 1.9, -chute + 0.02, zp - palier / 2 + 0.6 + i * 0.95), "#23283c", r=0.01)
    for dz in (-palier / 2 + 0.3, palier / 2 - 0.3):  # câbles
        b.bloc((0.14, chute, 0.14), (x - 2.0, -chute / 2, zp + dz), "#2c3038", r=0.03, metal=0.4, rug=0.4)


def _garde_corps(b, x, z0, z1, trous=()):
    n = int(abs(z1 - z0) / 3)
    for i in range(n):
        z = z0 + (z1 - z0) * (i + 0.5) / n
        if any(a < -z < c for a, c in trous):
            continue
        b.bloc((0.2, 1.7, 0.2), (x, 0.85, z), "#f6f1e6", r=0.05)
        b.bloc((0.16, 0.16, abs(z1 - z0) / n), (x, 1.6, z), "#f6f1e6", r=0.04)
        b.bloc((0.12, 0.12, abs(z1 - z0) / n), (x, 0.9, z), "#f6f1e6", r=0.03)


def _chaine(b, a, c, r=1.5, flotte=0.0):
    """Grosse chaîne d'acier entre deux points."""
    a, c = np.array(a, float), np.array(c, float)
    d = c - a
    lg = np.linalg.norm(d)
    n = max(2, round(lg / (r * 1.75)))
    lacet = math.atan2(-d[2], d[0])
    pente = math.atan2(d[1], math.hypot(d[0], d[2]))
    forme = geo.tore(r, r * 0.27, 10, 22)
    for i in range(n):
        u = (i + 0.5) / n
        p = a + d * u
        p[1] -= flotte * 4 * u * (1 - u)
        m = T(*p) @ R(0, lacet, 0) @ R(0, 0, pente) @ R((math.pi / 2 if i % 2 else 0) + 0.35, 0, 0) @ S(1.25, 0.8, 1)
        b.lot.ajouter(forme, b.m @ m, geo.matiere("#6f7783" if i % 2 else "#7e8692", 0.35, 0.75))


def _cloche(b, r):
    """Pastille rouge avec une cloche blanche en relief (dessin caché sous la bâche)."""
    b.maille(geo.cylindre(r, r, 0.8, 64), (0, 0.4, 0), c="#ffffff", rug=0.7)
    b.maille(geo.cylindre(r * 0.93, r * 0.93, 0.3, 64), (0, 0.8, 0), c="#e2382c", rug=0.6)
    P = []
    for k in range(25):  # profil gauche puis droit de la cloche (haut = -z)
        u = k / 24
        P.append((0.12 + 0.30 * min(1, u * 2.4) ** 0.5 + 0.22 * max(0, u - 0.62) ** 1.3 * 3.2, -0.52 + 0.92 * u))
    poly = [(-x * r, z * r) for x, z in P] + [(x * r, z * r) for x, z in P[::-1]]
    b.maille(extrusion(poly, 0.5), (0, 1.52, 0), c="#ffffff", rug=0.6)
    b.maille(geo.cylindre(r * 0.13, r * 0.13, 0.5, 24), (0, 1.2, -0.58 * r), c="#ffffff", rug=0.6)
    b.maille(geo.cylindre(r * 0.16, r * 0.16, 0.5, 24), (0, 1.2, 0.55 * r), c="#ffffff", rug=0.6)
    for s in (-1, 1):  # ondes de sonnerie
        for rr in (0.62, 0.77):
            for k in range(14):
                a = math.radians(12 + k * 3.4)
                b.maille(geo.cylindre(r * 0.04, r * 0.04, 0.4, 14), (s * math.cos(a) * rr * r, 1.1 + 0.04 * (k % 2), -math.sin(a) * rr * r), c="#ffffff", rug=0.6)


def _main(b):
    """Main géante en blocs, paume vers le bas, manche de pyjama rayé ; bout de l'index à l'origine."""
    p, om = "#f0bd98", "#e3a981"
    b.bloc((7.5, 26, 7.5), (0, 13, 0), p, r=2.4)                      # index
    b.bloc((5.0, 6.4, 0.9), (0, 4.4, 3.75), "#fbe0d2", r=0.4)          # ongle
    for i, x in enumerate((8.2, 16.2, 23.6)):                          # doigts repliés
        b.bloc((7.6, 13, 13), (x, 25 - i * 0.6, 4.5), p if i % 2 else om, r=2.6)
    b.bloc((32, 24, 15), (11.5, 38, -1), p, r=4)                       # paume
    b.bloc((21, 8, 8), (6, 28, 11), p, r=2.8, rot=(0, 0.15, 0.25))     # pouce
    b.bloc((21, 12, 14), (11.5, 53, -1), p, r=4)
    b.bloc((33, 9, 25), (11.5, 62, -1), "#f4f6fb", r=2.5)              # revers
    for i in range(12):                                                # manche
        b.bloc((29, 8.3, 21), (11.5, 70 + i * 8, -1), "#5b8fd6" if i % 2 else "#e9f0fb", r=1.5)
    b.maille(geo.cylindre(2.2, 2.2, 1.2, 24), (11.5, 62, 11.8), (math.pi / 2, 0, 0), "#f4c430", 0.5)


def horloge(scene, collection, repere="cadran", petite=207, grande=40, trotteuse=(150, 6), habitants=None, libre=None,
            fissure=0.0, pli=0, penchees=0, glisse=0, lampadaire=None, chaines=True, bache=True, main=None,
            humeur=None, ombre=0, goupille=0, lampe=None, **_):
    d = decors.Decor(scene, collection, False)
    d.portee = 1400
    angles = {"cadran": 0, "petite": petite, "grande": grande, "trotteuse": trotteuse}
    hab = {"petite": 6, "grande": 12, "trotteuse": 14, **(habitants or {})}
    hr = H[repere]
    B.ciel(scene, "#3f93e8", "#e4f0f8", force_hemi=1.2)
    nt = scene.world.node_tree
    melange = nt.nodes["fond_vu"].inputs["Color"].links[0].from_node
    k = melange.inputs["Factor"].links[0].from_node
    hauteur = next(n for n in nt.nodes if n.type == "SEPXYZ" and n.inputs[0].links[0].from_socket.name == "Generated")
    nt.links.new(hauteur.outputs["Z"], k.inputs["Value"])  # dégradé selon le regard : l'horizon se fond dans la brume
    k.inputs["From Min"].default_value, k.inputs["From Max"].default_value = 0.0, 0.42
    B.soleil(collection, (15, 21, 15), 2.9, "#ffeccb", 2.5)
    soleils = [(o.data, o.data.energy) for o in collection.objects if o.type == "LIGHT"]
    fonds = [(n, n.inputs["Strength"].default_value) for n in nt.nodes if n.type == "BACKGROUND"]
    geo.regler_brouillard("#e4f0f8", 190, 760, haut=-16 - hr, bas=-62 - hr)

    if lampe:
        B.point(collection, tuple(lampe[:3]), lampe[3], "#fff1d8", rayon=1.5)

    # --- repères mobiles
    nœud = {}
    for n in H:
        e = bpy.data.objects.new(n, None)
        collection.objects.link(e)
        nœud[n] = e
    bout = bpy.data.objects.new("bout", None)
    collection.objects.link(bout)
    bout.parent = nœud["trotteuse"]

    def parent(ob, n):
        ob.parent = n if not isinstance(n, str) else nœud[n]
        return ob

    def place(ob_modele, n, m):
        o = bpy.data.objects.new(ob_modele.name, ob_modele.data)
        collection.objects.link(o)
        parent(o, n)
        o.matrix_basis = geo.vers_blender(m)
        return o

    lots = {n: geo.Lot(n) for n in (*H, "bout")}
    br = {n: B.Briques(l) for n, l in lots.items()}

    # ================= cadran =================
    b = br["cadran"]
    b.maille(geo.cylindre(RC, RC, 2, 160), (0, -1, 0), c="#f7efdc", rug=0.75)
    b.maille(geo.cylindre(RC + 3, RC - 6, 60, 160), (0, -31.5, 0), c="#c9463a", rug=0.45)
    b.maille(geo.tore(RC + 1, 2.6, 14, 160), (0, 0, 0), (math.pi / 2, 0, 0), c="#d9a93a", rug=0.35, metal=0.55)
    for rr, ep, c in ((72, 0.35, "#e6d8b8"), (RC - 6, 0.5, "#cdb98d"), (RC - 13, 0.35, "#cdb98d")):
        b.maille(geo.tore(rr, ep, 4, 160), (0, -0.05, 0), (math.pi / 2, 0, 0), c=c, rug=0.8, echelle=(1, 1, 0.4))
    for i in range(60):
        a = math.radians(i * 6)
        grand = i % 5 == 0
        with b.groupe((0, 0, 0), (0, -a, 0)):
            b.bloc((2.2 if grand else 0.8, 1.2 if grand else 0.6, 6.4 if grand else 5), (0, 0.3, -(RC - 9.5)), "#23304a", r=0.2)
    police = bpy.data.fonts.load(str(B.POLICES / "Poppins-Black.ttf"))
    for h in range(1, 13):
        a = math.radians(h * 30)
        c = bpy.data.curves.new(f"chiffre{h}", "FONT")
        c.body, c.font, c.size = str(h), police, 36
        c.align_x, c.align_y = "CENTER", "CENTER"
        c.extrude, c.bevel_depth, c.bevel_resolution, c.space_character = 4.2, 0.3, 2, 0.95
        c.materials.append(geo.matiere("#4d6ba3", 0.55))
        o = bpy.data.objects.new(c.name, c)
        collection.objects.link(o)
        parent(o, "cadran")
        o.matrix_basis = geo.vers_blender(T(math.sin(a) * RN, 4.45, -math.cos(a) * RN))
        c2 = c.copy()  # dessus plus foncé : le chiffre se lit d'en haut
        c2.extrude, c2.bevel_depth = 0.12, 0.0
        c2.materials[0] = geo.matiere("#1d2a45", 0.6)
        o2 = bpy.data.objects.new(f"dessus{h}", c2)
        collection.objects.link(o2)
        parent(o2, "cadran")
        o2.matrix_basis = geo.vers_blender(T(math.sin(a) * RN, 8.98, -math.cos(a) * RN))
    # le 7 : bâche ou cloche
    x7, z7 = math.sin(A7) * RN, -math.cos(A7) * RN
    xc, zc = math.sin(A7) * 79, -math.cos(A7) * 79
    l_bache = geo.Lot("bache")
    b_cadran, tombe = b, isinstance(bache, dict)
    if not bache or tombe:
        with b.groupe((xc, 0, zc)):
            _cloche(b, 9.5)
    if bache:
        def bosse(X, Z, cx, cz, lx, lz, h):
            q = (np.abs((X - cx) / lx) ** 5 + np.abs((Z - cz) / lz) ** 5) ** 0.2
            an = np.arctan2(Z - cz, X - cx)
            pl = 1 + 0.045 * np.sin(an * 23) * np.clip((q - 0.75) * 3, 0, 1)
            return h * np.clip((1.32 * pl - q) / 0.34, 0, 1) ** 0.8

        def toile(X, Z):
            y = np.maximum(bosse(X, Z, x7, z7, 12.5, 15, 11), bosse(X, Z, xc, zc, 10, 10, 4.5))
            plis = 0.28 * np.sin(X * 0.9 + 1.2 * np.sin(Z * 0.35)) + 0.2 * np.sin(Z * 1.1 + X * 0.3)
            return np.where(y > 0.05, y + plis * np.clip(y / 5, 0, 1), y - 0.02)
        b = B.Briques(l_bache)
        b.maille(_surface(toile, x7 - 19, xc + 16, zc - 16, z7 + 22, 150, 210), c="#3f7fc4", rug=0.7)
        for k in range(4):  # sangles
            z = z7 - 9 + k * 6
            X = np.linspace(x7 - 16, x7 + 16, 30)
            Y = toile(X, np.full(30, z)) + 0.18
            for i in range(29):
                lg = math.hypot(X[i + 1] - X[i], Y[i + 1] - Y[i])
                b.bloc((lg + 0.15, 0.22, 0.7), ((X[i] + X[i + 1]) / 2, (Y[i] + Y[i + 1]) / 2, z), "#f4c430", r=0.05,
                       rot=(0, 0, math.atan2(Y[i + 1] - Y[i], X[i + 1] - X[i])))
    if bache:
        for k, (dx, dz) in enumerate(((-18, 19), (17, 18))):
            with b.groupe((x7 + dx, 0, z7 + dz)):
                b.maille(geo.cylindre(0.3, 1.5, 3.4, 20), (0, 1.8, 0), c="#f07a1f", rug=0.6)
                b.maille(geo.cylindre(0.72, 1.0, 0.8, 20), (0, 2.0, 0), c="#ffffff", rug=0.6)
        with b.groupe((x7 + 1, 0, z7 + 22), (0, 0.1, 0)):
            for s in (-5, 5):
                b.bloc((0.6, 7, 0.6), (s, 3.5, -0.4), "#7a5030", r=0.1)
        obj_bache = l_bache.objet(collection)
        parent(obj_bache, "cadran")
        b = b_cadran
        parent(B.panneau(d, "TRAVAUX", (14, 4.6), T(0, -500, 0), fond="#f4c430", couleur="#23283c", bord="#23283c"), obj_bache) \
            .matrix_basis = geo.vers_blender(T(x7 + 1, 6.2, z7 + 22) @ R(0, 0.1, 0) @ R(-0.12, 0, 0))
    # axe et bouton (le moyeu est en fait le bouton du réveil)
    b.maille(geo.cylindre(5.2, 6.5, H["trotteuse"], 48), (0, H["trotteuse"] / 2, 0), c="#b58a2c", rug=0.35, metal=0.6)
    lb = geo.Lot("bouton")
    bb = B.Briques(lb)
    bb.maille(geo.cylindre(9, 9.6, 2.2, 64), (0, 1.1, 0), c="#d9a93a", rug=0.3, metal=0.6)
    bb.maille(geo.sphere(7.6, 48, 20, math.pi / 2), (0, 2.1, 0), c="#f0c04a", rug=0.25, metal=0.45, echelle=(1, 0.62, 1))
    bouton = parent(lb.objet(collection), "cadran")

    # ================= nuages =================
    b.plan_sol((3000, 3000), (0, -64, 0), "#e4f0f8")
    nuages = []
    for v in range(4):
        ln = geo.Lot(f"nuage{v}")
        for k in range(8):
            t = 7 + random(f"ns{v}{k}") * 8
            ln.ajouter(geo.sphere(1, 24, 14), T((random(f"nx{v}{k}") - 0.5) * 36, (random(f"ny{v}{k}") - 0.5) * 5, (random(f"nz{v}{k}") - 0.5) * 24)
                       @ S(t, t * 0.62, t), geo.matiere("#ffffff", 1.0))
        o = ln.objet(collection)
        o.hide_render = True
        nuages.append(o)
    for i in range(170):
        a = random(f"na{i}") * 2 * math.pi
        r = RC + 26 + random(f"nr{i}") ** 1.6 * 480
        o = place(nuages[i % 4], "cadran", T(math.sin(a) * r, -40 - random(f"nh{i}") * 10, math.cos(a) * r)
                  @ R(0, random(f"nl{i}") * 6.28, 0) @ S(0.8 + random(f"nt{i}") * 0.9 + r / 500))
        o.visible_shadow = False

    # ================= aiguilles : planchers =================
    paves = {"petite": B.texture_paves("#efe3c6"), "grande": B.texture_paves("#c9c6c0"), "trotteuse": B.texture_paves("#d8c3ae")}

    def rue(n, noeud, z0, z1, larg):
        o = B.sol(collection, (larg, z0 - z1), (0, 0, 0), paves[n], (larg / 5, (z0 - z1) / 5))
        parent(o, noeud).matrix_basis = geo.vers_blender(T(0, 0.03, (z0 + z1) / 2))

    for n in ("petite", "grande"):
        w, l = LARG[n] / 2, LONG[n]
        br[n].maille(extrusion([(-w, 14), (-w, -(l - w * 0.95)), (0, -l), (w, -(l - w * 0.95)), (w, 14)], 2), c=TON[n], rug=0.5)
        rue(n, n, 12.8, -(l - w * 0.95), 2 * w - 1.8)
    w, l = 7.0, LONG["trotteuse"]
    # la trotteuse est en deux morceaux, bord de cassure en dents de scie (invisible tant qu'elle ne plie pas)
    dents = [(-w, 0.5), (-4.6, -0.9), (-2.2, 0.7), (0.4, -0.8), (2.6, 0.9), (4.8, -0.5), (w, 0.6)]
    br["trotteuse"].maille(extrusion([(-w, 26)] + [(x, -PLI + dz) for x, dz in dents] + [(w, 26)], 2), c=TON["trotteuse"], rug=0.5)
    br["bout"].maille(extrusion([(x, dz) for x, dz in dents] + [(w, -(l - PLI - 7)), (0, -(l - PLI)), (-w, -(l - PLI - 7))], 2), c=TON["trotteuse"], rug=0.5)
    rue("trotteuse", "trotteuse", 24.5, -PLI + 0.9, 12.4)
    rue("trotteuse", bout, -0.9, -(l - PLI - 7), 12.4)
    bt = br["trotteuse"]
    # contrepoids rond de la trotteuse
    bt.maille(geo.cylindre(11, 11, 2, 64), (0, -1, 32), c=TON["trotteuse"], rug=0.5)
    bt.maille(geo.cylindre(9.6, 9.6, 0.1, 64), (0, 0.02, 32), c="#7cc266", rug=0.9)
    for i, (x, z) in enumerate(((-5, 33), (4.5, 36), (3, 28))):
        B.arbre(bt, (x, 0, z), 80 + i)
    if fissure:
        noir = "#1c1214"
        pts = []
        for i in range(15):
            x = -w - 0.05 + i * (2 * w + 0.1) / 14
            pts.append((x, -PLI + 0.2 + (random(f"fi{i}") - 0.5) * 2.4))
        for (xa, za), (xb, zb) in zip(pts, pts[1:]):
            bt.bloc((math.hypot(xb - xa, zb - za) + 0.2, 0.06, fissure * (0.6 + random(f"fl{xa}") * 0.8)), ((xa + xb) / 2, 0.055, (za + zb) / 2),
                    noir, r=0.0, rot=(0, -math.atan2(zb - za, xb - xa), 0))
        for i in range(9):  # branches et éclats
            x, z = pts[1 + i % 13]
            a = random(f"fb{i}") * 6.28
            lg = 1.2 + random(f"fg{i}") * 2.6
            bt.bloc((lg, 0.06, fissure * 0.45), (x + math.cos(a) * lg / 2, 0.055, z - math.sin(a) * lg / 2), noir, r=0.0, rot=(0, a, 0))
            t = 0.25 + random(f"fe{i}") * 0.5
            bt.bloc((t, t * 0.7, t), (x + (random(f"fex{i}") - 0.5) * 3, t * 0.3, z + (random(f"fez{i}") - 0.5) * 5), "#c9b49f", r=0.06, rot=(0.3, a, 0.2))
        for s in (-1, 1):  # sur la tranche
            zz = [pts[0 if s < 0 else -1][1] + e for e in (0, 0.38, -0.12, 0.42, 0.1)]
            for i in range(4):
                dz = zz[i + 1] - zz[i]
                bt.bloc((0.06, math.hypot(0.5, dz) + 0.12, fissure * (0.5 - i * 0.08)), (s * (w + 0.02), -0.25 - i * 0.5, (zz[i] + zz[i + 1]) / 2), noir,
                        r=0.0, rot=(-math.atan2(dz, 0.5), 0, 0))

    # ================= maisons =================
    def modele(nom, seed):
        lot = geo.Lot(nom)
        _maison(B.Briques(lot), seed, False)
        o = lot.objet(collection)
        o.hide_render = True
        return o
    bas = [s for s in (f"hor{i}" for i in range(60)) if int(random(f"e{s}") * 2) == 0]   # 2 étages : passent sous l'aiguille du dessus
    hauts = [s for s in (f"hor{i}" for i in range(60)) if int(random(f"e{s}") * 2) == 1]
    m_bas = [modele(f"mb{i}", s) for i, s in enumerate(bas[:9])]
    m_haut = [modele(f"mh{i}", s) for i, s in enumerate(hauts[:5])]

    # trotteuse : une rangée côté arrière, façades vers l'avant (+x)
    toutes = m_bas[:6] + m_haut
    r, i, dernieres = 17.0, 0, []
    rayons = [17, 25.2, 33.4, 41.6, 74, 82.2, 90.4, 98.6, 112.5, 121, 129.5, 138]
    for i, r in enumerate(rayons):
        m = toutes[(i * 4 + 1) % len(toutes)]
        if r < PLI:
            place(m, "trotteuse", T(-3.3, 0, -r))
        else:
            dernieres.append((place(m, bout, T(-3.3, 0, -(r - PLI))), r - PLI))
    # grande : deux rangées face à face, place vide au rayon 47-70
    for s in (-1, 1):
        for i, r in enumerate((16, 24.3, 32.6, 40.9, 75, 82.5)):
            if r > 80 and s == 1:
                continue
            place(m_bas[(i * 2 + (3 if s > 0 else 0)) % len(m_bas)], "grande", T(s * (7.3 if r < 80 else 5.6), 0, -r) @ R(0, 0 if s == -1 else math.pi, 0))
    # petite : grandes maisons écartées, jardins
    bp = br["petite"]
    for s in (-1, 1):
        for i, r in enumerate((17, 34)):
            place(m_bas[(i * 3 + (5 if s > 0 else 1)) % len(m_bas)], "petite", T(s * 9.2, 0, -r) @ R(0, 0 if s == -1 else math.pi, 0))
            bp.bloc((9, 0.16, 13), (s * 9.6, 0.05, -r), "#7cc266", r=0.05)
            for dz in (-5.6, 5.6):
                bp.bloc((7.6, 1.5, 0.9), (s * 9.8, 0.75, -r + dz), "#4a9e45", r=0.3)
                B.arbre(bp, (s * 6.6, 0, -r + dz * 1.0), 40 + i * 2 + s)
    with bp.groupe((0, 0, -45), echelle=0.85):
        decors.fontaine(bp, (0, 0, 0))
        bp.maille(geo.cylindre(2.9, 2.9, 0.06, 40), (0, 1.05, 0), c="#5fb3e0", rug=0.15)
        bp.maille(geo.cylindre(1.15, 1.15, 0.06, 24), (0, 3.36, 0), c="#5fb3e0", rug=0.15)
    for s in (-1, 1):
        B.banc(bp, (s * 6, 0, -45), -s * math.pi / 2)
        bp.bloc((2.6, 1.3, 2.6), (s * 10.6, 0.65, -44.5), "#56ad4e", r=0.4)
        _garde_corps(bp, s * 14.4, 12, -45)

    p = parent(B.panneau(d, "MAIRE", (4.6, 1.3), T(0, -500, 0), fond="#fff4d6", couleur="#23283c", bord="#d8a634"), "petite")
    p.matrix_basis = geo.vers_blender(T(-12.42, 4.1, -34) @ R(0, -math.pi / 2, 0))

    # ================= rue de la trotteuse =================
    bo = br["bout"]
    _garde_corps(bt, 6.6, 22, -PLI + 1.5, trous=((49, 55),))
    _garde_corps(bt, -6.6, -47, -69)
    _garde_corps(bo, 6.6, -1.5, -(l - PLI - 8))
    for i, r in enumerate((21, 45, 71, 94, 134)):
        q, rr = (bt, r) if r < PLI else (bo, r - PLI)
        B.lampadaire(q, (5.6, 0, -rr), False, -1)
    for i, (x, r) in enumerate(((-4.5, 49.5), (-4.5, 67.5))):
        B.arbre(bt, (x, 0, -r), 12 + i)
    B.banc(bt, (-5, 0, -58.5), math.pi / 2)
    _escalier(bt, 9.2, -51.5, H["trotteuse"] - H["grande"] - 1.6, 10.5)
    bt.bloc((4.6, 0.4, 3), (9.2, -0.2, -50), "#f4c430", r=0.1)
    bg = br["grande"]
    _escalier(bg, 13.2, -42.5, H["grande"] - H["petite"] - 1.6, 10.0)
    bg.bloc((4.6, 0.4, 3), (13.2, -0.2, -41), "#f4c430", r=0.1)
    for n, q, x, z in (("trotteuse", bt, 5.9, -47.6), ("grande", bg, 9.6, -46.5)):  # panneaux d'arrêt
        q.bloc((0.25, 6, 0.25), (x, 3, z), "#2c3038", r=0.05)
        p = parent(B.panneau(d, "SAUT", (2.6, 1.3), T(0, -500, 0), fond="#dd3b2f", couleur="#ffffff", bord="#ffffff"), n)
        p.matrix_basis = geo.vers_blender(T(x, 5.6, z + 0.2))
        q.bloc((2.6, 1.3, 0.12), (x, 5.6, z + 0.1), "#dd3b2f", r=0.03)
    # grande : zone d'atterrissage peinte
    for i in range(7):
        bg.bloc((1.0, 0.05, 5.5), (-7.5 + i * 2.5, 0.05, -61), "#f4c430", r=0.01, rot=(0, 0.5, 0))
    for s in (-1, 1):
        _garde_corps(bg, s * 10.4, 12, -47, trous=((39, 44),) if s > 0 else ())
        _garde_corps(bg, s * 10.4, -70, -80)
        for r in (20.2, 36.7, 71):
            B.lampadaire(bg, (s * 3.7, 0, -r), False, -s)
    # linge soufflé à l'horizontale entre les lampadaires
    coul = ["#ffffff", "#3498db", "#f1c40f", "#2ecc71", "#ff7fa8", "#e67e22"]
    for q, z0, z1 in ((bt, -72, -93), (bo, -12, -26)):
        for k in range(8):
            z = z0 + (z1 - z0) * (k + 0.5) / 8
            q.bloc((2.0, 0.08, 1.7), (4.3, 7.4 + 0.12 * math.sin(k * 2.1), z), coul[k % 6], r=0.03, rot=(0, 0, 0.12 * math.sin(k * 1.7) - 0.08))
        q.bloc((0.07, 0.07, abs(z1 - z0)), (5.35, 7.45, (z0 + z1) / 2), "#f6f1e6", r=0.02)
        for z in (z0, z1):
            q.bloc((0.16, 7.6, 0.16), (5.35, 3.8, z), "#f6f1e6", r=0.04)

    # ================= chaînes =================
    liens, pin = [], None
    if chaines:
        for r in (13, 25.5, 41):
            with bp.groupe((-14.2, 0, -r)):
                bp.bloc((2.4, 0.8, 3.4), (0.4, 0.3, 0), "#555c68", r=0.15, metal=0.6, rug=0.4)
                bp.maille(geo.tore(1.5, 0.45, 10, 24), (-0.2, 1.4, 0), c="#6f7783", rug=0.35, metal=0.75)
            lc_ = geo.Lot(f"chaine{r}")  # pivote autour de son ancre quand elle lâche
            _chaine(B.Briques(lc_), (20.8, 5.4, 1), (0, 0, 0), 1.7, 0.5)
            liens.append((lc_.objet(collection), (-36, -4.2, -r - 1)))
            with bp.groupe((-37, -5, -r - 1)):  # ancre boulonnée dans le cadran
                bp.maille(geo.cylindre(3.4, 3.8, 1.2, 8), (0, 0.6, 0), c="#555c68", rug=0.4, metal=0.6)
                for k in range(6):
                    a = k * math.pi / 3
                    bp.maille(geo.cylindre(0.4, 0.4, 0.5, 6), (math.cos(a) * 2.7, 1.4, math.sin(a) * 2.7), c="#9aa2ad", rug=0.3, metal=0.7)
        # la goupille
        lp = geo.Lot("goupille")
        bpn = B.Briques(lp)
        bpn.bloc((5.4, 0.6, 0.6), (0.8, 0, 0), "#dd3b2f", r=0.2)
        bpn.maille(geo.tore(1.0, 0.24, 8, 24), (4.3, 0, 0), (0, 0, 0), c="#dd3b2f", rug=0.45)
        pin = parent(lp.objet(collection), "petite")

    # ================= lampadaire qui tombe, clous, main =================
    lamp = None
    if lampadaire:
        ll = geo.Lot("lamp")
        B.lampadaire(B.Briques(ll), (0, -3.3, 0), False, -1)
        lamp = parent(ll.objet(collection), "trotteuse")
    if penchees:
        lc = geo.Lot("clou")
        bc = B.Briques(lc)
        bc.maille(geo.cylindre(0.2, 0.06, 2.6, 12), (0, 0, 0), c="#8d95a1", rug=0.3, metal=0.7)
        bc.maille(geo.cylindre(0.6, 0.6, 0.16, 16), (0, 1.35, 0), c="#8d95a1", rug=0.3, metal=0.7)
        clou = lc.objet(collection)
        clou.hide_render = True
        for _, r in dernieres[1:]:
            place(clou, bout, T(0.35, 0.9, -r + 3.75) @ R(0, 0, -0.35))
    geante = None
    if main is not None:
        lm = geo.Lot("main")
        bm = B.Briques(lm)
        with bm.groupe(echelle=1.35):
            _main(bm)
        geante = parent(lm.objet(collection), "cadran")

    for n, q in lots.items():
        if q.V:
            parent(q.objet(collection), bout if n == "bout" else n)

    # ================= habitants =================
    gens = []
    for n, nb in hab.items():
        larg = {"petite": (-4, 4), "grande": (-3, 3), "trotteuse": (0.9, 4.6)}[n]
        zf = LONG[n] - (16 if n != "trotteuse" else 14)
        for i in range(nb):
            r = 13 + (zf - 13) * (i + 0.3 + random(f"kz{n}{i}") * 0.4) / nb
            if libre and n == repere and libre[0] < -r < libre[1]:
                continue
            if n == "petite" and 40 < r < 50:
                r = 39
            x = larg[0] + (larg[1] - larg[0]) * random(f"kx{n}{i}")
            gens.append({"tenue": decors.figurant(1300 + len(gens) * 3 + len(n)), "pos": (0, 0, 0), "rot": 0, "aig": n, "loc": (x, 0, -r),
                         "lacet": random(f"kr{n}{i}") * 2 * math.pi if n != "trotteuse" else math.pi / 2 + (random(f"kr{n}{i}") - 0.5) * 1.6,
                         "graine": len(gens), "expr": humeur or choisir(["content", "rire", "neutre", "content"], f"ke{n}{i}"),
                         "anim": "salut" if random(f"ka{n}{i}") > 0.75 else "idle"})
    d.gens = gens
    base = d.poser

    def etat(frame):
        """Matrices des aiguilles à une image (M = racines, Mb = morceau plié de la trotteuse, repère de la trotteuse)."""
        t = frame / 30
        v = lambda x: _val(x, t, d.duree)
        a = {n: math.radians(v(x)) for n, x in angles.items()}
        M = {n: T(0, H[n] - hr, 0) @ R(0, -(a[n] - a[repere]), 0) for n in H}
        p = math.radians(v(pli))
        Mb = T(0, 0, -PLI) @ T(0, -1.0, 0) @ R(-p, 0, 0) @ T(0, 1.0, 0) @ R(0, 0, -p * 0.35)
        return t, v, a, M, Mb

    def monde(n, frame, pos):
        """Position et rotation (radians) dans la scène d'un point porté par l'aiguille n (personnages « sur »)."""
        _, _, a, M, Mb = etat(frame)
        x, y, z = pos
        m = M[n]
        if n == "trotteuse" and -z > PLI:
            m, z = m @ Mb, z + PLI
        return tuple((m @ T(x, y, z)).translation), -(a[n] - a[repere])
    d.monde = monde
    d.duree = 90

    def poser(frame):
        t, v, a, M, Mb = etat(frame)
        for n, e in nœud.items():
            e.matrix_world = geo.vers_blender(M[n])
        bout.matrix_basis = geo.vers_blender(Mb)
        pe, gl = math.radians(v(penchees)), v(glisse)
        for k, (o, r) in enumerate(dernieres):
            f = (0, 0.7, 1.0, 1.25)[k]
            # la maison bascule vers le bord avant (+x) autour du bas de sa façade
            o.matrix_basis = geo.vers_blender(T(-0.2 + (gl if k == 3 else 0), 0, -r) @ R(0, (0, 0.05, -0.07, 0.1)[k] * min(1, pe * 8), -pe * f) @ T(-3.1, 0, 0))
        if lamp:
            q, vi, ro = lampadaire["de"], lampadaire.get("vitesse", (0, 0, 0)), v(lampadaire.get("rot", 0))
            lamp.matrix_basis = geo.vers_blender(T(*(q[i] + vi[i] * t for i in range(3))) @ R(math.radians(ro) * 0.4, 0, -math.radians(ro)))
        # chaînes : ancrées au cadran, elles tombent dessus quand elles lâchent
        lache = isinstance(chaines, dict)
        s_l = t - (chaines["lache"] * d.duree / 30 if lache else 1e9)
        ac = math.radians(_val(petite, 0, d.duree))
        for k, (o, (x, y, z)) in enumerate(liens):
            c = 0.0
            if s_l > 0:
                q = max(0, s_l - 0.06 * k)
                haut = 3.2 * math.sin(min(1, q / 0.32) * math.pi)  # coup de fouet, puis chute
                c = -math.radians(haut * 5) + 0.225 * min(1, q / 0.42) ** 2
            o.matrix_world = geo.vers_blender(M["cadran"] @ T(0, H["petite"], 0) @ R(0, -ac, 0) @ T(x, y, z) @ R(0, 0, -c))
        if pin:
            pin.matrix_basis = geo.vers_blender(T(-13.4 + v(goupille), 1.4 + 0.12 * v(goupille), -25.5))
        if tombe:
            k = max(0.0, min(1.0, (t * 30 / d.duree - bache["tombe"][0]) / (bache["tombe"][1] - bache["tombe"][0])))
            g = 210 * k * k
            chute = 0.02 * max(0, g - 60) ** 2
            obj_bache.matrix_basis = geo.vers_blender(T(math.sin(A7) * g, -chute, -math.cos(A7) * g))
        o_ = v(ombre)
        for lampe, e in soleils:
            lampe.energy = e * (1 - 0.88 * o_)
        for n_, e in fonds:
            n_.inputs["Strength"].default_value = e * (1 - 0.5 * o_)
        enfonce = 0.0
        if geante:
            y = max(0.0, v(main))
            enfonce = 2.6 * max(0.0, 1 - y / 2.6)
            geante.matrix_basis = geo.vers_blender(T(0, H["trotteuse"] + 6.7 + y - enfonce, 0) @ R(0, a[repere], 0))
        bouton.matrix_basis = geo.vers_blender(T(0, H["trotteuse"] - enfonce, 0))
        for g in gens:
            g["pos"], r_ = monde(g["aig"], frame, g["loc"])
            g["rot"] = g["lacet"] + r_
        base(frame)
    d.poser = poser
    return d
