"""
Série « Le numéro 2 », épisode 1 : décors et objets autres que le Grand Mur (decors_mur.py).

Décors (réglages dans `reglagesDecor`) :
  bureau-maire : grand bureau face à la caméra, plateau à y = 2,35 (x de -3,9 à 3,9, z de -3,9 à -1,3). Le petit dernier s'assoit dessus.
  porte-ville  : vue de DEHORS ; la porte est en z = -10, la ville derrière. `grille` : 1 = levée, 0 = fermée (ou {"de", "a", "u"}).
  portes       : façade à cinq portes, une en haut (y = 15,2), deux au milieu (7,6), deux en bas (0) ; suspects en z = -1,9, x = 0 ou ±3,1.
                 `claque` : [u, …] moment où chaque porte se ferme (ordre : haut, milieu gauche, milieu droite, bas gauche, bas droite).
  enquete      : chambre de Sarah et son tableau (centre (0, 6,4, -6,7), 8,6 x 11,2). `epingles` : [u, …] arrivée de chaque portrait (défaut : tous là).
Objets : veste, veste-mot, paquet, mot, plateau-frites, plateau-haricots, album-1/2/3, valise, calendrier, affiche-dechiree, affiche-morceaux, cornet.
"""
import math

import numpy as np

import geo
from geo import T, R, S
from hasard import random
import briques as B
from briques import choisir
import decors
import numeros


def valeur(v, u):
    """Nombre fixe, ou {"de", "a", "u": [début, fin], "mode": "chute"}."""
    if not isinstance(v, dict):
        return v
    a, b = v.get("u", (0, 1))
    k = max(0.0, min(1.0, (u - a) / max(1e-6, b - a)))
    k = k * k if v.get("mode") == "chute" else k * k * (3 - 2 * k)
    return v["de"] + (v["a"] - v["de"]) * k


# =====================================================================================
# dessins à plat (papier, photos)
# =====================================================================================
def _enc(c, a=1.0):
    import skia
    return skia.Paint(AntiAlias=True, Color=skia.Color4f(*B._hex(c), a))


def _trait(c, ep):
    import skia
    p = _enc(c)
    p.setStyle(skia.Paint.kStroke_Style)
    p.setStrokeWidth(ep)
    p.setStrokeCap(skia.Paint.kRound_Cap)
    return p


def _police(nom, taille):
    import skia
    return skia.Font(skia.Typeface.MakeFromFile(str(B.POLICES / f"{nom}.ttf")), taille)


def _centre(c, t, x, y, f, p):
    c.drawString(t, x - f.measureText(t) / 2, y, f, p)


def image(nom, w, h, dessin):
    if nom in B._images:
        return B._images[nom]
    import skia
    surf = skia.Surface(w, h)
    dessin(skia, surf.getCanvas())
    a = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].astype(float) / 255
    return B.image_bpy(nom, a)


def matiere_image(nom, w, h, dessin):
    cle = ("numero2", nom)
    if cle not in B._speciales:
        B._speciales[cle] = B._matiere_image(nom, image(nom, w, h, dessin), 0.95)
    return B._speciales[cle]


def carte(lot, m, l, h, mat, ep=0.03, dos="#fff6e4"):
    """Feuille épaisse, dessin sur la face +z."""
    lot.ajouter(geo.bloc_arrondi((l, h, ep), min(0.01, ep / 3), 1), m, geo.matiere(dos, 0.95))
    lot.ajouter(geo.plan(l, h), m @ T(0, 0, ep / 2 + 0.004), mat, None, lambda nl, Vf: (mat, [(v[0] / l + 0.5, v[1] / h + 0.5) for v in Vf]))


def _dessin_mot(skia, c):
    c.clear(skia.Color4f(*B._hex("#fdf8e8"), 1))
    for i in range(9):
        c.drawLine(0, 95 + i * 78, 1200, 95 + i * 78, _trait("#a9c6e6", 4))
    c.drawLine(120, 0, 120, 800, _trait("#e89a9a", 5))
    for x, y, x2, y2 in ((600, 0, 606, 800), (0, 398, 1200, 404)):          # plis
        c.drawLine(x, y, x2, y2, _trait("#e2d9c0", 9))
        c.drawLine(x + 7, y + 7, x2 + 7, y2 + 7, _trait("#fffdf6", 6))
    f, p = _police("PatrickHand-Regular", 250), _enc("#27357a")
    c.save()
    c.rotate(-2.5)
    c.drawString("Ne dis rien", 150, 345, f, p)
    c.drawString("à maman.", 205, 640, f, p)
    c.restore()


def _tete(skia, c, x, y, t, peau, chev, n=None):
    """Bébé du cube : tête carrée, joues, sourire, numéro sur le ventre."""
    r = lambda x0, y0, w, h, k, col: c.drawRoundRect(skia.Rect.MakeXYWH(x + x0 * t, y + y0 * t, w * t, h * t), k * t, k * t, _enc(col))
    r(-0.62, 0.42, 1.24, 0.75, 0.2, "#7fb2e8")
    r(-0.5, -0.5, 1.0, 1.0, 0.2, peau)
    r(-0.54, -0.6, 1.08, 0.26, 0.12, chev)
    for s in (-1, 1):
        c.drawCircle(x + s * 0.2 * t, y, 0.09 * t, _enc("#2a2320"))
        c.drawCircle(x + s * 0.34 * t, y + 0.17 * t, 0.08 * t, _enc("#f09a90"))
    c.drawArc(skia.Rect.MakeXYWH(x - 0.15 * t, y + 0.06 * t, 0.3 * t, 0.24 * t), 0, 180, False, _enc("#7c2f2a"))
    if n:
        _centre(c, str(n), x, y + 1.08 * t, _police("Poppins-Black", 0.62 * t), _enc("#fff4c8"))


def _dessin_album(n):
    def d(skia, c):
        c.clear(skia.Color4f(*B._hex("#f7ecd2"), 1))
        c.drawRect(skia.Rect.MakeXYWH(492, 0, 16, 700), _enc("#d9c9a4"))
        photos = {1: [(130, 110, -7), (350, 130, 5), (150, 330, 4), (370, 350, -5), (240, 560, 3), (640, 120, 6), (860, 110, -4), (650, 340, -6), (865, 350, 5), (740, 570, -3), (420, 585, 8), (930, 590, 6)],
                  2: [(180, 180, -6), (380, 470, 5), (740, 230, 4)], 3: []}[n]
        fonds = ["#f6b7a8", "#bfe0c4", "#cfd6f4", "#fbe0a0"]
        for i, (x, y, a) in enumerate(photos):
            c.save()
            c.translate(x, y)
            c.rotate(a)
            c.drawRect(skia.Rect.MakeXYWH(-104, -96, 216, 216), _enc("#b9a988"))
            c.drawRect(skia.Rect.MakeXYWH(-110, -104, 216, 216), _enc("#ffffff"))
            c.clipRect(skia.Rect.MakeXYWH(-94, -88, 184, 160))
            c.drawRect(skia.Rect.MakeXYWH(-94, -88, 184, 160), _enc(fonds[i % 4]))
            _tete(skia, c, 0, -14, 84, "#d9a27c", "#2a1c14", n)
            c.restore()
        if n == 3:                                          # coins de photos vides, une toile d'araignée
            for cx in (250, 750):
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        x, y = cx + sx * 130, 350 + sy * 130
                        q = skia.Path()
                        q.moveTo(x, y); q.lineTo(x - sx * 52, y); q.lineTo(x, y - sy * 52); q.close()
                        c.drawPath(q, _enc("#b99a62"))
            for k in range(6):
                a = math.pi / 2 + k * math.pi / 10
                c.drawLine(1000, 0, 1000 + 270 * math.cos(a), 270 * math.sin(a), _trait("#a9a08c", 4))
            for r in (90, 160, 230):
                c.drawArc(skia.Rect.MakeXYWH(1000 - r, -r, 2 * r, 2 * r), 90, 90, False, _trait("#a9a08c", 4))
    return d


def _dessin_calendrier(skia, c):
    c.clear(skia.Color4f(*B._hex("#fffaf0"), 1))
    c.drawRect(skia.Rect.MakeXYWH(0, 0, 900, 190), _enc("#d8342c"))
    _centre(c, "AVRIL", 450, 145, _police("Poppins-Black", 140), _enc("#fff6dc"))
    f = _police("Poppins-Bold", 74)
    for i in range(30):
        x, y = 105 + (i % 6) * 138, 320 + (i // 6) * 158
        j = i + 1
        _centre(c, str(j), x, y, f, _enc("#23283c" if j != 20 else "#d8342c"))
        if j < 10:                                          # jours passés, barrés au feutre
            for s in (-1, 1):
                c.drawLine(x - 42, y - 26 - s * 38, x + 42, y - 26 + s * 38, _trait("#5b6b8c", 9))
        if j == 20:                                         # le jour des seize ans, dans dix jours
            c.save()
            c.translate(x, y - 26)
            c.rotate(-8)
            for k in (0, 9):
                c.drawOval(skia.Rect.MakeXYWH(-76 - k, -64 + k / 2, 152 + k, 126), _trait("#d8342c", 11))
            c.restore()


# =====================================================================================
# objets
# =====================================================================================
LAINE, LAINE_F, CUIR = "#c98a2c", "#7a4a24", "#8a5a38"


def _veste(b, mot=False):
    """Vieille veste tricotée, tendue par les épaules, face vers +z ; origine = milieu du col. Usée aux coudes."""
    s2 = geo.assombrir(LAINE, 0.86)
    b.bloc((1.75, 2.15, 0.36), (0, -1.08, 0), LAINE, r=0.12, rug=1.0)
    for i in range(12):                                     # côtes du tricot
        for s in (-1, 1):
            b.bloc((0.8, 0.075, 0.06), (s * 0.45, -0.2 - i * 0.155, 0.18), s2 if i % 2 else "#dc9f42", r=0.03, rug=1.0)
    b.bloc((1.8, 0.26, 0.42), (0, -2.12, 0), LAINE_F, r=0.08, rug=1.0)
    b.bloc((0.17, 2.0, 0.08), (0, -1.05, 0.19), LAINE_F, r=0.03, rug=1.0)
    for i in range(4):                                      # boutons ; il en manque un, il reste le fil
        if i == 2:
            b.bloc((0.02, 0.2, 0.02), (0.02, -0.4 - i * 0.48, 0.24), "#f3e6c8", r=0.005, rot=(0, 0, 0.5))
        else:
            b.maille(geo.cylindre(0.085, 0.085, 0.05, 18), (0, -0.4 - i * 0.48, 0.25), (math.pi / 2, 0, 0), "#4a2a18", 0.4)
    for s in (-1, 1):
        b.bloc((0.5, 0.2, 0.44), (s * 0.24, -0.02, 0.02), LAINE_F, r=0.08, rot=(0, 0, s * 0.35), rug=1.0)
        with b.groupe((s * 0.86, -0.24, 0), (0, 0, s * 0.42)):
            b.bloc((0.56, 1.05, 0.38), (0, -0.45, 0), LAINE, r=0.12, rug=1.0)
            for i in range(5):
                b.bloc((0.5, 0.07, 0.05), (0, -0.1 - i * 0.16, 0.19), s2 if i % 2 else "#dc9f42", r=0.02, rug=1.0)
            with b.groupe((0, -0.95, 0), (0, 0, -s * 0.22)):
                b.bloc((0.54, 1.0, 0.37), (0, -0.42, 0), LAINE, r=0.12, rug=1.0)
                b.bloc((0.6, 0.2, 0.42), (0, -0.88, 0), LAINE_F, r=0.07, rug=1.0)
                # coude : pièce cousue, trou au milieu, fils
                b.bloc((0.5, 0.56, 0.06), (0, 0.04, 0.2), "#ead2a2", r=0.02, rug=1.0)
                for k in range(8):
                    a = k * math.pi / 4
                    b.bloc((0.09, 0.025, 0.02), (0.2 * math.cos(a), 0.04 + 0.23 * math.sin(a), 0.235), "#8c3f2a", r=0.004, rot=(0, 0, a))
                b.maille(geo.disque(0.13, 7), (0.02, 0.03, 0.234), c="#3a2415", rug=1.0)
                for k in range(3):
                    b.bloc((0.02, 0.2, 0.02), (-0.05 + 0.06 * k, -0.02, 0.245), "#f6e9c8", r=0.004, rot=(0, 0, 0.5 * (k - 1)))
    for s in (-1, 1):                                       # poches
        b.bloc((0.56, 0.5, 0.07), (s * 0.47, -1.62, 0.21), LAINE, r=0.03, rug=1.0)
        b.bloc((0.58, 0.1, 0.09), (s * 0.47, -1.38, 0.215), LAINE_F, r=0.03, rug=1.0)
    if mot:                                                 # coin de papier qui dépasse
        b.bloc((0.42, 0.5, 0.025), (0.47, -1.2, 0.2), "#fdf8e8", r=0.006, rot=(0, 0, -0.16), rug=0.95)
        b.bloc((0.43, 0.02, 0.02), (0.48, -1.12, 0.215), "#a9c6e6", r=0.004, rot=(0, 0, -0.16))


def _plateau(b, c="#c9743a"):
    b.bloc((2.5, 0.1, 1.8), (0, 0.05, 0), c, r=0.04, rug=0.5)
    b.bloc((2.6, 0.12, 0.1), (0, 0.12, 0.9), c, r=0.04, rug=0.5)
    b.bloc((2.6, 0.12, 0.1), (0, 0.12, -0.9), c, r=0.04, rug=0.5)
    b.maille(geo.cylindre(0.85, 0.6, 0.14, 36), (0, 0.18, 0), c="#ffffff", rug=0.3)
    b.maille(geo.cylindre(0.62, 0.62, 0.02, 36), (0, 0.26, 0), c="#eef1f4", rug=0.3)


def _frites(b):
    _plateau(b)
    n = 190
    for i in range(n):
        k = i / n
        h = 0.26 + 1.35 * k
        r = 0.86 * (1 - k) ** 0.75 + 0.05
        a = i * 2.39996
        q = r * (0.55 + 0.45 * random(f"fq{i}"))
        b.bloc((0.13, 0.13, 0.62 + 0.3 * random(f"fl{i}")), (q * math.cos(a), h, q * math.sin(a)), choisir(["#f7c33c", "#f2b02e", "#fbd35f", "#e79f27"], f"fc{i}"),
               r=0.025, rot=(1.5 * (random(f"fa{i}") - 0.5), a + 1.6 * (random(f"fb{i}") - 0.5), 0), rug=0.6)
    for i, (x, z) in enumerate(((1.02, 0.55), (-1.02, 0.5))):
        b.maille(geo.cylindre(0.2, 0.15, 0.18, 20), (x, 0.2, z), c="#ffffff", rug=0.3)
        b.maille(geo.cylindre(0.17, 0.17, 0.02, 20), (x, 0.3, z), c="#d8281e" if i else "#fbe9a8", rug=0.3)


def _haricots(b):
    _plateau(b)
    for x, z, a in ((-0.24, 0.05, 0.5), (0.08, -0.1, -0.35), (0.26, 0.2, 0.9)):
        b.maille(geo.capsule(0.06, 0.42, 6, 12), (x, 0.33, z), (math.pi / 2, 0, a), "#4f9a3a", 0.5)


def _album(b, n):
    b.bloc((2.36, 1.72, 0.12), (0, 0, -0.06), {1: "#b5473c", 2: "#3f7d6b", 3: "#4a6aa8"}[n], r=0.04)
    carte(b.lot, b.m @ T(0, 0, 0.05), 2.2, 1.54, matiere_image(f"album-{n}", 1000, 700, _dessin_album(n)), 0.1, "#fff8e8")
    numeros.plaquer(b.lot, b.m @ T(0, -0.5, 0.2), 1.25, numeros.matiere_chiffre(n))


def _morceau(lot, m, cle, x0, x1, y0, y1, l=1.9):
    """Morceau déchiré de l'affiche : rectangle (0 à 1) aux bords irréguliers."""
    import decors_mur
    h = l * 1040 / 760
    if ("affiche-cherche",) not in B._speciales:
        B._speciales[("affiche-cherche",)] = B._matiere_image("affiche-cherche", decors_mur._image_affiche(), 0.95)
    mat = B._speciales[("affiche-cherche",)]
    pts, n = [], 9
    for i in range(n):
        pts.append((x0 + (x1 - x0) * i / n, y0 + 0.05 * random(f"{cle}a{i}")))
    for i in range(n):
        pts.append((x1 - 0.05 * random(f"{cle}b{i}"), y0 + (y1 - y0) * i / n))
    for i in range(n):
        pts.append((x1 - (x1 - x0) * i / n, y1 - 0.05 * random(f"{cle}c{i}")))
    for i in range(n):
        pts.append((x0 + 0.05 * random(f"{cle}d{i}"), y1 - (y1 - y0) * i / n))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    uv = [(cx, cy)] + pts
    V = np.array([[(u - cx) * l, (v - cy) * h, 0.05 * math.sin(7 * u + 5 * v)] for u, v in uv])
    F = [[0, 1 + i, 1 + (i + 1) % len(pts)] for i in range(len(pts))]
    lot.ajouter((V, np.array([[0, 0, 1.0]] * len(V)), F), m, mat, None, lambda nl, Vf: (mat, [(v[0] / l + cx, v[1] / h + cy) for v in Vf]))


def _boule(b, cle, t=0.34):
    for i in range(5):
        a = [3 * random(f"{cle}{i}{k}") for k in range(3)]
        b.bloc((t * 1.3, t, t * 1.15), (0.1 * (random(f"{cle}x{i}") - 0.5), t * 0.6, 0.1 * (random(f"{cle}z{i}") - 0.5)), ["#fff6dc", "#f1e4c2", "#d8342c", "#fff6dc", "#ece0c0"][i], r=0.05, rot=a, rug=0.95)


def objet(lot, type_, couleur, base):
    """Construit l'objet ; False s'il n'est pas de cette série."""
    b = B.Briques(lot)
    b.pile = [base]
    if type_ in ("veste", "veste-mot"):
        with b.groupe((0, 0.15, 0.32)):
            _veste(b, type_ == "veste-mot")
    elif type_ == "paquet":                                 # origine au sol
        b.bloc((1.7, 1.15, 1.35), (0, 0.58, 0), "#c79a63", r=0.05, rug=0.95)
        b.bloc((1.72, 0.03, 0.3), (0, 1.16, 0), "#dbb784", r=0.01, rug=0.6)
        b.bloc((1.74, 1.19, 0.07), (0, 0.58, 0), "#f3e6c8", r=0.02)
        b.bloc((0.07, 1.19, 1.39), (0, 0.58, 0), "#f3e6c8", r=0.02)
        for s in (-1, 1):
            b.maille(geo.tore(0.17, 0.035, 8, 20), (s * 0.18, 1.27, 0), (math.pi / 2 - 0.4, 0, s * 0.3), "#f3e6c8")
            b.bloc((0.06, 0.03, 0.4), (s * 0.12, 1.19, 0.2), "#f3e6c8", r=0.01, rot=(0, s * 0.5, 0))
    elif type_ == "mot":
        carte(lot, base, 3.0, 2.0, matiere_image("mot-maman", 1200, 800, _dessin_mot), 0.02)
    elif type_ == "plateau-frites":
        _frites(b)
    elif type_ == "plateau-haricots":
        _haricots(b)
    elif type_.startswith("album-"):
        with b.groupe((0, 0, 0), (-0.7, 0, 0)):             # posé contre un pupitre, incliné vers nous
            _album(b, int(type_[-1]))
    elif type_ == "grande-table":
        B.table(b, (0, 0, 0), (6.6, 2.3), 2.0, "#b98552")
    elif type_ == "valise":                                 # origine au sol
        b.bloc((1.7, 1.25, 0.62), (0, 0.72, 0), couleur or "#8a4f2e", r=0.1, rug=0.6)
        for x in (-0.5, 0.5):
            b.bloc((0.16, 1.3, 0.67), (x, 0.72, 0), "#d9b06a", r=0.03)
            b.bloc((0.2, 0.16, 0.06), (x, 1.02, 0.34), "#e8c04a", r=0.02, rug=0.3, metal=0.6)
        b.bloc((0.6, 0.1, 0.14), (0, 1.52, 0), "#3a2415", r=0.04)
        for x in (-0.26, 0.26):
            b.bloc((0.1, 0.24, 0.14), (x, 1.42, 0), "#3a2415", r=0.03)
    elif type_ == "valise-main":                            # la même, tenue par la poignée
        objet(lot, "valise", couleur, base @ T(0, -1.5, 0))
    elif type_ == "seuil":                                  # maison du héros : mur percé d'une porte ouverte ; dehors = -z, dedans = +z
        L, H = 4.3, 6.5
        for s in (-1, 1):
            b.bloc((6, 11, 0.5), (s * (L / 2 + 3), 5.5, 0), "#c9a98a", r=0.03, rug=0.95)
            b.bloc((6, 11, 0.1), (s * (L / 2 + 3), 5.5, -0.3), "#d98f6a", r=0.03, rug=0.95)
            b.bloc((0.4, H + 0.2, 0.75), (s * (L / 2 + 0.1), H / 2, 0), "#fff8ea", r=0.06)
            with b.groupe((s * 5.1, 3.7, -0.36), (0, math.pi, 0)):
                decors.fenetre(b, (0, 0, 0), "#2f6fb5", True, True)
            b.bloc((0.3, 0.55, 0.3), (s * 2.75, 5.4, -0.55), "#ffd98a", emissif="#ffb85a", r=0.06)
            b.bloc((0.4, 0.1, 0.4), (s * 2.75, 5.75, -0.55), "#2c3038", r=0.03)
        b.bloc((L, 11 - H, 0.5), (0, H + (11 - H) / 2, 0), "#c9a98a", r=0.03, rug=0.95)
        b.bloc((L, 11 - H, 0.1), (0, H + (11 - H) / 2, -0.3), "#d98f6a", r=0.03, rug=0.95)
        b.bloc((L + 0.7, 0.4, 0.75), (0, H + 0.1, 0), "#fff8ea", r=0.06)
        b.bloc((17.4, 0.35, 5.0), (0, 11.9, 0.9), "#a24b3a", r=0.08, rot=(-0.5, 0, 0))
        b.bloc((L, 0.12, 1.6), (0, 0.06, -0.9), "#cfc4b4", r=0.04)
        b.bloc((2.6, 0.06, 1.1), (0, 0.14, -0.9), "#7a5a3a", r=0.02, rug=1.0)
        b.bloc((16, 0.04, 14), (0, 0.02, 7.2), "#8a5a38", r=0.01, rug=0.6)
        with b.groupe((-L / 2, 0, 0.25), (0, -0.45, 0)):    # la porte, ouverte vers l'intérieur (côté x < 0)
            b.bloc((0.16, H - 0.1, L - 0.2), (0, H / 2, L / 2), "#2f6fb5", r=0.05, rug=0.5)
    elif type_ == "calendrier":
        carte(lot, base, 2.7, 3.3, matiere_image("calendrier", 900, 1100, _dessin_calendrier), 0.06)
        b.maille(geo.sphere(0.08, 12, 8), (0, 1.62, 0.05), c="#2f6fb5", rug=0.3)
    elif type_ == "affiche-dechiree":                       # moitié d'affiche, tenue en main
        _morceau(lot, base @ T(0, -0.35, 0.35) @ R(0, 0, 0.16), "ad", 0.0, 0.92, 0.42, 1.0)
    elif type_ == "affiche-morceaux":                       # par terre : morceaux et boules de papier
        for i, (x, z, a, q) in enumerate(((-1.6, 0.3, 0.5, (0, 0.55, 0.5, 1)), (0.4, 0.9, -0.7, (0.3, 1, 0, 0.55)), (1.9, -0.4, 1.9, (0, 1, 0.6, 1)), (-0.4, -1.0, 2.6, (0, 0.6, 0, 0.4)), (-2.9, -0.8, -1.3, (0.4, 1, 0.4, 1)))):
            _morceau(lot, base @ T(x, 0.06 + 0.012 * i, z) @ R(0, a, 0) @ R(-math.pi / 2, 0, 0), f"am{i}", *q)
        for i, (x, z) in enumerate(((2.7, 0.8), (-2.2, 1.3), (1.2, -1.3))):
            with b.groupe((x, 0, z)):
                _boule(b, f"bo{i}")
    elif type_ == "cornet":                                 # glace géante, trois boules
        b.maille(geo.cylindre(0.34, 0.04, 0.95, 20), (0, 0.0, 0), c="#dba258", rug=0.8)
        for i in range(3):
            b.maille(geo.tore(0.12 + 0.1 * i, 0.02, 6, 20), (0, -0.25 + i * 0.27, 0), (math.pi / 2, 0, 0), "#b87a35")
        for (x, y, z, r, c) in ((0, 0.62, 0, 0.42, "#f7a3bd"), (0.04, 1.18, 0, 0.38, "#fff1cf"), (-0.03, 1.68, 0, 0.33, "#8a5232")):
            b.maille(geo.sphere(r, 22, 16), (x, y, z), c=c, rug=0.6)
        b.maille(geo.sphere(0.13, 14, 10), (0, 2.08, 0), c="#d8281e", rug=0.2)
        for a in (0.4, 2.2, 4.1):
            b.bloc((0.1, 0.34, 0.1), (0.35 * math.cos(a), 0.4, 0.35 * math.sin(a)), "#f7a3bd", r=0.045)
    else:
        import decors_numero2_ep2
        return decors_numero2_ep2.objet(lot, type_, couleur, base)
    return True


# =====================================================================================
# décors
# =====================================================================================
class DecorAnime(decors.Decor):
    """Décor avec des pièces mobiles : liste de fonctions (u = avancement du plan, f = image)."""

    def __init__(self, *a):
        super().__init__(*a)
        self.mobiles = []

    def piece(self, nom, dessin):
        lot = geo.Lot(nom)
        dessin(B.Briques(lot))
        return lot.objet(self.col)

    def poser(self, frame):
        super().poser(frame)
        u = frame / max(1, getattr(self, "duree", 60))
        for fn in self.mobiles:
            fn(u, frame)


def bureau_maire(scene, collection, texte=None, **_):
    d = decors.Decor(scene, collection)
    b = d.b
    B.piece(d, "#6b3f2a", B.texture_parquet("#8a5a38"), (5, 7), mur_haut="#2f5b57", plinthe="#d9a13b", plafond="#e7dcc6")
    B.lumiere_interieur(scene, collection, d.fond, soleil_p=(12, 13, 9))
    for i in range(-4, 5):                                  # boiseries
        b.bloc((1.9, 2.3, 0.08), (i * 2.15, 1.6, -6.94), "#7d4c33", r=0.05, rug=0.5)
    for s in (-1, 1):                                       # rideaux, drapeaux
        B.fenetre_mur(b, (s * 6.4, 5.4, -6.9), t=(2.6, 3.6))
        for x in (-1.8, 1.8):
            b.bloc((0.8, 4.9, 0.2), (s * 6.4 + x, 5.3, -6.7), "#a8322c", r=0.1)
        b.bloc((4.8, 0.2, 0.25), (s * 6.4, 7.85, -6.65), "#d9a13b", r=0.08, metal=0.4, rug=0.4)
        for k, c in enumerate(("#1f4fb5", "#f6f6f6", "#d32a2a")):
            b.bloc((0.34, 2.8, 0.1), (s * 3.4 - 0.34 + k * 0.34, 5.6, -5.9), c, r=0.04)
        b.bloc((0.1, 6.8, 0.1), (s * 3.4 - 0.56, 3.6, -5.9), "#d9a13b", r=0.04, metal=0.5, rug=0.3)
    # la clé de la ville, encadrée
    b.bloc((2.9, 2.9, 0.16), (0, 6.2, -6.85), "#d9a13b", r=0.08, metal=0.4, rug=0.4)
    b.bloc((2.5, 2.5, 0.1), (0, 6.2, -6.74), "#fbf3dc", r=0.04)
    b.maille(geo.tore(0.42, 0.13, 10, 28), (0, 6.75, -6.62), c="#d9a13b", rug=0.3, metal=0.6)
    b.bloc((0.22, 1.4, 0.16), (0, 5.75, -6.62), "#d9a13b", r=0.05, metal=0.6, rug=0.3)
    for y in (5.2, 5.5):
        b.bloc((0.5, 0.18, 0.16), (0.28, y, -6.62), "#d9a13b", r=0.04, metal=0.6, rug=0.3)
    # fauteuil
    b.bloc((3.0, 4.6, 0.6), (0, 3.0, -5.1), "#8e2a26", r=0.25, rug=0.6)
    b.bloc((3.3, 0.3, 0.7), (0, 5.3, -5.1), "#d9a13b", r=0.12, metal=0.4, rug=0.4)
    # bureau
    b.bloc((7.8, 0.3, 2.7), (0, 2.2, -2.6), "#5e3320", r=0.09, rug=0.35)
    b.bloc((7.2, 2.1, 2.3), (0, 1.05, -2.6), "#74432b", r=0.06, rug=0.5)
    for i in range(3):
        b.bloc((2.1, 1.5, 0.08), ((i - 1) * 2.35, 1.1, -1.43), "#8a5236", r=0.05, rug=0.5)
    b.bloc((3.5, 0.72, 0.12), (0, 1.35, -1.36), "#d9a13b", r=0.05, metal=0.4, rug=0.35)
    B.panneau(d, texte or "M. LE MAIRE", (3.3, 0.56), T(0, 1.35, -1.28), fond="#fbf3dc", couleur="#2f3b52")
    b.pile.append(T(2.7, 2.35, -2.5))
    for i in range(7):
        b.bloc((1.3, 0.1, 0.95), (0.05 * math.sin(i * 2), 0.05 + i * 0.1, 0), "#fffaf0" if i % 2 else "#efe4cc", r=0.01, rot=(0, 0.12 * math.sin(i * 3), 0))
    b.bloc((0.4, 0.5, 0.4), (0, 0.95, 0), "#b5473c", r=0.08)      # tampon
    b.pile.pop()
    for i, (x, z) in enumerate(((-2.7, -2.1), (-2.1, -2.7), (-3.1, -2.9))):       # dossiers en désordre, taches de glace
        b.bloc((1.0, 0.06, 0.75), (x, 2.39 + i * 0.03, z), ["#fffaf0", "#7fa8e0", "#fffaf0"][i], r=0.01, rot=(0, 0.5 * i - 0.4, 0))
    for x, z, r in ((-1.5, -1.6, 0.2), (1.35, -1.7, 0.16), (-2.6, -2.0, 0.13)):
        b.maille(geo.cylindre(r, r, 0.03, 20), (x, 2.4, z), c="#f7a3bd", rug=0.3)
    b.maille(geo.disque(4.4, 48), (0, 0.02, 1.4), (-math.pi / 2, 0, 0), "#a8322c", 1.0, ombre=False)
    b.maille(geo.anneau(3.9, 4.1, 48), (0, 0.03, 1.4), (-math.pi / 2, 0, 0), "#d9a13b", 1.0, ombre=False)
    return d


def porte_ville(scene, collection, texte=None, grille=0.0, **_):
    d = DecorAnime(scene, collection)
    b, col = d.b, d.col
    d.portee = 400
    d.arbre_lumieres = False
    B.ciel(scene, "#5a74b8", "#f4d2b4", sol_hemi="#8d8176", ciel_hemi="#c4d2f2", force_hemi=1.25)
    B.soleil(col, (-13, 15, 18), 2.2, "#ffe2bd", 3.0)
    geo.regler_brouillard("#f0cdb4", 60, 210)
    b.plan_sol((260, 260), (0, -0.02, 0), "#a9b06e", 1.0)
    B.sol(col, (7.5, 70), (0, 0.0, 10), B.texture_paves("#cdbb9c"), (4, 36))
    z0, larg, haut = -10.0, 7.4, 9.4                        # passage
    for s in (-1, 1):
        b.bloc((40, 13.5, 3.0), (s * (larg / 2 + 20), 6.75, z0), "#cbb38e", r=0.1, rug=0.95)
        for i in range(12):
            b.bloc((1.9, 1.5, 3.3), (s * (larg / 2 + 5.5 + i * 3.1), 14.0, z0), "#d9c39e", r=0.12, rug=0.95)
        for i in range(46):                                 # pierres
            x, y = larg / 2 + 4.6 + 20 * random(f"px{s}{i}"), 0.7 + 12 * random(f"py{s}{i}")
            b.bloc((1.5, 0.62, 0.12), (s * x, y, z0 + 1.5), choisir(["#bda37c", "#dbc7a4", "#c4a982"], f"pc{s}{i}"), r=0.05, rug=0.95)
        b.bloc((4.4, 18.5, 5.0), (s * (larg / 2 + 2.2), 9.25, z0), "#d6bf98", r=0.14, rug=0.95)
        b.bloc((5.1, 0.7, 5.7), (s * (larg / 2 + 2.2), 18.2, z0), "#b99d74", r=0.12)
        for i in (-1, 0, 1):
            b.bloc((1.1, 1.5, 5.4), (s * (larg / 2 + 2.2) + i * 1.85, 19.2, z0), "#d6bf98", r=0.1)
        b.bloc((1.0, 2.4, 0.2), (s * (larg / 2 + 2.2), 13.2, z0 + 2.5), "#2b2622", r=0.1)
        for i in range(16):
            b.bloc((1.2, 0.55, 0.12), (s * (larg / 2 + 0.8 + 2.9 * random(f"tx{s}{i}")), 0.6 + 16.5 * random(f"ty{s}{i}"), z0 + 2.5), choisir(["#c4a982", "#e3d0ad"], f"tc{s}{i}"), r=0.05, rug=0.95)
        B.buisson(b, (s * 7.6, 0, z0 + 4.2))
        B.arbre(b, (s * 15.5, 0, z0 + 7), 31 + s)
    b.bloc((larg + 0.4, 8.9, 4.0), (0, haut + 4.45, z0), "#d6bf98", r=0.12, rug=0.95)
    b.bloc((larg + 0.6, 0.6, 4.6), (0, haut + 9.1, z0), "#b99d74", r=0.1)
    B.panneau(d, texte or "VILLE IMPOSSIBLE", (6.8, 1.5), T(0, haut + 2.6, z0 + 2.12), fond="#2f4b63", couleur="#fff1cf", bord="#e0a93a")
    # la ville derrière la grille
    for i, x in enumerate((-15.5, -7.8, 0, 7.8, 15.5)):
        decors.maison(b, x, z0 - 21, 40 + i, False, 1, rotY=0)
    b.plan_sol((60, 26), (0, 0.0, z0 - 13), "#cdbb9c", 1.0)

    def herse(q):
        for i in range(8):
            x = -larg / 2 + larg * (i + 0.5) / 8
            q.bloc((0.26, haut + 1, 0.26), (x, (haut + 1) / 2 + 0.35, 0), "#33363f", r=0.06, rug=0.45, metal=0.5)
            q.maille(geo.cylindre(0.2, 0.0, 0.5, 8), (x, 0.24, 0), c="#33363f", rug=0.45, metal=0.5)
        for y in (1.4, 3.4, 5.4, 7.4, 9.4):
            q.bloc((larg + 0.1, 0.24, 0.32), (0, y, 0), "#41454f", r=0.06, rug=0.45, metal=0.5)
    ob = d.piece("grille", herse)

    def bouge(u, f):
        ob.matrix_world = geo.vers_blender(T(0, 8.2 * valeur(grille, u), z0 + 1.0))
    d.mobiles.append(bouge)
    return d


PORTES = ((0.0, 15.2), (-3.1, 7.6), (3.1, 7.6), (-3.1, 0.0), (3.1, 0.0))


def portes(scene, collection, claque=(2, 2, 2, 2, 2), **_):
    d = DecorAnime(scene, collection)
    b, col = d.b, d.col
    d.arbre_lumieres = False
    B.ciel(scene, "#4d9fea", "#d4ebfa", force_hemi=1.3)
    B.soleil(col, (-9, 17, 24), 2.4, "#fff0d6", 3.0)
    geo.regler_brouillard("#d4ebfa", 90, 300)
    B.sol(col, (60, 30), (0, 0, 14), B.texture_paves("#d8c9b2"), (16, 8))
    L, H, e = 4.3, 6.3, 7.6                                 # ouverture d'une porte, hauteur d'un étage
    fac = ("#e9c9a0", "#d98f6a", "#e9c9a0")
    coul = ("#1f7a5a", "#2c5aa0", "#a8322c", "#c0567f", "#d9822b")
    trous = {0: (-3.1, 3.1), 1: (-3.1, 3.1), 2: (0.0,)}
    for et, xs in trous.items():
        y0 = et * e
        bords = [-12.0] + [v for x in xs for v in (x - L / 2, x + L / 2)] + [12.0]
        for i in range(0, len(bords), 2):                   # pans de mur entre les ouvertures
            w = bords[i + 1] - bords[i]
            b.bloc((w, e, 0.8), ((bords[i] + bords[i + 1]) / 2, y0 + e / 2, -0.4), fac[et], r=0.02, rug=0.95)
        for x in xs:
            b.bloc((L, e - H, 0.8), (x, y0 + H + (e - H) / 2, -0.4), fac[et], r=0.02, rug=0.95)
        b.bloc((24, 0.34, 1.7), (0, y0 - 0.17, 0.25), "#f3e8d2", r=0.08)
    b.bloc((24, 0.7, 1.8), (0, 3 * e + 0.3, 0.1), "#f3e8d2", r=0.1)
    b.bloc((24, 3.0, 0.8), (0, 3 * e + 2.0, -0.6), "#a24b3a", r=0.1, rot=(-0.5, 0, 0))
    for s in (-1, 1):                                       # dernier étage : deux fenêtres fleuries autour de la porte
        decors.fenetre(b, (s * 4.5, 2 * e + 3.6, 0.05), "#2f6fb5", False, False)
        b.bloc((1.9, 0.45, 0.6), (s * 4.5, 2 * e + 2.3, 0.4), "#9b6a3f", r=0.06)
        for k in range(5):
            b.maille(geo.sphere(0.2, 12, 9), (s * 4.5 - 0.72 + 0.36 * k, 2 * e + 2.65 + 0.06 * (k % 2), 0.45), c=["#e8486a", "#f6c23a", "#ffffff"][k % 3], rug=0.9)
    battants = []
    for i, (x, y) in enumerate(PORTES):
        with b.groupe((x, y, 0)):
            for s in (-1, 1):
                b.bloc((0.34, H + 0.3, 0.35), (s * (L / 2 + 0.05), H / 2, 0.05), "#fff8ea", r=0.06)
            b.bloc((L + 0.7, 0.4, 0.4), (0, H + 0.1, 0.07), "#fff8ea", r=0.06)
            b.bloc((L, H, 0.2), (0, H / 2, -4.3), choisir(["#f0d9a8", "#d7e3ec", "#ecd0c4"], f"in{i}"), r=0.02)       # entrée
            b.bloc((L, 0.2, 4.0), (0, -0.09, -2.4), "#a7744a", r=0.02)
            for s in (-1, 1):
                b.bloc((0.2, H, 3.8), (s * (L / 2 + 0.1), H / 2, -2.6), "#e3cfae", r=0.02)
            b.bloc((L, 0.2, 3.8), (0, H + 0.1, -2.6), "#f6efe0", r=0.02)
            B.point(col, (x, y + 5.8, -0.9), 5.5, "#ffe3b4", rayon=0.4)
            b.bloc((2.2, 0.12, 1.0), (0, 0.05, 0.6), "#7a5a3a", r=0.04, rug=1.0)

        def battant(q, c=coul[i]):
            q.bloc((L - 0.06, H - 0.06, 0.2), (L / 2, H / 2, 0), c, r=0.05, rug=0.5)
            for yy, hh in ((1.7, 2.3), (4.6, 2.4)):
                for z in (-0.11, 0.11):
                    q.bloc((L - 1.2, hh, 0.06), (L / 2, yy, z), geo.assombrir(c, 0.82), r=0.05, rug=0.5)
            for z in (-0.2, 0.2):
                q.maille(geo.sphere(0.15, 14, 10), (L - 0.45, 3.0, z), c="#e8b923", rug=0.3, metal=0.6)
        battants.append((d.piece(f"battant-{i}", battant), x, y, claque[i]))

    def bouge(u, f):
        for ob, x, y, uc in battants:
            n = (u - uc) * d.duree                          # images depuis le claquement ; il se ferme en 5 images
            k = max(0.0, min(1.0, (n + 5) / 5))
            a = 1.95 * (1 - k * k)
            if n > 0:
                a = 0.05 * math.exp(-n / 3) * abs(math.sin(n * 1.3))      # petit rebond
            ob.matrix_world = geo.vers_blender(T(x - L / 2, y + 0.02, 0.05) @ R(0, -a, 0))
    d.mobiles.append(bouge)
    return d


# deux rangées seulement : tout tient au-dessus des sous-titres
SUSPECTS = (("KEVIN", -2.75, 9.6, -0.05), ("LA FACTRICE", 0.0, 9.75, 0.03), ("LE PROF", 2.75, 9.6, -0.04), ("LA FLEURISTE", -1.5, 5.95, 0.04), ("HUGO", 1.5, 5.85, -0.05))
CLES = ("kevin", "factrice", "prof", "fleuriste", "hugo")
TENUES = {
    "kevin": {"peau": "#eab892", "haut": "#1f9d57", "cheveux": "#3b2a1a", "coiffure": "courte"},
    "factrice": {"peau": "#8d5a3b", "haut": "#2c5aa0", "cheveux": "#1a1a1a", "coiffure": "longue"},
    "prof": {"peau": "#f0c9a8", "haut": "#c0392b", "cheveux": "#c9a15a", "coiffure": "courte"},
    "fleuriste": {"peau": "#d9a27c", "haut": "#3f7d4f", "cheveux": "#a0442b", "coiffure": "boucles"},
    "hugo": {"peau": "#f6d2b8", "haut": "#e74c3c", "cheveux": "#e2c27a", "coiffure": "boucles"},
}


def _polaroid(q, i):
    import decors_mur
    nom, cle = SUSPECTS[i][0], CLES[i]
    q.bloc((3.0, 3.55, 0.08), (0, 0, 0), "#fffdf6", r=0.03, rug=0.9)
    q.bloc((2.66, 2.55, 0.05), (0, 0.32, 0.035), ["#bfe0c4", "#cfd9f2", "#f6cdb8", "#f7dfe8", "#fbe6b0"][i], r=0.02, rug=0.95)
    decors_mur._portrait(q, (0, 0.86, 0.07), 0.98, TENUES[cle], "neutre", numero=1)
    p = (0, 0.72, 0.07)
    if cle == "factrice":
        q.bloc((1.24, 0.42, 0.95), (0, 1.31, 0.4), "#f2b632", r=0.12)
        q.bloc((1.0, 0.09, 0.4), (0, 1.13, 0.92), "#c98f1e", r=0.03)
    if cle == "prof":
        for s in (-1, 1):
            q.bloc((0.24, 0.1, 0.05), (s * 0.12, 0.76, 0.73), "#2a1c14", r=0.03, rot=(0, 0, -s * 0.2))
    if cle == "fleuriste":
        for s in (-1, 1):
            q.bloc((0.18, 0.3, 0.06), (s * 0.5, p[1] - 0.45, 0.46), "#e58fb0", r=0.03)
    w, h = 1100, 260

    def ecrit(skia, c):
        c.clear(skia.Color4f(*B._hex("#fffdf6"), 1))
        f = _police("PatrickHand-Regular", 230)
        l = f.measureText(nom)
        if l > w * 0.94:
            f = _police("PatrickHand-Regular", 230 * w * 0.94 / l)
        _centre(c, nom, w / 2, 195, f, _enc("#23283c"))
    carte(q.lot, q.m @ T(0, -1.36, 0.045), 2.75, 0.65, matiere_image(f"nom-{cle}", w, h, ecrit), 0.01, "#fffdf6")
    q.maille(geo.sphere(0.15, 16, 12), (0, 1.62, 0.16), c="#d8281e", rug=0.25)


def enquete(scene, collection, epingles=None, barres=None, vedettes=None, vide=False, jour="J-10", decroche=None, **_):
    """`decroche` : {"kevin": u} = portrait retiré à ce moment (0 = déjà), il reste la punaise et une trace claire.
    `barres` : {"prof": u} = croix rouge tracée à ce moment (0 = déjà là) ; `vedettes` : {"kevin": u, …} = le portrait grossit un instant ;
    `vide` : liège nu (sans portraits, ni fils, ni post-it) ; `jour` : post-it du compte à rebours."""
    d = DecorAnime(scene, collection)
    b, col = d.b, d.col
    B.piece(d, "#a98bc4", B.texture_parquet("#b98a5e"), (5, 7), plafond="#d8cfe2", hauteur=13)
    B.lumiere_interieur(scene, collection, d.fond, soleil_p=(-9, 13, 13))
    y0 = 6.4
    b.bloc((9.4, 11.9, 0.3), (0, y0, -6.85), "#8a5a34", r=0.1)
    b.bloc((8.7, 11.2, 0.2), (0, y0, -6.72), "#cfa26c", r=0.03, rug=1.0)
    for i in range(150):
        b.maille(geo.disque(0.05 + 0.06 * random(f"kr{i}"), 7), (8.4 * (random(f"kx{i}") - 0.5), y0 + 10.8 * (random(f"ky{i}") - 0.5), -6.612), c=choisir(["#b98852", "#dcb483", "#a87743"], f"kc{i}"), ombre=False)
    # post-it et plan de la ville
    for x, y, c, a, t in ((-3.55, 6.6, "#ffe066", 0.08, "?"), (3.6, 6.4, "#ff9fb2", -0.1, jour), (-2.2, 2.6, "#9fe0c0", 0.06, "QUI ?"), (2.3, 2.3, "#ffe066", -0.05, "NUMÉRO 1")) if not vide else ():
        B.panneau(d, t, (1.35, 1.0), T(x, y, -6.55) @ R(0, 0, a), fond=c, couleur="#23283c", epaisseur=0.03)
    # fils rouges : de portrait en portrait, tendus sur le liège
    pts = [(x, y + 1.4) for _, x, y, _ in SUSPECTS]
    fils = []
    for i, j in ((0, 1), (1, 2), (0, 3), (1, 3), (1, 4), (2, 4), (3, 4)):
        (x0, ya), (x1, yb) = pts[i], pts[j]
        fils.append((i, j, d.piece(f"fil-{i}{j}", lambda q, x0=x0, x1=x1, ya=ya, yb=yb: q.maille(geo.cylindre(0.035, 0.035, math.hypot(x1 - x0, yb - ya), 8), ((x0 + x1) / 2, (ya + yb) / 2, -6.56),
                                                                                (0, 0, math.atan2(yb - ya, x1 - x0) - math.pi / 2), "#d8281e", 0.7))))
    for s in (-1, 1):
        B.etagere(b, (s * 7.6, 0, -6.4), 80 + s, l=3)
    B.plante(b, (-5.6, 0, -5.4))
    if vide:
        for *_x, ob in fils:
            ob.hide_render = True
        return d
    croix = []
    for cle, uc in (barres or {}).items():                  # deux traits de feutre, l'un après l'autre
        i = CLES.index(cle)
        for k, s in enumerate((-1, 1)):
            croix.append((i, uc + 0.12 * k, s, d.piece(f"croix-{i}{k}", lambda q: q.bloc((0.3, 4.1, 0.05), (0, -2.05, 0), "#e0261c", r=0.024, rug=0.5))))
    for cle in decroche or {}:
        _, x, y, a = SUSPECTS[CLES.index(cle)]
        with b.groupe((x, y, -6.6), (0, 0, a), 0.86):
            b.bloc((3.0, 3.55, 0.012), (0, 0, 0), "#e6c493", r=0.004, rug=1.0, ombre=False)
            b.maille(geo.sphere(0.15, 16, 12), (0, 1.62, 0.12), c="#d8281e", rug=0.25)
    obs = [d.piece(f"portrait-{i}", lambda q, i=i: _polaroid(q, i)) for i in range(5)]

    def bouge(u, f):
        for i, j, ob in fils:                               # un fil est tendu une fois ses deux photos épinglées
            ob.hide_render = epingles is not None and u < max(epingles[i], epingles[j]) + 0.015
        for i, ob in enumerate(obs):
            _, x, y, a = SUSPECTS[i]
            n = 99 if epingles is None else (u - epingles[i]) * d.duree       # la photo arrive de l'avant et se plaque en 6 images
            k = max(0.0, min(1.0, (n + 6) / 6))
            ob.hide_render = k <= 0 or u >= (decroche or {}).get(CLES[i], 9)
            v = (vedettes or {}).get(CLES[i])
            z = math.exp(-(((u - v - 0.05) / 0.055) ** 2)) if v is not None else 0
            e = 0.86 + 0.13 * z + 0.9 * (1 - k) ** 2 + (0.06 * math.exp(-n / 3) * math.cos(n) if n > 0 else 0)
            ob.matrix_world = geo.vers_blender(T(x, y, -6.5 + 0.25 * z + 3.0 * (1 - k)) @ R(0, 0, a + 0.5 * (1 - k)) @ S(e))
        for i, uc, s, ob in croix:
            _, x, y, a = SUSPECTS[i]
            k = 1.0 if uc <= 0 else max(0.0, min(1.0, (u - uc) / 0.09))
            ob.hide_render = k <= 0
            ob.matrix_world = geo.vers_blender(T(x, y, -5.52 + 0.01 * s) @ R(0, 0, a) @ T(s * 1.12, 1.35, 0) @ R(0, 0, -s * 0.72) @ S(0.86, 0.86 * max(k, 0.01), 0.86))
    d.mobiles.append(bouge)
    return d
