"""
Série « Passant », épisode 1 : la chambre du joueur, la nuit (plans 9 à 16). Chambre bleue et sombre, jeu doré et lumineux.

Repères : l'écran est au centre du mur du fond, ECRAN = (0, 5,3, -5,3), 6,4 x 3,6, face à +z. Le héros est assis en (0, 0, -1,9), rotationY 180 (dos à la pièce).
  Bureau de z = -5,4 à -3,1, plateau à y = 2. Lit à gauche, fenêtre et étagère à droite, porte au fond de la pièce (z = +9).
Caméra de face : derrière l'écran, vers z = -4,3, on voit la pièce derrière lui.

Réglages (`reglagesDecor`) :
  ecran   : "village", "coup-de-pied", "ennui", "poule" (images du jeu : blender/images/passant/<nom>.jpg, faites par controle/passant/images_ecran.py),
            "menu" (trois lignes), "option" (la quatrième ligne s'allume), "seule" (« Entrer pour de vrai » seule), "blanc" (aspiration)
  chaise  : angle de la chaise en degrés (180 = face à l'écran), nombre ou {"de", "a", "u"} ; "recul" et "decale" : décalage en z et en x
  casque  : "pendu" = le casque se balance au bout de son fil, au bord du bureau
  aspire  : True = crayons, feuilles et gobelet volent vers l'écran, rayons de lumière
  lampe   : [x, y, z, intensité, couleur] ou liste (appoint)
"""
import math
from pathlib import Path

import bpy
import numpy as np

import geo
from geo import T, R, S
from hasard import random
import briques as B
import decors
import decors_salles as DS
import decors_village as V
from decors_numero2 import valeur

ECRAN, LE, HE = (0.0, 5.3, -5.3), 6.4, 3.6
IMAGES = Path(__file__).resolve().parent / "images" / "passant"


# ---------------- image de l'écran ----------------
def _skia_image(nom, flou=0, sombre=1.0):
    from PIL import Image, ImageFilter
    f = IMAGES / f"{nom}.jpg"
    im = Image.open(f).convert("RGB").resize((1920, 1080)) if f.exists() else Image.new("RGB", (1920, 1080), "#d8a860")
    if flou:
        im = im.filter(ImageFilter.GaussianBlur(flou))
    return np.asarray(im).astype(np.float32) * sombre


def image_ecran(quoi):
    """Image affichée (1920 x 1080). Le menu tient dans la colonne centrale : lisible en gros plan vertical."""
    import skia
    if quoi == "blanc":
        y, x = np.mgrid[0:1080, 0:1920]
        d = np.hypot((x - 960) / 960, (y - 540) / 540)[..., None]
        return np.clip(np.array([[[1.0, 0.98, 0.9]]]) - np.array([[[0.0, 0.12, 0.42]]]) * np.clip(d - 0.35, 0, 1), 0, 1)
    if quoi not in ("menu", "option", "seule"):
        return _skia_image(quoi) / 255
    base = _skia_image("village", 14, 0.34 if quoi != "seule" else 0.1)
    rgba = np.dstack([np.clip(base, 0, 255), np.full((1080, 1920), 255)]).astype(np.uint8)
    surf = skia.Surface(1920, 1080)
    c = surf.getCanvas()
    c.drawImage(skia.Image.fromarray(np.ascontiguousarray(rgba), colorType=skia.kRGBA_8888_ColorType), 0, 0)
    enc = lambda h, a=1.0, **k: skia.Paint(AntiAlias=True, Color=skia.Color4f(*B._hex(h), a), **k)
    pol = lambda t: skia.Font(skia.Typeface.MakeFromFile(str(B.POLICES / "Poppins-Black.ttf")), t)

    def ligne(t, y, taille, coul, l=0, h=0, fond=None, bord=None, lueur=0):
        if fond:
            q = skia.Rect.MakeXYWH(960 - l / 2, y - h / 2, l, h)
            if lueur:
                c.drawRoundRect(q, 26, 26, skia.Paint(AntiAlias=True, Color=skia.Color4f(*B._hex("#ffc83a"), 0.9), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, lueur)))
            c.drawRoundRect(q, 26, 26, enc(fond, 0.95))
            c.drawRoundRect(q, 26, 26, enc(bord, 1, Style=skia.Paint.kStroke_Style, StrokeWidth=8))
        f = pol(taille)
        lignes = t.split("\n")
        for i, s in enumerate(lignes):
            c.drawString(s, 960 - f.measureText(s) / 2, y + taille * 0.36 + (i - (len(lignes) - 1) / 2) * taille * 1.08, f, enc(coul))
    if quoi == "seule":
        ligne("ENTRER\nPOUR\nDE VRAI", 540, 176, "#4a2a08", 860, 690, "#ffd24d", "#fff6d8", 70)
    else:
        eteint = quoi == "option"
        for i, t in enumerate(("JOUER", "OPTIONS", "QUITTER")):
            ligne(t, (150 if eteint else 250) + i * (180 if eteint else 250), 104, "#ffffff" if not eteint else "#b9b3a6", 760, 150 if eteint else 180, "#3a2a1c", "#a5814a" if not eteint else "#6b5636")
        if eteint:
            ligne("ENTRER\nPOUR DE VRAI", 838, 118, "#4a2a08", 1010, 330, "#ffd24d", "#fff6d8", 60)
    a = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].astype(float) / 255
    return a


def _lueur(col, taille, m, puissance, couleur):
    """Lampe rectangulaire tournée vers +z du repère m."""
    l = bpy.data.lights.new("ecran", "AREA")
    l.shape, l.size, l.size_y = "RECTANGLE", taille[0], taille[1]
    l.energy, l.color = puissance, geo.lineaire(couleur)
    ob = bpy.data.objects.new("ecran", l)
    col.objects.link(ob)
    ob.matrix_world = geo.vers_blender(m) @ geo.R(math.pi / 2, 0, 0)          # -z de Blender (sens de la lampe) amené sur +z de three
    ob.visible_camera = False
    return ob


def _affiche(b, d, p, motif, rot=0.0, t=(2.5, 3.4), a=0.0):
    """Affiches de jeu inventées : épée, tour, dragon stylisé."""
    fond, c = {"epee": ("#2b3f78", "#ffd24d"), "tour": ("#7a3350", "#ffb36b"), "lune": ("#1f6a6e", "#d8f3e6")}[motif]
    with b.groupe(p, (0, rot, a)):
        b.bloc((t[0], t[1], 0.05), (0, 0, 0), fond, r=0.02, rug=0.9)
        if motif == "epee":
            b.maille(geo.octaedre(1.0), (0, 0.15, 0.0), c=geo.assombrir(fond, 1.5), echelle=(1, 1, 0.05))
            V.epee(b.lot, b.m @ T(0, 0.15, 0.06) @ S(0.95, 0.95, 0.4))
        elif motif == "tour":
            b.maille(geo.disque(0.8, 28), (0.1, 0.4, 0.04), c=c, rug=0.9)
            for x, h in ((-0.6, 1.4), (0, 2.1), (0.6, 1.2)):
                b.bloc((0.5, h, 0.05), (x, -t[1] / 2 + 0.2 + h / 2, 0.07), "#2a1826", r=0.02)
                b.maille(geo.cylindre(0.0, 0.36, 0.5, 4), (x, -t[1] / 2 + 0.42 + h, 0.07), (0, math.pi / 4, 0), "#2a1826", echelle=(1, 1, 0.1))
        else:
            b.maille(geo.disque(0.75, 32), (0, 0.35, 0.04), c=c, rug=0.9)
            for i in range(5):
                b.maille(geo.cylindre(0.0, 0.45, 1.2 + 0.4 * (i % 2), 4), (-0.9 + i * 0.45, -0.95, 0.07), (0, math.pi / 4, 0), "#0f3b40", echelle=(1, 1, 0.1))


def chambre_joueur(scene, collection, ecran="village", chaise=180, recul=0.0, decale=0.0, casque=None, aspire=False, lampe=None, texte=None, **_):
    d = decors.Decor(scene, collection, True)
    b, col, murs = d.b, d.col, d.b_murs
    d.arbre_lumieres = False
    B.ciel(scene, "#0a1030", "#0a1030", sol_hemi="#2a2f5a", ciel_hemi="#6f86d8", force_hemi=0.8)
    bleu, bleu2 = "#5a70b8", "#4a5ea6"
    # --- pièce fermée : 12,4 x 16, plafond à 9,4
    X, Z0, Z1, H = 6.4, -5.7, 10.2, 9.4
    B.sol(col, (2 * X, Z1 - Z0), (0, 0, (Z0 + Z1) / 2), B.texture_parquet("#8d6a52"), (4, 5))
    for p, rot, l in (((0, 0, Z0), 0, 2 * X), ((0, 0, Z1), math.pi, 2 * X), ((-X, 0, (Z0 + Z1) / 2), math.pi / 2, Z1 - Z0), ((X, 0, (Z0 + Z1) / 2), -math.pi / 2, Z1 - Z0)):
        with murs.groupe(p, (0, rot, 0)):
            murs.maille(geo.plan(l, H), (0, H / 2, 0), c=bleu, rug=0.95)
            murs.maille(geo.plan(l, 2.6), (0, 1.3, 0.01), c=bleu2, rug=0.95)
            murs.bloc((l, 0.14, 0.12), (0, 2.6, 0.05), "#6f83c4", r=0.03)
            murs.bloc((l, 0.36, 0.12), (0, 0.18, 0.05), "#e4e8f4", r=0.03)
    murs.maille(geo.plan(2 * X, Z1 - Z0), (0, H, (Z0 + Z1) / 2), (math.pi / 2, 0, 0), c="#5a6cae", rug=1.0)
    geo.regler_brouillard("#0a1030", 200, 400)
    # --- bureau
    with b.groupe((0, 0, -4.25)):
        b.bloc((9.2, 0.22, 2.4), (0, 1.9, 0), "#d9a066", r=0.07, rug=0.6)
        for s in (-1, 1):
            b.bloc((1.5, 1.8, 2.1), (s * 3.6, 0.9, 0), "#c08a54", r=0.06)
            for y in (0.4, 0.95, 1.5):
                b.bloc((1.3, 0.46, 0.08), (s * 3.6, y, 1.07), "#d9a066", r=0.04)
                b.bloc((0.4, 0.08, 0.1), (s * 3.6, y, 1.13), "#3a3d45", r=0.03)
        b.bloc((5.0, 0.04, 1.5), (0.2, 2.03, 0.35), "#27305c", r=0.02)                    # tapis
        b.bloc((2.5, 0.12, 0.8), (-0.35, 2.1, 0.45), "#1d2030", r=0.04)                   # clavier
        for i in range(4):
            for j in range(11):
                c = ["#ff6ab0", "#8a7bff", "#4ac8ff", "#58f0c0"][(i + j // 3) % 4]
                b.bloc((0.18, 0.08, 0.15), (-1.45 + j * 0.22, 2.18, 0.18 + i * 0.18), "#343a55", r=0.03, emissif=c if (i + j) % 3 == 0 else None)
        b.bloc((0.4, 0.2, 0.6), (1.5, 2.13, 0.5), "#eef1f8", r=0.09, rug=0.4)             # souris
        b.bloc((0.06, 0.06, 0.16), (1.5, 2.23, 0.36), "#ff6ab0", r=0.02, emissif="#ff6ab0")
        for s in (-1, 1):                                                                 # enceintes
            b.bloc((0.8, 1.35, 0.8), (s * 3.75, 2.7, -0.5), "#1d2030", r=0.08)
            for y, r in ((2.45, 0.27), (3.0, 0.15)):
                b.maille(geo.disque(r, 20), (s * 3.75, y, -0.09), c="#6f83c4", rug=0.5)
        if not aspire:
            b.maille(geo.cylindre(0.3, 0.26, 0.7, 16), (2.7, 2.36, 0.1), c="#e8504a", rug=0.6)      # pot à crayons
            for i in range(5):
                V.objet(b.lot, "crayon", ["#ffcf3f", "#4ac8ff", "#8fd14f", "#ff8fb0", "#ffffff"][i], b.m @ T(2.7 + 0.13 * math.cos(i * 1.3), 2.95, 0.1 + 0.13 * math.sin(i * 1.3)) @ R(0.12 * math.sin(i), 0, 0.14 * math.cos(i * 1.3)) @ S(0.8))
            b.maille(geo.cylindre(0.28, 0.23, 0.75, 16), (-2.65, 2.38, 0.4), c="#4ac8ff", rug=0.4)       # canettes, part de pizza
            b.maille(geo.cylindre(0.28, 0.23, 0.75, 16), (-3.1, 2.38, 0.05), c="#ff6ab0", rug=0.4)
    # --- écran (bras au mur)
    x, y, z = ECRAN
    b.bloc((0.8, 0.8, 0.3), (x, y, z - 0.3), "#1d2030", r=0.06)
    b.bloc((LE + 0.36, HE + 0.36, 0.2), (x, y, z - 0.12), "#15172a", r=0.09, rug=0.4)
    nom = f"ecran-{ecran}"
    ob = B._objet_plan(col, "ecran", LE, HE, T(x, y, z + 0.0), uv=True)
    ob.data.materials.append(B._matiere_image(nom, B.image_bpy(nom, image_ecran(ecran)), 0.4, emissive=True))
    chaud = {"menu": "#ffd9a0", "option": "#ffd68a", "seule": "#ffcf6a", "blanc": "#fff6dc"}.get(ecran, "#ffe0ae")
    _lueur(col, (LE, HE), T(x, y, z + 0.06), 900 if ecran == "blanc" else 620, chaud)
    # --- bandeaux lumineux derrière le bureau et au plafond
    for (t, p, c) in (((9.0, 0.12, 0.12), (0, 7.75, -5.55), "#a06bff"), ((9.0, 0.1, 0.1), (0, 1.7, -5.5), "#4ac8ff")):
        b.bloc(t, p, c, r=0.04, emissif=c)
    B.point(col, (0, 7.4, -4.9), 7, "#a06bff", rayon=0.5)
    # --- murs du fond : étagères et affiches
    _affiche(b, d, (-5.0, 5.7, -5.64), "epee", t=(2.0, 2.9), a=0.03)
    _affiche(b, d, (5.0, 5.9, -5.64), "tour", t=(2.0, 2.9), a=-0.03)
    # --- chaise de joueur (pivote)
    lot = geo.Lot("chaise")
    q = B.Briques(lot)
    q.bloc((1.9, 0.34, 1.8), (0, 0.55, 0), "#2a2d44", r=0.13)
    for s in (-1, 1):
        q.bloc((0.32, 0.42, 1.7), (s * 0.95, 0.68, 0), "#e8504a", r=0.12)
    q.bloc((1.7, 2.4, 0.34), (0, 1.75, -0.95), "#2a2d44", r=0.15, rot=(-0.1, 0, 0))
    for s in (-1, 1):
        q.bloc((0.26, 2.2, 0.44), (s * 0.85, 1.75, -0.94), "#e8504a", r=0.1, rot=(-0.1, 0, 0))
    q.maille(geo.cylindre(0.14, 0.14, 0.5, 12), (0, 0.25, 0), c="#8d95a8", rug=0.3, metal=0.5)
    for i in range(5):
        with q.groupe((0, 0.1, 0), (0, i * 2 * math.pi / 5, 0)):
            q.bloc((0.18, 0.12, 1.2), (0, 0.04, 0.6), "#1d2030", r=0.04)
            q.maille(geo.sphere(0.12, 10, 8), (0, 0, 1.15), c="#1d2030")
    siege = lot.objet(col)
    # --- reste de la chambre
    DS.lit(b, (-4.4, 0, 6.4), 0.0, "#e8504a")
    with b.groupe((-4.4, 0, 6.4)):
        for i in range(3):
            b.bloc((3.34, 0.37, 0.4), (0, 1.5, -0.4 + i * 1.3), "#ffd24d", r=0.14)
    B.etagere(b, (5.9, 0, 5.8), 77, rot=(0, -math.pi / 2, 0), l=4)
    with b.groupe((5.75, 4.05, 5.8), (0, -math.pi / 2, 0)):                               # sa collection : tour, épée, trophée
        for i, xx in enumerate((-1.4, 0.0, 1.35)):
            b.bloc((0.9, 0.16, 0.8), (xx, 0.08, 0), "#5b3a22", r=0.04)
            if i == 0:
                b.maille(geo.cylindre(0.3, 0.34, 1.0, 10), (xx, 0.65, 0), c=V.PIERRES[2], rug=0.9)
                b.maille(geo.cylindre(0.0, 0.42, 0.6, 10), (xx, 1.45, 0), c="#4f6fa3", rug=0.8)
            elif i == 1:
                V.epee(b.lot, b.m @ T(xx, 1.3, 0) @ S(0.85))
            else:
                b.maille(geo.cylindre(0.4, 0.2, 0.7, 14), (xx, 0.8, 0), c="#ffc83a", rug=0.3, metal=0.5)
                b.bloc((0.2, 0.4, 0.2), (xx, 0.32, 0), "#e2a41c", r=0.04, metal=0.4)
    B.fenetre_mur(b, (0.9, 5.4, Z1 - 0.12), (0, math.pi, 0), (3.6, 3.6), nuit=True)
    with b.groupe((0.9, 5.4, Z1 - 0.12), (0, math.pi, 0)):
        b.maille(geo.disque(0.55, 28), (0.95, 0.85, 0.125), mat=B.matiere_plate("#fff3cf"), ombre=False)
        for i in range(12):
            b.maille(geo.disque(0.045, 8), (3.2 * (random(f"ex{i}") - 0.5), 3.2 * (random(f"ey{i}") - 0.5), 0.122), mat=B.matiere_plate("#ffffff"), ombre=False)
        for s in (-1, 1):
            for i in range(4):
                b.bloc((0.34, 4.6, 0.3), (s * (2.15 + i * 0.3), -0.1, 0.35 + 0.08 * (i % 2)), "#7a5ac8" if i % 2 else "#6b4cb8", r=0.13, rug=0.95)
        b.bloc((6.6, 0.14, 0.14), (0, 2.35, 0.4), "#d9a93a", r=0.05, metal=0.4)
    _lueur(col, (3.2, 3.2), T(0.9, 5.4, Z1 - 0.7) @ R(0, math.pi, 0), 160, "#8fb0ff")
    _affiche(b, d, (-4.6, 6.2, Z1 - 0.06), "lune", math.pi, (2.4, 3.2), 0.04)
    b.maille(geo.disque(2.6, 40), (0.4, 0.02, 2.6), (-math.pi / 2, 0, 0), "#5a49a8", 1.0, ombre=False)
    b.maille(geo.anneau(2.2, 2.4, 40), (0.4, 0.03, 2.6), (-math.pi / 2, 0, 0), "#ffd24d", 1.0, ombre=False)
    for (px, pz, c, r) in ((3.3, 1.7, "#4ac8ff", 0.7), (-2.6, 1.4, "#ff8fb0", -0.4)):       # vêtements par terre
        b.bloc((1.5, 0.22, 1.2), (px, 0.11, pz), c, r=0.1, rot=(0, r, 0), rug=1.0)
        b.bloc((0.8, 0.2, 0.5), (px + 0.7, 0.14, pz + 0.5), geo.assombrir(c, 0.85), r=0.09, rot=(0, r + 0.6, 0.1), rug=1.0)
    B.point(col, (-3.2, 7.6, 1.2), 40, "#c3ccff", rayon=1.2)
    B.point(col, (3.6, 7.4, 6.8), 34, "#c3ccff", rayon=1.2)                                  # nuit bleue dans le dos
    for a in ([lampe] if lampe and not isinstance(lampe[0], (list, tuple)) else lampe or []):
        B.point(col, tuple(a[:3]), a[3], a[4] if len(a) > 4 else "#ffe3b8", rayon=0.6)
    if aspire:
        c5 = ["#ffcf3f", "#4ac8ff", "#8fd14f", "#ff8fb0", "#ffffff", "#ff7a4a"]
        for i in range(13):
            a, r, zz = i * 2.4, 1.2 + 1.5 * random(f"ar{i}"), -4.6 + 3.4 * random(f"az{i}")
            m = T(x + r * math.cos(a), y - 0.2 + 0.8 * r * math.sin(a), zz) @ R(-math.pi / 2 + 0.4 * (random(f"aa{i}") - 0.5), 0, 0.5 * (random(f"ab{i}") - 0.5))
            if i not in (4, 9):
                V.objet(b.lot, "crayon", c5[i % 6], m @ S(0.95))
            else:
                b.lot.ajouter(geo.bloc_arrondi((0.9, 1.15, 0.03), 0.012, 2), m @ R(1.1, 0.5, i), geo.matiere("#f6f1e4", 0.95))
    pendu = None
    if casque == "pendu":
        l2 = geo.Lot("casque")
        V.objet(l2, "casque-pendu", None, T())
        pendu = l2.objet(col)
    base = d.poser

    def poser(f):
        base(f)
        u = f / max(1, getattr(d, "duree", 1))
        siege.matrix_world = geo.vers_blender(T(decale, 0, -1.9 + recul) @ R(0, math.radians(valeur(chaise, u)), 0))
        if pendu:
            pendu.matrix_world = geo.vers_blender(T(1.7, 2.02, -2.62) @ R(0, 0.1, 0.3 * math.sin(f * 0.13 + 1.1)) @ S(0.85))
    d.poser = poser
    return d
