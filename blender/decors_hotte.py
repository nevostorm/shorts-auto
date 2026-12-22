"""
Décor « hotte » : une ville de maisons-cadeaux empilées au fond de la hotte du Père Noël (nuit), et « salon-noel » (dehors).

Repère : le sac est rond (axe x = z = 0), sol à y = 0, ouverture tout en haut (y = HAUT). La montagne de paquets est au fond (-z),
en demi-cercle : 4 étages de plus en plus hauts (ETAGES). Le devant (z > -16) est libre : c'est le quartier du héros.
Maisons nommées : "heros" (papier kraft, SANS étiquette), "hugo" (étiquette LÉA), "maire" (sans étiquette), puis "0", "1", "2"… de haut en bas.

Réglages (`reglagesDecor`) ; * = valeur fixe, [départ, vitesse/s] ou {"de", "a", "u", "mode"} (voir decors_horloge._val) :
  prises    : nombre de maisons déjà emportées, en partant du HAUT (0 à 26)
  absentes  : liste de noms de maisons absentes
  vide      : True = il ne reste que les maisons du héros et du maire, plus aucun paquet (partie 5)
  habitants : nombre de figurants sur les étages
  main      : None ou {"pos": [x*, y*, z*], "tient": nom de maison ou None, "ouverte": 0 (pince) à 1, "lacet": degrés, "bras": [rx, rz], "tourne": degrés}
              origine de la main = pied de la maison qu'elle tient ; personnages accrochés : "sur": "main"
  ombre     : 0..1* ombre de la main sur la ville ; lampe : [x, y, z, intensité] ; humeur : expression des figurants
  trembler  : amplitude* de la secousse de tout le tas (arrêts du traîneau)
  etiquette : étiquette collée sur la maison du héros : "" (vierge) ou un mot ; perron : True = rabat de carton devant sa porte (on y tient à deux)
  autres    : {"3": ["JULES", 12]} = autre prénom et autre papier pour une maison (arrêts des années passées) ; guirlandes : False = sans celles tendues en l'air
  lampe_bas : place de la lampe du bas (à écarter quand la main passe au centre, sinon elle la brûle)
  ecrit     : 0..1* le stylo tenu par la main écrit « TOI » sur l'étiquette du héros (la main suit la plume, `pos` est ignoré) ; stylo : True = stylo en main
« salon-noel » : maison = {"nom", "pos", "taille", "rot", "bouge": amplitude*, "etiquette"} posée au sol ; main = idem ; personnages "sur": "main" (taille 0.17) ; étiquette et chaussette au nom de LÉA.
"""
import math
from pathlib import Path

import numpy as np
import bpy

import geo
from geo import T, R, S
from hasard import random
import briques as B
import decors
from decors_horloge import _val

HAUT, RS = 150.0, 66.0
ETAGES = [(25.0, 10.0, 3, 46), (38.5, 22.0, 5, 62), (50.0, 35.0, 7, 72), (58.0, 49.0, 7, 72)]  # rayon, hauteur, nombre, demi-angle
PRENOMS = ["MALO", "EVA", "NOAH", "JADE", "ADAM", "LINA", "HUGO", "EMMA", "LÉO", "ROSE", "SAMI", "ALICE", "YANIS", "ZOÉ", "ENZO", "MAYA",
           "PAUL", "SARA", "LUCAS", "NINA", "TOM", "INÈS", "ILYES", "LOLA", "THÉO", "ANNA"]
PAPIERS = [("#d8343c", "#fff3dc"), ("#1f8a56", "#f7d774"), ("#2f66c4", "#ffffff"), ("#e9a62b", "#c4262e"), ("#7a45b5", "#f7d774"),
           ("#f4efe4", "#d8343c"), ("#e0668f", "#ffffff"), ("#1c9aa3", "#fff3dc")]
AMPOULES = ["#ffcf5a", "#ff5a4d", "#5ad17a", "#5aa9ff", "#ff8ad0"]


def noeud(b, p, c, t=1.0):
    """Gros nœud de ruban."""
    with b.groupe(p, echelle=t):
        for s in (-1, 1):
            b.maille(geo.tore(0.85, 0.34, 10, 24), (s * 1.0, 0.72, 0), (0, 0, s * 0.35), c, 0.45, echelle=(1.15, 0.72, 1.5))
            b.bloc((0.75, 0.16, 1.9), (s * 1.0, 0.1, 1.0), c, r=0.06, rot=(0.12, s * 0.55, 0), rug=0.45)
        b.bloc((0.8, 0.8, 1.0), (0, 0.55, 0), c, r=0.28, rug=0.45)


def paquet(b, t, papier, ruban, motif, seed, couvercle=True):
    """Boîte emballée posée à y = 0, centrée. t = (largeur, hauteur, profondeur)."""
    w, h, p = t
    b.bloc((w, h, p), (0, h / 2, 0), papier, r=0.12, rug=0.55)
    f = p / 2 + 0.02
    if motif == 0:    # pois
        for i in range(int(w / 1.6)):
            for j in range(int(h / 1.6)):
                x, y = -w / 2 + 0.9 + i * 1.6 + (0.8 if j % 2 else 0), 0.9 + j * 1.6
                if x < w / 2 - 0.4:
                    b.maille(geo.cylindre(0.24, 0.24, 0.06, 14), (x, y, f), (math.pi / 2, 0, 0), ruban, 0.6)
    elif motif == 1:  # rayures verticales
        n = max(3, int(w / 1.5))
        for i in range(n):
            b.bloc((w / n * 0.45, h - 0.2, 0.05), (-w / 2 + (i + 0.5) * w / n, h / 2, f), ruban, r=0.01, rug=0.6)
    elif motif == 2:  # étoiles simples (croix)
        for i in range(int(w * h / 7)):
            x, y = (random(f"px{seed}{i}") - 0.5) * (w - 1.2), 0.7 + random(f"py{seed}{i}") * (h - 1.4)
            for a in (0, math.pi / 3, -math.pi / 3):
                b.bloc((0.12, 0.62, 0.05), (x, y, f), ruban, r=0.01, rot=(0, 0, a))
    if couvercle:
        b.bloc((w + 0.8, 1.3, p + 0.8), (0, h - 0.35, 0), geo.assombrir(papier, 0.86) if motif != 1 else papier, r=0.14, rug=0.55)


PLUME = np.array([2.2, 6.2, 6.6])   # de la pointe du stylo au point de pincement (repère de la main)


def stylo(b, haut=7.6):
    """Gros stylo tenu par la main : pointe en PINCE - PLUME."""
    from mathutils import Vector
    d = PLUME / np.linalg.norm(PLUME)
    q = Vector((0, 1, 0)).rotation_difference(Vector(d)).to_euler("XYZ")
    pince = np.array([0, haut + 1.9, 0])
    pointe = pince - PLUME
    lg = float(np.linalg.norm(PLUME)) + 5.0
    from mathutils import Matrix
    with b.groupe(tuple(pointe), tuple(q)):
        b.maille(geo.cylindre(0.34, 0.03, 1.1, 24), (0, 0.55, 0), c="#e9c46a", rug=0.25, metal=0.7)
        b.maille(geo.cylindre(0.52, 0.34, 0.8, 24), (0, 1.5, 0), c="#f0c64e", rug=0.3, metal=0.6)
        b.maille(geo.cylindre(0.52, 0.52, lg - 1.9, 24), (0, 1.9 + (lg - 1.9) / 2, 0), c="#1f7a45", rug=0.3)
        b.maille(geo.cylindre(0.57, 0.57, 0.5, 24), (0, lg * 0.62, 0), c="#f0c64e", rug=0.3, metal=0.6)
        b.maille(geo.sphere(0.54, 20, 12), (0, lg, 0), c="#f0c64e", rug=0.3, metal=0.6)


def _traits_toi():
    """« TOI » en traits de feutre, coordonnées de l'étiquette (3,1 × 1,35) ; None = plume levée."""
    arc = [(0.02 + 0.40 * math.sin(a), 0.42 * math.cos(a)) for a in np.linspace(0, -2 * math.pi, 23)]
    traits = [[(-1.15, 0.40), (-0.50, 0.42)], [(-0.82, 0.40), (-0.84, -0.42)], arc, [(0.80, 0.42), (0.79, -0.42)]]
    pts = []
    for tr in traits:
        L = [np.array(p) for p in tr]
        for p, q in zip(L, L[1:]):
            n = max(1, int(np.linalg.norm(q - p) / 0.035))
            pts += [(*(p + (q - p) * i / n), True) for i in range(n)]
        pts.append((*L[-1], True))
        pts.append(None)
    out = []
    for i, p in enumerate(pts[:-1]):
        if p is None:
            a, c = pts[i - 1], pts[i + 1]
            out += [(a[0] + (c[0] - a[0]) * u, a[1] + (c[1] - a[1]) * u, False) for u in np.linspace(0.15, 0.85, 5)]
        else:
            out.append(p)
    return out


def maison_cadeau(b, nom, seed, rang=0):
    """Maison-paquet : façade vers +z, pied à y = 0. rang : -1 pauvre (kraft), 0 normale, 1 riche (doré). Renvoie (largeur, hauteur, profondeur)."""
    kraft, riche = rang < 0, rang > 0
    k = int(random(f"mk{seed}") * 8)
    papier, ruban = PAPIERS[k]
    if riche:
        papier, ruban = [("#e3b23c", "#a3202b"), ("#f6ead0", "#d9a21f"), ("#8f1f3a", "#f0c64e")][seed % 3]
    if kraft:
        papier, ruban = "#c2935c", "#efe2c4"
    if nom == "maire":
        papier, ruban = "#5d6b86", "#b9c0cc"
    w, h, p = 8.4, (6.6 if kraft else 10.2 if riche or seed % 3 == 0 else 7.6), 6.8
    paquet(b, (w, h, p), papier, ruban, 9 if kraft or nom == "maire" else seed % 3, seed)
    f = p / 2
    er = 0.28 if kraft else 1.05                       # ficelle ou ruban
    for z, prof in ((f + 0.05, 0.12), (-f - 0.05, 0.12)):
        b.bloc((er, h - 0.9, prof), (0, h / 2 - 0.45, z), ruban, r=0.03, rug=0.45)
    for s in (-1, 1):
        b.bloc((0.12, h - 0.9, er), (s * (w / 2 + 0.05), h / 2 - 0.45, 0), ruban, r=0.03, rug=0.45)
    b.bloc((er, 1.42, p + 0.98), (0, h - 0.33, 0), ruban, r=0.05, rug=0.45)
    b.bloc((w + 0.98, 1.42, er), (0, h - 0.33, 0), ruban, r=0.05, rug=0.45)
    noeud(b, (0, h + 0.3, 0), ruban, 0.55 if kraft else 1.25)
    volet = "#7a4d2c" if kraft else ["#2f6fb5", "#3f8f5a", "#d9483b", "#6b4fa0"][seed % 4]
    b.bloc((1.75, 3.6, 0.16), (-2.35, 1.8, f + 0.06), "#fafafa", r=0.05)          # porte
    b.bloc((1.45, 3.35, 0.12), (-2.35, 1.7, f + 0.13), volet, r=0.05)
    b.maille(geo.sphere(0.1, 12, 8), (-1.85, 1.75, f + 0.24), c="#f0c64e", rug=0.3, metal=0.6)
    b.maille(geo.tore(0.42, 0.14, 8, 20), (-2.35, 2.6, f + 0.22), c="#2f8a4d", rug=0.8)  # couronne
    b.bloc((2.2, 0.25, 0.9), (-2.35, 0.12, f + 0.45), "#c9c4bc", r=0.05)
    with b.groupe((2.45, 2.5, f + 0.04), echelle=1.0):
        decors.fenetre(b, (0, 0, 0), volet, True, True)
    if h > 9:
        for x in (-2.45, 2.45):
            decors.fenetre(b, (x, 6.4, f + 0.04), volet, True, True)
    if kraft:  # rafistolé au ruban adhésif
        for x, y, a in ((3.2, 5.0, 0.5), (-3.5, 4.8, -0.4), (0.9, 0.9, 0.2)):
            b.bloc((1.7, 0.5, 0.05), (x, y, f + 0.05), "#e6d3a6", r=0.02, rot=(0, 0, a), rug=0.4)
    if nom == "maire":  # poussière
        for i in range(14):
            b.maille(geo.sphere(0.5 + random(f"po{i}") * 0.5, 12, 8), ((random(f"pa{i}") - 0.5) * 8.6, h + 0.32, (random(f"pb{i}") - 0.5) * 7), c="#cfd3da", rug=1.0, echelle=(1.4, 0.16, 1.2))
    return w, h, p


_cache_gant = {}
ECH_MAIN, PENCHE = 27.0, 14.0   # taille de la main (poignet → majeur) ; inclinaison du poignet au-dessus du point de pincement


def _rot(v):
    a = np.linalg.norm(v)
    if a < 1e-9:
        return np.eye(3)
    x, y, z = v / a
    K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K


def _forme_gant(ouverte):
    """Gant : main humaine MakeHuman (CC0, modeles/main.npz) posée os par os, épaissie, puis lissée (plus d'ongles ni de plis de peau).
    Repère : point de pincement à l'origine, poignet vers +y, pouce et index devant (+z). ouverte : 0 pince, 1 main ouverte.
    Renvoie (maillage, position du poignet, coutures)."""
    cle = round(ouverte, 2)
    if cle in _cache_gant:
        return _cache_gant[cle]
    dos = Path(__file__).resolve().parent / "modeles"
    D, Q = np.load(dos / "main.npz"), np.load(dos / "main-poses.npz")
    noms = [str(o)[:-2] for o in D["os"]]
    M = {}
    for k, o in enumerate(noms):
        R = _rot(Q["pince." + o] * (1 - ouverte) + Q["ouverte." + o] * ouverte)
        p = D["tetes"][k]
        t = p - R @ p
        par = None if o == "wrist" else o[:-1] + str(int(o[-1]) - 1) if o.startswith("finger") and o[-1] != "1" else \
            "metacarpal" + str(int(o[6]) - 1) if o.startswith("finger") and o[6] != "1" else "wrist"
        if par:
            A, a = M[par]
            R, t = A @ R, A @ t + a
        M[o] = (R, t)
    v = sum(D["w"][:, k:k + 1] * (D["v"] @ M[o][0].T + M[o][1]) for k, o in enumerate(noms))
    # avant-bras prolongé : remis droit dans la manche ; repère centré sur la pince, poignet à la verticale
    pt = Q["point"]
    ang = math.atan2(-pt[0], -pt[1]) + math.radians(PENCHE)
    Rz = _rot(np.array([0, 0, ang]))
    placer = lambda X: (X - pt) @ Rz.T * ECH_MAIN
    v, poignet = placer(v), placer(np.zeros(3))
    me0 = bpy.data.meshes.new("gant")
    me0.from_pydata([(x, -z, y) for x, y, z in v], [], [[int(q) for q in f] for f in D["f"]])
    ob = bpy.data.objects.new("gant", me0)
    bpy.context.scene.collection.objects.link(ob)
    # boucher le poignet pour que le remaillage soit étanche
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me0)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me0)
    bm.free()
    m = ob.modifiers.new("s", "SUBSURF")
    m.levels = m.render_levels = 1
    m = ob.modifiers.new("e", "DISPLACE")
    m.strength, m.mid_level = 0.42, 0.0
    m = ob.modifiers.new("v", "REMESH")
    m.mode, m.voxel_size = "VOXEL", 0.2
    m = ob.modifiers.new("l", "SMOOTH")
    m.factor, m.iterations = 0.5, 9
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ev.to_mesh()
    nv = len(me.vertices)
    co, no = np.empty(nv * 3), np.empty(nv * 3)
    me.vertices.foreach_get("co", co)
    me.vertices.foreach_get("normal", no)
    faces = [list(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me0)
    en_three = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], -1)
    co, no = en_three(co.reshape(-1, 3)), en_three(no.reshape(-1, 3))
    # trois coutures sur le dos, posées sur la surface
    coutures = []
    for i, z in ((2, 0.055), (3, -0.02), (4, -0.10)):
        k = noms.index(f"finger{i}-1")
        haut, bas = np.array([0.0, -0.20, z * 0.75]), D["tetes"][k]
        ligne = []
        for u in np.linspace(0.18, 0.80, 16):
            p = placer(haut + (bas - haut) * u)
            pres = np.hypot(co[:, 1] - p[1], co[:, 2] - p[2]) < 0.3
            if pres.any():
                c = co[pres]
                ligne.append(c[c[:, 0].argmax()])
        coutures.append(ligne)
    _cache_gant[cle] = ((co, no, faces), poignet, coutures)
    return _cache_gant[cle]


def gant(b, ouverte=0.0, bras=(0, 0), haut=7.6, tourne=-50):
    """Main du Père Noël qui pince le nœud d'une maison haute de `haut` ; origine = pied de la maison.
    ouverte : 0 (pince) à 1 ; bras = inclinaison de la manche ; tourne = angle de la main autour de la verticale."""
    with b.groupe((0, haut + 1.9, 0), (0, math.radians(tourne), 0)):
        forme, poignet, coutures = _forme_gant(ouverte)
        b.maille(forme, c="#dce2ef", rug=1.0)
        for ligne in coutures:
            for p, q in zip(ligne, ligne[1:]):
                b.maille(geo.sphere(0.26, 10, 8), tuple((p + q) / 2), c="#b9c0d0", rug=0.9, echelle=(0.7, 1.5, 0.7))
        with b.groupe(tuple(poignet + np.array([0, -0.6, 0])), (math.radians(bras[0]), 0, math.radians(bras[1]))):
            b.maille(geo.sphere(6.1, 32, 20), (0, 3.6, 0), c="#c0222d", rug=0.8)  # coude de la manche : cache le poignet quand le bras est incliné
            for i in range(230):  # fourrure : petites touffes serrées
                t, u = random(f"gfa{i}") * 6.283, random(f"gfb{i}") * 6.283
                rr = 6.0 + 1.6 * math.cos(u)
                b.maille(geo.sphere(0.95 + 0.45 * random(f"gfc{i}"), 10, 8), (math.cos(t) * rr, 1.6 + 1.9 * math.sin(u), math.sin(t) * rr * 1.05), c="#f4f7ff", rug=1.0, emissif="#dfe6ff", force=0.16)
            b.maille(geo.tore(5.9, 2.0, 16, 40), (0, 1.6, 0), (math.pi / 2, 0, 0), c="#f4f4f6", rug=1.0, echelle=(1, 1.05, 1))
            n, m = 48, 40   # manche de velours, plis doux
            th, ys = np.linspace(0, 2 * math.pi, n, endpoint=False), np.linspace(2, 150, m)
            VV, NN, FF = [], [], []
            for y in ys:
                for t in th:
                    r = 6.5 + 0.022 * y + 0.35 * math.sin(y * 0.55 + 1.3 * math.sin(t)) + 0.2 * math.sin(3 * t + y * 0.2)
                    VV.append([math.cos(t) * r, y, math.sin(t) * r])
                    NN.append([math.cos(t), -0.19 * math.cos(y * 0.55 + 1.3 * math.sin(t)), math.sin(t)])
            for a in range(m - 1):
                for k in range(n):
                    q = (k + 1) % n
                    FF.append([a * n + k, (a + 1) * n + k, (a + 1) * n + q, a * n + q])
            b.maille((np.array(VV), np.array(NN), FF), c="#c0222d", rug=0.8)


def _sac(b):
    """Paroi intérieure du sac : surface de révolution plissée, normales vers l'intérieur."""
    nt, ny = 360, 70
    th = np.linspace(0, 2 * math.pi, nt, endpoint=False)
    u = np.linspace(0, 1, ny)
    y = HAUT * u
    prof = RS * (1 + 0.10 * np.sin(np.clip(u * 1.25, 0, 1) * math.pi)) * (1 - 0.36 * np.clip((u - 0.45) / 0.55, 0, 1) ** 2)
    TH, Y = np.meshgrid(th, y)
    pl = (0.5 + 0.9 * (Y / HAUT) ** 1.4)
    rr = prof[:, None] + pl * (1.5 * np.sin(TH * 17 + 1.3 * np.sin(Y * 0.05)) + 0.8 * np.sin(TH * 31 + Y * 0.04) + 0.7 * np.sin(Y * 0.16 + 3 * np.sin(TH * 3)))
    P = np.stack([rr * np.sin(TH), Y, -rr * np.cos(TH)], -1)
    dt = np.roll(P, -1, 1) - np.roll(P, 1, 1)
    dy = np.gradient(P, axis=0)
    N = np.cross(dt, dy)
    N *= -np.sign(np.sum(N * P * [1, 0, 1], -1, keepdims=True))
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    F = []
    for j in range(ny - 1):
        for i in range(nt):
            k = (i + 1) % nt
            F.append([j * nt + i, j * nt + k, (j + 1) * nt + k, (j + 1) * nt + i])
    b.maille((P.reshape(-1, 3), N.reshape(-1, 3), F), c="#94262f", rug=0.95)
    return rr[-1], P[-1]


def _neige_sol():
    """Nappe de neige irrégulière au centre du sac (bords ondulés, légères bosses)."""
    nt, nr = 120, 14
    th = np.linspace(0, 2 * math.pi, nt, endpoint=False)
    bord = 37 + 3.2 * np.sin(th * 5 + 1) + 2.2 * np.sin(th * 11) + 1.4 * np.sin(th * 19 + 2)
    V, N, F = [], [], []
    for j in range(nr + 1):
        u = j / nr
        for i in range(nt):
            x, z = math.sin(th[i]) * bord[i] * u, math.cos(th[i]) * bord[i] * u
            y = 0.02 + 0.07 * math.sin(x * 0.35) * math.sin(z * 0.3) * (1 - u) - (0.25 if j == nr else 0)
            V.append([x, y, z])
            N.append([0, 1, 0] if j < nr else [math.sin(th[i]) * 0.6, 0.8, math.cos(th[i]) * 0.6])
    for j in range(nr):
        for i in range(nt):
            k = (i + 1) % nt
            F.append([j * nt + i, (j + 1) * nt + i, (j + 1) * nt + k, j * nt + k])
    return np.array(V, float), np.array(N, float), F


def _guirlande(b, a, c, creux, n, k0=0, t=0.42):
    a, c = np.array(a, float), np.array(c, float)
    pts = [a + (c - a) * u - np.array([0, creux * 4 * u * (1 - u), 0]) for u in np.linspace(0, 1, n + 1)]
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        d = q - p
        lg = np.linalg.norm(d)
        b.bloc((0.14, 0.14, lg), tuple((p + q) / 2), "#1f3a2a", r=0.03, rot=(-math.asin(d[1] / lg), math.atan2(d[0], d[2]), 0))
        m = AMPOULES[(i + k0) % 5]
        b.maille(geo.sphere(t, 14, 10), tuple(p - np.array([0, t + 0.1, 0])), c=m, rug=0.4, emissif=m, force=1.5, echelle=(1, 1.35, 1))


def _etiquette(d, parent, texte, m, t=(3.1, 1.35)):
    """Étiquette en carton au prénom, attachée à une maison (objet `parent`)."""
    p = B.panneau(d, texte, t, T(0, -500, 0), fond="#fff6df", couleur="#2b2320", bord="#d9a21f")
    p.parent = parent
    p.matrix_basis = geo.vers_blender(m)


def _maison_objet(d, nom, seed, rang, etiquette, perron=False):
    lot = geo.Lot(f"maison-{nom}")
    b = B.Briques(lot)
    w, h, p = maison_cadeau(b, nom, seed, rang)
    me = T(2.35, h - 1.95, p / 2 + 0.5) @ R(0.1, 0, -0.1)
    if perron:  # rabat de carton : le devant de la boîte, déplié
        b.bloc((8.2, 0.22, 3.4), (0, -0.1, p / 2 + 1.7), "#b5864f", r=0.06, rug=0.8)
    if etiquette is not None:
        b.lot.ajouter(geo.bloc_arrondi((3.3, 1.5, 0.12), 0.05, 3), me @ T(0, 0, -0.08), geo.matiere("#e9d7ac", 0.8))
        b.bloc((0.07, 1.0, 0.07), (1.0, h - 1.0, p / 2 + 0.5), "#fff6df", r=0.02, rot=(0, 0, 0.5))
    o = lot.objet(d.col)
    if etiquette is not None:
        _etiquette(d, o, " " if etiquette in ("", "TOI") else etiquette, me @ T(0, 0, 0.01))
        if etiquette == "TOI":  # écrit au feutre par la main
            le = geo.Lot("encre")
            for x, y, pose in _traits_toi():
                if pose:
                    with B.Briques(le).groupe((0, 0, 0)):
                        le.ajouter(geo.sphere(0.075, 12, 8), me @ T(x, y, 0.05) @ S(1, 1, 0.35), geo.matiere("#c4232d", 0.4))
            e = le.objet(d.col)
            e.parent = o
            e.matrix_basis = geo.vers_blender(T())
    o["haut"] = h
    return o


def _poser_main(o, main, v):
    x, y, z = (v(q) for q in main["pos"])
    m = T(x, y, z) @ R(0, math.radians(v(main.get("lacet", 0))), 0)
    o.matrix_world = geo.vers_blender(m)
    return m


def _creer_main(d, main, maisons):
    lm = geo.Lot("main")
    tenue = maisons.get(main.get("tient"))
    gant(B.Briques(lm), main.get("ouverte", 0), main.get("bras", (0, 0)), main.get("haut", tenue["haut"] if tenue else 7.6), main.get("tourne", -50))
    if main.get("stylo"):
        stylo(B.Briques(lm), main.get("haut", 7.6))
    o = lm.objet(d.col)
    if tenue:
        tenue.parent = o
        tenue.matrix_basis = geo.vers_blender(T())
    return o


def hotte(scene, collection, prises=0, absentes=(), vide=False, habitants=22, main=None, ombre=0, lampe=None, humeur=None, trembler=0,
          etiquette=None, perron=False, ecrit=None, autres=None, guirlandes=True, lampe_bas=(0, 15, 6), **_):
    d = decors.Decor(scene, collection, True)
    d.portee = 900
    d.duree = 90
    B.ciel(scene, "#0b1540", "#2b4a96", sol_hemi="#7a2a36", ciel_hemi="#a9b4e6", force_hemi=1.5)
    lune = B.soleil(collection, (-10, 30, 16), 1.1, "#c9d6ff", 5)
    chaud = B.soleil(collection, (14, 14, 22), 0.95, "#ffe6c4", 8)
    lampes = [B.point(collection, p, i, "#ffdcb0", rayon=5.0) for p, i in
              ((tuple(lampe_bas), 130), ((-22, 27, 8), 260), ((22, 27, 8), 260), ((-30, 58, 14), 700), ((30, 58, 14), 700), ((-30, 92, 20), 900), ((30, 92, 20), 900))]
    if lampe:
        B.point(collection, tuple(lampe[:3]), lampe[3], "#ffe2b8", rayon=1.5)
    geo.regler_brouillard("#4a1c3c", 90, 420)

    # --- sac (sans ombre portée : la lune entre)
    ls = geo.Lot("sac")
    bs = B.Briques(ls)
    _, bord = _sac(bs)
    d.b.maille(geo.cylindre(RS + 6, RS + 6, 1, 96), (0, -0.55, 0), c="#8c2a35", rug=0.95)
    d.b.maille(_neige_sol(), c="#bccae6", rug=0.95)  # neige tombée par l'ouverture : la place du bas
    for k, (th, y, c) in enumerate(((-0.75, 92, "#2f8a4d"), (0.9, 70, "#e0a030"), (0.35, 112, "#3567b8"))):  # pièces de tissu cousues
        r = RS * 1.02
        with bs.groupe((math.sin(th) * r, y, -math.cos(th) * r), (0, -th, 0.12 * (k - 1))):
            bs.bloc((15, 13, 1.2), (0, 0, 0), c, r=0.5, rug=0.95)
            for i in range(7):
                for s in (-1, 1):
                    bs.bloc((0.45, 2.2, 0.4), (-6.3 + i * 2.1, s * 6.4, 0.8), "#fff3dc", r=0.12)
    o = ls.objet(collection)
    o.visible_shadow = False
    lf = geo.Lot("fourrure")
    bf = B.Briques(lf)
    for i in range(0, 360, 7):
        x, y, z = bord[i]
        bf.maille(geo.sphere(4.6 + 1.2 * random(f"fo{i}"), 20, 14), (x * 1.02, HAUT + 1.5 + random(f"fh{i}") * 2, z * 1.02), c="#ffffff", rug=1.0,
                  emissif="#c9d4ff", force=0.18)
    lf.objet(collection).visible_shadow = False
    le = geo.Lot("etoiles")
    be = B.Briques(le)
    for i in range(260):  # étoiles vues par l'ouverture
        a, r = random(f"ea{i}") * 6.283, 330 * math.sqrt(random(f"er{i}"))
        be.maille(geo.sphere(0.7 + 1.5 * random(f"et{i}") ** 3, 8, 6), (math.sin(a) * r, 480 + random(f"eh{i}") * 40, math.cos(a) * r), c="#ffffff", emissif="#fff7e0", force=6)
    oe = le.objet(collection)
    oe.visible_shadow = False
    oe.visible_diffuse = False

    # --- montagne de paquets et maisons
    maisons, places, gens = {}, {}, []
    tas = bpy.data.objects.new("tas", None)
    collection.objects.link(tas)
    lt = geo.Lot("paquets")
    bt = B.Briques(lt)
    prevues = [("heros", (-9.5, 0, -7.5), math.radians(24), 2, -1, etiquette), ("maire", (-27, 0, 7), math.radians(72), 5, 0, None)]
    if not vide:
        prevues.append(("hugo", (9.5, 0, -8.5), math.radians(-22), 4, 0, "LÉA"))
        n = 0
        for e in range(3, -1, -1):
            ray, haut, nb, demi = ETAGES[e]
            for i in range(nb):
                th = math.radians(-demi + 2 * demi * i / (nb - 1)) + (random(f"th{e}{i}") - 0.5) * 0.05
                x, z = math.sin(th) * ray, -math.cos(th) * ray
                # colonne de grosses boîtes empilées
                y, j = 0.0, 0
                with bt.groupe((x, 0, z), (0, -th, 0)):
                    while y < haut - 0.1:
                        hb = min(haut - y, 9 + 4 * random(f"hb{e}{i}{j}"))
                        if haut - y - hb < 5:
                            hb = haut - y
                        pa, ru = PAPIERS[int(random(f"pp{e}{i}{j}") * 8)]
                        with bt.groupe((0, y, 0), (0, (random(f"pr{e}{i}{j}") - 0.5) * 0.1, 0)):
                            paquet(bt, (14.6, hb, 13), pa, ru, int(random(f"pm{e}{i}{j}") * 3), f"{e}{i}{j}", couvercle=False)
                            bt.bloc((1.5, hb + 0.04, 13.2), (0, hb / 2, 0), ru, r=0.05, rug=0.45)
                            if hb > 8:
                                bt.bloc((14.8, 1.5, 13.2), (0, hb * 0.55, 0), ru, r=0.05, rug=0.45)
                        y += hb
                        j += 1
                    bt.bloc((15, 0.5, 13.4), (0, haut - 0.2, 0), "#c3cde4", r=0.2, rug=0.95)  # neige tassée
                    for s in (-1, 1):
                        bt.maille(geo.sphere(1.1, 14, 10), (s * 6.6, haut + 0.1, 5.4), c="#ffffff", rug=1.0, echelle=(1.3, 0.5, 1))
                    for q in range(6):  # barrière en sucre d'orge
                        bt.bloc((0.28, 1.9, 0.28), (-6.8 + q * 2.72, haut + 0.95, 6.2), "#ffffff" if q % 2 else "#d8343c", r=0.1)
                    bt.bloc((13.9, 0.26, 0.26), (0, haut + 1.85, 6.2), "#ffffff", r=0.1)
                if n >= prises:
                    eti, graine = (autres or {}).get(str(n), (PRENOMS[n % len(PRENOMS)], n + 7))
                    prevues.append((str(n), (x + math.sin(th) * 2.2, haut, z - math.cos(th) * 2.2), -th, graine, 1 if e == 3 else 0, eti))
                    if random(f"ha{n}") < habitants / 24 and str(n) not in absentes and str(n) != (main or {}).get("tient"):
                        for q in range(1 + int(random(f"hc{n}") * 2)):
                            dx = (random(f"hx{n}{q}") - 0.5) * 6 + (3 if q else -2.5)
                            rr = ray - 3.7
                            t2 = th + dx / ray
                            tenue = decors.figurant(2100 + n * 5 + q)
                            tenue["accessoires"] = ["bonnet-" + ["#d8343c", "#2f8a4d", "#2f66c4", "#e9a62b"][(n + q) % 4]]
                            gens.append({"tenue": tenue, "pos": (math.sin(t2) * rr, haut, -math.cos(t2) * rr), "rot": -t2 + (random(f"hr{n}{q}") - 0.5),
                                         "expr": humeur or B.choisir(["content", "neutre", "surpris", "content"], f"hu{n}{q}"),
                                         "anim": "salut" if random(f"hs{n}{q}") > 0.8 else "idle", "graine": n * 3 + q})
                n += 1
        for e, (ray, haut, nb, demi) in enumerate(ETAGES):  # guirlandes au bord des étages
            pts = [math.radians(-demi - 6 + (2 * demi + 12) * i / nb) for i in range(nb + 1)]
            for i, (a, c) in enumerate(zip(pts, pts[1:])):
                rr = ray - 6.9
                _guirlande(bt, (math.sin(a) * rr, haut - 0.8, -math.cos(a) * rr), (math.sin(c) * rr, haut - 0.8, -math.cos(c) * rr), 1.6, 9, i + e)
    for nom, pos, lacet, seed, rang, eti in prevues:
        if nom in absentes:
            continue
        ob = _maison_objet(d, nom, seed, rang, eti, perron and nom == "heros")
        ob.parent = tas
        ob.matrix_basis = geo.vers_blender(T(*pos) @ R(0, lacet, 0))
        maisons[nom], places[nom] = ob, (pos, lacet)
    # guirlandes tendues d'une paroi à l'autre
    for i, (y, a, c, cr) in enumerate(((78, -1.35, 1.2, 16), (98, -1.0, 1.5, 18), (64, -1.75, 1.75, 20)) if guirlandes else ()):
        r = RS * 0.98
        _guirlande(bt, (math.sin(a) * r, y, -math.cos(a) * r), (math.sin(c) * r, y + 6, -math.cos(c) * r), cr, 34, i, 0.75)
    # rue du bas : lampadaires en sucre d'orge, petits paquets, confettis de papier
    for x, z in ((-17.5, 3), (1, -13.5), (18.5, 0)):
        for i in range(8):
            bt.maille(geo.cylindre(0.32, 0.32, 1.0, 14), (x, 0.5 + i, z), c="#ffffff" if i % 2 else "#d8343c", rug=0.4)
        bt.maille(geo.sphere(0.95, 20, 14), (x, 8.7, z), c="#ffe2a0", emissif="#ffc766", force=1.7)
        lampes.append(B.point(collection, (x, 8.4, z + 1.6), 34, "#ffc27a", rayon=0.8))
    for i in range(26 if not vide else 46):
        a, r = random(f"sa{i}") * 6.283, 14 + 40 * math.sqrt(random(f"sr{i}"))
        x, z = math.sin(a) * r, math.cos(a) * r
        if z < -9 or (abs(x) < 13 and z < 34) or math.hypot(x + 27, z - 7) < 11:
            continue
        pa, ru = PAPIERS[i % 8]
        if vide or i % 3:
            bt.bloc((1.6, 0.05, 0.5), (x, 0.06, z), pa, r=0.02, rot=(0.05, a * 3, 0.06))
            bt.bloc((0.9, 0.05, 1.3), (x + 1.5, 0.05, z + 1), ru, r=0.02, rot=(0, a * 5, 0.08))
        else:
            t = 1.6 + 1.6 * random(f"st{i}")
            with bt.groupe((x, 0, z), (0, a * 2, 0)):
                paquet(bt, (t, t * 0.8, t), pa, ru, 9, i, couvercle=False)
                bt.bloc((t * 0.16, t * 0.82, t * 1.02), (0, t * 0.4, 0), ru, r=0.02)
                noeud(bt, (0, t * 0.8, 0), ru, t * 0.2)
    ot = lt.objet(collection)
    ot.parent = tas

    # --- flocons qui tombent par l'ouverture
    lneige = geo.Lot("neige")
    bn = B.Briques(lneige)
    for i in range(150):
        a, r = random(f"na{i}") * 6.283, 44 * math.sqrt(random(f"nr{i}"))
        for q in (0, 1):
            bn.maille(geo.sphere(0.22 + 0.16 * random(f"nt{i}"), 8, 6), (math.sin(a) * r, (random(f"ny{i}") + q) * 120, math.cos(a) * r), c="#ffffff", emissif="#dfe6ff", force=0.7)
    neige = lneige.objet(collection)
    neige.visible_shadow = False
    for i, mat in enumerate(neige.data.materials):  # un flocon tout près de l'objectif = grosse boule blanche : invisible à moins de 16 unités
        mat = neige.data.materials[i] = mat.copy()
        nt = mat.node_tree
        sortie = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL" and x.is_active_output)
        origine = sortie.inputs["Surface"].links[0].from_socket
        lp, cmp_, tr, mix = (nt.nodes.new(k) for k in ("ShaderNodeLightPath", "ShaderNodeMath", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader"))
        cmp_.operation = "GREATER_THAN"
        cmp_.inputs[1].default_value = 16
        nt.links.new(lp.outputs["Ray Length"], cmp_.inputs[0])
        nt.links.new(cmp_.outputs[0], mix.inputs[0])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(origine, mix.inputs[2])
        nt.links.new(mix.outputs[0], sortie.inputs["Surface"])

    ob_main = _creer_main(d, main, maisons) if main else None
    traits, encres = [], []
    if ecrit is not None:  # l'encre : une goutte de feutre par point, montrée au passage de la plume
        traits = _traits_toi()
        carton = T(*places["heros"][0]) @ R(0, places["heros"][1], 0) @ T(2.35, maisons["heros"]["haut"] - 1.95, 3.9) @ R(0.1, 0, -0.1)
        for i, (x, y, pose) in enumerate(traits):
            if pose:
                le2 = geo.Lot(f"encre-{i}")
                B.Briques(le2).maille(geo.sphere(0.075, 12, 8), (0, 0, 0), c="#c4232d", rug=0.4, echelle=(1, 1, 0.35))
                encres.append((i, le2.objet(collection), carton @ T(x, y, 0.04)))
    decors.ecarter  # (figurants déjà espacés)
    d.gens = gens
    base = d.poser
    energies = [(o.data, o.data.energy) for o in (lune, chaud, *lampes)]
    fond = next(x for x in scene.world.node_tree.nodes if x.type == "BACKGROUND" and x.name != "fond_vu")
    f0 = fond.inputs["Strength"].default_value

    def monde(nom, frame, pos):
        """Point accroché à la main (personnages « sur »: "main")."""
        t = frame / 30
        v = lambda q: _val(q, t, d.duree)
        x, y, z = (v(q) for q in main["pos"])
        lac = math.radians(v(main.get("lacet", 0)))
        return tuple((T(x, y, z) @ R(0, lac, 0) @ T(*pos)).translation), lac
    d.monde = monde

    def poser(frame):
        t = frame / 30
        v = lambda q: _val(q, t, d.duree)
        s = v(trembler)
        tas.matrix_world = geo.vers_blender(T(s * math.sin(t * 41), s * 0.5 * abs(math.sin(t * 53)), s * 0.6 * math.sin(t * 37)) @ R(0, 0, s * 0.004 * math.sin(t * 29)))
        neige.matrix_world = geo.vers_blender(T(1.5 * math.sin(t * 0.7), -((t * 7) % 120), 0))
        if ob_main and traits:
            e = max(0.0, min(1.0, v(ecrit))) * (len(traits) - 1)
            i = min(int(e), len(traits) - 2)
            a, c = traits[i], traits[i + 1]
            x, y = a[0] + (c[0] - a[0]) * (e - i), a[1] + (c[1] - a[1]) * (e - i)
            leve = 0.05 if a[2] and c[2] else 0.35
            if v(ecrit) <= 0:
                leve = 0.9
            pt = np.array((carton @ T(x, y, leve)).translation)
            lac = math.radians(v(main.get("lacet", 0)))
            off = np.array((R(0, lac, 0) @ T(*(np.array([0, main.get("haut", 7.6) + 1.9, 0]) - PLUME))).translation)
            ob_main.matrix_world = geo.vers_blender(T(*(pt - off)) @ R(0, lac, 0))
            for k, o, m in encres:
                o.matrix_world = geo.vers_blender(m if k <= e and v(ecrit) > 0 else T(0, -400, 0))
        elif ob_main:
            _poser_main(ob_main, main, v)
        q = v(ombre)
        for l, e in energies:
            l.energy = e * (1 - 0.7 * q)
        fond.inputs["Strength"].default_value = f0 * (1 - 0.45 * q)
        base(frame)
    d.poser = poser
    return d


def sapin(b, p, h=9.0):
    """Sapin de Noël décoré (taille d'un salon)."""
    with b.groupe(p):
        b.maille(geo.cylindre(0.4, 0.5, 1.6, 16), (0, 0.8, 0), c="#6b4226", rug=0.9)
        b.maille(geo.cylindre(1.1, 0.85, 1.0, 24), (0, 0.5, 0), c="#c4232d", rug=0.6)
        n = 6
        for i in range(n):
            u = i / (n - 1)
            r = 2.9 * (1 - u) + 0.55
            y = 1.5 + (h - 2.4) * u * 0.93
            b.maille(geo.cylindre(0.12, r, 2.0 - 0.7 * u, 28), (0, y + 0.8, 0), c="#1f7a45" if i % 2 else "#25874e", rug=0.9)
            for k in range(8 - i):
                a = k * 6.283 / (8 - i) + i * 0.5
                c = AMPOULES[(k + i) % 5]
                b.maille(geo.sphere(0.2, 12, 8), (math.sin(a) * r * 0.93, y + 0.05, math.cos(a) * r * 0.93), c=c, rug=0.3, emissif=c, force=2.2)
            for k in range(5 - i // 2):
                a = k * 6.283 / (5 - i // 2) + i * 1.1
                b.maille(geo.sphere(0.33, 16, 12), (math.sin(a) * r * 0.78, y + 0.42, math.cos(a) * r * 0.78), c=["#d8343c", "#f0c64e", "#e9eef5"][k % 3], rug=0.2, metal=0.4)
        for k in range(5):
            b.bloc((0.36, 1.5, 0.22), (0, h - 0.1, 0), "#ffd95e", r=0.1, rot=(0, 0, k * math.pi / 2.5), emissif="#ffcf4a")


def salon_noel(scene, collection, maison=None, main=None, **k):
    from decors_salles import salon
    d = salon(scene, collection, True)
    d.duree = 90
    b = d.b
    for o in collection.objects:  # la lampe du plafond brûlait le gant blanc : baissée, compensée par une lampe basse
        if o.type == "LIGHT" and o.data.type == "POINT" and o.location.z > 7:
            o.data.energy *= 0.25
            o.data.shadow_soft_size = 1.5
    sapin(b, (-6.4, 0, -3.8), 8.6)
    B.point(collection, (-4.4, 2.6, 5.5), 18, "#ffd0a0", rayon=1.5)
    B.point(collection, (4, 3.6, 10), 44, "#ffe0ba", rayon=2.5)
    for i, (x, z, t) in enumerate(((-8.4, -0.9, 1.3), (-6.6, -0.3, 1.1), (-5.0, -1.2, 0.9))):
        pa, ru = PAPIERS[(i * 3) % 8]
        with b.groupe((x, 0, z), (0, i * 0.7, 0)):
            paquet(b, (t, t * 0.8, t), pa, ru, 9, i, couvercle=False)
            b.bloc((t * 0.16, t * 0.82, t * 1.02), (0, t * 0.4, 0), ru, r=0.02)
            noeud(b, (0, t * 0.8, 0), ru, t * 0.24)
    # chaussette au prénom de la petite fille, accrochée au-dessus du canapé
    b.bloc((0.62, 1.25, 0.3), (4.15, 5.75, -6.6), "#c4232d", r=0.14)
    b.bloc((1.05, 0.5, 0.32), (4.35, 5.05, -6.55), "#c4232d", r=0.2)
    b.bloc((0.8, 0.36, 0.38), (4.15, 6.4, -6.58), "#ffffff", r=0.14)
    B.panneau(d, "LÉA", (1.7, 0.75), T(4.2, 7.15, -6.7), fond="#fff6df", couleur="#2b2320", bord="#d9a21f")
    maisons = {}
    m = maison or (main or {}).get("maison")
    if m:
        o = _maison_objet(d, m.get("nom", "hugo"), m.get("seed", 4), m.get("rang", 0), m.get("etiquette", "LÉA"), m.get("perron", False))
        maisons[m.get("nom", "hugo")] = o
        o.matrix_world = geo.vers_blender(T(*m.get("pos", (-4, 0, 1))) @ R(0, math.radians(m.get("rot", 0)), 0) @ S(m.get("taille", 0.3)))
    ob = None
    if main:
        ob = _creer_main(d, main, maisons)
    base = d.poser

    def monde(nom, frame, pos):
        v = lambda q: _val(q, frame / 30, d.duree)
        x, y, z = (v(q) for q in main["pos"])
        lac = math.radians(v(main.get("lacet", 0)))
        return tuple((T(x, y, z) @ R(0, lac, 0) @ S(main.get("taille", 0.3)) @ T(*pos)).translation), lac
    d.monde = monde

    def poser(frame):
        if m and m.get("bouge"):
            t = frame / 30
            s = _val(m["bouge"], t, d.duree)
            x, y, z = m.get("pos", (-4, 0, 1))
            maisons[m.get("nom", "hugo")].matrix_world = geo.vers_blender(
                T(x + s * 0.05 * math.sin(t * 38), y + s * 0.13 * abs(math.sin(t * 15)), z) @ R(0, math.radians(m.get("rot", 0)) + s * 0.05 * math.sin(t * 27), s * 0.07 * math.sin(t * 30)) @ S(m.get("taille", 0.3)))
        if ob:
            v = lambda q: _val(q, frame / 30, d.duree)
            x, y, z = (v(q) for q in main["pos"])
            ob.matrix_world = geo.vers_blender(T(x, y, z) @ R(0, math.radians(v(main.get("lacet", 0))), 0) @ S(main.get("taille", 0.3)))
        base(frame)
    d.poser = poser
    return d
