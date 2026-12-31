"""
Décors : portage de src/decors/*.tsx (les 22 décors du registre src/decors/index.tsx).

Chaque décor = des lots statiques (avec / sans ombre portée, murs) + objets texturés (sols, panneaux)
+ lumière + ciel + figurants. Tout est en repère three.js (y en haut) comme le reste du dossier.
Ce module : le cœur (Decor, figurants) + extérieurs de ville (rue, place, mairie) + boulangerie et salle
des mariages ; decors_salles.py : école, sport, intérieurs.
"""
import math

import geo
from geo import T, R
from hasard import random
from personnage import Personnage
import briques as B
from briques import choisir


# =====================================================================================
# figurants (figurants.ts)
# =====================================================================================
PEAUX = ["#f6d2b8", "#eab892", "#d9a27c", "#b97a56", "#8d5a3b", "#6b4430"]
HAUTS = ["#e74c3c", "#3498db", "#2ecc71", "#f1c40f", "#9b59b6", "#e67e22", "#1abc9c", "#ecf0f1", "#34495e", "#ff7fa8"]
BAS = ["#23283c", "#2c3e50", "#5d6d7e", "#7b5e3b", "#1f4f7a", "#3b3b3b"]
CHEVEUX = ["#2a1c14", "#4a2f1d", "#7a4a26", "#c9a15a", "#e2c27a", "#1a1a1a", "#a0442b"]
COIFFURES = ["courte", "courte", "boucles", "longue", "longue", "chignon"]
TYPES = ["sweat", "tshirt", "tshirt", "chemise"]


def figurant(seed):
    acc = ["lunettes"] if random(f"fa{seed}") > 0.85 else ["casquette"] if random(f"fa2{seed}") > 0.9 else []
    return {"peau": choisir(PEAUX, f"fp{seed}"), "haut": choisir(HAUTS, f"fh{seed}"), "typeHaut": choisir(TYPES, f"ft{seed}"),
            "bas": choisir(BAS, f"fb{seed}"), "cheveux": choisir(CHEVEUX, f"fc{seed}"), "coiffure": choisir(COIFFURES, f"fco{seed}"),
            "accessoires": acc}


class Foule:
    """Figurants d'un décor. `animee=False` : posés une fois (image 0), plus jamais touchés pendant le plan."""

    def __init__(self, collection, gens, n_visage=256, animee=True):
        self.gens = gens
        self.animee = animee
        self.persos = [Personnage(f"fig{i}", g["tenue"], collection, n_visage=n_visage) for i, g in enumerate(gens)]
        self._pose = False

    def poser(self, frame):
        if self._pose and not self.animee:
            return
        for p, g in zip(self.persos, self.gens):
            p.poser(frame, g["pos"], g["rot"], g["anim"], g["expr"], graine=g.get("graine", 0))
        self._pose = True


def ecarter(gens, mini):
    """Écarte les figurants trop proches (sinon deux têtes fusionnent) ; même calcul que ecarter() de Ville.tsx."""
    for _ in range(10):
        for i in range(len(gens)):
            for j in range(i + 1, len(gens)):
                xi, _, zi = gens[i]["pos"]
                xj, _, zj = gens[j]["pos"]
                dx, dz = xj - xi, zj - zi
                d = math.hypot(dx, dz) or 1e-6
                if d < mini:
                    k = (mini - d) / 2 / d
                    gens[i]["pos"] = (xi - dx * k, 0, zi - dz * k)
                    gens[j]["pos"] = (xj + dx * k, 0, zj + dz * k)


EXPRESSIONS_FOULE = ["content", "rire", "surpris", "neutre", "content"]


# =====================================================================================
# décor
# =====================================================================================
class Decor:
    def __init__(self, scene, collection, nuit=False):
        self.scene = scene
        self.col = collection
        self.lot = geo.Lot("decor")
        self.lot_so = geo.Lot("decor-sans-ombre")
        self.lot_murs = geo.Lot("murs")
        self.b = B.Briques(self.lot, self.lot_so)
        self.b_murs = B.Briques(self.lot_murs)
        self.gens = []
        self.foule = None
        self.nuit = nuit
        self.fond = None
        geo.regler_brouillard("#ffffff", 1e8, 2e8)

    def figurant(self, tenue, p, rot, expr, anim="idle", graine=0):
        """Ajoute un figurant placé dans le groupe courant des briques (p, rot : repère local du groupe)."""
        m = self.b.m
        pos = m @ T(*p)
        lacet = math.atan2(m[0][2], m[0][0])
        self.gens.append({"tenue": tenue, "pos": tuple(pos.translation), "rot": lacet + rot, "expr": expr,
                          "anim": anim, "graine": graine})

    def finir(self, n_visage_foule=256, foule_animee=True):
        self.objet = self.lot.objet(self.col)
        for lot in (self.lot_so, self.lot_murs):
            if lot.V:
                ob = lot.objet(self.col)
                ob.visible_shadow = False
        if self.gens:
            self.foule = Foule(self.col, self.gens, n_visage_foule, foule_animee)
        return self

    def poser(self, frame):
        if self.foule:
            self.foule.poser(frame)


def ciel_exterieur(d, nuit, jour=("#4d9fea", "#d4ebfa", 50, 140), nuit_=("#050814", "#1b2240", 30, 90)):
    if nuit:
        haut, horizon, pres, loin = nuit_
        B.lumiere_nuit(d.scene, d.col, haut, horizon)
    else:
        haut, horizon, pres, loin = jour
        B.ciel(d.scene, haut, horizon, force_hemi=1.25)
        B.soleil(d.col, (14, 24, 18), 2.6, "#fff3df", 3.0)
    geo.regler_brouillard(horizon, pres, loin)


# =====================================================================================
# maisons (Rue.tsx)
# =====================================================================================
FACADES = ["#f3eee6", "#ecdcc6", "#dbe6ee", "#f1e2c2", "#ead3d0", "#dfe9d5", "#f6e7a8"]
VOLETS = ["#d9483b", "#2f6fb5", "#3f8f5a", "#e08a2e", "#6b4fa0"]
TOITS = ["#a24b3a", "#7a5a4a", "#5b6470", "#8c3f35"]
STORES = ["#d9483b", "#2f7fd8", "#3f8f5a", "#e8a530"]


def _js(v):
    """Nombre affiché comme en JavaScript (clé des random() de Remotion)."""
    return str(int(v)) if float(v).is_integer() else repr(v)


def fenetre(b, p, volet, allumee, nuit):
    with b.groupe(p):
        b.bloc((1.5, 1.9, 0.14), c="#fafafa", r=0.05)
        b.bloc((1.22, 1.6, 0.06), (0, 0, 0.06), "#ffd98a" if allumee else "#1a2233" if nuit else "#3d5a80",
               emissif="#ffc46b" if allumee else None, rug=0.15, metal=0.2, r=0.03, ombre=False)
        b.bloc((0.08, 1.6, 0.04), (0, 0, 0.1), "#fafafa", r=0.02, ombre=False)
        b.bloc((1.22, 0.08, 0.04), (0, 0.15, 0.1), "#fafafa", r=0.02, ombre=False)
        b.bloc((1.8, 0.14, 0.35), (0, -1.0, 0.12), "#e4e4e4", r=0.04)
        b.bloc((0.55, 1.95, 0.1), (-1.05, 0, 0.04), volet, r=0.04)
        b.bloc((0.55, 1.95, 0.1), (1.05, 0, 0.04), volet, r=0.04)


def maison(b, x, z, seed, nuit, cote, rotY=None):
    W, D = 7.4, 6
    etages = 2 + int(random(f"e{seed}") * 2)
    H = etages * 3 + 0.6
    facade = choisir(FACADES, f"f{seed}")
    volet = choisir(VOLETS, f"v{seed}")
    toit = choisir(TOITS, f"t{seed}")
    boutique = random(f"b{seed}") > 0.55
    store = choisir(STORES, f"s{seed}")
    pente = 0.5
    pan = (D / 2 + 0.5) / math.cos(pente)
    fz = D / 2 + 0.05
    rot = rotY if rotY is not None else (math.pi / 2 if cote == -1 else -math.pi / 2)
    with b.groupe((x, 0, z), (0, rot, 0)):
        b.bloc((W, H, D), (0, H / 2, 0), facade, r=0.08)
        b.bloc((W + 0.1, 0.7, D + 0.1), (0, 0.35, 0), "#b9b2a8", r=0.05)
        b.bloc((W + 0.35, 0.35, D + 0.35), (0, H, 0), "#e9e5df", r=0.06)
        b.bloc((W + 0.5, 0.28, pan), (0, H + math.sin(pente) * pan * 0.5, D / 4 + 0.1), toit, rot=(pente, 0, 0), r=0.06)
        b.bloc((W + 0.5, 0.28, pan), (0, H + math.sin(pente) * pan * 0.5, -D / 4 - 0.1), toit, rot=(-pente, 0, 0), r=0.06)
        b.bloc((0.7, 1.6, 0.7), (W / 4, H + 2.2, -0.8), "#9a6b55", r=0.06)
        with b.groupe((0, 0, fz)):
            if boutique:
                b.bloc((4.6, 2.2, 0.14), (0.9, 1.7, 0), "#fafafa", r=0.05)
                b.bloc((4.2, 1.9, 0.06), (0.9, 1.7, 0.07), "#ffd98a" if nuit else "#5e7fa6",
                       emissif="#ffb85a" if nuit else None, rug=0.1, metal=0.2, r=0.03, ombre=False)
                for i in range(7):
                    b.bloc((0.7, 0.12, 1.3), (-1.2 + i * 0.7, 3.15, 0.55), "#fafafa" if i % 2 else store, rot=(0.35, 0, 0), r=0.03)
                b.bloc((4.8, 0.55, 0.12), (0.9, 3.65, 0.02), store, r=0.05)
                b.bloc((1.2, 2.3, 0.14), (-2.6, 1.15 + 0.1, 0), "#6b4a35", r=0.05)
            else:
                b.bloc((1.5, 2.6, 0.16), (-W / 4, 1.3 + 0.2, 0), "#fafafa", r=0.05)
                b.bloc((1.2, 2.4, 0.1), (-W / 4, 1.3 + 0.1, 0.06), volet, r=0.04)
                b.maille(geo.sphere(0.07, 12, 8), (-W / 4 + 0.4, 1.4, 0.14), c="#e8b923", rug=0.3, metal=0.6)
                b.bloc((1.9, 0.2, 0.7), (-W / 4, 0.1, 0.3), "#c9c4bc", r=0.04)
                fenetre(b, (W / 4, 1.8, 0), volet, nuit and random(f"w0{seed}") > 0.4, nuit)
        for e in range(etages - 1):
            for dx in (-W / 4, W / 4):
                # clé identique au code TS : `w${seed}-${e}-${dx}` (dx affiché comme en JS : 1.85 / -1.85)
                fenetre(b, (dx, 4.9 + e * 3, fz), volet, nuit and random(f"w{seed}-{e}-{_js(dx)}") > 0.45, nuit)


# =====================================================================================
# rue (jour / nuit)
# =====================================================================================
def rue(scene, collection, nuit=False, **_):
    d = Decor(scene, collection, nuit)
    b = d.b
    ciel_exterieur(d, nuit, jour=("#5ea8ee", "#cfe6f7", 45, 130), nuit_=("#050814", "#1b2240", 30, 85))
    b.plan_sol((240, 240), (0, -0.01, -30), "#2d313b" if nuit else "#b9bcc2", 1.0)
    b.plan_sol((11, 240), (0, 0.0, -30), "#1a1d24" if nuit else "#4b4f58", 0.95)
    for i in range(20):
        b.plan_sol((0.22, 2.6), (0, 0.012, 6 - i * 6), "#f2f2ea", 0.8)
    for i in range(6):
        b.plan_sol((0.9, 3.2), (-4.2 + i * 1.7, 0.013, -14), "#f2f2ea", 0.8)
    for s in (-1, 1):
        b.bloc((3.5, 0.24, 240), (s * 7.25, 0.12, -30), "#4a4f5c" if nuit else "#d6d6d2", r=0.02, rug=1)
        b.bloc((0.25, 0.3, 240), (s * 5.55, 0.15, -30), "#5c6170" if nuit else "#e9e9e6", r=0.04)
    for i in range(10):
        maison(b, -12, 8 - i * 7.7, i * 2, nuit, -1)
        maison(b, 12, 4 - i * 7.7, i * 2 + 1, nuit, 1)
    for i in range(6):
        B.lampadaire(b, (-6.1, 0.24, 2 - i * 13), nuit, 1, d.col)
        B.lampadaire(b, (6.1, 0.24, -4.5 - i * 13), nuit, -1, d.col)
    B.arbre(b, (-7.9, 0.24, -5), 1)
    B.arbre(b, (7.9, 0.24, -11), 2)
    B.arbre(b, (-7.9, 0.24, -24), 3)
    B.arbre(b, (7.9, 0.24, -31), 4)
    B.buisson(b, (8.1, 0.24, 3))
    B.buisson(b, (-8.1, 0.24, -16))
    B.banc(b, (-7.6, 0.24, 1), math.pi / 2)
    B.poubelle(b, (7.6, 0.24, -1.5))
    B.voiture(b, (4.0, 0, -9), 1)
    B.voiture(b, (-4.0, 0, -22), 2, math.pi)
    B.voiture(b, (4.0, 0, -36), 3)
    return d


# =====================================================================================
# place du village (Ville.tsx)
# =====================================================================================
def fontaine(b, p):
    with b.groupe(p):
        b.maille(geo.cylindre(3.2, 3.4, 1, 40), (0, 0.5, 0), c="#d8d2c6", rug=0.8)
        b.maille(geo.cylindre(2.9, 2.9, 0.1, 40), (0, 0.95, 0), c="#5fb3e0", rug=0.1, metal=0.1, ombre=False)
        b.maille(geo.cylindre(0.35, 0.5, 2.2, 20), (0, 2, 0), c="#d8d2c6")
        b.maille(geo.cylindre(1.3, 0.6, 0.5, 24), (0, 3.1, 0), c="#d8d2c6")


def place(scene, collection, nuit=False, foule=16, humeur=None, reglages=None, **_):
    reglages = reglages or {}
    d = Decor(scene, collection, nuit)
    b = d.b
    if nuit:
        ciel_exterieur(d, True)
    else:
        B.lumiere_jour(scene, collection, reglages)
        geo.regler_brouillard("#d4ebfa", 50, 140)
    B.sol(collection, (100, 100), (0, 0, -10), B.texture_paves(), (22, 22))
    for i, x in enumerate((-15, -7.5, 0, 7.5, 15)):
        maison(b, x, -22, 40 + i, nuit, 1, rotY=0)
    maison(b, -21, -12, 50, nuit, -1)
    maison(b, 21, -12, 51, nuit, 1)
    fontaine(b, (0, 0, -14))
    B.fanions(b, (-14, 9, -8), (14, 9, -8))
    B.fanions(b, (-14, 8.5, -16), (14, 8.5, -16))
    B.lampadaire(b, (-11, 0, -4), nuit, 1, d.col)
    B.lampadaire(b, (11, 0, -4), nuit, -1, d.col)
    gens = []
    for i in range(foule):
        a = -1.1 + (2.2 * i) / max(1, foule - 1) + (random(f"pa{i}") - 0.5) * 0.12
        rayon = 7 + random(f"pr{i}") * 5
        gens.append({
            "tenue": figurant(100 + i),
            "pos": (math.sin(a) * rayon, 0, -math.cos(a) * rayon + 1),
            "rot": -a + (random(f"po{i}") - 0.5) * 0.6,
            "expr": humeur or EXPRESSIONS_FOULE[int(random(f"pe{i}") * len(EXPRESSIONS_FOULE))],
            "anim": "bras-leves" if random(f"pn{i}") > 0.8 else "idle",
        })
    ecarter(gens, 1.7)
    d.gens = gens
    return d


# =====================================================================================
# mairie (extérieur)
# =====================================================================================
def drapeau(b, p):
    with b.groupe(p):
        b.bloc((0.14, 4.2, 0.14), (0, 0, 0), "#d0d0d0", r=0.05, metal=0.6, rug=0.3, rot=(0.5, 0, 0))
        with b.groupe((0, 1.1, 1.0), (0.5, 0, 0)):
            for i, c in enumerate(("#1f4fb5", "#f6f6f6", "#d32a2a")):
                b.bloc((0.04, 1.2, 0.6), (0, 0.9, 0.3 + i * 0.6), c, r=0.01)


def mairie(scene, collection, texte=None, nuit=False, **_):
    texte = texte or "MAIRIE"
    d = Decor(scene, collection, nuit)
    b = d.b
    ciel_exterieur(d, nuit)
    B.sol(collection, (90, 90), (0, 0, -10), B.texture_paves(), (18, 18))
    with b.groupe((0, 0, -14)):
        b.bloc((26, 12, 7), (0, 6, 0), "#efe6d4", r=0.08)
        b.bloc((26.6, 0.7, 7.6), (0, 12.2, 0), "#d8cdb8", r=0.06)
        b.bloc((22, 3, 6), (0, 14, -0.5), "#5b6470", r=0.1)
        b.maille(geo.cylindre(7, 7, 0.6, 3), (0, 13.9, 3.2), (-math.pi / 2, 0, 0), "#e7dcc6", 0.9, echelle=(1, 1, 0.4))
        B.horloge(b, (0, 14.3, 3.6), r=0.9, heure=12, minute=0)
        for x in (-6, -3, 0, 3, 6):
            b.maille(geo.cylindre(0.55, 0.62, 10.6, 24), (x, 5.3, 4.2), c="#f6f1e6", rug=0.8)
        b.bloc((15, 1.7, 2.4), (0, 11.3, 4.2), "#e7dcc6", r=0.05)
        B.panneau(d, texte, (8, 1.3), b.m @ T(0, 11.3, 5.46), fond="#e7dcc6", couleur="#2a3550", police="800")
        b.bloc((3.4, 5.2, 0.3), (0, 3.2, 3.55), "#6b3f26", r=0.08)
        for x in (-10.5, -8, 8, 10.5):
            for y in (3.4, 8):
                with b.groupe((x, y, 3.55)):
                    b.bloc((1.8, 2.8, 0.14), c="#fafafa", r=0.04)
                    b.bloc((1.5, 2.5, 0.06), (0, 0, 0.06), "#ffd98a" if nuit else "#5e7fa6",
                           emissif="#ffc46b" if nuit else None, r=0.02, rug=0.15, ombre=False)
        for i in range(3):
            b.bloc((16 - i * 1.2, 0.35, 1.2), (0, 0.17 + i * 0.35, 6.4 - i * 0.9), "#d6d0c4", r=0.04)
        drapeau(b, (-2.2, 11.6, 3.9))
        drapeau(b, (2.2, 11.6, 3.9))
    B.lampadaire(b, (-9, 0, -3), nuit, 1, d.col)
    B.lampadaire(b, (9, 0, -3), nuit, -1, d.col)
    B.plante(b, (-6, 0, -4.6), 1.2)
    B.plante(b, (6, 0, -4.6), 1.2)
    B.arbre(b, (-14, 0, 2), 7)
    B.arbre(b, (14, 0, -1), 8)
    return d


# =====================================================================================
# boulangerie (intérieur)
# =====================================================================================
def viennoiserie(b, p, seed):
    t = int(random(f"vi{seed}") * 3)
    if t == 0:
        b.maille(geo.tore(0.2, 0.12, 10, 16, math.pi * 1.2), p, (math.pi / 2, 0, random(f"vr{seed}") * 3), "#d6913f", 0.7)
    elif t == 1:
        b.maille(geo.sphere(0.25, 16, 10, math.pi / 2), p, c="#8b4a2b", rug=0.6)
    else:
        b.bloc((0.5, 0.18, 0.35), p, "#e8b86b", r=0.08, ombre=False)


def boulangerie(scene, collection, texte=None, **_):
    texte = texte or "BOULANGERIE"
    d = Decor(scene, collection)
    b = d.b
    B.piece(d, "#c98f5a", B.texture_damier("#f1ece2", "#8a4b32"), (7, 9), mur_haut="#f7ead4", plinthe="#7a4a2a")
    B.lumiere_interieur(scene, collection, d.fond, soleil_p=(14, 14, 12))
    B.panneau(d, texte, (9, 1.5), T(0, 7.2, -6.85), fond="#7a1f2b", couleur="#ffffff", police="800")
    for r, y in enumerate((2.6, 4.2, 5.8)):
        b.bloc((14, 0.16, 1.0), (0, y, -6.4), "#8b5a33", r=0.03)
        for i in range(16):
            b.maille(geo.capsule(0.13, 1.5, 6, 12), (-6.6 + i * 0.88, y + 0.35, -6.4),
                     (0.35, 0, 0.12 * (1 if r % 2 else -1)), "#d99a4e", 0.75)
    with b.groupe((0, 0, -3.2)):
        b.bloc((13, 2.2, 1.8), (0, 1.1, 0), "#7a4a2a", r=0.06)
        b.bloc((13.2, 0.12, 2.0), (0, 2.25, 0), "#e8dcc8", r=0.03)
        b.boite((12.6, 1.2, 1.6), (0, 2.9, 0.1), mat=B.matiere_alpha("#e8f6ff", 0.22), ombre=False)
        for i in range(18):
            viennoiserie(b, (-5.8 + (i % 9) * 1.45, 2.45, -0.35 if i < 9 else 0.4), i)
        b.bloc((1.3, 0.9, 1.0), (5.4, 3.75, 0), "#3a3d45", r=0.08)
        b.bloc((0.9, 0.5, 0.1), (5.4, 4.2, -0.3), "#5ad1ff", emissif="#2a9fd0", r=0.03, ombre=False)
    B.horloge(b, (-8, 6.8, -6.85), r=0.6, heure=7, minute=30)
    B.plante(b, (8.4, 0, 3))
    for x in (-4, 0, 4):
        B.plafonnier(b, (x, 8.4, 1))
    return d


# =====================================================================================
# salle des mariages (mairie, intérieur)
# =====================================================================================
def salle_mariage(scene, collection, texte=None, **_):
    texte = texte or "SALLE DES MARIAGES"
    d = Decor(scene, collection)
    b = d.b
    B.piece(d, "#e8dcc6", B.texture_paves("#d8cbb4"), (6, 8), mur_haut="#f7f1e6", plinthe="#a88a5a", plafond="#ddd3c2")
    B.lumiere_interieur(scene, collection, d.fond, soleil_p=(-14, 14, 10))
    B.panneau(d, texte, (8, 1.2), T(0, 7.3, -6.85), fond="#f7f1e6", couleur="#2a3550", police="800")
    for x in (-4.5, 4.5):
        with b.groupe((x, 3.6, -6.8)):
            for i, c in enumerate(("#1f4fb5", "#f6f6f6", "#d32a2a")):
                b.bloc((0.7, 4.6, 0.06), (-0.7 + i * 0.7, 0, 0), c, r=0.02)
    b.bloc((6, 2.1, 1.8), (0, 1.05, -4.2), "#7a4a2a", r=0.06)
    b.bloc((6.2, 0.12, 2.0), (0, 2.16, -4.2), "#5e3820", r=0.03)
    b.bloc((1.6, 0.06, 1.1), (-1.2, 2.25, -4.1), "#fbf6e9", r=0.01, ombre=False)
    with b.groupe((2.2, 2.6, -4.2)):
        b.maille(geo.cylindre(0.25, 0.2, 0.5, 16), (0, -0.2, 0), mat=B.matiere_alpha("#e8f6ff", 0.5), ombre=False)
        for i, c in enumerate(("#e74c3c", "#ffffff", "#e84393", "#f1c40f")):
            b.maille(geo.sphere(0.16, 12, 10), (math.sin(i * 1.6) * 0.18, 0.25 + (i % 2) * 0.1, math.cos(i * 1.6) * 0.18),
                     c=c, rug=1.0, ombre=False)
    b.plan_sol((3, 15), (0, 0.015, 3.5), "#b3202e", 1.0)
    for i, x in enumerate((-7.4, -5.8, -4.2, 4.2, 5.8, 7.4)):
        for j, z in enumerate((0.5, 3.2, 5.9)):
            with b.groupe((x, 0, z)):
                b.bloc((1.2, 0.14, 1.1), (0, 1.15, 0), "#c9a15a", r=0.04)
                b.bloc((1.2, 1.4, 0.14), (0, 1.9, 0.5), "#c9a15a", r=0.04)
                if random(f"inv{i}{j}") > 0.25:
                    d.figurant(figurant(300 + i * 3 + j), (0, -0.9, 0.05), math.pi,
                               "content" if random(f"ie{i}{j}") > 0.5 else "neutre", graine=i * 3 + j)
    B.plante(b, (-8.6, 0, -6), 1.2)
    B.plante(b, (8.6, 0, -6), 1.2)
    for x in (-4, 4):
        for z in (-2, 6):
            B.plafonnier(b, (x, 8.4, z))
    return d


# =====================================================================================
# registre (src/decors/index.tsx) ; `nuit` = vignette et halo plus forts
# =====================================================================================
def _salles():
    import decors_salles
    return decors_salles


def _horloge():
    import decors_horloge
    return decors_horloge.horloge


def _hotte():
    import decors_hotte
    return decors_hotte


def _ocean():
    import decors_ocean
    return decors_ocean.ocean


def _falaises():
    import decors_falaises
    return decors_falaises.falaises


def _soleil():
    import decors_soleil
    return decors_soleil


def _mur():
    import decors_mur
    return decors_mur


def _numero2():
    import decors_numero2
    return decors_numero2


DECORS = {
    "village": lambda s, c, **k: __import__("decors_village").village(s, c, **k),
    "village-champ": lambda s, c, **k: __import__("decors_village").champ(s, c, **k),
    "mine-entree": lambda s, c, **k: __import__("decors_mine").entree(s, c, **k),
    "mine-gouffre": lambda s, c, **k: __import__("decors_mine").gouffre(s, c, **k),
    "mine-couloir": lambda s, c, **k: __import__("decors_mine").couloir(s, c, **k),
    "mine-salle": lambda s, c, **k: __import__("decors_mine").salle(s, c, **k),
    "forge-mur": lambda s, c, **k: __import__("decors_mine").forge_mur(s, c, **k),
    "chambre-joueur": lambda s, c, **k: __import__("decors_joueur").chambre_joueur(s, c, **k),
    "bureau-maire": lambda s, c, **k: _numero2().bureau_maire(s, c, **k),
    "porte-ville": lambda s, c, **k: _numero2().porte_ville(s, c, **k),
    "portes": lambda s, c, **k: _numero2().portes(s, c, **k),
    "enquete": lambda s, c, **k: _numero2().enquete(s, c, **k),
    "supermarche": lambda s, c, **k: __import__("decors_numero2_ep2").supermarche(s, c, **k),
    "piece-vide-nuit": lambda s, c, **k: __import__("decors_numero2_ep3").piece_vide(s, c, **k),
    "mur": lambda s, c, **k: _mur().mur(s, c, "jour", **k),
    "mur-soir": lambda s, c, **k: _mur().mur(s, c, "soir", **k),
    "rue-jour": lambda s, c, **k: rue(s, c, False, **k),
    "rue-nuit": lambda s, c, **k: rue(s, c, True, **k),
    "classe": lambda s, c, **k: _salles().classe(s, c, **k),
    "cour": lambda s, c, **k: _salles().cour(s, c, **k),
    "cour-foule": lambda s, c, **k: _salles().cour(s, c, foule=18, **k),
    "cantine": lambda s, c, **k: _salles().cantine(s, c, **k),
    "mairie": lambda s, c, **k: mairie(s, c, nuit=False, **k),
    "mairie-nuit": lambda s, c, **k: mairie(s, c, nuit=True, **k),
    "salle-mariage": salle_mariage,
    "boulangerie": boulangerie,
    "place": lambda s, c, **k: place(s, c, False, **k),
    "place-nuit": lambda s, c, **k: place(s, c, True, **k),
    "chambre": lambda s, c, **k: _salles().chambre(s, c, False, **k),
    "chambre-nuit": lambda s, c, **k: _salles().chambre(s, c, True, **k),
    "salon": lambda s, c, **k: _salles().salon(s, c, False, **k),
    "salon-nuit": lambda s, c, **k: _salles().salon(s, c, True, **k),
    "gymnase": lambda s, c, **k: _salles().gymnase(s, c, **k),
    "stade": lambda s, c, **k: _salles().stade(s, c, **k),
    "bibliotheque": lambda s, c, **k: _salles().bibliotheque(s, c, **k),
    "maternite": lambda s, c, **k: _salles().maternite(s, c, **k),
    "falaises": lambda s, c, **k: _falaises()(s, c, False, **k),
    "falaises-soir": lambda s, c, **k: _falaises()(s, c, False, soir=True, **k),
    "falaises-nuit": lambda s, c, **k: _falaises()(s, c, True, **k),
    "horloge": lambda s, c, **k: _horloge()(s, c, **k),
    "hotte": lambda s, c, **k: _hotte().hotte(s, c, **k),
    "salon-noel": lambda s, c, **k: _hotte().salon_noel(s, c, **k),
    "ocean-matin": lambda s, c, **k: _ocean()(s, c, "matin", **k),
    "ocean-soir": lambda s, c, **k: _ocean()(s, c, "soir", **k),
    "ocean-nuit": lambda s, c, **k: _ocean()(s, c, "nuit", **k),
    "soleil": lambda s, c, **k: _soleil().soleil(s, c, **k),
    "soleil-enface": lambda s, c, **k: _soleil().soleil(s, c, enface=True, **k),
    "cave": lambda s, c, **k: _soleil().cave(s, c, **k),
    "cinema": lambda s, c, **k: _salles().cinema(s, c, **k),
    "cinema-ecran": lambda s, c, **k: _salles().cinema_ecran(s, c, **k),
}
NUIT = {"mine-gouffre", "mine-couloir", "mine-salle", "chambre-joueur", "cave", "piece-vide-nuit", "ocean-nuit", "hotte", "salon-noel", "falaises-nuit", "rue-nuit", "mairie-nuit", "place-nuit", "chambre-nuit", "salon-nuit", "cinema", "cinema-ecran"}


def construire(nom, scene, collection, texte=None, n_visage_foule=256, foule_animee=True, numeros=False, humeur_foule=None, appoint=(), passants=(), **k):
    """Construit le décor `nom` (identifiant de script) et ses figurants.
    `numeros` : chaque figurant porte son rang de naissance (série « Le numéro 2 ») ; `humeur_foule` : {"expr": [...], "anim": [...]} ;
    `appoint` : lampes d'appoint [[x, y, z, intensité, couleur], …]."""
    d = DECORS[nom](scene, collection, texte=texte, **k)
    for a in appoint:
        B.point(collection, tuple(a[:3]), a[3], a[4], rayon=0.6)
    if numeros:
        import decors_mur
        for i, g in enumerate(d.gens):
            g["tenue"] = {**g["tenue"], **{c: v for c, v in decors_mur.passant(400 + i).items() if c in ("numero", "haut")}}
    for i, g in enumerate(d.gens if humeur_foule else ()):
        g["expr"] = choisir(humeur_foule.get("expr", [g["expr"]]), f"hf{i}")
        g["anim"] = choisir(humeur_foule.get("anim", [g["anim"]]), f"ha{i}")
    if passants:                                            # figurants numérotés placés à la main (decors_numero2_ep2.py)
        import decors_numero2_ep2
        decors_numero2_ep2.passants(d, passants)
    d.nuit = nom in NUIT
    if d.fond is not None:
        # fond d'une pièce, vu au-dessus des murs dans les plans larges : dans Remotion il sort blanc dans les
        # pièces à plafonniers (halo) et noir dans les autres (constaté sur les planches) ; on reproduit ce rendu
        blanc = getattr(d.b, "plafonniers", False) and not d.nuit
        scene.world.node_tree.nodes["fond_vu"].inputs["Strength"].default_value = 1.3 if blanc else 0.0
    return d.finir(n_visage_foule, foule_animee)
