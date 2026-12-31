"""
Série « Ma vie dans un jeu », épisode 2 : la mine.

Décors :
  `mine-entree`  : dehors, la bouche de la mine dans la falaise (portail en bois, rails, wagonnet, casques cabossés des douze essais)
  `mine-gouffre` : le gouffre (plan 1) : ponts de bois superposés, cristaux bleus tout en bas ; pont du haut en y = PONT_Y au milieu, le long de x
  `mine-couloir` : couloir le long de z (x de -5,5 à 5,5, sol y = 0, dalles à y = 0,42 (0,18 enfoncée) ; la caméra vers +z regarde vers -z)
  `mine-salle`   : la salle du Géant, ronde (rayon 38) ; porte en z = PORTE_Z (mur sud, 6,4 x 8,2), couloir de sortie au-delà (z > 38)
  `forge-mur`    : l'intérieur de la forge, mur du fond en z = -4 avec les deux tabliers
Réglages (`reglagesDecor`) :
  entree  : casques (12 ; 0 = aucun), heure
  gouffre : ponts (4)
  couloir : genre "bois" (chauves-souris) ou "dalles" (flèches) ; lanternes True/False ; noir True (lanterne soufflée : lueur bleue, yeux des chauves-souris) ;
            chauves : avancée de la nuée, 0 (au fond) à 1 (passée derrière la caméra), nombre ou {"de","a","u"} ; enfonce : "gauche"/"droite" (dalle cliquée) ; fleches : True = elles volent, {"devant": z} = visage du héros dégagé
  salle   : geant : None ou {"pose": nom | {"de","a","u"}, "pos": [x, z], "rot", "yeux": 0 à 1 (ou {"de","a","u"}), "humeur": 0 doux à 1 fâché, "regard": [x, y], "epee": True, "mot": True}
            pos aussi en {"de": [x, z], "a": [x, z], "u"} (il court vers nous) ; pose {"de","a","u","souple": True ou "chute"} = geste d'un bloc, sans se démonter
            poses : debout, menace, frappe, court (animée), terre (en morceaux, à plat ventre, tête vers +z), oeil (penché, l'œil à la porte)
            or_ : True = tas d'or ; vides : cristal déjà pris ; lampe : [x, y, z, intensité, couleur] ou liste (tous décors)
  forge   : petit : False = le petit tablier est décroché ; heure
Géant : 28 de haut (personnages : 5,4). Couché, son dos est à y = DOS_Y ; l'épée est plantée en EPEE (repère du Géant).
"""
import math

import numpy as np

import geo
from geo import T, R, S
from hasard import random
import briques as B
from briques import choisir
import decors
from decors_falaises import _modele, _instance
from decors_numero2 import valeur
import decors_village as V
from decors_village import _o, _lampes, _animer, _texte, BOIS, BOIS2, BOIS3

ROCHE = ["#5d5674", "#6a6284", "#524c69", "#746b8c", "#625a7b"]
ROCHE_CLAIRE = ["#8b8296", "#9a90a2", "#7d748a", "#a59bab", "#8f8598"]
GEANT = ["#a39a94", "#b3a9a0", "#8f8783", "#beb4a8", "#998f8b"]
MOUSSE = ["#7f9663", "#8fa46f", "#718957"]
BLEUS = ["#3f8df0", "#63b1ff", "#2f6fd6", "#4fd0ff"]
PONT_Y, PORTE_Z, DOS_Y, EPEE = 0.0, 34.0, 8.6, (0.0, 8.6, 2.2)


# =====================================================================================
# formes
# =====================================================================================
_prismes = {}


def prisme(r, h, n=6, pointe=0.35):
    """Cristal : prisme à n faces plates, pointe en haut ; base à y = 0."""
    cle = (r, h, n, pointe)
    if cle in _prismes:
        return _prismes[cle]
    V_, N, F = [], [], []
    k = h * (1 - pointe)
    for i in range(n):
        a, b_ = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        A, C = np.array([r * math.sin(a), 0, r * math.cos(a)]), np.array([r * math.sin(b_), 0, r * math.cos(b_)])
        haut = np.array([0, k, 0])
        for coins in ([A * 0.82, C * 0.82, C + haut, A + haut], [A + haut, C + haut, np.array([0, h, 0])]):
            nn = np.cross(coins[1] - coins[0], coins[2] - coins[0])
            nn = nn / np.linalg.norm(nn)
            j = len(V_)
            V_ += [list(c) for c in coins]
            N += [list(nn)] * len(coins)
            F.append(list(range(j, j + len(coins))))
    _prismes[cle] = (np.array(V_, float), np.array(N, float), F)
    return _prismes[cle]


def decoupe(points, ep):
    """Silhouette plate (contour [(x, y)] dans le sens inverse des aiguilles) d'épaisseur ep, centrée en z = 0 : cuir, coin de fromage."""
    n = len(points)
    V_ = [[x, y, ep / 2] for x, y in points] + [[x, y, -ep / 2] for x, y in points]
    N = [[0, 0, 1]] * n + [[0, 0, -1]] * n
    F = [list(range(n)), list(range(2 * n - 1, n - 1, -1))]
    for i in range(n):
        (x0, y0), (x1, y1) = points[i], points[(i + 1) % n]
        l = math.hypot(x1 - x0, y1 - y0) or 1
        j = len(V_)
        V_ += [[x0, y0, ep / 2], [x0, y0, -ep / 2], [x1, y1, -ep / 2], [x1, y1, ep / 2]]
        N += [[(y1 - y0) / l, -(x1 - x0) / l, 0]] * 4
        F.append([j, j + 1, j + 2, j + 3])
    return np.array(V_, float), np.array(N, float), F


def cristal(lot, m, r, h, c, force=1.1):
    lot.ajouter(prisme(round(r, 2), round(h, 2)), m, geo.matiere(c, 0.18, 0.0, c, force))


def grappe(lot, m, cle, e=1.0, n=7, force=1.1):
    """Bouquet de cristaux bleus, hauteur ~4 x e."""
    cristal(lot, m, 0.62 * e, 4.2 * e, BLEUS[int(random(f"{cle}k") * 4)], force)
    for i in range(n - 1):
        a = 2 * math.pi * i / (n - 1) + random(f"{cle}a{i}")
        h = (1.4 + 1.9 * random(f"{cle}h{i}")) * e
        cristal(lot, m @ T(0.62 * e * math.sin(a), 0, 0.62 * e * math.cos(a)) @ R(0, a, 0) @ R(0.35 + 0.35 * random(f"{cle}i{i}"), 0, 0), (0.24 + 0.2 * random(f"{cle}r{i}")) * e, h, BLEUS[i % 4], force)


def roche(b, t, p, cle, tons, r=0.7, pas=2.9, mousse=0.0, ep=0.3):
    """Gros bloc de pierre fait de plaques irrégulières : le corps du Géant, les rochers."""
    x, y, z = t
    with b.groupe(p):
        b.bloc(t, (0, 0, 0), geo.assombrir(tons[1], 0.82), r=r, rug=0.95)
        for f, (l, h, d, rot) in enumerate(((x, y, z, (0, 0, 0)), (x, y, z, (0, math.pi, 0)), (z, y, x, (0, math.pi / 2, 0)), (z, y, x, (0, -math.pi / 2, 0)), (x, z, y, (-math.pi / 2, 0, 0)))):
            l1, h1 = l - 1.1 * r, h - 1.1 * r
            ny = max(1, round(h1 / (pas * 0.85)))
            with b.groupe((0, 0, 0), rot):
                for j in range(ny):
                    x0, i = -l1 / 2, 0
                    while x0 < l1 / 2 - 0.05:
                        q = f"{cle}{f}{i}{j}"
                        w = min(pas * (0.6 + 1.0 * random(q + "w")), l1 / 2 - x0)
                        if l1 / 2 - x0 - w < 0.45 * pas:
                            w = l1 / 2 - x0
                        x0, i = x0 + w, i + 1
                        if random(q + "s") < 0.1:
                            continue
                        c = choisir(MOUSSE, q) if random(q + "m") < mousse * (2.0 if f == 4 else 0.3) else choisir(tons, q)
                        e = ep * (0.6 + 1.0 * random(q + "e"))
                        b.bloc((w - 0.12, h1 / ny - 0.12, 2 * e), (x0 - w / 2, (j + 0.5) * h1 / ny - h1 / 2, d / 2), c, r=0.3, rot=(0, 0, 0.05 * (random(q + "r") - 0.5)), rug=0.95)


def _colonne(v, l=11.0, haut=52.0, tons=ROCHE):
    """Pan de paroi : pile de blocs qui avancent et reculent, face vers +z."""
    def dessin(b):
        b.seg = 1
        y, i = -2.0, 0
        while y < haut:
            h = 3.2 + 3.6 * random(f"p{v}h{i}")
            z = 1.9 * (random(f"p{v}z{i}") - 0.5)
            b.bloc((l + 1.4, h + 0.3, 7), (0.8 * (random(f"p{v}x{i}") - 0.5), y + h / 2, -3.5 + z), choisir(tons, f"p{v}c{i}"), r=0.55, rot=(0, 0.14 * (random(f"p{v}r{i}") - 0.5), 0), rug=0.95)
            for j in range(3):
                w = 1.8 + 2.6 * random(f"p{v}w{i}{j}")
                b.bloc((w, 1.0 + 1.5 * random(f"p{v}y{i}{j}"), 1.4), ((random(f"p{v}u{i}{j}") - 0.5) * (l - 2), y + h * random(f"p{v}t{i}{j}"), z + 0.05 + 0.13 * j + 0.03 * (i % 4)), choisir(tons, f"p{v}d{i}{j}"), r=0.35, rug=0.95)
            y += h
            i += 1
    return dessin


def _stalactite(v):
    def dessin(b):
        b.seg = 1
        h, r = 0.0, 2.4 + random(f"s{v}")
        for i in range(5):
            k = 2.0 + 1.6 * random(f"s{v}h{i}")
            b.bloc((r * 2, k + 0.3, r * 2), (0.3 * (random(f"s{v}x{i}") - 0.5), -h - k / 2, 0.3 * (random(f"s{v}z{i}") - 0.5)), ROCHE[(i + v) % 5], r=r * 0.35, rot=(0, random(f"s{v}r{i}") * 1.5, 0), rug=0.95)
            h += k
            r *= 0.68
    return dessin


def _cadre(b, z, l=10.4, h=9.4):
    """Étai de mine : deux poteaux, une poutre, deux jambes de force."""
    with b.groupe((0, 0, z)):
        for s in (-1, 1):
            b.bloc((0.85, h, 0.85), (s * l / 2, h / 2, 0), BOIS2, r=0.12)
            b.bloc((0.55, 2.9, 0.55), (s * (l / 2 - 1.05), h - 1.35, 0), BOIS, r=0.08, rot=(0, 0, -s * 0.75))
            for y in (1.6, h - 0.5):
                b.bloc((0.97, 0.3, 0.97), (s * l / 2, y, 0), "#3a3d47", r=0.05, metal=0.4, rug=0.5)
        b.bloc((l + 1.9, 0.95, 0.95), (0, h, 0), BOIS2, r=0.12)


def _rails(b, z0, z1, x=0.0, cle="ra"):
    n = int(abs(z1 - z0) / 1.7)
    for i in range(n):
        b.bloc((4.2, 0.24, 0.6), (x, 0.1, z0 + (i + 0.5) * (z1 - z0) / n), BOIS if i % 2 else BOIS2, r=0.05, rot=(0, 0.08 * (random(f"{cle}{i}") - 0.5), 0))
    for s in (-1, 1):
        b.bloc((0.22, 0.3, abs(z1 - z0)), (x + s * 1.35, 0.34, (z0 + z1) / 2), "#8d93a3", r=0.05, metal=0.5, rug=0.4)


def _lanterne(b, d, p, allumee=True, i=14, lampe=True):
    objet(b.lot, "lanterne-mine" if allumee else "lanterne-eteinte", None, b.m @ T(*p) @ S(1.15))
    if allumee and lampe:
        q = (b.m @ T(p[0], p[1] - 1.0, p[2])).translation
        B.point(d.col, tuple(q), 3.2 * i, "#ffb45e", rayon=0.45)


def _decor(scene, collection, brouillard, haut="#0c0b22", horizon="#1e1b45", force=1.0, hemi="#8088d8", sol="#4a3f66"):
    d = decors.Decor(scene, collection, True)
    d.portee = 400
    d.arbre_lumieres = False
    B.ciel(scene, haut, horizon, sol_hemi=sol, ciel_hemi=hemi, force_hemi=force)
    geo.regler_brouillard(*brouillard[:3], **(brouillard[3] if len(brouillard) > 3 else {}))
    return d


# =====================================================================================
# le Géant de pierre
# =====================================================================================
class Geant:
    """Morceaux rigides, chacun un objet : pose = {morceau: matrice dans le repère du Géant}."""

    def __init__(self, col):
        self.obs = {}
        for nom, dessin in self._dessins().items():
            lot = geo.Lot(f"geant-{nom}")
            q = B.Briques(lot)
            q.seg = 2
            dessin(q)
            self.obs[nom] = lot.objet(col)
        self.mot = [0.0, 0.0, 0.0]

    # ---------- formes (origine de chaque morceau = son articulation)
    def _dessins(self):
        def bassin(b):
            roche(b, (9, 4.2, 6.4), (0, 0, 0), "gb", GEANT, mousse=0.1)

        def torse(b):
            roche(b, (10.4, 4.6, 7.4), (0, 1.9, 0), "gt", GEANT, mousse=0.08)
            roche(b, (14.6, 7.4, 8.8), (0, 6.6, 0), "gu", GEANT, r=1.1, pas=3.3, mousse=0.2)
            for i, (x, y) in enumerate(((-3.6, 10.6), (3.4, 10.5), (4.8, 10.3), (-5.0, 10.3))):
                b.bloc((2.2, 0.9, 2.4), (x, y, -1.4 + i * 0.7), MOUSSE[i % 3], r=0.35, rug=1.0)

        def tete(b):
            roche(b, (7.4, 6.0, 6.4), (0, 2.7, 1.0), "gh", GEANT, r=0.9, pas=2.5, mousse=0.18)
            z = 4.42
            b.bloc((6.6, 2.5, 0.7), (0, 2.95, z - 0.1), "#3b3440", r=0.4)                         # orbites
            b.bloc((1.5, 1.5, 1.5), (0, 1.9, z + 0.35), GEANT[3], r=0.4, rug=0.95)                # nez
            b.bloc((4.2, 0.42, 0.5), (0, 0.62, z + 0.05), "#3b3440", r=0.16)                      # bouche
            for x in (-1.45, -0.5, 0.45, 1.4):                                                    # dents plates, de travers
                b.bloc((0.7, 0.5, 0.45), (x, 0.55 + 0.06 * math.sin(9 * x), z + 0.14), "#e9dfcc", r=0.1, rot=(0, 0, 0.12 * math.sin(7 * x)))
            for s in (-1, 1):
                b.bloc((1.3, 2.2, 2.2), (s * 4.0, 2.4, 0.6), GEANT[2], r=0.4, rug=0.95)
            for x, z_ in ((-1.6, 0.2), (0.6, 1.4), (1.9, -0.6)):                                  # touffe d'herbe
                for k in range(4):
                    b.bloc((0.22, 1.2, 0.22), (x + (k - 1.5) * 0.28, 6.3, z_), MOUSSE[k % 3], r=0.08, rot=(0, 0, (1.5 - k) * 0.22))

        def bras(s):
            def f(b):
                roche(b, (6.0, 5.4, 6.0), (s * 0.4, 0.3, 0), f"ge{s}", GEANT, r=1.0, mousse=0.35)
                roche(b, (4.6, 5.0, 4.6), (0, -3.9, 0), f"gb{s}", GEANT, mousse=0.06)
            return f

        def avant(s):
            def f(b):
                roche(b, (5.6, 6.2, 5.6), (0, -3.0, 0), f"ga{s}", GEANT, mousse=0.12)
                roche(b, (6.0, 3.6, 5.6), (0, -7.6, 0), f"gp{s}", GEANT, r=0.8, mousse=0.0)
                for i in range(4):                                                               # doigts repliés
                    b.bloc((1.35, 3.0, 1.9), ((i - 1.5) * 1.45, -8.5, 2.5), choisir(GEANT, f"gd{s}{i}"), r=0.45, rug=0.95)
                b.bloc((1.6, 2.8, 1.6), (-s * 3.0, -7.4, 1.9), GEANT[3], r=0.5, rug=0.95)
            return f

        def cuisse(b):
            roche(b, (4.8, 6.0, 5.2), (0, -2.5, 0), "gc", GEANT)

        def tibia(b):
            roche(b, (5.2, 5.0, 5.4), (0, -2.4, 0), "gi", GEANT, mousse=0.1)
            roche(b, (6.0, 2.2, 7.8), (0, -5.4, 1.0), "gf", GEANT, r=0.6, mousse=0.2)

        def oeil(b):
            b.maille(geo.sphere(1.0, 28, 20), c="#ffc247", rug=0.25, emissif="#ffa51f", force=1.5, echelle=(1.02, 1.02, 0.42))

        def pupille(b):
            b.bloc((0.62, 0.95, 0.3), (0, 0, 0), "#2a1408", r=0.14, rug=0.2)
            b.bloc((0.22, 0.24, 0.1), (0.16, 0.26, 0.17), "#ffffff", r=0.05, emissif="#ffffff")

        def paupiere(b):
            b.bloc((2.5, 2.3, 0.8), (0, 1.15, 0), GEANT[0], r=0.3, rug=0.95)

        def sourcil(b):
            b.bloc((3.2, 1.0, 1.5), (0, 0, 0), GEANT[4], r=0.35, rug=0.95)
            b.bloc((1.4, 0.4, 1.2), (0.6, 0.5, 0), MOUSSE[0], r=0.18, rug=1.0)

        def epee_(b):
            epee_geant(b.lot, b.m)
        q = {"bassin": bassin, "torse": torse, "tete": tete, "epee": epee_}
        for n, s in (("G", -1), ("D", 1)):
            q.update({f"bras{n}": bras(s), f"avant{n}": avant(s), f"cuisse{n}": cuisse, f"tibia{n}": tibia, f"oeil{n}": oeil, f"pupille{n}": pupille, f"paupiere{n}": paupiere, f"sourcil{n}": sourcil})
        return q

    # ---------- poses
    @staticmethod
    def articule(y=0.0, avance=0.0, penche=0.0, tourne=0.0, bassin=0.0, tete=(0, 0, 0), brasG=(0, 0), brasD=(0, 0), coudeG=0.0, coudeD=0.0, jambeG=0.0, jambeD=0.0, genouG=0.0, genouD=0.0):
        """Angles en radians ; bras = (vers l'avant, écartement) ; penche > 0 = vers l'avant (+z)."""
        m = {}
        m["bassin"] = T(0, 13.0 + y, avance) @ R(bassin, 0, 0)
        m["torse"] = m["bassin"] @ T(0, 1.9, 0) @ R(penche - bassin, tourne, 0)
        m["tete"] = m["torse"] @ T(0, 9.6, 2.6) @ R(-penche * 0.75 + tete[0], tete[1], tete[2])
        for n, s, b_, c, j, g in (("G", -1, brasG, coudeG, jambeG, genouG), ("D", 1, brasD, coudeD, jambeD, genouD)):
            m[f"bras{n}"] = m["torse"] @ T(s * 9.0, 7.6, 0) @ R(-b_[0], 0, 0) @ R(0, 0, s * b_[1])
            m[f"avant{n}"] = m[f"bras{n}"] @ T(0, -6.0, 0) @ R(-c, 0, 0)
            m[f"cuisse{n}"] = m["bassin"] @ T(s * 2.9, -1.0, 0) @ R(-j - bassin, 0, 0)
            m[f"tibia{n}"] = m[f"cuisse{n}"] @ T(0, -5.4, 0) @ R(g, 0, 0)
        return m

    @classmethod
    def pose(cls, nom, f):
        a = cls.articule
        if nom == "debout":
            r = 0.03 * math.sin(f * 0.07)
            return a(penche=0.16 + r, brasG=(0.1 + r, 0.2), brasD=(0.1 - r, 0.2), coudeG=0.4, coudeD=0.4)
        if nom == "menace":                                  # un poing levé
            return a(penche=0.22, tourne=-0.2, brasD=(2.5, 0.25), coudeD=0.9, brasG=(0.3, 0.3), coudeG=0.7, jambeG=0.35, genouG=0.35, jambeD=-0.15, y=-0.3)
        if nom == "frappe":                                  # le poing D s'écrase au sol devant lui
            return a(y=-3.6, penche=1.2, tourne=-0.2, brasD=(1.72, -0.12), coudeD=0.0, brasG=(-0.3, 0.45), coudeG=0.9, jambeG=1.23, genouG=1.23, jambeD=-0.5, genouD=0.45, tete=(-0.1, 0.1, 0))
        if nom == "court":
            c = math.sin(f * 0.24)
            return a(y=-1.9 + 0.7 * abs(math.cos(f * 0.24)), penche=0.42, tourne=0.12 * c, brasG=(1.0 * c + 0.4, 0.2), brasD=(-1.0 * c + 0.4, 0.2), coudeG=1.0, coudeD=1.0,
                     jambeG=-0.75 * c + 0.15, jambeD=0.75 * c + 0.15, genouG=0.55 + 0.55 * c, genouD=0.55 - 0.55 * c)
        if nom == "oeil":                                    # à quatre pattes, la tête au ras du sol
            return a(y=-9.6, penche=1.5, bassin=0.9, brasG=(1.6, 0.45), brasD=(1.6, 0.45), coudeG=0.0, coudeD=0.0, jambeG=0.5, jambeD=0.5, genouG=2.0, genouD=2.0, tete=(-0.3, 0, 0))
        if nom == "terre":
            h = math.pi / 2
            m = {"torse": T(0, 4.35, -4.0) @ R(h, 0, 0.0), "tete": T(0.6, 0.65, 10.2) @ R(-0.04, 0.22, 0.05), "bassin": T(-0.5, 3.35, -8.0) @ R(h, 0.12, 0)}
            for n, s in (("G", -1), ("D", 1)):
                m[f"bras{n}"] = T(s * 12.2, 3.0, 4.2) @ R(0, s * 0.45, 0) @ R(-h, 0, 0) @ R(0, s * 0.3, 0)
                m[f"avant{n}"] = T(s * 15.0, 2.9, 11.0) @ R(0, s * (-0.55 if s < 0 else -0.75), 0) @ R(-h, 0, 0)
                m[f"cuisse{n}"] = T(s * 3.7, 2.7, -11.4) @ R(0, -s * 0.2, 0) @ R(h, 0, 0)
                m[f"tibia{n}"] = T(s * 5.2, 2.9, -18.2) @ R(0, -s * 0.4, 0) @ R(h, 0, 0) @ R(0, s * 1.45, 0)
            return m
        raise ValueError(f"pose du Géant inconnue : {nom}")

    def poser(self, g, f, u):
        p = g.get("pose", "debout")
        if isinstance(p, dict):                              # {"de", "a", "u"} : les morceaux se rassemblent (ou s'écroulent) l'un après l'autre
            A, C = self.pose(p["de"], f), self.pose(p["a"], f)
            a, z = p.get("u", (0.1, 0.9))
            if p.get("souple"):                              # d'un bloc, sans se démonter (lever le poing, frapper) ; "chute" : départ lent, arrivée sèche
                k = max(0.0, min(1.0, (u - a) / max(1e-6, z - a)))
                k = k ** 3 if p["souple"] == "chute" else k * k * (3 - 2 * k)
                m = {n: _entre(A[n], C[n], k) for n in A}
            ordre = [] if p.get("souple") else ["bassin", "cuisseG", "tibiaG", "cuisseD", "tibiaD", "torse", "brasG", "brasD", "avantG", "avantD", "tete"]
            m = m if p.get("souple") else {}
            for i, n in enumerate(ordre):
                r = 0.45 * i / (len(ordre) - 1)
                k = max(0.0, min(1.0, ((u - a) / max(1e-6, z - a) - r) / 0.55))
                k = k * k * (3 - 2 * k)
                qa, qc = A[n].to_quaternion(), C[n].to_quaternion()
                pos = A[n].translation.lerp(C[n].translation, k)
                m[n] = T(pos.x, pos.y + 2.5 * math.sin(math.pi * k), pos.z) @ qa.slerp(qc, k).to_matrix().to_4x4()
        else:
            m = self.pose(p, f)
        x, z = g.get("pos", (0, 0)) if not isinstance(g.get("pos"), dict) else [valeur({**g["pos"], "de": g["pos"]["de"][i], "a": g["pos"]["a"][i]}, u) for i in (0, 1)]
        base = T(x, 0, z) @ R(0, math.radians(g.get("rot", 0)), 0)
        yeux, humeur, (rx, ry) = valeur(g.get("yeux", 1.0), u), valeur(g.get("humeur", 1.0), u), g.get("regard", (0, 0))
        if yeux > 0.3 and (f + 20) % 97 < 5:
            yeux *= 0.15
        for n, s in (("G", -1), ("D", 1)):
            q = m["tete"] @ T(s * 1.75, 3.0, 4.35)
            m[f"oeil{n}"] = q @ S(1, max(0.05, min(1, yeux * 1.4)), 1 if yeux > 0.04 else 0.02)
            m[f"pupille{n}"] = q @ T(0.38 * rx, 0.3 * ry, 0.36 if yeux > 0.12 else -0.6) @ S(1, min(1, yeux * 1.3), 1)
            m[f"paupiere{n}"] = q @ T(0, -1.05 + 2.1 * yeux - 0.25 * humeur, 0.2) @ R(0, 0, 0)
            m[f"sourcil{n}"] = m["tete"] @ T(s * 1.8, 4.75 - 0.3 * humeur + 0.1 * (1 - humeur), 4.55) @ R(0, 0, s * (0.42 * humeur - 0.24 * (1 - humeur))) @ S(s, 1, 1)
        e = g.get("epee", True)
        m["epee"] = m["torse"] @ T(0, 6.2, -4.3) @ R(-math.pi / 2, 0, 0) @ R(0.12, 0.35, 0.08)
        self.obs["epee"].hide_render = not e
        for n, ob in self.obs.items():
            ob.matrix_world = geo.vers_blender(base @ m[n])
        t = (base @ m["tete"]).translation
        self.mot[:] = [t.x, t.y + g.get("motHaut", 8.6), t.z + 1.0]


def epee_geant(lot, m):
    """Vieille épée de joueur, plantée : la garde à y = 2,3, la lame part vers le bas ; un ruban rouge usé."""
    _o(lot, (0.62, 5.0, 0.2), m @ T(0, -0.2, 0), "#cfd8e2", 0.07, 0.28, 0.55)
    _o(lot, (0.16, 4.6, 0.24), m @ T(0, -0.2, 0), "#9aa7b6", 0.03, 0.4, 0.5)
    _o(lot, (2.1, 0.4, 0.5), m @ T(0, 2.4, 0), "#e2b23c", 0.12, 0.35, 0.5)
    _o(lot, (0.4, 1.7, 0.4), m @ T(0, 3.4, 0), "#5b3a22", 0.1)
    for i in range(3):
        _o(lot, (0.46, 0.16, 0.46), m @ T(0, 2.95 + 0.45 * i, 0), "#7a4e2c", 0.05)
    lot.ajouter(geo.sphere(0.36, 18, 12), m @ T(0, 4.45, 0), geo.matiere("#e2b23c", 0.35, 0.5))
    for i, (x, a) in enumerate(((0.45, 0.5), (0.95, 0.95), (1.5, 1.2))):
        _o(lot, (0.42, 0.85, 0.08), m @ T(x, 2.75 - 0.18 * i, 0.12) @ R(0, 0.2 * i, a), "#d8342c" if i % 2 == 0 else "#b52a24", 0.03, 0.95)


# =====================================================================================
# objets
# =====================================================================================
def fromage(lot, m, trou=None):
    """Quartier de fromage à trous, pointe vers +z ; origine à la base, 1,3 de haut."""
    j, c = "#ffd257", "#f0a93a"
    lot.ajouter(decoupe([(-1.0, -1.0), (1.0, -1.0), (0.0, 1.0)], 1.1), m @ T(0, 0.55, 0) @ R(math.pi / 2, 0, 0), geo.matiere(j, 0.6))
    _o(lot, (2.05, 1.12, 0.16), m @ T(0, 0.55, -1.05), c, 0.05, 0.7)
    for (x, y, r) in ((0.28, 0.62, 0.17), (0.62, 0.32, 0.12), (0.42, 0.9, 0.1)):          # trous sur les deux côtés
        for s in (-1, 1):
            z = 1.0 - 2.0 * x
            lot.ajouter(geo.sphere(r, 14, 10), m @ T(s * x, y, z) @ R(0, s * 1.107, 0) @ S(1, 1, 0.25), geo.matiere("#d9962c", 0.8))
    for (x, z, r) in ((0.1, -0.35, 0.2), (-0.38, -0.7, 0.14), (0.42, -0.75, 0.11)):
        lot.ajouter(geo.sphere(r, 14, 10), m @ T(x, 1.1, z) @ S(1, 0.2, 1), geo.matiere("#d9962c", 0.8))


def fleche(lot, m):
    """Flèche le long de +x, pointe en x = 1,7."""
    _o(lot, (3.2, 0.13, 0.13), m, BOIS3, 0.04)
    lot.ajouter(geo.cylindre(0.0, 0.24, 0.6, 4), m @ T(1.75, 0, 0) @ R(0, 0, -math.pi / 2), geo.matiere("#dfe6ee", 0.3, 0.5))
    for a in range(3):
        _o(lot, (0.75, 0.36, 0.05), m @ T(-1.3, 0, 0) @ R(a * 2.094, 0, 0) @ T(0, 0.2, 0), "#e8504a" if a else "#fbf1dc", 0.02)


def chauve_souris(lot, m, a=0.4):
    """Chauve-souris, face à +z ; a = angle des ailes."""
    n, w = "#5f4a80", "#8a69b8"
    _o(lot, (0.75, 0.8, 0.65), m, n, 0.24, 0.95)
    for s in (-1, 1):
        _o(lot, (0.24, 0.5, 0.12), m @ T(s * 0.25, 0.52, 0) @ R(0, 0, -s * 0.2), n, 0.05)
        lot.ajouter(geo.disque(0.17, 18), m @ T(s * 0.18, 0.1, 0.335), geo.matiere("#ffe066", 0.5, 0, "#ffd84a", 2.2))
        lot.ajouter(geo.disque(0.075, 12), m @ T(s * 0.16, 0.1, 0.342), geo.matiere("#1d1a22", 0.6))
        _o(lot, (0.09, 0.18, 0.06), m @ T(s * 0.12, -0.24, 0.33), "#ffffff", 0.02)
        q = m @ T(s * 0.32, 0.12, 0) @ R(0, 0, s * a)
        _o(lot, (1.0, 0.75, 0.08), q @ T(s * 0.5, -0.1, 0), w, 0.03, 0.95)
        q = q @ T(s * 1.0, 0.05, 0) @ R(0, 0, -s * a * 1.3)
        _o(lot, (0.85, 0.6, 0.07), q @ T(s * 0.4, -0.12, 0), w, 0.03, 0.95)
        _o(lot, (1.0, 0.1, 0.1), q @ T(s * 0.35, 0.2, 0), n, 0.03)


def casque_bleu(lot, m):
    """Casque cabossé de SirPoulet, posé au sol."""
    fer = lambda t, q, c="#b4bfcd", r=0.12: _o(lot, t, m @ T(*q), c, r, 0.42, 0.25)
    fer((1.5, 1.5, 1.5), (0, 0.78, 0), r=0.34)
    fer((1.2, 0.62, 0.3), (0, 0.42, 0.7), "#9aa6b6", 0.1)                                     # mentonnière
    fer((1.22, 0.24, 0.12), (0, 0.9, 0.74), "#1a1624", 0.05)                                  # fente des yeux
    fer((1.6, 0.18, 1.6), (0, 1.16, 0), "#e2b23c", 0.07)
    for x in (-0.3, 0, 0.3):
        fer((0.09, 0.32, 0.06), (x, 0.42, 0.85), "#1a1624", 0.02)
    for i in range(6):
        _o(lot, (0.3, 0.72 - 0.04 * i, 0.44), m @ T(0, 1.85 - 0.04 * i * i, 0.5 - i * 0.28) @ R(-0.25 - 0.18 * i, 0, 0), "#348ed7" if i % 2 else "#2c79b8", 0.1, 0.95)


def tablier(lot, m, e=1.0, c="#a8683a"):
    """Tablier de forgeron pendu par son lien ; origine = le clou, face à +z ; e = 1 : 4,4 de haut."""
    f = geo.assombrir(c, 0.7)
    m = m @ S(e)
    for s in (-1, 1):                                                                       # tour de cou
        _o(lot, (0.16, 1.25, 0.1), m @ T(s * 0.4, -0.5, 0) @ R(0, 0, s * 0.68), f, 0.04)
    bord = [(0.85, -0.95), (0.9, -1.5), (1.02, -1.95), (1.3, -2.3), (1.5, -2.6), (1.58, -3.4), (1.6, -4.1), (1.45, -4.5), (1.1, -4.75), (0.5, -4.86)]   # moitié droite, de haut en bas
    tour = [(-x, y) for x, y in bord] + bord[::-1]
    lot.ajouter(decoupe(tour, 0.2), m, geo.matiere(c, 0.95))
    lot.ajouter(decoupe([(x * 1.05, -2.9 + (y + 2.9) * 1.03) for x, y in tour], 0.12), m @ T(0, 0, -0.03), geo.matiere(f, 0.95))
    for s in (-1, 1):                                                                       # coutures claires
        for i in range(6):
            _o(lot, (0.07, 0.22, 0.05), m @ T(s * 1.36, -2.65 - 0.33 * i, 0.12), "#f0d9a0", 0.02)
        _o(lot, (1.0, 0.15, 0.1), m @ T(s * 1.75, -2.55, -0.02) @ R(0, 0, -s * 1.0), f, 0.04)
        _o(lot, (0.18, 0.18, 0.1), m @ T(s * 0.62, -1.2, 0.12), "#e2b23c", 0.05, 0.4, 0.5)
    _o(lot, (1.5, 1.0, 0.12), m @ T(0, -3.35, 0.12), geo.assombrir(c, 0.84), 0.06, 0.95)     # poche
    _o(lot, (1.56, 0.14, 0.12), m @ T(0, -2.88, 0.16), "#f0d9a0", 0.03)
    for (x, y) in ((-0.85, -4.0), (0.7, -4.1), (0.2, -1.9)):                                 # brûlures d'étincelles
        lot.ajouter(geo.disque(0.11, 10), m @ T(x, y, 0.17), geo.matiere("#3a2415", 1.0))


def _entre(A, C, k):
    return T(*A.translation.lerp(C.translation, k)) @ A.to_quaternion().slerp(C.to_quaternion(), k).to_matrix().to_4x4()


def objet(lot, type_, c, base):
    if type_ in ("lanterne-mine", "lanterne-eteinte"):
        on = type_ == "lanterne-mine"
        for s in (-1, 1):
            _o(lot, (0.07, 0.5, 0.07), base @ T(s * 0.2, -0.2, 0) @ R(0, 0, s * 0.5), "#2f3138", 0.02, 0.5, 0.4)
        _o(lot, (0.95, 0.2, 0.95), base @ T(0, -0.52, 0), "#3a3d47", 0.07, 0.5, 0.4)
        _o(lot, (0.6, 0.85, 0.6), base @ T(0, -1.02, 0), "#ffe2a0" if on else "#4f5a70", 0.12, 0.3, 0.0, "#ffbe5c" if on else None)
        for sx in (-1, 1):
            for sz in (-1, 1):
                _o(lot, (0.11, 0.9, 0.11), base @ T(sx * 0.36, -1.02, sz * 0.36), "#3a3d47", 0.03, 0.5, 0.4)
        _o(lot, (0.95, 0.2, 0.95), base @ T(0, -1.52, 0), "#3a3d47", 0.07, 0.5, 0.4)
        if not on:                                          # filet de fumée
            for i in range(4):
                lot.ajouter(geo.sphere(0.13 + 0.05 * i, 12, 8), base @ T(0.14 * math.sin(i * 1.7), 0.05 + 0.4 * i, 0), geo.matiere("#aab2d8", 1.0))
    elif type_ in ("fromage", "fromage-fleche"):
        fromage(lot, base)
        if type_ == "fromage-fleche":
            fleche(lot, base @ T(-1.55, 0.75, -0.45) @ R(0, 0.12, -0.12))
    elif type_ == "pierre-bleue":
        base = base @ S(0.66)
        cristal(lot, base @ T(0, -0.85, 0), 0.52, 1.9, "#4aa0ff", 1.5)
        cristal(lot, base @ T(0.35, -0.75, 0.1) @ R(0.1, 0, -0.45), 0.28, 1.1, "#7cc4ff", 1.5)
        cristal(lot, base @ T(-0.35, -0.75, 0.05) @ R(0.05, 0, 0.5), 0.26, 0.95, "#2f7fe8", 1.5)
    elif type_ == "cristaux":
        grappe(lot, base, "ob")
    elif type_ == "epee-geant":
        epee_geant(lot, base @ T(0, 3.4, 0) @ R(math.pi, 0, 0))     # tenue par la poignée, lame en l'air
    elif type_ == "epee-sol":
        epee_geant(lot, base @ T(0, 0.3, 0) @ R(math.pi / 2, 0, 0))
    elif type_ == "tablier-grand":
        tablier(lot, base, 1.0)
    elif type_ == "tablier-petit":                          # au mur
        tablier(lot, base, 0.5, "#d08a4c")
    elif type_ == "tablier-petit-tenu":                     # tenu à deux mains par le haut
        tablier(lot, base @ T(0, 0.75, 0.3), 0.5, "#d08a4c")
    elif type_ == "fleche":
        fleche(lot, base)
    elif type_ == "chauve-souris":
        chauve_souris(lot, base)
    elif type_ == "casque-bleu":
        casque_bleu(lot, base)
    elif type_ == "rocher":
        b = B.Briques(lot)
        b.pile = [base]
        roche(b, (4.6, 3.6, 3.4), (0, 1.7, 0), "ro", c.split(",") if c else ROCHE_CLAIRE, r=0.8, pas=1.7, mousse=0.0, ep=0.2)
        roche(b, (2.4, 1.9, 2.2), (2.6, 0.9, 0.5), "rp", ROCHE_CLAIRE, r=0.5, pas=1.4, ep=0.16)
    elif type_ == "eboulis":                                # éclats autour du poing
        for i in range(16):
            a = i * 0.39 + random(f"eb{i}")
            r, h = 3.2 + 2.4 * random(f"er{i}"), 0.5 + 1.0 * random(f"eh{i}")
            _o(lot, (h, h, h), base @ T(r * math.sin(a), 0.3 + 2.6 * random(f"ey{i}"), r * math.cos(a)) @ R(a, 2 * a, a), ROCHE_CLAIRE[i % 5], 0.12, 0.95)
    elif type_ == "wagonnet":
        _o(lot, (3.4, 1.9, 4.4), base @ T(0, 2.1, 0), "#59606f", 0.2, 0.5, 0.4)
        for y in (1.4, 2.95):
            _o(lot, (3.7, 0.3, 4.7), base @ T(0, y, 0), "#3a3d47", 0.08, 0.5, 0.4)
        for s in (-1, 1):
            for z in (-1.3, 1.3):
                lot.ajouter(geo.cylindre(0.62, 0.62, 0.3, 18), base @ T(s * 1.35, 0.95, z) @ R(0, 0, math.pi / 2), geo.matiere("#2b2d35", 0.5, 0.4))
        for i in range(9):
            _o(lot, (1.1, 0.9, 1.1), base @ T(-1.0 + (i % 3) * 1.0, 3.1, -1.4 + 1.4 * (i // 3)) @ R(i, i * 2, 0), ROCHE_CLAIRE[i % 5], 0.2, 0.95)
        for i, (x, z) in enumerate(((-0.5, 0.8), (0.7, -0.4), (0.1, -1.4))):
            cristal(lot, base @ T(x, 3.2, z) @ R(0.3 * i, 0, 0.35 - 0.3 * i), 0.38, 1.6, BLEUS[i], 1.2)
    elif type_ == "pioche":
        _o(lot, (0.22, 4.0, 0.22), base @ T(0, 2.0, 0), BOIS3, 0.06)
        for s in (-1, 1):
            _o(lot, (1.35, 0.36, 0.34), base @ T(s * 0.62, 3.85, 0) @ R(0, 0, -s * 0.28), "#8d93a3", 0.1, 0.4, 0.5)
    elif type_ == "bourse":
        lot.ajouter(geo.sphere(0.55, 18, 12), base @ S(1, 0.95, 0.9), geo.matiere("#a5713f", 0.95))
        _o(lot, (0.5, 0.35, 0.45), base @ T(0, 0.55, 0), "#a5713f", 0.12, 0.95)
        _o(lot, (0.6, 0.12, 0.55), base @ T(0, 0.45, 0), "#e2b23c", 0.05)
    else:
        raise ValueError(f"objet inconnu : {type_}")


# =====================================================================================
# décors
# =====================================================================================
def gouffre(scene, collection, ponts=4, lampe=None, texte=None, **_):
    d = _decor(scene, collection, ("#2b56c8", 55, 330, {"haut": -28, "bas": -150}), "#0b0a20", "#2348a8", 1.15)
    b, col = d.b, d.col
    mods = [_modele(col, f"gp{v}", _colonne(v, 13, 62)) for v in range(5)]
    for et, (y, rayon) in enumerate(((2, 33), (-58, 30), (-118, 26))):                     # la paroi, ouverte du côté de la caméra
        for i in range(17):
            a = math.radians(-205 + i * 230 / 16) - math.pi / 2 + math.radians(90)
            a = math.radians(65 + i * 230 / 16)                                              # 0 = +z ; de 65° à 295° en passant par le fond
            r = rayon + 4 * (random(f"gr{et}{i}") - 0.5)
            _instance(col, mods[(i * 2 + et) % 5], T(r * math.sin(a), y, r * math.cos(a)) @ R(0, a + math.pi, 0))
    st = [_modele(col, f"gs{v}", _stalactite(v)) for v in range(3)]
    for i in range(12):
        _instance(col, st[i % 3], T((random(f"gx{i}") - 0.5) * 54, 50 - 6 * random(f"gy{i}"), -26 + 26 * random(f"gz{i}")) @ S(1.2 + 0.9 * random(f"ge{i}")))

    def pont(p, a, l, cle, lanternes=2, wagon=False):
        with b.groupe(p, (0, a, 0)):
            creux = lambda x: -1.1 * (1 - (2 * x / l) ** 2)
            n = int(l / 1.05)
            for i in range(n):
                x = (i + 0.5) * l / n - l / 2
                if random(f"{cle}m{i}") < 0.05 and abs(x) > 4:
                    continue
                b.bloc((l / n - 0.13, 0.28, 4.4 + 0.5 * random(f"{cle}l{i}")), (x, creux(x) - 0.16, 0.2 * (random(f"{cle}z{i}") - 0.5)), choisir([BOIS2, BOIS3, "#96633a"], f"{cle}c{i}"), r=0.07, rug=0.95)
            for s in (-1, 1):
                k = 9
                for i in range(k):
                    x = (i + 0.5) * l / k - l / 2
                    b.bloc((0.3, 2.6, 0.3), (x, creux(x) + 1.1, s * 2.1), BOIS, r=0.06)
                for i in range(24):                                                          # cordes
                    x = (i + 0.5) * l / 24 - l / 2
                    pe = math.atan2(creux(x + 0.5) - creux(x - 0.5), 1)
                    for y in (1.35, 2.3):
                        b.bloc((l / 24 + 0.08, 0.13, 0.13), (x, creux(x) + y, s * 2.1), "#d8c49a", r=0.04, rot=(0, 0, pe), rug=1.0)
            for i in range(lanternes):
                x = (i + 0.5) * l / lanternes - l / 2 + (0.08 * l if lanternes > 1 else 0)
                b.bloc((0.3, 5.6, 0.3), (x, creux(x) + 2.6, -2.2), BOIS, r=0.06)
                b.bloc((0.2, 0.2, 1.2), (x, creux(x) + 5.3, -1.8), BOIS, r=0.05)
                _lanterne(b, d, (x, creux(x) + 5.2, -1.4), True, 26)
            if wagon:
                objet(b.lot, "wagonnet", None, b.m @ T(l * 0.2, creux(l * 0.2), 0) @ R(0, math.pi / 2, 0) @ S(0.95))
    PONTS = [((0, PONT_Y + 1.1, 0), 0.0, 66, 2, False), ((3, -17, -9), 0.42, 66, 3, True), ((-3, -35, -6), -0.5, 62, 2, False), ((2, -56, -10), 0.22, 60, 2, True)]
    for i, (p, a, l, n, w) in enumerate(PONTS[:ponts]):
        pont(p, a, l, f"po{i}", n, w)
    # échafaudages, échelles
    for i, (x, y, z, a) in enumerate(((-24, -10, -19, 0.8), (23, -28, -20, -0.75), (-22, -48, -17, 0.8), (22, 9, -22, -0.7))):
        with b.groupe((x, y, z), (0, a, 0)):
            b.bloc((9, 0.4, 6), (0, 0, 1), BOIS2, r=0.08)
            for s in (-1, 1):
                b.bloc((0.45, 8, 0.45), (s * 4, 3.6, 3.4), BOIS, r=0.08)
                b.bloc((0.4, 6, 0.4), (s * 3.4, -2.4, 1.2), BOIS, r=0.08, rot=(0.7, 0, 0))
            b.bloc((9.4, 0.5, 0.5), (0, 7.4, 3.4), BOIS, r=0.08)
            _lanterne(b, d, (2.0, 7.1, 3.4), True, 30)
            for s in (-1, 1):
                b.bloc((0.22, 18, 0.22), (-2.4 + s * 0.8, -9, 4.1), BOIS3, r=0.05)
            for k in range(14):
                b.bloc((1.6, 0.18, 0.18), (-2.4, -17 + k * 1.3, 4.1), BOIS3, r=0.04)
            objet(b.lot, "caisse" if False else "wagonnet", None, b.m @ T(1.6, -0.5, 0.6) @ R(0, 0.4, 0) @ S(0.8)) if i % 2 else V.objet(b.lot, "tonneau", None, b.m @ T(1.6, 0.2, 0.6))
    # treuil : une corde et sa nacelle, dans le vide
    b.bloc((0.2, 58, 0.2), (13.5, 20, -13), "#d8c49a", r=0.05)
    V.objet(b.lot, "tonneau", None, T(13.5, -10.8, -13) @ S(1.25))
    # le fond : lac de cristaux
    b.plan_sol((120, 120), (0, -112, 0), "#1c3f9a", mat=geo.matiere("#1c3f9a", 0.3, 0, "#2f6fe0", 0.9))
    for i in range(34):
        a, r = i * 2.4, 3.6 * math.sqrt(i + 0.5)
        grappe(b.lot, T(r * math.sin(a), -112, -6 + r * math.cos(a)) @ R(0, a, 0), f"fo{i}", 2.6 + 2.6 * random(f"fe{i}"), 6, 2.6)
    for i in range(20):                                                                    # et le long des parois, de plus en plus haut
        a = math.radians(80 + 200 * random(f"wa{i}"))
        y = -100 + 92 * (i / 20) ** 1.2
        grappe(b.lot, T(27 * math.sin(a), y, 27 * math.cos(a)) @ R(0, a + math.pi, 0) @ R(0.9, 0, 0), f"wp{i}", 1.3 + 0.9 * random(f"we{i}"), 6, 1.8)
    for p, i, c in (((0, -92, -4), 14000, "#4a96ff"), ((-14, -60, -4), 2600, "#6ab4ff"), ((14, -34, -2), 1500, "#8fb8ff"), ((0, 32, 20), 2600, "#c9c4ff"), ((-6, 6, 24), 420, "#ffd9b0")):
        B.point(col, p, i, c, rayon=3.0)
    _lampes(d, lampe)
    return d


def _tunnel(b, z0, z1, l=11.0, h=10.0, cle="tu", tons=ROCHE):
    """Parois, plafond et sol bosselé le long de z."""
    s0 = b.seg
    b.seg = 1
    n = max(1, int(abs(z1 - z0) / 3.4))
    pz = (z1 - z0) / n
    for i in range(n):
        z = z0 + (i + 0.5) * pz
        for s in (-1, 1):
            for j in range(4):
                e = 1.3 * random(f"{cle}e{s}{i}{j}")
                b.bloc((4, h / 3.6, abs(pz) + 0.35), (s * (l / 2 + 2 + 0.75 - e), (j + 0.5) * h / 3.6 - 0.3, z + 0.4 * (random(f"{cle}z{s}{i}{j}") - 0.5)), choisir(tons, f"{cle}c{s}{i}{j}"), r=0.5, rot=(0, 0, 0.1 * (random(f"{cle}r{s}{i}{j}") - 0.5)), rug=0.95)
        for j in range(4):
            b.bloc((l / 3.4, 3, abs(pz) + 0.35), ((j - 1.5) * l / 3.6, h + 1.5 + 0.9 * random(f"{cle}p{i}{j}"), z), choisir(tons, f"{cle}q{i}{j}"), r=0.5, rug=0.95)
        for j in range(3):
            b.bloc((l / 3 + 0.2, 1.0, abs(pz) + 0.2), ((j - 1) * l / 3, -0.52 + 0.12 * random(f"{cle}s{i}{j}"), z), choisir(tons[:3], f"{cle}t{i}{j}"), r=0.18, rug=1.0)
    b.seg = s0


def couloir(scene, collection, genre="bois", lanternes=True, noir=False, chauves=None, enfonce=None, fleches=False, lampe=None, texte=None, **_):
    d = _decor(scene, collection, ("#0d1030" if noir else "#171433", 22, 78), "#05060f", "#0d1030", 0.55 if noir else 0.9, "#6f8cff" if noir else "#8088d8")
    b, col = d.b, d.col
    dalles = genre == "dalles"
    _tunnel(b, 22, -74, tons=ROCHE if not dalles else ["#686a82", "#767990", "#5c5e76", "#82859b", "#6e7088"])
    if not dalles:
        _rails(b, 22, -74)
        for i in range(12):
            _cadre(b, 14 - i * 8)
            if i and i % 2:
                _lanterne(b, d, (1.9 * (-1) ** (i // 2), 8.9, 14 - i * 8), lanternes and not noir, 20)
        for i, (x, z) in enumerate(((-4.6, 3), (4.7, -9), (-4.7, -21), (4.6, -34))):
            grappe(b.lot, T(x, 0, z) @ R(0, i, 0) @ R(0, 0, -0.25 * (1 if x > 0 else -1) * -1), f"ca{i}", 0.62, 6, 1.0)
            if noir or i < 2:
                B.point(col, (x * 0.8, 2.6, z + 0.6), 26 if noir else 18, "#5aa8ff", rayon=0.4)
        objet(b.lot, "pioche", None, T(4.4, 0, 2.4) @ R(-0.12, -0.6, 0.2))
        V.objet(b.lot, "tonneau", None, T(-4.3, 0, -4.4))
    else:
        for i in range(9):                                                                  # deux rangs de dalles, grands motifs gravés
            z = 6 - i * 4.5
            for s, n in ((-1, "gauche"), (1, "droite")):
                bas = 0.24 if enfonce == n and i == 1 else 0.0
                b.bloc((4.5, 0.6, 4.2), (s * 2.4, 0.12 - bas, z), "#a59bab" if (i + (s > 0)) % 2 else "#958ba0", r=0.14, rug=0.95)
                b.maille(geo.anneau(1.0, 1.3, 28), (s * 2.4, 0.43 - bas, z), (-math.pi / 2, 0, 0), "#ff6a3a" if bas else "#6b6178", emissif="#ff5a2a" if bas else None, force=1.6, ombre=False)
                b.bloc((0.36, 0.05, 1.5), (s * 2.4, 0.42 - bas, z), "#6b6178", r=0.02)
        for i in range(9):                                                                  # têtes de pierre sculptées : les flèches sortent de leur bouche
            for s in (-1, 1):
                with b.groupe((s * 5.0, 0, 4 - i * 4.5), (0, -s * math.pi / 2, 0)):
                    b.bloc((2.5, 2.7, 1.2), (0, 4.6, -0.1), "#a59bab", r=0.3, rug=0.95)
                    b.bloc((2.7, 0.5, 0.5), (0, 5.45, 0.5), "#8b8296", r=0.15, rug=0.95)
                    for x in (-0.62, 0.62):
                        b.bloc((0.5, 0.34, 0.12), (x, 4.98, 0.5), "#e8504a", r=0.08, emissif="#ff4a30")
                    b.bloc((1.25, 0.95, 0.2), (0, 3.95, 0.45), "#1a1626", r=0.25)
                    lot_tip = b.m @ T(0, 3.95, 0.25) @ R(0, -math.pi / 2, 0)
                    _o(b.lot, (0.5, 0.2, 0.2), lot_tip @ T(0.15, 0, 0), "#dfe6ee", 0.05, 0.3, 0.5)
        for i in range(3):
            for s in (-1, 1):                                                               # torchères
                with b.groupe((s * 4.75, 0, -1 - i * 13.5 + 2.7)):
                    b.bloc((0.4, 0.5, 0.4), (0, 7.2, 0), "#3a3d47", r=0.08, metal=0.4, rug=0.5)
                    b.maille(geo.cylindre(0.55, 0.3, 0.7, 10), (-s * 0.35, 7.6, 0), c="#3a3d47", rug=0.5, metal=0.4)
                    for k, (h, r, c) in enumerate(((1.3, 0.42, "#ff7a1f"), (0.9, 0.28, "#ffc14a"))):
                        b.maille(prisme(r, h, 6, 0.75), (-s * 0.35, 7.9, 0.12 * k), c=c, emissif=c, force=2.2)
                    B.point(col, (s * 4.0, 8.4, -1 - i * 13.5 + 2.7), 70, "#ffa45c", rayon=0.5)
        for i, (x, y, z, a) in enumerate(((-3.4, 1.4, -2.0, 0.9), (3.5, 1.2, -6.4, 2.3), (0.4, 1.3, -11.0, 1.3))):    # vieilles flèches plantées dans le sol
            fleche(b.lot, T(x, y, z) @ R(0, a, 0) @ R(0, 0, -1.2))
    fonctions = []
    if chauves is not None:
        mods = [_modele(col, f"cs{k}", lambda q, a=a: chauve_souris(q.lot, q.m, a)) for k, a in enumerate((0.75, 0.1, -0.5))]
        nuee = []
        for i in range(38):
            trio = [_instance(col, m, T(0, -500, 0)) for m in mods]
            nuee.append((trio, 9.0 * (random(f"nx{i}") - 0.5), 2.2 + 6.4 * random(f"ny{i}"), 30 * random(f"nz{i}"), 0.95 + 0.5 * random(f"ne{i}")))

        def voler(f):
            k = valeur(chauves, f / max(1, d.duree))
            for i, (trio, x, y, z, e) in enumerate(nuee):
                m = (T(x + 0.5 * math.sin(f * 0.2 + i), y + 0.45 * math.sin(f * 0.33 + 2 * i), -62 + 100 * k + z) if abs(x) > 1.7 or -62 + 100 * k + z < 0 else T(x + (2.6 if x > 0 else -2.6), y, -62 + 100 * k + z)) @ R(0.1, 0.3 * math.sin(f * 0.15 + i), 0.2 * math.sin(f * 0.21 + i)) @ S(e)
                w = (0, 1, 2, 1)[(f // 2 + i) % 4]
                for j, ob in enumerate(trio):
                    ob.hide_render = j != w
                    ob.matrix_world = geo.vers_blender(m)
        fonctions.append(voler)
    if fleches:
        mod = _modele(col, "fl", lambda q: fleche(q.lot, q.m))
        volee = [(_instance(col, mod, T(0, -500, 0)), 1 if i % 2 else -1, 1.6 + 4.2 * random(f"fy{i}"), 4 - 4.5 * (i % 7) + 0.8 * (random(f"fz{i}") - 0.5), random(f"fd{i}")) for i in range(18)]

        if isinstance(fleches, dict):                       # {"devant": z} : devant lui, elles passent au ras du sol ou au-dessus de sa tête (visage libre)
            volee = [(ob, s, (1.0 if i % 4 < 2 else 7.2) if z > fleches["devant"] else y, z, dd) for i, (ob, s, y, z, dd) in enumerate(volee)]

        def tirer(f):
            for ob, s, y, z, dd in volee:
                q = (f / 13 + dd) % 1.0
                ob.matrix_world = geo.vers_blender(T(s * (-6.5 + 13 * q), y, z) @ R(0, 0 if s > 0 else math.pi, 0) @ S(1.1))
        fonctions.append(tirer)
    if noir:
        for z in (15, 2, -14):
            B.point(col, (1.5, 9.0, z), 150, "#7d9cff", rayon=1.5)
    else:                                                    # clarté douce : le ciel n'entre pas dans un couloir fermé
        for z, i in ((18, 130), (4, 90), (-12, 70), (-30, 60)):
            B.point(col, (0, 8.8, z), i, "#e9e6ff" if dalles else "#e8d6ff", rayon=1.6)
    _lampes(d, lampe)
    _animer(d, fonctions)
    return d


def salle(scene, collection, geant=None, or_=True, vides=False, lampe=None, texte=None, **k):
    d = _decor(scene, collection, ("#3a3c78", 45, 200), "#0c0b22", "#3a3c78", 1.05)
    b, col = d.b, d.col
    or_ = k.get("or", or_)
    # sol : grandes plaques
    b.plan_sol((110, 110), (0, -0.25, 0), "#4d4764")
    b.seg = 1
    for i in range(-6, 7):
        for j in range(-6, 6):
            x, z = i * 6.2 + (j % 2) * 3.1, j * 6.0
            if math.hypot(x, z) < 39:
                b.bloc((5.9 - 0.8 * random(f"sl{i}{j}"), 0.7, 5.7), (x, -0.34 + 0.1 * random(f"sy{i}{j}"), z), choisir(["#776f8c", "#6c6481", "#827a96", "#5f5875"], f"sc{i}{j}"), r=0.22, rot=(0, 0.1 * (random(f"sr{i}{j}") - 0.5), 0), rug=0.95)
    b.seg = 3
    mods = [_modele(col, f"sp{v}", _colonne(v, 11, 54)) for v in range(5)]
    for i in range(26):                                                                    # la paroi ronde, sauf la porte (mur sud)
        a = 2 * math.pi * (i + 0.5) / 26
        if math.cos(a) > 0.93:
            continue
        r = 38 + 2.4 * (random(f"sa{i}") - 0.5)
        _instance(col, mods[(i * 3) % 5], T(r * math.sin(a), 0, r * math.cos(a)) @ R(0, a + math.pi, 0))
    st = [_modele(col, f"ss{v}", _stalactite(v)) for v in range(3)]
    for i in range(18):
        a, r = i * 2.4, 7.4 * math.sqrt(i + 0.6)
        _instance(col, st[i % 3], T(r * math.sin(a), 53, r * math.cos(a)) @ S(1.1 + 0.8 * random(f"sq{i}")))
    b.plan_sol((110, 110), (0, 54, 0), "#3d3758")
    # --- mur de la porte, son ouverture, et le couloir de sortie
    b.seg = 1
    for j in range(13):
        for i in range(-5, 5):
            x, y = (i + 0.5) * 3.6 + (j % 2) * 1.2 - 0.6, (j + 0.5) * 3.0
            w = 3.6
            if abs(x) - w / 2 < 3.4 and y - 1.5 < 8.3:                                       # le bloc mord sur l'ouverture : on le rogne
                s = 1 if x >= 0 else -1
                ext = abs(x) + w / 2
                if ext < 4.2:
                    continue
                w = ext - 3.4
                x = s * (3.4 + w / 2)
            b.bloc((w + 0.12, 3.1, 4.6 + 0.9 * random(f"mp{i}{j}")), (x, y, PORTE_Z + 2.2), choisir(ROCHE, f"mc{i}{j}"), r=0.4, rug=0.95)
    b.seg = 3
    for z in (PORTE_Z - 0.6, PORTE_Z + 5.0):
        for s in (-1, 1):
            b.bloc((0.95, 8.6, 0.95), (s * 3.5, 4.3, z), BOIS2, r=0.12)
            b.bloc((1.07, 0.3, 1.07), (s * 3.5, 1.5, z), "#3a3d47", r=0.05, metal=0.4, rug=0.5)
        b.bloc((9.2, 1.05, 1.05), (0, 8.7, z), BOIS2, r=0.12)
    b.bloc((4.6, 1.5, 0.3), (0, 10.4, PORTE_Z - 0.55), BOIS3, r=0.08)
    _texte(b.lot, T(0, 10.4, PORTE_Z - 0.72) @ R(0, math.pi, 0), "SORTIE", 4.0, 1.2)
    _tunnel(b, 39.5, 66, 11.5, 11, "so")
    for i in range(3):
        _cadre(b, 46 + i * 8, 11, 10.2)
    for s in (-1, 1):
        for z in (PORTE_Z - 1.4,):
            with b.groupe((s * 6.6, 0, z)):
                b.maille(geo.cylindre(0.85, 0.5, 1.0, 12), (0, 5.4, 0), c="#3a3d47", rug=0.5, metal=0.4)
                b.bloc((0.4, 5.0, 0.4), (0, 2.5, 0), "#3a3d47", r=0.08, metal=0.4, rug=0.5)
                for h, r, c in ((2.3, 0.72, "#ff7a1f"), (1.6, 0.45, "#ffc14a")):
                    b.maille(prisme(r, h, 6, 0.75), (0, 5.8, -0.2 if r < 0.5 else 0), c=c, emissif=c, force=2.2)
            B.point(col, (s * 6.0, 8.0, z - 1.4), 75, "#ff9a4a", rayon=0.8)
    # --- cristaux au pied des parois, rochers
    for i in range(15):
        a = 2 * math.pi * (i + 0.3) / 15
        if math.cos(a) > 0.86:
            continue
        r = 30.5 + 2 * random(f"xr{i}")
        grappe(b.lot, T(r * math.sin(a), -0.2, r * math.cos(a)) @ R(0, a, 0), f"xc{i}", 1.3 + 1.5 * random(f"xe{i}"), 7, 1.2)
    if not vides:                                                                          # LA pierre : une petite grappe à hauteur de main, côté porte
        grappe(b.lot, T(-10.5, 1.5, 24) @ S(1), "pb", 0.72, 7, 1.5)
        B.point(col, (-9.5, 4.0, 22.5), 16, "#5aa8ff", rayon=0.5)
    roche(b, (3.6, 1.9, 3.4), (-10.5, 0.8, 24), "pr", ROCHE_CLAIRE, r=0.5, pas=1.7, ep=0.2)
    for i, (x, z, e) in enumerate(((21, 17, 1.4), (-23, 8, 1.7), (24, -8, 1.5), (-20, -19, 1.8), (17, -24, 1.5))):
        objet(b.lot, "rocher", None, T(x, -0.1, z) @ R(0, i * 1.3, 0) @ S(e))
    if or_:
        for i in range(60):
            a, r = i * 2.4, 0.62 * math.sqrt(i)
            y = max(0.1, 2.3 - 0.5 * r) * (0.35 + 0.65 * random(f"oy{i}"))
            b.maille(geo.cylindre(0.55, 0.55, 0.16, 16), (-17 + r * math.sin(a), y, -6 + r * math.cos(a)), (0.5 * random(f"oa{i}"), a, 0.6 * random(f"ob{i}")), c="#ffc83a" if i % 3 else "#e09a1c", rug=0.3, metal=0.5)
        b.maille(geo.cylindre(0.2, 4.4, 2.0, 14), (-17, 0.8, -6), c="#e0a22c", rug=0.4, metal=0.4)
    for p, i, c, r in (((-22, 9, -20), 300, "#7fb4ff", 2.0), ((23, 9, -18), 300, "#7fb4ff", 2.0), ((-26, 8, 12), 200, "#5aa8ff", 1.5), ((26, 8, 12), 200, "#5aa8ff", 1.5),
                       ((6, 44, 4), 3600, "#ded6ff", 3.0), ((0, 26, 26), 1000, "#ffe2c4", 3.0)):
        B.point(col, p, i, c, rayon=r)
    for z in (43, 54):
        B.point(col, (0, 9.4, z), 150, "#ffcf98", rayon=0.8)
    fonctions = []
    if geant:
        g = Geant(col)
        fonctions.append(lambda f: g.poser(geant, f, f / max(1, d.duree)))
        if geant.get("mot"):
            d.mots = [("Monstre", g.mot, False)]
    _lampes(d, lampe)
    _animer(d, fonctions)
    return d


def entree(scene, collection, casques=12, heure="matin", lampe=None, texte=None, **_):
    d = decors.Decor(scene, collection, False)
    d.portee = 600
    d.arbre_lumieres = False
    b, col = d.b, d.col
    V._lumiere(d, heure)
    b.plan_sol((400, 400), (0, -0.06, -40), "#74b04e")
    b.plan_sol((9.5, 60), (0, -0.01, 18), "#c9a873")
    claire = ["#a79fae", "#b5adb8", "#978f9f", "#c0b8c0", "#9f96a8"]
    mods = [_modele(col, f"ep{v}", _colonne(v, 10, 26 + 5 * v, claire)) for v in range(5)]
    for i in range(-5, 6):                                                                 # la falaise, creusée au milieu
        if abs(i) < 1:
            continue
        _instance(col, mods[(i + 5) % 5], T(i * 9.6 - (1.0 if i > 0 else -1.0), 0, -9 + 0.32 * i * i) @ R(0, -0.07 * i, 0))
        _instance(col, mods[(i + 7) % 5], T(i * 11, 15, -19 + 0.2 * i * i) @ R(0, -0.05 * i, 0))
    for s in (-1, 1):
        b.bloc((60, 40, 4), (s * 38.2, 18, -12), "#8a8294", r=0.3)
    with b.groupe((0, 0, 0)):                                                              # au-dessus de la bouche
        b.seg = 1
        for j in range(6):
            for i in range(-2, 3):
                b.bloc((4.6, 4.2, 6), (i * 3.9 + (j % 2) * 1.5 - 0.7, 13.4 + j * 3.9, -12 - j * 0.5 + 1.2 * random(f"hz{i}{j}")), choisir(claire, f"hc{i}{j}"), r=0.6, rug=0.95)
        for s in (-1, 1):
            for j in range(4):
                b.bloc((3.2, 3.4, 6), (s * 6.8, 1.4 + j * 3.2, -10.5), choisir(claire, f"hs{s}{j}"), r=0.5, rug=0.95)
        b.seg = 3
    _tunnel(b, -10.5, -42, 10.5, 10.5, "en", ["#4a4460", "#544d6c", "#3f3a54"])
    b.plan_sol((14, 14), (0, 5, -42), "#0c0b18")
    b.bloc((14, 13, 0.4), (0, 6, -42), "#0c0b18", r=0.05)
    for i in range(4):
        _cadre(b, -7.4 - i * 7, 10.2, 10.0)
    b.bloc((7.2, 2.3, 0.4), (0, 12.1, -6.7), BOIS3, r=0.12, rot=(0, 0, -0.03))
    for s in (-1, 1):
        b.bloc((0.2, 1.4, 0.2), (s * 2.8, 11.2, -6.8), "#3a3d47", r=0.04)
    _texte(b.lot, T(0, 12.1, -6.48) @ R(0, 0, -0.03), "MINE", 6.2, 2.0)
    _rails(b, 12, -42)
    for s in (-1, 1):
        _lanterne(b, d, (s * 3.6, 9.3, -6.6), True, 15)
    objet(b.lot, "wagonnet", None, T(0, 0.1, -13.5) @ R(0, 0, 0))
    B.point(col, (0, 5, -20), 40, "#5aa8ff", rayon=1.0)
    for i, (x, z, e) in enumerate(((-3.8, -21, 0.8), (3.9, -25, 1.0), (-4, -32, 1.2))):
        grappe(b.lot, T(x, 0, z), f"en{i}", e, 6, 1.4)
    objet(b.lot, "pioche", None, T(-6.9, 0, -4.9) @ R(-0.25, 0.3, 0.1) @ S(1.1))
    V.objet(b.lot, "tonneau", None, T(-8.6, 0, -4.6))
    V.objet(b.lot, "caisse", None, T(8.2, 0, -4.4) @ R(0, 0.3, 0) @ S(1.2))
    objet(b.lot, "rocher", ",".join(claire), T(-12.5, -0.2, -0.5) @ R(0, 0.4, 0))
    for i in range(casques):                                                               # les douze casques du joueur, alignés le long du chemin
        objet(b.lot, "casque-bleu", None, T(6.0 + (i // 6) * 2.7, 0, 5.2 - (i % 6) * 2.25) @ S(1.25) @ R(0, -0.45 + 0.5 * (random(f"ka{i}") - 0.5), 0.16 * (random(f"kb{i}") - 0.5)))
    V._collines(b, -95)
    for i in range(6):
        s = -1 if i % 2 else 1
        B.arbre(b, (s * (19 + 4 * i), 0, 2 + 3 * i), f"en{i}")
    V._herbes(b, "eh", (-22, -6, -3, 16), 60)
    V._herbes(b, "ei", (10.5, 24, -3, 16), 40)
    _lampes(d, lampe)
    return d


def forge_mur(scene, collection, petit=True, heure="soir", lampe=None, texte=None, **_):
    d = decors.Decor(scene, collection, False)
    d.portee = 300
    d.arbre_lumieres = False
    b, col = d.b, d.col
    B.ciel(scene, "#2a1c3a", "#3a2436", sol_hemi="#7a5238", ciel_hemi="#ffcfa0", force_hemi=1.05)
    geo.regler_brouillard("#3a2436", 60, 300)
    B.sol(col, (24, 26), (0, 0, 6), B.texture_paves("#a98f76"), (6, 6))
    V._pierres(b, 22, 12.5, 1.2, "fm", (0, 0, -4.6), 1.25, ["#b3aaa6", "#a59b98", "#c0b7b1", "#988e8c", "#aca29e"])
    for s in (-1, 1):
        with b.groupe((s * 10.2, 0, 5), (0, -s * math.pi / 2, 0)):
            V._pierres(b, 22, 12.5, 1.2, f"fs{s}", (0, 0, 0), 1.25, ["#b3aaa6", "#a59b98", "#c0b7b1", "#988e8c", "#aca29e"])
        b.bloc((0.8, 12.4, 0.8), (s * 9.3, 6.2, -3.6), BOIS, r=0.1)
    for z in (-2.6, 2.4, 7.4):
        b.bloc((21, 0.9, 0.9), (0, 11.6, z), BOIS, r=0.12)
    b.bloc((22, 0.4, 26), (0, 12.6, 6), "#5b3a22", r=0.05)
    # poutre aux clous et les deux tabliers
    b.bloc((8.0, 0.6, 0.35), (1.6, 8.1, -3.75), BOIS, r=0.08)
    for x in (0.0, 3.0):
        b.bloc((0.2, 0.2, 0.7), (x, 8.1, -3.4), "#3a3d47", r=0.05, metal=0.5, rug=0.4)
    objet(b.lot, "tablier-grand", None, T(0.0, 8.05, -3.2))
    if petit:
        objet(b.lot, "tablier-petit", None, T(3.0, 8.05, -3.2))
    # foyer à gauche
    with b.groupe((-6.6, 0, -2.6)):
        V._pierres(b, 4.6, 2.6, 2.6, "fg", pas=0.9)
        b.bloc((3.6, 0.3, 1.9), (0, 2.66, 0), "#ff7a1f", r=0.1, emissif="#ff6a12")
        for i in range(14):
            b.bloc((0.5, 0.4, 0.5), (-1.5 + 0.23 * i, 2.85 + 0.12 * random(f"fj{i}"), 0.7 * (random(f"fk{i}") - 0.5)), ["#ffc14a", "#3a2018", "#ff5a1a"][i % 3], r=0.1, emissif=["#ffb030", None, "#ff4a0a"][i % 3])
        b.bloc((4.8, 2.2, 2.8), (0, 7.2, -0.2), "#96836f", r=0.3)
        b.bloc((2.8, 5, 2.2), (0, 10.4, -0.5), "#8a7866", r=0.2)
        B.point(col, tuple((b.m @ T(0.4, 4.2, 1.8)).translation), 60, "#ff8a3a", rayon=0.6)
    # outils pendus à droite
    b.bloc((3.6, 0.4, 0.3), (7.0, 7.4, -3.8), BOIS, r=0.06)
    for i in range(3):
        V.epee(b.lot, T(5.9 + i * 1.1, 6.0, -3.6) @ S(1.25))
    V.objet(b.lot, "tonneau", None, T(7.6, 0, -2.6) @ S(1.15))
    with b.groupe((-3.4, 0, 0.4), (0, 0.3, 0)):                                              # enclume
        b.maille(geo.cylindre(0.75, 0.85, 1.4, 14), (0, 0.7, 0), c=BOIS2, rug=0.95)
        b.bloc((2.1, 0.5, 0.95), (0, 2.1, 0), "#5c6270", r=0.1, metal=0.5, rug=0.35)
        b.bloc((1.0, 0.5, 0.7), (0, 1.65, 0), "#4a4f5a", r=0.08, metal=0.5, rug=0.4)
        b.bloc((0.9, 0.3, 0.5), (-1.35, 2.15, 0), "#5c6270", r=0.12, metal=0.5, rug=0.35)
    B.point(col, (2.5, 9.8, 6.5), 190, "#ffe6c8", rayon=1.5)
    B.point(col, (8, 7, 10), 110, "#d9ccff", rayon=1.5)
    _lampes(d, lampe)
    return d
