"""
Objets tenus en main ou posés : portage de src/components/Objets.tsx.
Origine = point de prise (centre de l'objet). Repère three.js.
"""
import math
import geo
from geo import T, R, S, matiere


def _b(lot, t, p=(0, 0, 0), c="#888888", r=0.04, rot=(0, 0, 0), rug=0.6, m=None, base=None):
    rr = min(r, min(t) / 2 - 0.001)
    lot.ajouter(geo.bloc_arrondi(t, rr, 3), base @ T(*p) @ R(*rot), m or matiere(c, rug))


OBJETS_PASSANT = {"balai", "balai-sol", "poule", "poule-regarde", "corbeau", "epouvantail", "plume", "pomme", "piece", "marteau", "hallebarde", "epee-main", "tonneau", "caisse",
                  "foin", "panneau-chemins", "panneau-guerre", "potion", "casque-pendu", "crayon",
                  "recette", "avis-pierre", "avis-herbe", "caisse-pommes"}

OBJETS_MINE = {"lanterne-mine", "lanterne-eteinte", "fromage", "fromage-fleche", "pierre-bleue", "cristaux", "epee-geant", "epee-sol", "tablier-grand", "tablier-petit", "tablier-petit-tenu",
               "fleche", "chauve-souris", "casque-bleu", "rocher", "eboulis", "wagonnet", "pioche", "bourse"}


def construire(lot, type_, couleur=None, base=None):
    """Ajoute l'objet `type_` au lot, transformé par la matrice `base` (repère three)."""
    base = base if base is not None else T()

    def B(t, p=(0, 0, 0), c="#888888", r=0.04, rot=(0, 0, 0), rug=0.6, m=None, b=None):
        _b(lot, t, p, c, r, rot, rug, m, b if b is not None else base)

    def maille(forme, m, mat):
        lot.ajouter(forme, base @ m, mat)

    if type_.startswith("kit:"):  # objets 3D des packs Kenney (voir kits.py)
        import kits
        kits.ajouter(lot, type_[4:], base)
    elif type_ in OBJETS_MINE:     # épisode 2, la mine (decors_mine.py)
        import decors_mine
        decors_mine.objet(lot, type_, couleur, base)
    elif type_ in OBJETS_PASSANT:  # série « Passant » (decors_village.py)
        import decors_village
        decors_village.objet(lot, type_, couleur, base)
    elif type_ == "cadeau":
        c, ruban = couleur or "#e74c3c", "#f6d04d"
        B((0.9, 0.75, 0.9), c=c, r=0.06)
        B((0.98, 0.18, 0.98), (0, 0.3, 0), c=c, r=0.05)
        B((0.18, 0.8, 0.94), c=ruban, r=0.03)
        B((0.94, 0.8, 0.18), c=ruban, r=0.03)
        B((0.34, 0.22, 0.14), (-0.16, 0.48, 0), rot=(0, 0, 0.5), c=ruban, r=0.08)
        B((0.34, 0.22, 0.14), (0.16, 0.48, 0), rot=(0, 0, -0.5), c=ruban, r=0.08)
    elif type_ == "panier":
        # panier de croissants suspendu à un fil : origine = crochet
        B((0.07, 0.95, 0.07), (-0.42, -0.5, 0), c="#8b5a33", rot=(0, 0, -0.75), r=0.03)
        B((0.07, 0.95, 0.07), (0.42, -0.5, 0), c="#8b5a33", rot=(0, 0, 0.75), r=0.03)
        maille(geo.cylindre(0.95, 0.7, 0.75, 20), T(0, -1.2, 0), matiere("#c48a4c", 0.9))
        for y in (-0.88, -1.15, -1.42):
            maille(geo.tore(0.95 - (-0.85 - y) * 0.32, 0.055, 6, 24), T(0, y, 0) @ R(math.pi / 2, 0, 0), matiere("#9a6432", 0.9))
        for i, (x, z) in enumerate(((-0.45, 0.1), (0.1, 0.42), (0.45, -0.1), (-0.05, -0.4), (0.0, 0.05))):
            maille(geo.tore(0.24, 0.13, 8, 14, math.pi * 1.2), T(x, -0.72 + 0.05 * (i % 2), z) @ R(1.1, i * 1.3, 0.3), matiere("#e09a3e", 0.6))
    elif type_ == "ciseaux-casses":
        # posés à plat : deux moitiés séparées, une lame brisée
        for x, r, c in ((-0.45, 0.5, "#e67e22"), (0.5, -0.9, "#e67e22")):
            maille(geo.tore(0.24, 0.075, 8, 18), T(x, 0.09, 0.55) @ R(math.pi / 2, 0, 0), matiere(c, 0.5))
            B((0.17, 0.08, 0.95), (x, 0.09, -0.12), c="#cfd6dc", rot=(0, r * 0.3, 0), r=0.03, rug=0.3)
        B((0.17, 0.08, 0.5), (0.95, 0.07, -0.75), c="#cfd6dc", rot=(0, 1.1, 0), r=0.03, rug=0.3)
    elif type_ == "hache-cassee":
        B((0.2, 0.2, 1.5), (0, 0.12, 0.5), c="#9b6a3f", r=0.07)
        B((0.2, 0.2, 0.8), (0.55, 0.12, -0.75), c="#9b6a3f", r=0.07, rot=(0, 0.7, 0))
        B((0.95, 0.16, 0.6), (1.0, 0.12, -1.15), c="#b9c2c9", r=0.05, rot=(0, 0.7, 0), rug=0.35)
        B((0.32, 0.14, 0.24), (0.15, 0.09, -1.5), c="#b9c2c9", r=0.04, rot=(0, 0.3, 0), rug=0.35)
    elif type_ == "linge-tshirt":
        # linge pendu : origine = fil
        c = couleur or "#3498db"
        B((0.95, 1.25, 0.1), (0, -0.7, 0), c=c, r=0.04, rug=0.95)
        B((0.5, 0.42, 0.1), (-0.62, -0.32, 0), c=c, r=0.04, rot=(0, 0, 0.35), rug=0.95)
        B((0.5, 0.42, 0.1), (0.62, -0.32, 0), c=c, r=0.04, rot=(0, 0, -0.35), rug=0.95)
        for x in (-0.35, 0.35):
            B((0.09, 0.28, 0.16), (x, -0.05, 0), c="#d9a866", r=0.03)
    elif type_ == "linge-drap":
        B((1.7, 1.9, 0.07), (0, -1.0, 0), c=couleur or "#fafafa", r=0.03, rug=0.95)
        for x in (-0.7, 0.7):
            B((0.09, 0.28, 0.16), (x, -0.05, 0), c="#d9a866", r=0.03)
    elif type_ == "linge-chaussette":
        B((0.32, 0.75, 0.12), (0, -0.42, 0), c=couleur or "#f1c40f", r=0.05, rug=0.95)
        B((0.55, 0.3, 0.12), (0.12, -0.82, 0), c=couleur or "#f1c40f", r=0.06, rug=0.95)
        B((0.09, 0.28, 0.16), (0, -0.05, 0), c="#d9a866", r=0.03)
    elif type_ == "livre":
        B((0.9, 1.2, 0.22), c=couleur or "#2f6fb5", r=0.03)
        B((0.82, 1.14, 0.18), (0.04, 0, 0), c="#fbf6e9", r=0.02)
    elif type_ == "ballon":
        maille(geo.sphere(0.45, 24, 16), T(), matiere(couleur or "#fafafa", 0.5))
    elif type_ == "basket":
        maille(geo.sphere(0.5, 24, 16), T(), matiere("#e8742a", 0.6))
    elif type_ == "telephone":
        B((0.42, 0.8, 0.07), c="#1d1d22", r=0.06, rug=0.3)
        B((0.36, 0.68, 0.01), (0, 0, 0.04), c="#4aa3ff", r=0.02, rug=0.2)
    elif type_ == "ecrin":
        B((0.5, 0.25, 0.45), c="#8e1b3c", r=0.05)
        B((0.5, 0.06, 0.45), (0, 0.3, -0.2), rot=(-1.1, 0, 0), c="#8e1b3c", r=0.03)
        maille(geo.tore(0.1, 0.025, 8, 24), T(0, 0.2, 0.02), matiere("#f4c542", 0.2, 0.9))
        maille(geo.octaedre(0.06), T(0, 0.32, 0.02), matiere("#e8f8ff", 0.05, 0.3))
    elif type_ == "diplome":
        b2 = base @ R(0, 0, math.pi / 2)
        lot.ajouter(geo.cylindre(0.13, 0.13, 1.1, 16), b2, matiere("#fbf3dc"))
        B((0.3, 0.12, 0.3), c="#c62d2d", r=0.04, b=b2)
    elif type_ == "bouquet":
        maille(geo.cylindre(0, 0.3, 0.9, 12), T(0, -0.35, 0), matiere("#f3e7d3"))
        for x, y, z, c in ((0, 0.2, 0, "#e74c3c"), (-0.2, 0.12, 0.05, "#f1c40f"), (0.2, 0.12, 0.05, "#e84393"),
                           (0, 0.12, -0.18, "#ffffff"), (0, 0.08, 0.2, "#9b59b6")):
            maille(geo.sphere(0.15, 12, 10), T(x, y, z), matiere(c))
    elif type_ == "pancarte":
        B((0.08, 1.6, 0.08), (0, -0.6, 0), c="#8b5a33")
        B((1.4, 0.9, 0.06), (0, 0.4, 0), c=couleur or "#ffffff", r=0.02)
    elif type_ == "grille-pain":
        B((1.1, 0.75, 0.7), c=couleur or "#d8dde3", r=0.18, rug=0.25)
        B((0.5, 0.05, 0.12), (0, 0.38, -0.14), c="#2b2b30", r=0.02)
        B((0.5, 0.05, 0.12), (0, 0.38, 0.14), c="#2b2b30", r=0.02)
        B((0.45, 0.4, 0.08), (0, 0.5, -0.14), c="#d99a4e", r=0.05)
        B((0.45, 0.4, 0.08), (0, 0.5, 0.14), c="#c98a3e", r=0.05)
        B((0.08, 0.2, 0.08), (0.57, 0.05, 0), c="#2b2b30", r=0.03)
    elif type_ == "miroir":
        c = couleur or "#e84393"
        maille(geo.cylindre(0.42, 0.42, 0.08, 40), R(math.pi / 2, 0, 0), matiere(c, 0.4))
        maille(geo.disque(0.35, 40), T(0, 0, 0.045), matiere("#dff3ff", 0.08, 0.6, "#bfe6ff", 0.6))
        maille(geo.plan(0.07, 0.3), T(-0.1, 0.12, 0.05) @ R(0, 0, 0.6), matiere("#ffffff", basique=True))
        B((0.12, 0.6, 0.08), (0, -0.7, 0), c=c, r=0.04)
    elif type_ == "pigeon":
        # pigeon de profil (bec vers +x), ~0,9 de haut ; origine au centre (posé au sol : y = 0,45 × taille)
        gris = couleur or "#8e96a3"
        base = base @ T(0, -0.45, 0)
        B((0.62, 0.42, 0.38), (0, 0.42, 0), c=gris, r=0.16)
        B((0.3, 0.32, 0.36), (0.2, 0.48, 0), c="#6f8f86", r=0.12)
        B((0.2, 0.2, 0.3), (0.27, 0.62, 0), c="#5f9c8a", r=0.08)
        B((0.28, 0.28, 0.26), (0.33, 0.78, 0), c="#7d8592", r=0.11)
        B((0.14, 0.06, 0.07), (0.52, 0.76, 0), c="#e8a33a", r=0.02)
        for s_ in (-1, 1):
            maille(geo.sphere(0.045, 12, 10), T(0.42, 0.83, s_ * 0.12), matiere("#f39c12", 0.3))
            maille(geo.sphere(0.022, 10, 8), T(0.445, 0.835, s_ * 0.15), matiere("#111111", 0.2))
            B((0.46, 0.24, 0.06), (-0.04, 0.46, s_ * 0.2), c="#6e7682", r=0.05)
            B((0.2, 0.04, 0.065), (-0.05, 0.42, s_ * 0.2), c="#2d3038", r=0.015)
            B((0.2, 0.04, 0.065), (-0.05, 0.5, s_ * 0.2), c="#2d3038", r=0.015)
            B((0.04, 0.2, 0.04), (0.02, 0.1, s_ * 0.08), c="#d86b6b", r=0.015)
            B((0.14, 0.03, 0.08), (0.06, 0.015, s_ * 0.08), c="#d86b6b", r=0.012)
        B((0.3, 0.08, 0.22), (-0.42, 0.38, 0), rot=(0, 0, 0.25), c="#5c6470", r=0.03)
    elif type_ == "chaussette":
        c = couleur or "#e74c3c"
        b2 = base @ R(0, 0, 0.15)
        B((0.42, 0.85, 0.3), (0, 0.2, 0), c=c, r=0.12, b=b2)
        B((0.65, 0.34, 0.3), (0.13, -0.3, 0), c=c, r=0.14, b=b2)
        B((0.46, 0.12, 0.33), (0, 0.55, 0), c="#ffffff", r=0.04, b=b2)
        B((0.44, 0.1, 0.32), (0, 0.25, 0), c="#ffffff", r=0.04, b=b2)
        B((0.25, 0.3, 0.31), (0.36, -0.32, 0), c="#ffffff", r=0.1, b=b2)
    elif type_ == "bonbons":
        for i, (x, y, z, c) in enumerate(((-0.25, 0, 0, "#e74c3c"), (0.22, 0.04, 0.05, "#3498db"),
                                          (0, 0.22, -0.05, "#f1c40f"), (0.05, -0.18, 0.1, "#2ecc71"))):
            g = T(x, y, z) @ R(0, 0, i * 0.7)
            maille(geo.sphere(0.13, 16, 12), g, matiere(c, 0.2))
            for sens in (-1, 1):
                maille(geo.cylindre(0, 0.09, 0.14, 8), g @ T(sens * 0.18, 0, 0) @ R(0, 0, sens * math.pi / 2), matiere(c, 0.3))
    elif type_ == "porte":
        B((2.6, 5.4, 0.3), (0, 2.7, 0), c="#fafafa", r=0.04)
        B((2.2, 5.1, 0.2), (0, 2.55, 0.08), c=couleur or "#a0693d", r=0.04)
        B((1.7, 1.8, 0.05), (0, 3.6, 0.2), c="#8e5a33", r=0.03)
        B((1.7, 1.8, 0.05), (0, 1.4, 0.2), c="#8e5a33", r=0.03)
        maille(geo.sphere(0.1, 12, 8), T(0.8, 2.5, 0.25), matiere("#e8b923", 0.3, 0.7))
    elif type_ == "baguette":
        b2 = base @ R(0, 0, math.pi / 2)
        lot.ajouter(geo.capsule(0.16, 1.8, 6, 14), b2, matiere(couleur or "#b9773a", 0.8))
        for y in (-0.5, 0, 0.5):
            lot.ajouter(geo.boite((0.05, 0.25, 0.12)), b2 @ T(0.13, y, 0) @ R(0, 0, 0.5), matiere("#e3b27a", 0.9))
    elif type_ == "echiquier":
        B((2.0, 0.12, 2.0), c="#5e3820", r=0.03)
        for i in range(64):
            c = "#6b4428" if (i + i // 8) % 2 else "#f0dcb4"
            maille(geo.plan(0.25, 0.25), T(-0.875 + (i % 8) * 0.25, 0.065, -0.875 + (i // 8) * 0.25) @ R(-math.pi / 2, 0, 0), matiere(c))
        for x, z, c, h in ((0.125, -0.875, "#fafafa", 0.5), (-0.375, 0.875, "#1b1b1b", 0.55), (0.375, 0.875, "#1b1b1b", 0.45),
                           (0.625, -0.125, "#1b1b1b", 0.35), (-0.125, 0.375, "#fafafa", 0.35), (0.375, -0.375, "#fafafa", 0.4),
                           (-0.625, 0.625, "#1b1b1b", 0.3), (0.875, 0.625, "#1b1b1b", 0.3)):
            maille(geo.cylindre(0.06, 0.1, h, 16), T(x, 0.07 + h / 2, z), matiere(c, 0.3))
            maille(geo.sphere(0.07, 12, 10), T(x, 0.07 + h + 0.05, z), matiere(c, 0.3))
    elif type_ == "reglement":
        c = couleur or "#1b3b6f"
        B((1.4, 0.45, 1.9), c=c, r=0.05)
        B((1.3, 0.4, 1.8), (0.06, 0, 0), c="#fbf6e9", r=0.03)
        B((1.42, 0.06, 1.92), (0, 0.24, 0), c=c, r=0.02)
    elif type_ == "trophee":
        B((0.5, 0.2, 0.5), (0, -0.4, 0), c="#3a2a1d")
        maille(geo.cylindre(0.06, 0.1, 0.3, 12), T(0, -0.15, 0), matiere("#f4c542", 0.25, 0.9))
        maille(geo.cylindre(0.3, 0.12, 0.45, 20), T(0, 0.2, 0), matiere("#f4c542", 0.25, 0.9))
    elif type_ == "table-the":  # table ronde nappée, théière et tasses parfaitement droites
        maille(geo.cylindre(1.7, 1.95, 1.7, 32), T(0, 0.95, 0), matiere("#ffffff", 0.9))
        maille(geo.cylindre(1.75, 1.75, 0.12, 32), T(0, 1.84, 0), matiere("#fdf3f6", 0.8))
        por, ore = matiere("#ffffff", 0.2), matiere("#d8a634", 0.3, 0.6)
        maille(geo.sphere(0.42, 24, 16), T(0, 2.28, 0), por)
        maille(geo.cylindre(0.2, 0.26, 0.1, 20), T(0, 2.68, 0), ore)
        maille(geo.sphere(0.09, 12, 8), T(0, 2.78, 0), ore)
        maille(geo.cylindre(0.07, 0.13, 0.55, 12), T(0.52, 2.38, 0) @ R(0, 0, -0.8), por)
        maille(geo.tore(0.22, 0.05, 8, 20), T(-0.46, 2.3, 0), ore)
        for x, z in ((-0.95, 0.75), (0.95, 0.75), (0, -1.1)):
            maille(geo.cylindre(0.42, 0.3, 0.06, 24), T(x, 1.94, z), por)
            maille(geo.cylindre(0.26, 0.17, 0.32, 24), T(x, 2.12, z), por)
            maille(geo.cylindre(0.22, 0.22, 0.02, 24), T(x, 2.275, z), matiere("#a4581c", 0.1))
            maille(geo.tore(0.11, 0.03, 6, 14), T(x + 0.28, 2.12, z), ore)
    elif type_ == "longue-vue":  # sur trépied, vise vers -z, œilleton à y = 4,7 ; origine au sol
        bois, lai = "#7a4a2a", matiere("#d8a634", 0.28, 0.75)
        for a in (0, 2.1, 4.2):
            B((0.16, 4.4, 0.16), (0.62 * math.sin(a), 2.1, 0.62 * math.cos(a)), c=bois, r=0.05, rot=(-0.28 * math.cos(a), 0, 0.28 * math.sin(a)))
        maille(geo.sphere(0.24, 16, 12), T(0, 4.25, 0), lai)
        for z, r1, r2, l in ((-1.1, 0.34, 0.3, 1.5), (0.05, 0.25, 0.25, 1.0), (0.85, 0.2, 0.2, 0.8)):
            maille(geo.cylindre(r1, r2, l, 24), T(0, 4.62, z) @ R(-math.pi / 2, 0, 0), matiere("#7a2e2a", 0.4) if z < 0 else lai)
        for z, r in ((-1.85, 0.38), (-0.36, 0.33), (1.24, 0.25)):
            maille(geo.cylindre(r, r, 0.14, 24), T(0, 4.62, z) @ R(-math.pi / 2, 0, 0), lai)
    elif type_ == "combine":  # combiné du téléphone fixe, tenu à l'oreille
        b3 = base @ T(0.1, -0.5, 0.6) @ R(0, 0, -0.22)   # devant la paume, contre la joue
        B((0.28, 1.5, 0.22), c=couleur or "#c8433a", r=0.09, rug=0.3, b=b3)
        for y in (-0.62, 0.62):
            B((0.42, 0.36, 0.36), (-0.08, y, 0), c=couleur or "#c8433a", r=0.1, rug=0.3, b=b3)
    elif type_ in ("telephone-fixe", "telephone-decroche"):  # vieux téléphone à cadran, origine posée
        B((1.0, 0.42, 0.85), (0, 0.21, 0), c=couleur or "#c8433a", r=0.14, rug=0.3)
        maille(geo.cylindre(0.27, 0.3, 0.1, 24), T(0, 0.42, 0.12) @ R(0.35, 0, 0), matiere("#fbf6e9", 0.4))
        maille(geo.cylindre(0.1, 0.1, 0.13, 16), T(0, 0.44, 0.13) @ R(0.35, 0, 0), matiere(couleur or "#c8433a", 0.3))
        if type_ == "telephone-fixe":
            B((1.25, 0.2, 0.26), (0, 0.72, -0.2), c=couleur or "#c8433a", r=0.09, rug=0.3)
        for x in (-0.5, 0.5) if type_ == "telephone-fixe" else ():
            B((0.32, 0.3, 0.34), (x, 0.6, -0.2), c=couleur or "#c8433a", r=0.1, rug=0.3)
    elif type_ == "soupe":  # bol renversé par le vent, la soupe part à l'horizontale vers -x
        s = matiere("#f08a24", 0.15)
        maille(geo.cylindre(0.55, 0.28, 0.45, 28), T(0, 0, 0) @ R(0, 0, 1.15), matiere("#ffffff", 0.3))
        for i in range(11):
            t = 0.36 - i * 0.02 + 0.09 * math.sin(i * 2.3)
            maille(geo.sphere(1, 16, 10), T(-0.45 - i * 0.36, 0.12 + 0.16 * math.sin(i * 1.1), 0.14 * math.sin(i * 1.9)) @ S(t * 1.5, t * 0.8, t), s)
        for i in range(7):
            maille(geo.sphere(0.1 + 0.03 * (i % 3), 10, 8), T(-1.2 - i * 0.5, 0.5 * math.sin(i * 2.7), 0.45 * math.cos(i * 1.7)), s)
    elif type_ == "bol-soupe":  # soupe bien à plat (l'aiguille ralentit)
        maille(geo.cylindre(0.6, 0.32, 0.45, 28), T(0, 0.23, 0), matiere("#ffffff", 0.3))
        maille(geo.cylindre(0.53, 0.53, 0.03, 28), T(0, 0.45, 0), matiere("#f08a24", 0.15))
    elif type_ == "casque-audio":  # casque du maire quand il le remet (même forme que l'accessoire « casque »)
        for t, q, c in (((1.62, 0.16, 0.34), (0, 0.86, 0), "#23262e"), *(((0.16, 0.95, 0.3), (x * 0.78, 0.42, 0), "#23262e") for x in (-1, 1)),
                        *(((0.34, 0.78, 0.78), (x * 0.82, 0, 0), "#e2382c") for x in (-1, 1)), *(((0.12, 0.5, 0.5), (x, 0, 0), "#23262e") for x in (-1, 1))):
            B(t, q, c=c, r=0.05)
    elif type_ == "biscotte":  # tenue à la main, déjà croquée
        B((0.62, 0.78, 0.13), (0, 0.2, 0.12), c="#d9964a", r=0.06)
        B((0.5, 0.64, 0.15), (0, 0.2, 0.12), c="#efc07c", r=0.05)
        for x, y in ((0.3, 0.56), (0.16, 0.63)):
            maille(geo.sphere(0.13, 12, 8), T(x, y, 0.12), matiere("#d9964a", 0.9))
    elif type_ == "paquet-biscottes":
        B((1.5, 1.0, 0.8), (0, 0.5, 0), c=couleur or "#e2574c", r=0.05)
        B((1.52, 0.4, 0.82), (0, 0.5, 0), c="#fbf6ec", r=0.03)
        for i in range(4):
            B((0.16, 0.5, 0.62), (-0.45 + i * 0.3, 1.05, 0), c="#e0a45c", r=0.04)
    elif type_ == "affiche-cherche":  # « CHERCHE NUMÉRO 1 » : 1,9 x 2,6, face vers +z, origine au centre
        import decors_mur
        decors_mur.affiche(lot, base @ T(0, -0.85, 0.35))   # tenue par le haut, le visage reste visible
    elif type_ == "liste":  # longue liste de noms rayés, tenue en haut
        B((1.0, 0.09, 0.12), (0, 0.12, 0.2), c="#8b5a33", r=0.03)
        B((0.95, 2.5, 0.03), (0, -1.1, 0.2), c="#fffaf0", r=0.01)
        for i in range(11):
            B((0.62 - 0.12 * (i % 3), 0.06, 0.02), (-0.05, -0.12 - i * 0.2, 0.225), c="#4a5160", r=0.005)
            if i < 9:
                B((0.78, 0.035, 0.02), (-0.03, -0.12 - i * 0.2, 0.24), c="#d8342c", r=0.005, rot=(0, 0, 0.04))
    elif type_ == "baton-craie":
        B((0.13, 0.5, 0.13), (0, -0.05, 0.1), c="#ffffff", r=0.05)
    elif type_ == "haie":  # haie taillée, 5,4 de long selon z
        for i in range(4):
            B((1.5, 2.5 + 0.08 * (i % 2), 1.45), (0, 1.25, -2.0 + i * 1.35), c="#4c9a4a" if i % 2 else "#56a552", r=0.35, rug=0.95)
        for y, z in ((1.9, -1.6), (0.9, -0.4), (1.7, 0.8), (1.0, 1.9)):
            maille(geo.sphere(0.13, 10, 8), T(-0.76, y, z), matiere("#f4c95d", 0.9))
    elif type_ == "transat":  # tête vers -z, pieds vers +z
        bois = matiere("#b38252", 0.8)
        for x in (-1.75, 1.75):
            B((0.18, 0.2, 5.6), (x, 0.95, 0.4), m=bois, r=0.05, rot=(0.0, 0, 0))
            for z in (-1.6, 2.6):
                B((0.18, 1.0, 0.18), (x, 0.45, z), m=bois, r=0.05)
        for i in range(9):
            B((3.5, 0.14, 0.62), (0, 1.02, -0.3 + i * 0.4), c="#f4ead6" if i % 2 else "#2f8f9e", r=0.04, rug=0.95)
        for i in range(7):
            B((3.5, 0.14, 0.62), (0, 1.2 + i * 0.34, -0.75 - i * 0.42), c="#f4ead6" if i % 2 else "#2f8f9e", r=0.04, rug=0.95, rot=(0.68, 0, 0))
    elif type_ == "chat":  # assis, regarde vers +z ; origine au sol
        c, cl = couleur or "#e08a3c", "#fbf0dc"
        B((0.95, 1.15, 0.9), (0, 0.62, -0.1), c=c, r=0.3)
        B((0.55, 0.75, 0.2), (0, 0.6, 0.3), c=cl, r=0.1)
        B((1.05, 0.88, 0.85), (0, 1.55, 0.05), c=c, r=0.24)
        for s_ in (-1, 1):
            B((0.3, 0.38, 0.16), (s_ * 0.34, 2.05, 0.05), c=c, r=0.05, rot=(0, 0, s_ * -0.25))
            B((0.3, 0.3, 0.42), (s_ * 0.26, 0.15, 0.32), c=cl, r=0.1)
            maille(geo.sphere(0.11, 14, 10), T(s_ * 0.25, 1.62, 0.45), matiere("#fbfff0", 0.3))
            B((0.05, 0.17, 0.04), (s_ * 0.25, 1.62, 0.55), c="#1a1a1a", r=0.015)
            B((0.34, 0.07, 0.05), (s_ * 0.25, 1.8, 0.5), c=c, r=0.02, rot=(0, 0, s_ * 0.45))      # sourcils froncés : il boude
        B((0.13, 0.09, 0.08), (0, 1.45, 0.49), c="#e0788a", r=0.03)
        for i in range(5):
            B((0.22, 0.22, 0.32), (0.5 + 0.1 * i, 0.16, -0.35 + 0.17 * i), c=c, r=0.08, rot=(0, 0.5, 0))
    elif type_ == "lanterne":
        B((0.5, 0.1, 0.5), (0, -0.25, 0.1), c="#2f3947", r=0.03)
        B((0.38, 0.55, 0.38), (0, -0.6, 0.1), r=0.08, m=matiere("#ffe2a0", 0.5, 0, "#ffc46b", 2.0))
        B((0.5, 0.1, 0.5), (0, -0.92, 0.1), c="#2f3947", r=0.03)
        B((0.06, 0.3, 0.06), (0, -0.08, 0.1), c="#2f3947", r=0.02)
    elif type_ in ("table", "arbre"):
        # mêmes meubles que les décors (Table de mobilier.tsx, Arbre de commun.tsx)
        import briques
        b = briques.Briques(lot)
        b.pile = [base]
        if type_ == "table":
            briques.table(b, (0, 0, 0), (2.6, 2), 1.9, couleur or "#b98552")
        else:
            briques.arbre(b, (0, 0, 0), 9)
    elif __import__("decors_numero2").objet(lot, type_, couleur, base):  # série « Le numéro 2 »
        pass
    else:
        raise ValueError(f"objet inconnu : {type_}")
