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
    coudeG: float = 0.0  # flexion du coude (> 0 : l'avant-bras monte vers l'avant)
    coudeD: float = 0.0
    rentreG: float = 0.0  # avant-bras G ramené vers la hanche (main dans la poche)
    genouG: float = 0.0  # flexion du genou (> 0 : le pied part vers l'arrière)
    genouD: float = 0.0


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
             "tombe", "allonge", "essouffle", "tire", "grimpe", "grimpe-coucou", "agrippe", "rame"}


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
    if anim == "au-telephone":
        # combiné du téléphone fixe à l'oreille (bras D, x > 0), tête penchée dessus
        return p(brasD=(1.5, 0.05, 0.42), coudeD=1.5, brasG=(0.1, 0.1), tete=(0.12 + s(0.05, 0.02), 0, -0.1), buste=(0.06, 0))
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
    if anim == "s-etale":
        # trébuche en courant et s'étale de tout son long vers l'avant, bras tendus
        k = min(1, f / 11)
        e = k * k
        return p(couche=e * (math.pi / 2), y=e * 0.5, brasG=(0.6 + 2.3 * e, 0.25), brasD=(0.6 + 2.3 * e, 0.25), jambeG=0.1 - 0.15 * e, jambeD=-0.5 * (1 - e), tete=(-0.45 * e, 0.0, 0))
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
    # --- fil rouge (21/12) : gestes sans animation Mixamo, coudes et genoux pliés
    if anim == "tire":
        # tire sur le fil, face au Vide, penché en arrière : effort en deux temps (on tire, on reprend appui)
        c = math.sin(f * 0.16)  # toute la file tire ensemble (pas de décalage par personnage)
        e = 0.5 + 0.5 * c
        return p(couche=-0.20 - 0.10 * e, brasG=(1.15 - 0.25 * e, 0, 0.42), brasD=(1.0 - 0.25 * e, 0, 0.42),
                 coudeG=0.25 + 0.45 * e, coudeD=0.35 + 0.45 * e, jambeG=0.62, jambeD=0.12, genouG=0.35 + 0.1 * e, genouD=0.45,
                 y=-0.12, buste=(0.06, 0), tete=(0.12 - 0.12 * e, 0, s(0.3, 0.03)))
    if anim == "grimpe":
        # monte le long du fil : une main puis l'autre, genoux qui suivent
        c = s(0.14)
        return p(brasG=(2.45 + 0.35 * c, 0, 0.42), brasD=(2.45 - 0.35 * c, 0, 0.42), coudeG=0.35 - 0.3 * c, coudeD=0.35 + 0.3 * c,
                 jambeG=0.75 - 0.35 * c, jambeD=0.75 + 0.35 * c, genouG=1.25 - 0.35 * c, genouD=1.25 + 0.35 * c,
                 tete=(-0.32, 0, s(0.07, 0.04)), roulis=0.05 * c)
    if anim == "grimpe-coucou":
        # accroché au fil d'une main (G), tourné vers la caméra, l'autre main salue
        return p(brasG=(2.95 + s(0.09, 0.05), 0.02), brasD=(2.3, 0.5 + s(0.3, 0.3)), coudeD=0.3, jambeG=0.5 + s(0.09, 0.12), jambeD=0.15 - s(0.09, 0.12),
                 genouG=0.9, genouD=0.5, tete=(-0.25, 0, s(0.07, 0.05)))
    if anim == "agrippe":
        # accrochée au rebord : avant-bras posés à plat sur le bord, le corps pend dans le vide
        return p(brasG=(1.95 + s(0.12, 0.04), 0.06, 0), brasD=(1.95 + s(0.12, 0.04, 1), 0.06, 0), coudeG=-0.38, coudeD=-0.38,
                 jambeG=s(0.1, 0.12), jambeD=-s(0.1, 0.12), genouG=0.3, genouD=0.3, tete=(-0.12, 0, s(0.06, 0.05)))
    if anim == "rame":
        # assis, deux rames : penché en avant bras tendus, puis tire vers soi (les rames du décor océan suivent les mains)
        c = math.sin(f * 0.105)  # pas de décalage par personnage : le décor calcule les rames avec la même phase
        a, k = 0.72 + 0.4 * c - 0.09 * math.cos(f * 0.105), 0.42 - 0.32 * c  # mains à peu près à la même hauteur tout du long
        return p(jambeG=1.38, jambeD=1.38, genouG=0.35, genouD=0.35, y=-0.95, buste=(0.12 + 0.2 * c, 0),
                 brasG=(a, 0, 0.12), brasD=(a, 0, 0.12), coudeG=k, coudeD=k,
                 tete=(-0.1 - 0.1 * c, 0, 0))
    if anim == "touche-mur":
        # main G (x < 0) posée à plat sur un mur, tête baissée
        return p(brasG=(1.62, 0.0, 0.05), brasD=(0.02, 0.07), tete=(0.12, 0.0, 0.0), buste=(0.06, 0))
    if anim == "assis-blesse":
        # dans un fauteuil, avant-bras sur les genoux, mains en avant bien visibles
        return p(jambeG=1.5, jambeD=1.5, genouG=1.35, genouD=1.35, y=-0.6, brasG=(0.55, 0.0, 0.3), brasD=(0.55, 0.0, 0.3), coudeG=0.75, coudeD=0.75,
                 tete=(0.06 + s(0.05, 0.02), 0, 0.05), buste=(-0.04, 0))
    if anim == "main-poche":
        # main G (x < 0) enfoncée dans la poche
        return p(brasG=(-0.22, 0.34, 0), coudeG=0.3, rentreG=1.0, brasD=(0.05 + s(0.07, 0.03), 0.06), roulis=0.03, tete=(0.03, 0.05, 0))
    if anim == "assis-bord":
        # assis au bord du Vide, jambes pendantes (bord sous les genoux)
        return p(jambeG=1.5 + s(0.05, 0.05), jambeD=1.5 + s(0.05, 0.05, 2), genouG=1.35 + s(0.05, 0.12), genouD=1.35 + s(0.05, 0.12, 2),
                 y=-1.55, brasG=(0.35, 0.1, 0), brasD=(0.75, 0.02, 0.25), coudeD=0.75, coudeG=0.2, buste=(0.05, 0), tete=(0.16, 0, 0))
    if anim == "regarde-bas":
        # penché au-dessus du Vide
        return p(buste=(0.38, 0), tete=(0.42, 0, 0), brasD=(0.75, 0.1, 0.1), coudeD=0.5, brasG=(-0.35, 0.35), jambeG=-0.1, jambeD=0.12)
    if anim == "montre-poignet":
        # bras G levé devant soi, fil au poignet (Kevin sort la main de sa poche)
        return p(brasG=(1.05, 0, 0.3), coudeG=1.15, brasD=(0.05 + s(0.07, 0.03), 0.08), tete=(0.12, -0.15, -0.04))
    if anim == "regarde-haut":
        return p(tete=(-0.5, 0, s(0.05, 0.03)), buste=(-0.08, 0), brasD=(1.35, 0.05, 0.1), coudeD=0.9, brasG=(0.1, 0.14))
    if anim == "regarde-poignet":
        return p(brasD=(1.0, 0, 0.45), coudeD=1.0, brasG=(0.1, 0.1), tete=(0.2, 0.22, 0.05), buste=(0.03, 0.05))
    # --- une dispute bloque le soleil (26/12)
    if anim in ("donne-main-D", "donne-main-G"):
        # tient la main du voisin (D = côté x > 0) ; deux personnages à 3,9 l'un de l'autre
        a, r = (0.12, 0.215, 0.0), (0.05 + s(0.07, 0.03), 0.06)
        return p(brasD=a if anim[-1] == "D" else r, brasG=a if anim[-1] == "G" else r, tete=(0, 0.12 if anim[-1] == "D" else -0.12, 0))
    if anim in ("marche-main-D", "marche-main-G"):
        # marche en tenant la main du voisin : jambes de « marche », bras tenu fixe (les deux avancent du même pas)
        ph = f * 0.2
        c, d = math.sin(ph) * 0.42, anim[-1] == "D"
        tenu, libre = (0.12, 0.215, 0.0), ((c if d else -c) * -0.6, 0.08, 0.05)
        return p(brasD=tenu if d else libre, brasG=libre if d else tenu, jambeG=c, jambeD=-c, y=0.08 * math.cos(ph) ** 2,
                 tete=(0.05, 0.1 if d else -0.1, 0))
    # --- série « Le numéro 2 » (27/12)
    if anim in ("calin-D", "calin-G"):
        # étreinte côte à côte, bras autour des épaules du voisin (D = côté x > 0), têtes penchées l'une vers l'autre ;
        # à ~2,3 l'un de l'autre, tournés de 20° l'un vers l'autre : visages et numéros restent visibles
        d = anim[-1] == "D"
        autour, libre = (-0.35, 1.3, 0.0), (0.12, 0.08, 0.0)
        return p(brasD=autour if d else libre, brasG=libre if d else autour, buste=(0.03, 0),
                 roulis=-0.05 if d else 0.05, tete=(0.02, 0.18 if d else -0.18, -0.2 if d else 0.2))
    if anim == "frissonne":
        # debout, bras serrés contre soi, tremble de froid ou de peur (sans le corps plié de « tremble » Mixamo)
        return p(brasG=(1.05 + s(1.5, 0.05), 0, 0.75), brasD=(1.05 + s(1.5, 0.05, 1), 0, 0.75), coudeG=0.5, coudeD=0.5, buste=(0.08, s(1.6, 0.015)),
                 tete=(0.12, 0, s(1.4, 0.03)))
    if anim == "grignote":
        # main D devant la bouche, petits coups de dents
        return p(brasD=(0.62 + s(0.35, 0.05), 0.0, 0.98), coudeD=1.2, brasG=(0.1, 0.1), tete=(0.1 + s(0.35, 0.03), 0, 0))
    if anim == "ebloui":
        # main en visière au-dessus des yeux
        return p(brasD=(1.75, 0.0, 0.62), coudeD=1.15, brasG=(0.1, 0.1), tete=(0.05, 0, -0.06), buste=(-0.04, 0))
    if anim == "transat":
        # allongé sur un transat, bras le long du corps
        return p(couche=-1.05, y=0.55, avance=0.0, jambeG=0.42, jambeD=0.42, brasG=(0.2, 0.12), brasD=(0.2, 0.12), tete=(0.1, 0, 0))
    # --- série « Passant » (30/12) ; assis devant l'ordinateur : pieds au sol, assise à 0,7
    if anim in ("clavier", "menton", "clic", "assis-droit"):
        a = dict(jambeG=1.5, jambeD=1.5, genouG=1.5, genouD=1.5, y=-0.88)
        if anim == "clavier":      # deux mains sur le clavier, doigts qui s'agitent
            return p(**a, brasG=(0.62 + s(0.9, 0.03), 0, 0.28), brasD=(0.62 + s(0.8, 0.03, 2), 0, 0.12), coudeG=0.82, coudeD=0.82, buste=(0.07, 0), tete=(0.0, s(0.05, 0.05), s(0.06, 0.03)))
        if anim == "menton":       # il s'ennuie : joue dans la main, tête penchée
            return p(**a, brasG=(0.95, 0, 0.42), coudeG=1.62, brasD=(0.6 + s(0.3, 0.02), 0, 0.12), coudeD=0.8, buste=(0.2, 0.05), tete=(0.1, 0.1, 0.24))
        if anim == "clic":         # penché vers l'écran, main D sur la souris
            return p(**a, brasG=(0.62, 0, 0.28), coudeG=0.82, brasD=(0.78, 0.0, -0.05), coudeD=0.72, buste=(0.2, -0.05), tete=(-0.16, -0.04, 0))
        return p(**a, brasG=(0.62, 0, 0.28), coudeG=0.82, brasD=(0.62, 0, 0.12), coudeD=0.82, buste=(-0.03, 0), tete=(-0.08, 0, 0))
    if anim == "aspire":           # aspiré par l'écran, à l'horizontale, bras devant, jambes qui battent
        return p(couche=1.25, y=0.2, brasG=(2.9, 0.12), brasD=(2.75, 0.18), jambeG=-0.25 + s(0.5, 0.3), jambeD=0.15 - s(0.5, 0.3), genouG=0.5, genouD=0.7, tete=(-0.55, 0, 0.1))
    if anim == "assis-sol":        # assis par terre, jambes devant, mains sur les cuisses (une poule dessus)
        return p(jambeG=1.5, jambeD=1.5, y=-1.57, brasG=(0.62, 0.02, 0.1), brasD=(0.62, 0.02, 0.1), coudeG=0.3, coudeD=0.3, tete=(0.0, s(0.05, 0.08), 0))
    if anim == "balaie":           # deux mains sur le manche, va-et-vient
        c = s(0.13)
        return p(brasD=(1.05 + 0.18 * c, 0, 0.42), brasG=(0.75 + 0.18 * c, 0, 0.62), coudeD=0.55, coudeG=0.5, buste=(0.14, 0.12 * c), tete=(0.22, 0.05 * c, 0))
    if anim == "forge":            # frappe l'enclume : le marteau monte lentement et retombe d'un coup
        k = ((f + g * 7) % 26) / 26
        h = math.sin(k / 0.7 * math.pi / 2) if k < 0.7 else 1 - ((k - 0.7) / 0.12) if k < 0.82 else 0
        return p(brasD=(0.95 + 1.55 * h, 0.05, 0.1), coudeD=0.35 + 0.5 * h, brasG=(0.8, 0, 0.25), coudeG=0.45, buste=(0.2 - 0.14 * h, 0.12 * h), tete=(0.18, 0, 0))
    if anim == "coup-de-pied":     # le joueur donne un coup de pied sans regarder
        return p(jambeD=1.15, genouD=0.12, jambeG=-0.12, buste=(-0.12, 0.1), brasG=(0.7, 0.3), brasD=(-0.5, 0.3), tete=(-0.1, 0.5, 0))
    if anim == "craie":
        # accroupi, trace au sol de la main D
        return p(jambeG=1.55, jambeD=-1.45, y=-0.95, avance=-0.15, buste=(0.55, -0.1), brasD=(1.0 + s(0.12, 0.08), 0, 0.2), brasG=(0.5, 0.1), tete=(0.1, 0, 0))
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
        coudeG=_mix(a.coudeG, b.coudeG, k),
        coudeD=_mix(a.coudeD, b.coudeD, k),
        rentreG=_mix(a.rentreG, b.rentreG, k),
        genouG=_mix(a.genouG, b.genouG, k),
        genouD=_mix(a.genouD, b.genouD, k),
    )


def rebondi(k):
    """Courbe de transition avec léger dépassement (le geste va un peu trop loin puis se pose)."""
    k = max(0.0, min(1.0, k))
    c1 = 1.2
    return 1 + (c1 + 1) * (k - 1) ** 3 + c1 * (k - 1) ** 2
