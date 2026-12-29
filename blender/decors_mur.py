"""
Décor « mur » (série « Le numéro 2 ») : la place et le Grand Mur des familles.
`mur` = grand jour ; `mur-soir` = heure bleue (lampes allumées, les numéros brillent davantage).

Le mur est un arc de cercle (centre CENTRE, rayon RAYON), creux vers la place ; son milieu est en (0, -24). La place va de z = -22 à z = 34.
Chaque cadre = une famille : la mère en haut, ses enfants dessous, chacun avec son numéro lumineux (même mère = même suite, sans trou).
Cadre du HÉROS : milieu du mur, rangée du bas (centre CADRE_HEROS, 3,3 x 3,5) : la mère, un trou à la place du 1, puis le héros et son 2.
Personnage devant son cadre : z = -18 environ, rotationY 180 (de dos) ou 0 (dos au mur).

Réglages (`reglagesDecor`) :
  foules    : [{"centre": [x, z], "n", "rayon", "aplat" (0-1, écrase en z), "vers": [x, z], "expr" (ou liste), "anim", "ecart" (3,4), "numeros": [du 1er rang au fond],
              "tourne": [u0, u1] = ils regardent d'abord ailleurs puis se tournent vers "vers"}] : passants avec un numéro
  affiches  : True = affiches « CHERCHE NUMÉRO 1 » collées partout (à partir du plan 27) ; "arrachees" = il n'en reste que des lambeaux
  echelle   : True = échelle roulante contre le mur (défaut) ; {"penche": radians, ou {"de", "a", "u", "mode"}} = elle glisse sur le côté (> 0 : vers la droite),
              et un personnage `"sur": "echelle"` (position dans SON repère : x de côté, y le long des barreaux, z devant) la suit et penche avec elle
  lampe     : [x, y, z, intensité, couleur] ou liste : lampe d'appoint
"""
import math

import numpy as np

import geo
from geo import T, R, S
from hasard import random
import briques as B
from briques import choisir
import decors
import decors_soleil as DS
from decors_falaises import _modele, _instance
import numeros

RAYON = 46.0
CENTRE = (0.0, 22.0)
COLS, PAS, HC = 25, 3.62, 3.62          # colonnes, largeur et hauteur d'une case
BAS, RANGS = 3.9, 8                     # bas des cadres, nombre de rangées
HAUT = BAS + RANGS * HC + 0.5
CADRE_HEROS = (0.0, BAS + HC / 2, -23.6)

MURS = {"fond": "#2f6273", "pierre": "#efe2c8", "sombre": "#d9c8a8", "or": "#e0a93a"}
CADRES = ["#d9a13b", "#8a5a34", "#f3ead9", "#c98a2e", "#6b3f2a", "#e3b95a", "#b5473c", "#3f7d6b"]
FONDS = ["#f6e7cb", "#dcebea", "#f3d9cf", "#e6e2f2", "#e2ecd2", "#fbf0d6"]

MERE = {"peau": "#eab892", "haut": "#c96f5e", "cheveux": "#5a3a22", "coiffure": "chignon"}
HEROS = {"peau": "#eab892", "haut": "#348ed7", "cheveux": "#5a3a22", "coiffure": "boucles"}


def place_mur(a, y, avant=0.0):
    """Repère d'un point du mur : angle a (0 = milieu, > 0 vers la droite), hauteur y, `avant` vers la place."""
    r = RAYON - avant
    return T(CENTRE[0] + r * math.sin(a), y, CENTRE[1] - r * math.cos(a)) @ R(0, -a, 0)


# =====================================================================================
# portraits et cadres
# =====================================================================================
def _portrait(b, p, e, t, humeur="content", numero=None):
    """Buste en relief : épaules, tête, cheveux, visage simple. e = échelle (tête = 1 x e)."""
    noir = "#2a2320"
    with b.groupe(p, echelle=e):
        b.bloc((1.5, 1.15, 0.42), (0, -1.04, 0.16), t["haut"], r=0.16)
        if numero:                      # le numéro brille sur la poitrine, comme en vrai
            numeros.plaquer(b.lot, b.m @ T(0, -1.08, 0.42), 2.35, numeros.matiere_chiffre(numero))
        b.bloc((1.0, 1.0, 0.7), (0, 0, 0.3), t["peau"], r=0.17)
        c = t["cheveux"]
        b.bloc((1.1, 0.3, 0.8), (0, 0.44, 0.28), c, r=0.11)
        s = t.get("coiffure")
        if s == "longue":
            for x in (-0.55, 0.55):
                b.bloc((0.2, 1.25, 0.6), (x, -0.08, 0.2), c, r=0.07)
        elif s == "chignon":
            b.maille(geo.sphere(0.27, 14, 10), (0, 0.72, 0.2), c=c, rug=0.8)
            for x in (-0.52, 0.52):
                b.bloc((0.13, 0.5, 0.6), (x, 0.2, 0.2), c, r=0.05)
        elif s == "boucles":
            for i, x in enumerate((-0.4, 0, 0.4)):
                b.bloc((0.44, 0.34, 0.5), (x, 0.6, 0.38), c if i % 2 else geo.assombrir(c, 0.86), r=0.13)
        else:
            for x in (-0.52, 0.52):
                b.bloc((0.13, 0.45, 0.6), (x, 0.22, 0.2), c, r=0.05)
        for x in (-0.2, 0.2):
            b.maille(geo.disque(0.12, 18), (x, 0.04, 0.655), c="#ffffff", rug=0.6, ombre=False)
            b.maille(geo.disque(0.07, 14), (x, 0.03, 0.662), c=noir, rug=0.6, ombre=False)
        if humeur == "content":
            b.maille(geo.disque(0.15, 18, math.pi, math.pi), (0, -0.17, 0.655), c="#7c2f2a", rug=0.8, ombre=False)
        elif humeur == "neutre":
            b.bloc((0.24, 0.05, 0.02), (0, -0.22, 0.652), noir, r=0.008, ombre=False)


def _bordure(b, w, h, c, e=0.24, prof=0.34):
    for s in (-1, 1):
        b.bloc((e, h, prof), (s * (w - e) / 2, 0, prof / 2), c, r=0.07, rug=0.45, metal=0.15)
        b.bloc((w + 0.05, e + 0.03, prof + 0.05), (0, s * (h - e) / 2, prof / 2), c, r=0.07, rug=0.45, metal=0.15)
    f = geo.assombrir(c, 0.78)
    for s in (-1, 1):
        b.bloc((0.06, h - 2 * e, 0.2), (s * (w / 2 - e - 0.03), 0, 0.12), f, r=0.02)
        b.bloc((w - 2 * e, 0.06, 0.2), (0, s * (h / 2 - e - 0.03), 0.12), f, r=0.02)


def _famille(seed, n):
    """Tenues d'une famille : même peau et même couleur de cheveux (ou presque)."""
    peau, chev = choisir(decors.PEAUX, f"mp{seed}"), choisir(decors.CHEVEUX, f"mc{seed}")
    gens = [{"peau": peau, "cheveux": chev, "haut": choisir(decors.HAUTS, f"mh{seed}"), "coiffure": ["chignon", "longue"][int(random(f"mk{seed}") * 2)]}]
    for i in range(n):
        gens.append({"peau": peau, "cheveux": chev, "haut": choisir(decors.HAUTS, f"mh{seed}{i}"), "coiffure": choisir(["courte", "boucles", "longue"], f"mk{seed}{i}")})
    return gens


def _cadre(seed, n, w, h):
    """Cadre d'une famille de n enfants, centré, face vers +z."""
    def dessin(b):
        b.seg = 1                       # 225 cadres : arrondis simples, normales lissées (69 000 -> ~14 000 faces par modèle)
        c = choisir(CADRES, f"cc{seed}")
        b.bloc((w - 0.1, h - 0.1, 0.12), (0, 0, 0.04), choisir(FONDS, f"cf{seed}"), r=0.03, rug=0.95)
        _bordure(b, w, h, c)
        g = _famille(seed, n)
        _portrait(b, (0, h * 0.27, 0.12), 0.68, g[0], "content" if random(f"cq{seed}") > 0.3 else "neutre")
        pas = min(1.02, (w - 0.75) / n)
        e = min(0.62, pas * 0.68)
        for i in range(n):
            x = (i - (n - 1) / 2) * pas
            _portrait(b, (x, -h * 0.40 + 1.32 * e, 0.17), e, g[i + 1], numero=i + 1)
    return dessin


def _cadre_heros(b):
    """Cadre du héros : la mère, le trou (l'enfant n° 1, arraché), le héros et son 2."""
    w, h = 4.9, 5.2
    fond = "#f6e7cb"
    trou = (-1.05, -0.95)
    b.bloc((w - 0.1, h - 0.1, 0.12), (0, 0, 0.04), fond, r=0.03, rug=0.95)
    _bordure(b, w, h, "#8a5a34", 0.32, 0.46)
    _portrait(b, (0, 1.38, 0.12), 0.98, MERE, "neutre")
    _portrait(b, (1.05, -0.52, 0.17), 0.94, HEROS, "neutre", numero=2)
    # trou : contour déchiqueté, papier arraché autour, fond noir et briques derrière
    n = 26
    def contour(r0, r1, cle):
        return [((r0 + r1 * random(f"{cle}{i}")) * math.cos(2 * math.pi * i / n) * 0.82, (r0 + r1 * random(f"{cle}{i}")) * math.sin(2 * math.pi * i / n) * 1.28) for i in range(n)]
    for (r0, r1, cle, z, c) in ((0.98, 0.16, "tb", 0.115, "#fffaf0"), (0.80, 0.20, "tn", 0.125, "#0d0b10")):
        pts = contour(r0, r1, cle)
        V = np.array([[0, 0, 0]] + [[x, y, 0] for x, y in pts], float)
        F = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)]
        b.maille((V, np.array([[0, 0, 1.0]] * len(V)), F), (trou[0], trou[1], z), mat=B.matiere_plate(c) if cle == "tn" else None, c=c, rug=0.95, ombre=False)
    for i in range(11):                      # lambeaux de papier recourbés
        a = 2 * math.pi * i / 11 + 0.3 * random(f"la{i}")
        x, y = trou[0] + 0.80 * math.cos(a), trou[1] + 1.22 * math.sin(a)
        b.bloc((0.34 + 0.2 * random(f"lb{i}"), 0.2 + 0.12 * random(f"lc{i}"), 0.03), (x, y, 0.2), "#fffaf0" if i % 2 else "#ecdcbb", r=0.01,
               rot=(0.5 * math.sin(a), -0.6 * math.cos(a), a + math.pi / 2), rug=0.95)
    for x0, y0, a, l in ((-0.2, 0.55, 0.9, 0.7), (-0.1, -1.4, -0.7, 0.6), (-1.75, 0.72, 2.3, 0.6)):      # fissures
        for k in range(3):
            b.bloc((l / 3 + 0.05, 0.035, 0.015), (x0 + math.cos(a) * l * k / 3, y0 + math.sin(a) * l * k / 3, 0.115), "#8c7a62", r=0.004,
                   rot=(0, 0, a + (0.45 if k % 2 else -0.35)), ombre=False)


# =====================================================================================
# affiche
# =====================================================================================
def _image_affiche():
    nom = "affiche-cherche"
    if nom in B._images:
        return B._images[nom]
    import skia
    w, h = 760, 1040
    surf = skia.Surface(w, h)
    c = surf.getCanvas()
    c.clear(skia.Color4f(*B._hex("#fff6dc"), 1))
    pol = lambda g, t: skia.Font(skia.Typeface.MakeFromFile(str(B.POLICES / f"Poppins-{g}.ttf")), t)
    enc = lambda x: skia.Paint(AntiAlias=True, Color=skia.Color4f(*B._hex(x), 1))

    def ligne(t, y, taille, coul, g="Black", maxi=w - 90):
        f = pol(g, taille)
        l = f.measureText(t)
        if l > maxi:
            f = pol(g, taille * maxi / l)
            l = f.measureText(t)
        c.drawString(t, (w - l) / 2, y, f, enc(coul))
    c.drawRect(skia.Rect.MakeXYWH(0, 0, w, 215), enc("#d8342c"))
    ligne("CHERCHE", 168, 175, "#fff6dc")
    ligne("NUMÉRO 1", 350, 150, "#23283c")
    # silhouette sans visage
    c.drawRoundRect(skia.Rect.MakeXYWH(270, 400, 220, 210), 40, 40, enc("#3b4157"))
    c.drawRoundRect(skia.Rect.MakeXYWH(195, 625, 370, 205), 46, 46, enc("#3b4157"))
    ligne("?", 575, 190, "#fff6dc")
    ligne("1", 790, 175, "#ffb12e")
    ligne("PERDU DEPUIS", 915, 78, "#d8342c", "ExtraBold")
    ligne("TOUJOURS", 1000, 88, "#d8342c", "ExtraBold")
    a = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].astype(float) / 255
    return B.image_bpy(nom, a)


def affiche(lot, m, l=1.9):
    h = l * 1040 / 760
    cle = ("affiche-cherche",)
    if cle not in B._speciales:
        B._speciales[cle] = B._matiere_image("affiche-cherche", _image_affiche(), 0.95)
    mat = B._speciales[cle]
    lot.ajouter(geo.bloc_arrondi((l, h, 0.04), 0.01, 1), m, geo.matiere("#fff6dc", 0.95))
    lot.ajouter(geo.plan(l, h), m @ T(0, 0, 0.024), mat, None, lambda nl, Vf: (mat, [(v[0] / l + 0.5, v[1] / h + 0.5) for v in Vf]))
    for s in (-1, 1):
        lot.ajouter(geo.boite((0.5, 0.17, 0.012)), m @ T(s * l * 0.46, h * 0.47, 0.035) @ R(0, 0, -s * 0.7), geo.matiere("#e9d9a0", 0.6))


# =====================================================================================
# décor
# =====================================================================================
def passant(i, numero=None):
    """Figurant avec un numéro ; jamais de haut blanc ou jaune (le chiffre s'y perdrait)."""
    t = dict(decors.figurant(2300 + i))
    if t["haut"] in ("#ecf0f1", "#f1c40f"):
        t["haut"] = choisir(["#7a4fb0", "#1f7a6b", "#c0392b", "#2c5aa0"], f"ph{i}")
    u = random(f"pn{i}")
    t["numero"] = numero or (1 if u < 0.40 else 2 if u < 0.70 else 3 if u < 0.88 else 4 if u < 0.96 else 5)
    return t


def _echelle_mobile(d, ob, penche):
    """Échelle qui glisse : pivote sur sa roue du côté où elle part ; donne aussi le repère de qui est dessus."""
    from decors_numero2 import valeur
    socle = place_mur(0.24, 0, 0) @ T(0, 0, 3.6)

    def angle(f):
        return -valeur(penche, f / max(1, d.duree))

    def repere(f):
        a = angle(f)
        x = -1.0 if a > 0 else 1.0
        return socle @ T(x, 0, 0) @ R(0, 0, a) @ T(-x, 0, 0) @ R(-0.165, 0, 0)

    def monde(nom, f, pos):
        return tuple((repere(f) @ T(*pos)).translation), -0.24

    d.monde = monde
    d.bascule = lambda f: R(0, -0.24, 0) @ R(0, 0, angle(f)) @ R(0, 0.24, 0)
    base = d.poser

    def poser(frame):
        base(frame)
        ob.matrix_world = geo.vers_blender(repere(frame))
    d.poser = poser


def mur(scene, collection, heure="jour", foules=(), affiches=False, echelle=True, lampe=None, texte=None, **_):
    d = decors.Decor(scene, collection, False)
    d.portee = 600
    d.arbre_lumieres = False
    b, col = d.b, d.col
    soir = heure == "soir"
    if soir:
        B.ciel(scene, "#2a3f94", "#f7a98c", sol_hemi="#6f6880", ciel_hemi="#8fa4ea", force_hemi=1.35)
        B.soleil(col, (-16, 13, 20), 1.7, "#ffd3ac", 4.0)
        geo.regler_brouillard("#e79f92", 90, 330)
    else:
        B.ciel(scene, "#3f97ea", "#d8edfb", force_hemi=1.3)
        B.soleil(col, (-15, 23, 21), 2.7, "#fff0d6", 2.5)
        geo.regler_brouillard("#d8edfb", 90, 330)
    for q in ([lampe] if lampe and not isinstance(lampe[0], (list, tuple)) else lampe or []):
        B.point(col, tuple(q[:3]), q[3], q[4] if len(q) > 4 else "#ffd9a8", rayon=0.8)

    # --- sol : pavés, grand cercle de pierre claire
    B.sol(col, (150, 150), (0, 0, 10), B.texture_paves("#d8c9b2"), (36, 36))
    for r0, r1, c in ((14.2, 15.0, "#f3e8d2"), (8.6, 9.0, "#f3e8d2")):
        b.maille(geo.anneau(r0, r1, 96), (0, 0.012, 2), (-math.pi / 2, 0, 0), c, ombre=False)

    # --- le mur
    da = PAS / RAYON
    demi = (COLS / 2) * da
    for i in range(COLS):
        a = (i - (COLS - 1) / 2) * da
        b.pile.append(place_mur(a, 0))
        b.bloc((PAS + 0.12, HAUT, 2.4), (0, HAUT / 2, -1.2), MURS["fond"], r=0.02, rug=0.92)
        b.bloc((PAS + 0.16, 3.2, 3.0), (0, 1.6, -0.95), MURS["pierre"], r=0.08, rug=0.9)               # soubassement
        b.bloc((PAS + 0.2, 0.4, 3.4), (0, 3.3, -0.85), MURS["sombre"], r=0.1)
        b.bloc((PAS + 0.2, 0.55, 3.5), (0, 0.27, -0.85), MURS["sombre"], r=0.1)
        for y, h, p in ((HAUT + 0.35, 0.7, 3.3), (HAUT + 1.0, 0.7, 4.0), (HAUT + 1.65, 0.65, 4.7)):       # corniche
            b.bloc((PAS + 0.24, h, p), (0, y, -0.9), MURS["pierre"] if y != HAUT + 1.0 else MURS["or"], r=0.1,
                   rug=0.85 if y != HAUT + 1.0 else 0.4, metal=0 if y != HAUT + 1.0 else 0.35)
        b.pile.pop()
    for s in (-1, 1):                                  # deux tours aux bouts
        b.pile.append(place_mur(s * (demi + 0.035), 0))
        b.bloc((4.6, HAUT + 4.4, 5.2), (0, (HAUT + 4.4) / 2, -1.0), MURS["pierre"], r=0.16)
        b.bloc((5.4, 0.9, 6.0), (0, HAUT + 4.6, -1.0), MURS["sombre"], r=0.14)
        b.maille(geo.cylindre(0.0, 3.6, 4.4, 4), (0, HAUT + 7.2, -1.0), (0, math.pi / 4, 0), "#b5473c", 0.8)
        b.pile.pop()
    # fronton et inscription
    b.pile.append(place_mur(0, 0))
    b.bloc((17.5, 3.9, 2.6), (0, HAUT + 3.7, -0.3), MURS["pierre"], r=0.16)
    b.bloc((18.3, 0.6, 3.2), (0, HAUT + 5.8, -0.3), MURS["or"], r=0.12, rug=0.4, metal=0.35)
    B.panneau(d, "LE GRAND MUR\nDES FAMILLES", (15.5, 3.3), b.m @ T(0, HAUT + 3.75, 1.06), MURS["pierre"], "#2f4b63", police="900")
    b.pile.pop()

    # --- cadres : modèles partagés, un peu de désordre
    w, h = 3.22, 3.22
    tailles = [1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 5]
    mods = [_modele(col, f"cadre-{k}", _cadre(k, tailles[k % len(tailles)], w, h)) for k in range(28)]
    mil = (COLS - 1) // 2
    dernier = None
    for r in range(RANGS):
        for i in range(COLS):
            if r == 0 and i == mil:            # la place du cadre du héros
                continue
            a = (i - mil) * da
            k = int(random(f"mm{r}-{i}") * len(mods))
            if k == dernier:
                k = (k + 5) % len(mods)
            dernier = k
            m = place_mur(a, BAS + (r + 0.5) * HC, 0.02) @ T(0.1 * (random(f"mx{r}-{i}") - 0.5), 0.1 * (random(f"my{r}-{i}") - 0.5), 0) @ \
                R(0, 0, 0.05 * (random(f"mr{r}-{i}") - 0.5)) @ S(0.94 + 0.08 * random(f"ms{r}-{i}"))
            _instance(col, mods[k], m)
    mh = place_mur(0, CADRE_HEROS[1], 0.02) @ S(0.67)
    b.pile.append(mh)
    _cadre_heros(b)
    b.pile.pop()
    p = place_mur(0, CADRE_HEROS[1] + 1.4, 2.6).translation
    B.point(col, tuple(p), 14 if soir else 8, "#fff0d8", rayon=0.4)

    # --- lampes au pied du mur
    for s in (-1, 1):
        for q in (0.16, 0.42):
            p = place_mur(s * q, 0, 5.5).translation
            B.lampadaire(b, (p.x, 0, p.z), soir, -s, None)
            if soir:
                B.point(col, (p.x - s * 1.15, 6.6, p.z), 95, "#ffe6c8", rayon=0.5)
    if soir:                                            # le haut du mur ne tombe pas dans le noir
        for x in (-15, 0, 15):
            B.point(col, (x, 25, -6 if x == 0 else 0), 270, "#ffe9d0", rayon=1.5)

    if echelle:                                         # échelle roulante, à droite
        b.pile.append(place_mur(0.24, 0, 0))
        def montants(q):
            for s in (-1, 1):
                q.bloc((0.22, 21, 0.3), (s * 1.0, 10.5, 0), "#a5713f", r=0.07)
            for i in range(17):
                q.bloc((2.0, 0.18, 0.22), (0, 1.1 + i * 1.2, 0), "#c08a50", r=0.06)
            for s in (-1, 1):
                q.maille(geo.cylindre(0.42, 0.42, 0.26, 20), (s * 1.0, 0.42, 0), (0, 0, math.pi / 2), "#2c3038", 0.5)
        if isinstance(echelle, dict):
            lot = geo.Lot("echelle")
            montants(B.Briques(lot))
            _echelle_mobile(d, lot.objet(col), echelle.get("penche", 0))
        else:
            with b.groupe((0, 0, 3.6), (-0.165, 0, 0)):
                montants(b)
        b.pile.pop()

    # --- maisons autour de la place
    mods2 = {(v, e): _modele(col, f"mur-m{v}-{e}", DS._maison(False, v, e, soir)) for v in range(6) for e in (1, 2)}
    for s in (-1, 1):
        for i, z in enumerate((9.0, 21.8, 34.6)):
            _instance(col, mods2[((i * 2 + (s > 0)) % 6, 2 if (i + (s > 0)) % 2 else 1)], T(s * 28.5, 0, z) @ R(0, -s * math.pi / 2, 0))
        B.arbre(b, (s * 21.0, 0, -1.5), 70 + s)
        B.arbre(b, (s * 20.5, 0, 15.4), 72 + s)
        B.banc(b, (s * 19.5, 0, 6), -s * math.pi / 2)
    for i in range(-3, 4):
        _instance(col, mods2[((i + 3) % 6, 1 + (i % 2))], T(i * 12.4, 0, 46) @ R(0, math.pi, 0))
    for i in range(-5, 6):                               # toits derrière le mur, de chaque côté
        if abs(i) > 2:
            _instance(col, mods2[((i + 7) % 6, 2)], T(i * 12.5, 0, -30 + 6 * (abs(i) - 3)))

    if affiches:
        for i, a in enumerate((-0.31, -0.235, -0.135, -0.085, 0.0, 0.12, 0.235, 0.33)):
            m = place_mur(a, 1.75, 0.6) @ R(0, 0, 0.14 * (random(f"af{i}") - 0.5))
            if affiches == "arrachees":
                import decors_numero2
                for j, q in enumerate(((0, 0.34, 0.72, 1), (0.6, 1, 0.8, 1), (0.1, 0.5, 0, 0.16))):
                    decors_numero2._morceau(b.lot, m @ T(1.95 * ((q[0] + q[1]) / 2 - 0.5), 2.67 * ((q[2] + q[3]) / 2 - 0.5), 0.05), f"ar{i}{j}", *q)
            else:
                affiche(b.lot, m, 1.95)

    # --- passants
    for j, f in enumerate(foules):
        cx, cz = f["centre"]
        vx, vz = f.get("vers", [0, 40])
        n, gens = f.get("n", 10), []
        for i in range(n):
            a, r = i * 2.39996 + j, f.get("rayon", 5) * math.sqrt((i + 0.6) / n)
            ex = f.get("expr", ["neutre", "content", "content", "neutre", "fier"])
            g = 60 * j + i + f.get("graine", 0)
            gens.append({"tenue": passant(g), "pos": (cx + r * math.cos(a), 0, cz + r * math.sin(a) * f.get("aplat", 1)), "rot": 0,
                         "expr": ex if isinstance(ex, str) else choisir(ex, f"me{g}"), "anim": f.get("anim", "idle"), "graine": g})
        decors.ecarter(gens, f.get("ecart", 3.4))
        for g in gens:
            x, _, z = g["pos"]
            g["rot"] = math.atan2(vx - x, vz - z) + (random(f"mo{g['graine']}") - 0.5) * 0.25
        if f.get("numeros"):                 # numéros imposés, du premier rang vers le fond
            for q, g in enumerate(sorted(gens, key=lambda g: -g["pos"][2])):
                g["tenue"]["numero"] = f["numeros"][q % len(f["numeros"])]
        if f.get("tourne"):
            for g in gens:
                g["tourne"] = (*f["tourne"], g["rot"], g["rot"] + (1 if random(f"mt{g['graine']}") > 0.5 else -1) * (0.9 + 1.5 * random(f"mu{g['graine']}")))
        d.gens += gens
    if any("tourne" in g for g in d.gens):
        base = d.poser

        def poser(frame):
            u = frame / max(1, d.duree)
            for g in d.gens:
                if "tourne" in g:
                    u0, u1, fin, debut = g["tourne"]
                    r = 0.25 * random(f"mv{g['graine']}") * (u1 - u0)           # pas tous en même temps
                    k = max(0.0, min(1.0, (u - u0 - r) / max(1e-6, (u1 - u0) * 0.75)))
                    g["rot"] = debut + (fin - debut) * k * k * (3 - 2 * k)
            base(frame)
        d.poser = poser
    return d
