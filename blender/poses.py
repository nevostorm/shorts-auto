"""
Gestes : portage fidèle de src/components/poses.ts.

Une pose = angles simplifiés (bras, jambes, buste, tête) calculés image par image.
Conventions identiques à three.js (radians) :
  bras (avant, ecart, dedans) · jambe > 0 vers l'avant · buste (penche, torsion)
  tete (hoche, tourne, incline) · y : décalage vertical · couche : bascule du corps · avance
Le chantier Mixamo remplacera ces gestes par de vraies animations sur le même squelette.
"""
import math
from dataclasses import dataclass, field, replace


@dataclass
class Pose:
    brasG: tuple = (0.05, 0.06, 0.0)
    brasD: tuple = (0.05, 0.06, 0.0)
    jambeG: float = 0.0
    jambeD: float = 0.0
    buste: tuple = (0.0, 0.0)
    tete: tuple = (0.0, 0.0, 0.0)
    y: float = 0.0
    couche: float = 0.0
    avance: float = 0.0
    roulis: float = 0.0  # bascule latérale du corps (report du poids d'une jambe sur l'autre)


BASE = Pose()
REPOS = Pose(brasG=(0, 0, 0), brasD=(0, 0, 0))  # pose de référence du squelette (bras le long du corps)


def _b(v):
    return (v[0], v[1], v[2] if len(v) > 2 else 0.0)


def p(**k):
    for c in ("brasG", "brasD"):
        if c in k:
            k[c] = _b(k[c])
    return replace(BASE, **k)


GESTES = [
    "idle", "marche", "court", "pointe", "tend", "bras-croises", "bras-leves", "victoire", "salut",
    "applaudit", "haussement", "mains-hanches", "reflechit", "telephone", "moque", "agenouille", "assis",
    "allonge", "tombe", "essouffle", "lance", "danse", "lit", "ecoute", "tremble", "saute",
]


# gestes figés : on leur ajoute un peu de vie (respiration des bras, report du poids, regard)
CYCLIQUES = {"idle", "marche", "court", "victoire", "salut", "applaudit", "moque", "lance", "danse", "tremble", "saute",
             "tombe", "allonge", "essouffle"}


def pose_de(anim, f, g=0):
    """Pose du geste `anim` à l'image f (relative au plan) ; g = graine du personnage."""
    P = _pose_brute(anim, f, g)
    if anim not in CYCLIQUES:
        P = vie(P, f, g)
    return P


def vie(P, f, g):
    """Micro-mouvements d'un geste tenu : bras qui respirent, poids qui bascule, tête qui bouge un peu."""
    t = f + g * 13
    b = 0.035 * math.sin(t * 0.09)
    return replace(P, brasG=(P.brasG[0] + b, P.brasG[1], P.brasG[2]), brasD=(P.brasD[0] + 0.035 * math.sin(t * 0.09 + 1.3), P.brasD[1], P.brasD[2]),
                   roulis=P.roulis + 0.02 * math.sin(t * 0.045),
                   tete=(P.tete[0] + 0.025 * math.sin(t * 0.06), P.tete[1] + 0.05 * math.sin(t * 0.027 + 2), P.tete[2]))


def gestes_parole(P, anim, k, f, g):
    """Mains qui accompagnent la parole (k = 0 → 1 lissé, quand le personnage parle) pour les gestes au repos."""
    if k <= 0 or anim not in ("idle", "marche"):
        return P
    t = f + g * 13
    bat = max(0.0, math.sin(t * 0.21)) ** 1.5      # battements de la main droite
    bat2 = max(0.0, math.sin(t * 0.17 + 2.2)) ** 1.5  # la gauche, décalée
    d, gch = P.brasD, P.brasG
    return replace(P,
                   brasD=(d[0] + k * (0.55 + 0.45 * bat), d[1] + k * 0.12, d[2] + k * (0.35 + 0.15 * bat)),
                   brasG=(gch[0] + k * (0.25 + 0.35 * bat2), gch[1] + k * 0.08, gch[2] + k * 0.25 * bat2),
                   buste=(P.buste[0] + k * 0.04 * bat, P.buste[1] + k * 0.05 * math.sin(t * 0.08)),
                   tete=(P.tete[0] - k * 0.04 * bat, P.tete[1], P.tete[2] + k * 0.04 * math.sin(t * 0.11)))


def _pose_brute(anim, f, g):
    def s(v, k=1.0, d=0.0):
        return math.sin((f + g * 13) * v + d) * k

    if anim == "idle":
        # report du poids, regards de temps en temps, bras qui respirent
        t = f + g * 13
        regard = 0.16 * math.sin(t * 0.023 + g) ** 7
        return p(brasG=(0.05 + s(0.07, 0.03), 0.06 + s(0.05, 0.015)), brasD=(0.05 + s(0.07, 0.03, 1), 0.06 + s(0.05, 0.015, 2)),
                 roulis=s(0.045, 0.025), buste=(0.0, s(0.031, 0.03)), tete=(s(0.06, 0.02), regard, s(0.04, 0.03)))
    if anim == "marche":
        ph = (f + g * 13) * 0.22
        c = math.sin(ph) * 0.55
        return p(brasG=(-c * 0.85, 0.06 + 0.03 * abs(math.sin(ph)), 0.08), brasD=(c * 0.85, 0.06 + 0.03 * abs(math.sin(ph)), 0.08),
                 jambeG=c, jambeD=-c, y=0.1 * math.cos(ph) ** 2,
                 buste=(0.06, -c * 0.16), roulis=0.045 * math.sin(ph),
                 tete=(-0.03 * math.cos(2 * ph), c * 0.12, -0.02 * math.sin(ph)))
    if anim == "court":
        ph = (f + g * 13) * 0.34
        c = math.sin(ph)
        return p(brasG=(-c * 1.05, 0.12, 0.28), brasD=(c * 1.05, 0.12, 0.28), jambeG=c * 0.95, jambeD=-c * 0.95,
                 y=0.3 * abs(math.sin(ph)), buste=(0.3, -c * 0.18), roulis=0.05 * math.sin(ph),
                 tete=(-0.16 - 0.04 * math.cos(2 * ph), c * 0.1, 0))
    if anim == "pointe":
        return p(brasD=(1.55, 0.05), brasG=(0.1, 0.08), buste=(0.04, -0.12), tete=(0, -0.1, 0))
    if anim == "tend":
        return p(brasG=(1.3, 0, 0.3), brasD=(1.3, 0, 0.3), buste=(0.1, 0))
    if anim == "bras-croises":
        return p(brasG=(1.45, 0, 1.0), brasD=(1.3, 0, 0.95), tete=(-0.05, 0, s(0.05, 0.03)))
    if anim == "bras-leves":
        return p(brasG=(2.9, 0.25), brasD=(2.9, 0.25), tete=(-0.15, 0, 0))
    if anim == "victoire":
        return p(brasG=(2.7, 0.5 + s(0.4, 0.1)), brasD=(2.7, 0.5 - s(0.4, 0.1)), y=abs(s(0.3, 0.35)), tete=(-0.2, 0, 0))
    if anim == "salut":
        return p(brasD=(2.6, 0.45 + s(0.5, 0.35)), tete=(0, 0, 0.08))
    if anim == "applaudit":
        return p(brasG=(1.35, 0, 0.35 + s(0.9, 0.2)), brasD=(1.35, 0, 0.35 + s(0.9, 0.2)), tete=(s(0.9, 0.03), 0, 0))
    if anim == "haussement":
        return p(brasG=(0.5, 0.95), brasD=(0.5, 0.95), buste=(0, 0), tete=(0, 0, 0.18), y=0.1)
    if anim == "mains-hanches":
        return p(brasG=(-0.15, 0.6), brasD=(-0.15, 0.6), buste=(-0.05, 0), tete=(-0.08, 0, 0))
    if anim == "reflechit":
        return p(brasD=(2.35, 0, 0.75), brasG=(1.3, 0, 0.95), tete=(-0.1, 0, 0.12), buste=(0.04, 0))
    if anim == "telephone":
        return p(brasD=(2.25, 0, 0.55), brasG=(0.1, 0.08), tete=(0, 0, -0.12))
    if anim == "moque":
        return p(brasD=(1.5, 0.05), brasG=(1.0, 0, 0.9), buste=(0.15 + s(0.6, 0.08), 0), tete=(-0.1 + s(0.6, 0.06), 0, 0), y=abs(s(0.6, 0.05)))
    if anim == "agenouille":
        return p(jambeG=1.55, jambeD=-1.45, y=-0.95, avance=-0.15, brasD=(1.3, 0, 0.35), brasG=(0.6, 0.0), tete=(-0.1, 0, 0))
    if anim == "assis":
        return p(jambeG=1.5, jambeD=1.5, y=-0.95, brasG=(0.6, 0.05), brasD=(0.6, 0.05))
    if anim == "allonge":
        return p(couche=-math.pi / 2, y=0.5, brasG=(0.1, 0.4), brasD=(0.1, 0.4), jambeG=0.08, jambeD=-0.08)
    if anim == "tombe":
        k = min(1, f / 12)
        e = k * k
        return p(couche=-e * (math.pi / 2), y=e * 0.5, brasG=(1.8 * (1 - e) + 0.2, 0.6), brasD=(1.8 * (1 - e) + 0.2, 0.6), jambeG=0.4 * (1 - e), jambeD=0.1)
    if anim == "essouffle":
        return p(buste=(0.55 + s(0.5, 0.04), 0), brasG=(0.75, -0.05), brasD=(0.75, -0.05), tete=(0.1 + s(0.5, 0.05), 0, 0), y=-0.1)
    if anim == "lance":
        k = (f % 30) / 30
        angle = -0.9 * (k / 0.6) if k < 0.6 else -0.9 + 3.4 * ((k - 0.6) / 0.4)
        return p(brasD=(angle, 0.15), brasG=(0.6, 0.2), buste=(-0.1 if k < 0.6 else 0.25, 0.3 if k < 0.6 else -0.2))
    if anim == "danse":
        c = s(0.35, 1)
        return p(brasG=(1.6 + c * 0.8, 0.5), brasD=(1.6 - c * 0.8, 0.5), buste=(0, c * 0.25), y=abs(c) * 0.25, jambeG=c * 0.3, jambeD=-c * 0.3, tete=(0, 0, c * 0.15))
    if anim == "lit":
        return p(brasG=(1.1, 0, 0.45), brasD=(1.1, 0, 0.45), tete=(0.28, 0, 0), buste=(0.06, 0))
    if anim == "ecoute":
        return p(buste=(0.25, 0), brasD=(2.2, 0, 0.55), brasG=(1.2, 0, 0.2), tete=(0.1, 0, 0.35))
    if anim == "tremble":
        return p(brasG=(0.9 + s(1.7, 0.08), 0, 0.6), brasD=(0.9 + s(1.7, 0.08, 1), 0, 0.6), tete=(0, 0, s(1.3, 0.04)), buste=(0.05, 0))
    if anim == "saute":
        return p(y=abs(s(0.17, 0.75)), brasG=(0.4, 0.5 + s(0.17, 0.3)), brasD=(0.4, 0.5 + s(0.17, 0.3)), jambeG=s(0.17, 0.2), jambeD=-s(0.17, 0.2))
    return BASE


def _mix(a, b, k):
    return a + (b - a) * k


def melange(a, b, k):
    """Fondu entre deux poses (k = 0 -> a, k = 1 -> b)."""
    return Pose(
        brasG=tuple(_mix(x, y, k) for x, y in zip(a.brasG, b.brasG)),
        brasD=tuple(_mix(x, y, k) for x, y in zip(a.brasD, b.brasD)),
        jambeG=_mix(a.jambeG, b.jambeG, k),
        jambeD=_mix(a.jambeD, b.jambeD, k),
        buste=tuple(_mix(x, y, k) for x, y in zip(a.buste, b.buste)),
        tete=tuple(_mix(x, y, k) for x, y in zip(a.tete, b.tete)),
        y=_mix(a.y, b.y, k),
        couche=_mix(a.couche, b.couche, k),
        avance=_mix(a.avance, b.avance, k),
        roulis=_mix(a.roulis, b.roulis, k),
    )


def rebondi(k):
    """Courbe de transition avec léger dépassement (le geste va un peu trop loin puis se pose)."""
    k = max(0.0, min(1.0, k))
    c1 = 1.2
    return 1 + (c1 + 1) * (k - 1) ** 3 + c1 * (k - 1) ** 2
