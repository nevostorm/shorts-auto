"""
Série « Le numéro 2 », épisode 3 « L'échelle » : décor et objets propres à cet épisode (le reste : decors_numero2.py et _ep2.py).

Décor : piece-vide-nuit : la chambre nue de la mère, il y a seize ans (matelas en x = -4,6, seau, ampoule, fenêtre).
Objets :
  acte-pouce   : acte de naissance de Kevin, son pouce cache la ligne « Mère » (JAMAIS dit dans l'épisode 3, expliqué à l'épisode 8) ; acte-main : le même, tenu à deux mains.
  demi-photo   : moitié gauche de la photo (blender/images/photo-bebe.png) : la mère jeune, le bébé et son 1, visage déchiré ; demi-verso : le dos, écriture penchée ;
                 -main : tenus à deux mains. L'autre moitié (le visage) : `_demi` avec le bord opposé, à faire plus tard.
  bebe-bras    : bébé couché dans la veste trop grande (sert à fabriquer la photo). couffin : panier, le visage reste caché par la capote ; le 1 brille sous la laine.
  papier-secret : l'engagement signé ; metre : mètre ruban tendu, 4 unités ; lit-haut : lit sur pieds (valises dessous) ; etiquette-lui / etiquette-moi ;
  polaroid-kevin(-main) : sa photo décrochée ; bol-vide ; entree : couloir derrière la porte `seuil`.
Réglages ajoutés ailleurs : mur `echelle: {"penche": …}` (decors_mur.py : `"sur": "echelle"` porte un personnage), cantine `attables`, enquete `decroche`.
"""
import math
from pathlib import Path

import numpy as np

import geo
from geo import T, R, S
from hasard import random
import briques as B
import decors
import decors_numero2 as N
import decors_numero2_ep2 as N2
import numeros

PEAU_KEVIN = "#eab892"
ENCRE = "#27357a"
PHOTO = Path(__file__).resolve().parent / "images" / "photo-bebe.png"


# ---------------- papiers ----------------
def _tampon(skia, c, x, y, r, a=-14):
    rouge = "#c8281e"
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.drawCircle(0, 0, r, N._trait(rouge, r * 0.07))
    c.drawCircle(0, 0, r * 0.86, N._trait(rouge, r * 0.03))
    f = N._police("Poppins-Black", r * 0.36)
    N._centre(c, "MAIRIE", 0, -r * 0.34, f, N._enc(rouge))
    c.drawRect(skia.Rect.MakeXYWH(-r * 1.12, -r * 0.23, r * 2.24, r * 0.5), N._enc("#fbf3dc"))
    c.drawRect(skia.Rect.MakeXYWH(-r * 1.12, -r * 0.23, r * 2.24, r * 0.5), N._trait(rouge, r * 0.06))
    N._centre(c, "OFFICIEL", 0, r * 0.155, N._police("Poppins-Black", r * 0.42), N._enc(rouge))
    N._centre(c, "N° 1", 0, r * 0.66, f, N._enc(rouge))
    c.restore()


def _signature(skia, c, x, y, e, encre=ENCRE):
    q = skia.Path()
    q.moveTo(x, y)
    q.cubicTo(x + 60 * e, y - 150 * e, x + 110 * e, y - 120 * e, x + 60 * e, y + 20 * e)
    q.cubicTo(x + 120 * e, y - 90 * e, x + 160 * e, y - 60 * e, x + 160 * e, y)
    q.cubicTo(x + 200 * e, y - 80 * e, x + 230 * e, y - 50 * e, x + 235 * e, y - 5 * e)
    q.cubicTo(x + 300 * e, y - 70 * e, x + 320 * e, y + 10 * e, x + 420 * e, y - 50 * e)
    c.drawPath(q, N._trait(encre, 11 * e))
    c.drawLine(x - 10 * e, y + 42 * e, x + 400 * e, y + 18 * e, N._trait(encre, 8 * e))


def _acte(skia, c):
    w, h = 1200, 1600
    c.clear(skia.Color4f(*B._hex("#fbf3dc"), 1))
    c.drawRect(skia.Rect.MakeXYWH(38, 38, w - 76, h - 76), N._trait("#2f4b63", 12))
    c.drawRect(skia.Rect.MakeXYWH(62, 62, w - 124, h - 124), N._trait("#c98a2e", 5))
    N._centre(c, "VILLE IMPOSSIBLE", w / 2, 170, N._police("Poppins-Bold", 62), N._enc("#c98a2e"))
    N._centre(c, "ACTE DE", w / 2, 310, N._police("Poppins-Black", 130), N._enc("#2f4b63"))
    N._centre(c, "NAISSANCE", w / 2, 440, N._police("Poppins-Black", 150), N._enc("#2f4b63"))
    for i, (lab, val) in enumerate((("Prénom", "Kevin"), ("Rang", "premier enfant"), ("Père", "M. le Maire"), ("Mère", ""))):
        y = 610 + i * 165
        c.drawString(f"{lab} :", 115, y, N._police("Poppins-Bold", 78), N._enc("#2f4b63"))
        x = 520 if i < 3 else 400
        for k in range(int((w - 110 - x) / 26)):
            c.drawCircle(x + k * 26, y + 18, 4, N._enc("#a99a78"))
        c.drawString(val, 510, y, N._police("PatrickHand-Regular", 118 if i != 1 else 100), N._enc("#23283c"))
    _signature(skia, c, 130, 1410, 1.05)
    _tampon(skia, c, 860, 1350, 168)


def _secret(skia, c):
    w, h = 1200, 1400
    c.clear(skia.Color4f(*B._hex("#fffaf0"), 1))
    N._centre(c, "ENGAGEMENT", w / 2, 210, N._police("Poppins-Black", 142), N._enc("#2f4b63"))
    c.drawRect(skia.Rect.MakeXYWH(120, 260, w - 240, 10), N._enc("#c98a2e"))
    f = N._police("PatrickHand-Regular", 142)
    for i, t in enumerate(("Je ne dirai jamais", "le nom de mon fils.", "Sinon, il perd tout.")):
        N._centre(c, t, w / 2, 450 + i * 190, f, N._enc("#23283c" if i < 2 else "#c8281e"))
    c.drawString("Signé :", 130, 1130, N._police("Poppins-Bold", 74), N._enc("#2f4b63"))
    q = skia.Path()                                         # signature de la mère, ronde et tremblée (PAS celle de l'acte de Kevin)
    q.moveTo(470, 1170)
    for k in range(5):
        q.cubicTo(480 + 95 * k, 1010 + 14 * (k % 2), 575 + 95 * k, 1030, 535 + 95 * k, 1165 - 9 * (k % 2))
    q.cubicTo(980, 1100, 1010, 1180, 1050, 1130)
    c.drawPath(q, N._trait(ENCRE, 13))


def _etiquette(t):
    def d(skia, c):
        c.clear(skia.Color4f(*B._hex("#fff6dc"), 1))
        c.drawRect(skia.Rect.MakeXYWH(14, 14, 572, 272), N._trait("#c98a2e", 10))
        N._centre(c, t, 300, 212, N._police("PatrickHand-Regular", 210), N._enc("#23283c"))
    return d


# ---------------- la demi-photo ----------------
LP, HP = 2.4, 3.5                                           # moitié : largeur moyenne et hauteur
FRAC = 0.53                                                 # part de la photo entière gardée


def _image_photo():
    if "photo-bebe" not in B._images:
        from PIL import Image
        B._images["photo-bebe"] = B.image_bpy("photo-bebe", np.asarray(Image.open(PHOTO).convert("RGB"), float) / 255)
    return B._images["photo-bebe"]


def _bord(n, cle="dp", amp=0.07):
    """Bord déchiré : écart en x à chaque hauteur, de bas en haut."""
    return [amp * (2 * random(f"{cle}{i}") - 1) + 0.05 * math.sin(i * 0.55) for i in range(n + 1)]


def _bande(lot, m, x0, xs, y0, y1, z, mat, uv=None, miroir=1):
    """Surface entre le bord droit x0 et le bord déchiré xs (de bas en haut) ; normale +z."""
    n = len(xs) - 1
    V, F = [], []
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n
        V += [(miroir * x0, y, z), (miroir * xs[i], y, z)]
    for i in range(n):
        a, b, c, d = 2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2
        F.append([a, b, c, d] if miroir > 0 else [d, c, b, a])
    f = None if uv is None else (lambda nl, Vf: (mat, [uv(v[0], v[1]) for v in Vf]))
    lot.ajouter((np.array(V, float), np.array([[0, 0, 1.0]] * len(V)), F), m, mat, None, f)


def _ecrit_verso(skia, c):
    c.clear(skia.Color4f(*B._hex("#f7efdc"), 1))
    for i in range(40):                                     # papier photo vieilli
        c.drawCircle(1080 * random(f"va{i}"), 1400 * random(f"vb{i}"), 10 + 60 * random(f"vc{i}"), N._enc("#ecdfc0", 0.35))
    f = 1.0
    N2._penche(skia, c, ("Le reste est", "à la mairie."), 175, 420, 186 * f, 235, False)
    N2._penche(skia, c, ("Viens", "la nuit."), 250, 960, 232 * f, 250, False)


def _demi(lot, m, verso=False):
    n = 34
    g, h2 = -LP / 2, HP / 2
    bord = _bord(n)
    droite = [LP / 2 + e for e in bord]
    s = -1 if verso else 1
    papier = geo.matiere("#fffdf6", 0.95)
    _bande(lot, m, g, [x + 0.05 + 0.05 * random(f"pf{i}") for i, x in enumerate(droite)], -h2, h2, 0.0, papier, miroir=s)      # fibre blanche de la déchirure
    if not verso:
        _bande(lot, m @ R(0, math.pi, 0), g, droite, -h2, h2, 0.03, papier, miroir=-s)
    if verso:
        mat = N.matiere_image("demi-verso", 1080, 1400, _ecrit_verso)
        _bande(lot, m, g, droite, -h2, h2, 0.012, mat, lambda x, y: ((x + LP / 2 + 0.12) / (LP + 0.24), (y + h2) / HP), miroir=-1)
        return
    if ("numero2", "photo-bebe") not in B._speciales:
        B._speciales[("numero2", "photo-bebe")] = B._matiere_image("photo-bebe", _image_photo(), 0.55)
    mat, e = B._speciales[("numero2", "photo-bebe")], 0.16   # marge blanche du tirage
    _bande(lot, m, g + e, droite, -h2 + e, h2 - e, 0.012, mat, lambda x, y: ((x - g - e) / (LP - e) * FRAC, (y + h2 - e) / (HP - 2 * e)))


# ---------------- objets ----------------
def _tricot(b, t, p, n=6):
    """Bloc de laine à côtes, comme la veste."""
    b.bloc(t, p, N.LAINE, r=0.12, rug=1.0)
    for i in range(n):
        x = p[0] - t[0] / 2 + t[0] * (i + 0.5) / n
        b.bloc((t[0] / n * 0.55, t[1] + 0.04, t[2] + 0.04), (x, p[1], p[2]), "#dc9f42" if i % 2 else geo.assombrir(N.LAINE, 0.86), r=0.03, rug=1.0)


def _acte_pouce(b, lot, base):
    N.carte(lot, base, 3.0, 4.0, N.matiere_image("acte-kevin", 1200, 1600, _acte), 0.03, "#fbf3dc")
    y = 2.0 - 4.0 * (610 + 3 * 165 - 26) / 1600             # hauteur de la ligne « Mère »
    peau, omb = PEAU_KEVIN, geo.assombrir(PEAU_KEVIN, 0.93)
    with b.groupe((0.62, y, 0.16), (0, 0, 0.03)):
        b.bloc((2.0, 0.44, 0.34), (0.1, 0, 0), peau, r=0.16)
        b.bloc((0.36, 0.28, 0.05), (-0.66, 0.0, 0.165), "#f7d3b8", r=0.024)       # ongle
        for k in range(2):
            b.bloc((0.03, 0.24, 0.02), (0.15 + 0.09 * k, 0, 0.17), omb, r=0.005)
    b.bloc((1.0, 1.5, 0.8), (2.05, y - 0.35, -0.12), peau, r=0.26)                  # paume, au bord de la feuille
    b.bloc((1.5, 1.1, 0.8), (3.1, y - 0.75, -0.16), peau, r=0.24, rot=(0, 0, -0.42))
    for k in range(3):                                      # doigts derrière la feuille
        b.bloc((1.0, 0.34, 0.3), (1.2, y - 0.2 - 0.4 * k, -0.26), omb, r=0.13)


def objet(lot, type_, couleur, base):
    b = B.Briques(lot)
    b.pile = [base]
    if type_ == "acte-pouce":
        _acte_pouce(b, lot, base)
    elif type_ == "acte-main":
        m = base @ T(0, -0.15, 0.3) @ S(0.56)
        N.carte(lot, m, 3.0, 4.0, N.matiere_image("acte-kevin", 1200, 1600, _acte), 0.03, "#fbf3dc")
        b.bloc((1.15, 0.3, 0.2), (0.38, -0.15 + 0.56 * (2.0 - 4.0 * (610 + 3 * 165 - 26) / 1600), 0.36), PEAU_KEVIN, r=0.09)
    elif type_ in ("demi-photo", "demi-verso"):
        _demi(lot, base, type_ == "demi-verso")
    elif type_ in ("demi-photo-main", "demi-verso-main"):
        _demi(lot, base @ T(0, 0.1, 0.32) @ S(0.72), "verso" in type_)
    elif type_ == "papier-secret":
        N.carte(lot, base, 3.0, 3.5, N.matiere_image(type_, 1200, 1400, _secret), 0.03, "#fffaf0")
    elif type_ in ("etiquette-lui", "etiquette-moi"):
        N.carte(lot, base, 1.0, 0.5, N.matiere_image(type_, 600, 300, _etiquette("LUI" if "lui" in type_ else "MOI")), 0.02)
    elif type_ == "polaroid-kevin":
        N._polaroid(b, 0)
    elif type_ == "polaroid-kevin-main":
        with b.groupe((0, 0.15, 0.34), echelle=0.62):
            N._polaroid(b, 0)
    elif type_ == "bebe-bras":                              # couché, tête vers +x ; origine = milieu du corps
        _tricot(b, (1.75, 0.95, 0.85), (-0.25, 0, 0), 8)
        b.bloc((0.26, 1.02, 0.92), (-1.12, 0, 0), N.LAINE_F, r=0.1, rug=1.0)
        numeros.plaquer(lot, base @ T(-0.1, 0.02, 0.49), 1.5, numeros.matiere_chiffre(1))
        with b.groupe((0.38, -0.3, 0.42), (0, 0, 0.12)):    # manche beaucoup trop longue, qui pend
            _tricot(b, (0.42, 1.0, 0.3), (0, -0.4, 0), 3)
            b.bloc((0.48, 0.2, 0.36), (0, -0.9, 0), N.LAINE_F, r=0.07, rug=1.0)
        with b.groupe((1.36, 0.12, 0.05), (0, 0, -0.12)):   # tête : hors de la demi-photo
            b.bloc((0.95, 0.95, 0.9), (0, 0, 0), PEAU_KEVIN, r=0.2)
            b.bloc((1.0, 0.24, 0.95), (0, 0.42, 0), "#3b2a1a", r=0.1)
            for x in (-0.2, 0.2):
                b.maille(geo.disque(0.075, 14), (x, 0.02, 0.456), c="#2a2320", ombre=False)
    elif type_ == "couffin":                                # origine au sol ; capote vers -x, ouverture vers +x et la caméra
        osier, f2 = "#c9955a", "#a8743c"
        b.bloc((2.9, 0.95, 1.6), (0, 0.55, 0), osier, r=0.3, rug=0.95)
        for i in range(4):
            b.bloc((2.96, 0.09, 1.66), (0, 0.24 + 0.21 * i, 0), f2 if i % 2 else "#dcae74", r=0.04, rug=0.95)
        b.bloc((2.7, 0.3, 1.4), (0, 1.0, 0), "#fff6e4", r=0.12, rug=1.0)
        b.bloc((1.1, 1.35, 1.7), (-0.98, 1.35, 0), osier, r=0.36, rug=0.95)
        for i in range(3):
            b.bloc((0.1, 1.42, 1.76), (-1.3 + 0.32 * i, 1.35, 0), f2, r=0.05, rug=0.95)
        _tricot(b, (1.75, 0.95, 1.36), (0.45, 1.3, 0), 8)   # la veste, en couverture
        with b.groupe((1.05, 1.2, 0.76), (0.12, 0, 0.1)):   # une manche dépasse et pend
            _tricot(b, (0.4, 1.0, 0.26), (0, -0.4, 0.05), 3)
            b.bloc((0.46, 0.2, 0.32), (0, -0.9, 0.05), N.LAINE_F, r=0.07, rug=1.0)
        numeros.plaquer(lot, base @ T(0.35, 1.42, 0.735), 1.45, numeros.matiere_chiffre(1))
        for s in (-1,):
            b.maille(geo.tore(0.55, 0.06, 8, 24, math.pi), (0.1, 1.0, s * 0.83), (0, 0, 0), f2, 0.9)
    elif type_ == "entree":                                 # derrière la porte du héros (objet seuil) : couloir éclairé, au lieu de la rue
        b.bloc((12, 11, 0.2), (0, 5.5, -5.2), "#d9b98c", r=0.02, rug=0.95)
        b.bloc((12, 0.1, 5.2), (0, 0.02, -2.6), "#8a5a38", r=0.02, rug=0.6)
        for s in (-1, 1):
            b.bloc((0.2, 11, 5.2), (s * 3.4, 5.5, -2.6), "#cfae80", r=0.02, rug=0.95)
        b.bloc((1.5, 1.9, 0.12), (1.7, 5.3, -5.05), "#7a4a2a", r=0.04)
        b.bloc((1.2, 1.6, 0.06), (1.7, 5.3, -4.97), "#bfe0c4", r=0.02)
    elif type_ == "bol-vide":
        b.maille(geo.cylindre(0.62, 0.36, 0.42, 28), (0, 0.23, 0), c="#e8e2d4", rug=0.4)
        b.maille(geo.cylindre(0.53, 0.53, 0.02, 28), (0, 0.445, 0), c="#8f8a80", rug=0.6)
        b.bloc((0.1, 0.05, 1.1), (0.95, 0.04, 0.1), "#b9c0c8", r=0.02, metal=0.6, rug=0.3, rot=(0, 0.4, 0))
    elif type_ == "metre":                                  # 4 de long, centré, face vers +z
        b.bloc((4.0, 0.42, 0.05), (0, 0, 0), "#f7c931", r=0.02, rug=0.5)
        for i in range(21):
            h = 0.3 if i % 5 == 0 else 0.15
            b.bloc((0.045, h, 0.02), (-1.95 + i * 0.195, 0.2 - h / 2, 0.03), "#23283c", r=0.004)
        for s in (-1, 1):
            b.bloc((0.12, 0.62, 0.14), (s * 2.0, -0.04, 0), "#b9c0c8", r=0.03, metal=0.6, rug=0.3)

        def un(skia, c):
            c.clear(skia.Color4f(*B._hex("#d8342c"), 1))
            N._centre(c, "1 MÈTRE", 400, 172, N._police("Poppins-Black", 150), N._enc("#fff6dc"))
        N.carte(lot, base @ T(0, 0.62, 0.02), 2.0, 0.6, N.matiere_image("metre-1", 800, 240, un), 0.04, "#d8342c")
    elif type_ == "lit-haut":                               # vu du pied, face +z ; sommier à y = 2,3, vide dessous
        for x in (-2.7, 2.7):
            for z in (-3.2, 3.2):
                b.bloc((0.34, 2.5, 0.34), (x, 1.25, z), "#7a4a2a", r=0.06)
        b.bloc((5.8, 0.5, 6.8), (0, 2.5, 0), "#8a5a33", r=0.08)
        b.bloc((5.5, 0.6, 6.5), (0, 3.0, 0), "#f4f4f4", r=0.2)
        b.bloc((5.8, 0.5, 5.0), (0, 3.25, 0.95), couleur or "#b5606a", r=0.18, rug=1.0)
        b.bloc((5.86, 0.75, 0.2), (0, 2.95, 3.4), geo.assombrir(couleur or "#b5606a", 0.92), r=0.08, rug=1.0)
        b.bloc((5.8, 3.4, 0.35), (0, 3.4, -3.4), "#7a4a2a", r=0.1)
    else:
        return False
    return True


# ---------------- la chambre nue ----------------
def piece_vide(scene, collection, texte=None, matelas=True, **_):
    d = decors.Decor(scene, collection)
    b = d.b
    B.piece(d, "#8d93a6", B.texture_parquet("#8a6a4c"), (5, 7), plafond="#7d8394", plinthe="#6f7486")
    B.lumiere_interieur(scene, collection, d.fond, chaude=True, soleil_p=(8, 14, -4), intensite=0.5)
    B.fenetre_mur(b, (4.2, 5.0, -6.9), nuit=True, t=(3.0, 3.2))
    for x0, y0, a, n in ((-1.6, 7.9, -1.2, 6), (-6.8, 5.2, -0.5, 4), (1.4, 2.7, 0.7, 4)):      # fissures
        x, y = x0, y0
        for k in range(n):
            t = a + (0.5 if k % 2 else -0.45)
            b.bloc((0.75, 0.06, 0.02), (x + 0.36 * math.cos(t), y + 0.36 * math.sin(t), -6.96), "#5d6274", r=0.005, rot=(0, 0, t), ombre=False)
            x, y = x + 0.68 * math.cos(t), y + 0.68 * math.sin(t)
    for x, y, l, h in ((-4.3, 5.9, 1.7, 1.1), (0.6, 5.2, 1.1, 1.5), (-7.6, 7.0, 1.3, 0.8)):  # papier peint décollé
        b.bloc((l, h, 0.02), (x, y, -6.97), "#a7a08f", r=0.005, rug=1.0, ombre=False)
    b.bloc((0.05, 2.2, 0.05), (-0.4, 7.5, -1.5), "#23283c", r=0.01)
    b.maille(geo.sphere(0.26, 18, 14), (-0.4, 6.25, -1.5), c="#ffe9b8", emissif="#ffc873", force=2.2)
    B.point(collection, (-0.4, 6.0, -0.7), 30, "#ffcf8f", 14, portee_typique=5)
    if matelas:
        b.bloc((3.4, 0.6, 6.2), (-6.4, 0.32, -3.2), "#d9d4c6", r=0.2, rug=1.0)
        b.bloc((3.3, 0.2, 3.0), (-6.4, 0.7, -1.9), "#6f7f9c", r=0.08, rug=1.0, rot=(0, 0.06, 0))
        b.bloc((1.9, 0.4, 1.0), (-6.4, 0.8, -5.4), "#efeadd", r=0.16, rug=1.0)
    b.maille(geo.cylindre(0.62, 0.46, 1.0, 24), (6.6, 0.5, -4.6), c="#8f99a6", rug=0.4, metal=0.5)      # seau sous la fuite
    b.maille(geo.cylindre(0.55, 0.55, 0.02, 24), (6.6, 0.86, -4.6), c="#5f8fb8", rug=0.05)
    return d
