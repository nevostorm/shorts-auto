"""
Série « Le numéro 2 », épisode 2 « L'écriture » : décor et objets propres à cet épisode (le reste : decors_numero2.py).

Décor : supermarche : allée face à la caméra (sol z de -7 à 9), rayons à gauche et à droite (x = ±5,6), rayon du fond en z = -6,2.
Objets :
  mot-penche       : le mot du paquet (« Ne dis rien à maman. »), écriture penchée ; mot-prof : le mot du prof, MÊME écriture (« Maman, c'était pas moi. ») ;
                     suffixe « -m » : les « m » entourés au feutre rouge (comparaison).
  concours-1/2/3/5 : les mots du concours, une écriture par rang (5 = le petit dernier) ; feuille-blanche ; feuille-toi (« Maman, … »).
  affiche-concours, urne, table-concours (urne, crayons, montagne de frites), tas-mots (« couleur » = graine), loupe, ballon-foot, papillon, caddie, crayon-geant.
  col-brode        : dos du col retourné, petit 1 brodé à la main (centre du tissu ; posé derrière la nuque d'un personnage de dos).
Tenue : typeHaut "veste-tricot" = la vieille veste du paquet, portée (personnage.py).
"""
import math

import geo
from geo import T, R, S
from hasard import random
import briques as B
from briques import choisir
import decors
import decors_numero2 as N

PENCHE = -0.17                                              # inclinaison de l'écriture du mot et du prof


# ---------------- papiers ----------------
def _lignes(c, w, h, pas=78, marge=120):
    y = 95
    while y < h:
        c.drawLine(0, y, w, y, N._trait("#a9c6e6", 4))
        y += pas
    if marge:
        c.drawLine(marge, 0, marge, h, N._trait("#e89a9a", 5))


def _penche(skia, c, lignes, x, y, taille, inter, entoure):
    """Écriture de l'inconnu (et du prof) : Patrick Hand penchée ; `entoure` = les « m » cerclés de rouge."""
    f = N._police("PatrickHand-Regular", taille)
    c.save()
    c.rotate(-2.5)
    for i, t in enumerate(lignes):
        c.save()
        c.translate(x + 45 * (i % 2), y + i * inter)
        c.skew(PENCHE, 0)
        c.drawString(t, 0, 0, f, N._enc("#27357a"))
        if entoure:
            for k, ch in enumerate(t):
                if ch in "mM":
                    a, l = f.measureText(t[:k]), f.measureText(ch)
                    c.drawOval(skia.Rect.MakeXYWH(a - 12, -0.60 * taille, l + 24, 0.76 * taille), N._trait("#e0261c", 11))
        c.restore()
    c.restore()


def _mot_penche(entoure):
    def d(skia, c):
        c.clear(skia.Color4f(*B._hex("#fdf8e8"), 1))
        _lignes(c, 1200, 800)
        for x, y, x2, y2 in ((600, 0, 606, 800), (0, 398, 1200, 404)):
            c.drawLine(x, y, x2, y2, N._trait("#e2d9c0", 9))
        _penche(skia, c, ("Ne dis rien", "à maman."), 165, 345, 250, 295, entoure)
    return d


def _mot_prof(entoure):
    def d(skia, c):
        c.clear(skia.Color4f(*B._hex("#fffdf4"), 1))
        _lignes(c, 1200, 800)
        _penche(skia, c, ("Maman, c'était", "pas moi."), 150, 345, 205, 270, entoure)
    return d


# rang : (police, taille, encre, papier, lignes)
CONCOURS = {"1": ("Kalam-Bold", 196, "#23283c", "#ffffff", ("Maman,", "c'était pas", "moi.")),
            "2": ("GloriaHallelujah", 150, "#8a2f7a", "#fff3c9", ("Maman, je veux", "des habits", "NEUFS.")),
            "3": ("IndieFlower", 178, "#1f6b4a", "#e6f3ff", ("Maman, tu m'as", "oublié au", "supermarché.")),
            "5": ("GochiHand", 300, "#d8342c", "#ffe3ec", ("Maman,", "achète."))}


def _concours(n):
    pol, taille, encre, papier, lignes = CONCOURS[n]

    def d(skia, c):
        c.clear(skia.Color4f(*B._hex(papier), 1))
        if n in "13":
            _lignes(c, 1200, 800, marge=0)
        f = N._police(pol, taille)
        maxi = max(f.measureText(t) for t in lignes)
        if maxi > 1060:
            f = N._police(pol, taille * 1060 / maxi)
        pas = 800 / (len(lignes) + 0.35)
        for i, t in enumerate(lignes):
            c.save()
            c.translate(600, pas * (i + 0.92))
            c.rotate({"1": -1.5, "2": 1.5, "3": 0, "5": -4}[n])
            N._centre(c, t, 0, 0, f, N._enc(encre))
            c.restore()
        if n == "5":                                        # il a souligné trois fois
            for k in range(3):
                c.drawLine(300, 712 + k * 26, 930, 690 + k * 24, N._trait(encre, 12))
    return d


def _toi(skia, c):
    c.clear(skia.Color4f(*B._hex("#ffffff"), 1))
    _lignes(c, 1000, 1200, 118, 110)
    f = N._police("PatrickHand-Regular", 230)
    c.drawString("Maman,", 160, 330, f, N._enc("#23283c"))
    for k in range(3):
        c.drawCircle(230 + k * 150, 560, 24, N._enc("#23283c"))


def _affiche(skia, c):
    w, h = 900, 1160
    c.clear(skia.Color4f(*B._hex("#fff6dc"), 1))
    c.drawRect(skia.Rect.MakeXYWH(0, 0, w, 240), N._enc("#2f6fb5"))

    def ligne(t, y, taille, coul, pol="Poppins-Black", maxi=w - 80):
        f = N._police(pol, taille)
        l = f.measureText(t)
        N._centre(c, t, w / 2, y, f if l <= maxi else N._police(pol, taille * maxi / l), N._enc(coul))
    ligne("CONCOURS", 175, 190, "#fff6dc")
    ligne("Écris un mot", 420, 150, "#23283c", "PatrickHand-Regular")
    ligne("à ta maman", 580, 170, "#d8342c", "PatrickHand-Regular")
    c.drawRoundRect(skia.Rect.MakeXYWH(50, 680, w - 100, 420), 40, 40, N._enc("#f7c33c"))
    ligne("À GAGNER", 790, 84, "#7a3b10", "Poppins-Bold")
    ligne("DES FRITES", 925, 130, "#d8342c", maxi=w - 160)
    ligne("À VIE", 1060, 130, "#d8342c", maxi=w - 160)


# ---------------- objets ----------------
def _feuille(lot, m, nom, l, h, px, dessin, ep=0.025):
    N.carte(lot, m, l, h, N.matiere_image(nom, *px, dessin), ep, "#fffdf6")


def _caddie(b):
    """Caddie de supermarché, avant vers +z ; fond du panier à y = 1,35."""
    gris = "#b9c0c8"
    for y in (1.35, 2.0, 2.65):
        for s in (-1, 1):
            b.bloc((0.09, 0.09, 3.0), (s * 1.15, y, 0), gris, r=0.03, metal=0.6, rug=0.3)
            b.bloc((2.36, 0.09, 0.09), (0, y, s * 1.5), gris, r=0.03, metal=0.6, rug=0.3)
    for i in range(7):
        for s in (-1, 1):
            b.bloc((0.06, 1.35, 0.06), (s * 1.15, 2.0, -1.5 + i * 0.5), gris, r=0.02, metal=0.6, rug=0.3)
            b.bloc((0.06, 1.35, 0.06), (-1.15 + i * 2.3 / 6, 2.0, s * 1.5), gris, r=0.02, metal=0.6, rug=0.3)
    b.bloc((2.3, 0.08, 3.0), (0, 1.33, 0), "#9aa3ad", r=0.03, metal=0.5, rug=0.4)
    for s in (-1, 1):
        b.bloc((0.1, 1.2, 0.1), (s * 1.0, 0.75, -1.2), gris, r=0.03, metal=0.6, rug=0.3)
        b.bloc((0.1, 0.1, 2.6), (s * 1.0, 0.45, 0), gris, r=0.03, metal=0.6, rug=0.3)
        b.bloc((0.1, 0.1, 1.0), (s * 1.15, 2.75, -1.9), gris, r=0.03, metal=0.6, rug=0.3)
        for z in (-1.2, 1.2):
            b.maille(geo.cylindre(0.2, 0.2, 0.14, 18), (s * 1.0, 0.2, z), (0, 0, math.pi / 2), "#2b2f36", 0.6)
    b.bloc((2.5, 0.2, 0.2), (0, 2.8, -2.35), "#d8342c", r=0.08, rug=0.5)


JOUETS = ("food/cake-birthday", "food/donut-sprinkles", "food/lollypop", "food/ice-cream", "food/pizza-box", "food/watermelon", "food/cookie-chocolate", "food/soda", "food/cupcake", "food/candy-bar", "food/pineapple", "food/sundae")


def _kit(lot, m, nom, taille):
    import kits
    kits.ajouter(lot, nom, m @ S(taille))


def objet(lot, type_, couleur, base):
    b = B.Briques(lot)
    b.pile = [base]
    if type_ in ("mot-penche", "mot-penche-m", "mot-prof", "mot-prof-m"):
        m = type_.endswith("-m")
        prof = "prof" in type_
        _feuille(lot, base, type_, 3.0, 2.0, (1200, 800), _mot_prof(m) if prof else _mot_penche(m))
    elif type_.startswith("concours-"):
        _feuille(lot, base, type_, 3.0, 2.0, (1200, 800), _concours(type_[-1]))
    elif type_ == "feuille-toi":
        _feuille(lot, base, type_, 3.0, 3.6, (1000, 1200), _toi)
    elif type_ == "feuille-blanche":
        b.bloc((1.75, 2.3, 0.03), (0, 0, 0), "#ffffff", r=0.008, rug=0.95)
    elif type_ == "affiche-concours":
        _feuille(lot, base, type_, 2.7, 3.48, (900, 1160), _affiche)
    elif type_ == "crayon-geant":                           # pointe en (0, 0, 0), penché
        with b.groupe((0, 0, 0), (0.25, 0, -0.62)):
            b.maille(geo.cylindre(0.13, 0.0, 0.36, 6), (0, 0.18, 0), c="#f0d2a0", rug=0.7)
            b.maille(geo.cylindre(0.05, 0.0, 0.14, 6), (0, 0.07, 0.004), c="#23283c", rug=0.5)
            b.maille(geo.cylindre(0.13, 0.13, 2.3, 6), (0, 1.5, 0), c="#f2b632", rug=0.45)
            b.maille(geo.cylindre(0.14, 0.14, 0.16, 16), (0, 2.7, 0), c="#c9ccd2", rug=0.3, metal=0.6)
            b.maille(geo.cylindre(0.13, 0.13, 0.22, 16), (0, 2.88, 0), c="#e58fb0", rug=0.8)
    elif type_ == "urne":
        b.bloc((1.7, 1.5, 1.4), (0, 0.75, 0), "#2f6fb5", r=0.08, rug=0.6)
        b.bloc((1.8, 0.16, 1.5), (0, 1.52, 0), "#24598f", r=0.05, rug=0.6)
        b.bloc((0.95, 0.03, 0.16), (0, 1.605, 0), "#10131c", r=0.01)
        with b.groupe((0.05, 1.72, 0), (0, 0, 0.12)):       # une feuille à moitié glissée
            b.bloc((0.8, 0.8, 0.03), (0, 0.05, 0), "#ffffff", r=0.006, rug=0.95)

        def mots(skia, c):
            c.clear(skia.Color4f(*B._hex("#fff6dc"), 1))
            N._centre(c, "TES MOTS", 300, 175, N._police("Poppins-Black", 112), N._enc("#d8342c"))
        _feuille(lot, base @ T(0, 0.75, 0.72), "urne-mots", 1.4, 0.65, (600, 280), mots, 0.01)
    elif type_ == "table-concours":                         # plateau à y = 2,1
        B.table(b, (0, 0, 0), (6.4, 2.2), 2.1, "#b98552")
        objet(lot, "urne", None, base @ T(1.7, 2.16, 0))
        N.objet(lot, "plateau-frites", None, base @ T(-1.4, 2.16, 0) @ S(1.25))
        for i in range(3):
            b.maille(geo.cylindre(0.05, 0.05, 0.9, 8), (0.35 + 0.12 * i, 2.22, 0.5 - 0.1 * i), (math.pi / 2, 0.4 * i, 0), ["#f2b632", "#d8342c", "#3f9a5a"][i], 0.5)
    elif type_ == "tas-mots":                               # pile de mots en désordre ; « couleur » = graine, ex. "a"
        g = couleur or "a"
        n = 34
        for i in range(n):
            y = 0.03 + i * 0.075
            q = 1 - 0.35 * i / n
            b.bloc((1.9, 0.05, 1.35), (0.5 * q * (random(f"{g}x{i}") - 0.5), y, 0.5 * q * (random(f"{g}z{i}") - 0.5)),
                   choisir(["#ffffff", "#fff3c9", "#e6f3ff", "#ffe3ec", "#fffdf6"], f"{g}c{i}"), r=0.008, rot=(0.05 * (random(f"{g}a{i}") - 0.5), 1.4 * (random(f"{g}r{i}") - 0.5), 0.05 * (random(f"{g}b{i}") - 0.5)), rug=0.95)
        for i in range(7):                                  # feuilles tombées autour
            a, r = 2.4 * i, 1.7 + 0.9 * random(f"{g}q{i}")
            with b.groupe((r * math.cos(a), 0.04 + 0.01 * i, r * math.sin(a)), (0, 3 * random(f"{g}w{i}"), 0)):
                b.bloc((1.5, 0.02, 1.05), (0, 0, 0), choisir(["#ffffff", "#fff3c9", "#e6f3ff", "#ffe3ec"], f"{g}v{i}"), r=0.006, rug=0.95)
                for k in range(3):
                    b.bloc((1.0 - 0.2 * k, 0.012, 0.05), (-0.05 * k, 0.016, -0.25 + 0.24 * k), "#5b6b8c", r=0.004)
    elif type_ == "loupe":                                  # centre du verre à l'origine, face vers +z
        b.maille(geo.tore(0.95, 0.12, 12, 48), (0, 0, 0), c="#d9a13b", rug=0.3, metal=0.5)
        b.maille(geo.cylindre(0.92, 0.92, 0.04, 48), (0, 0, 0), (math.pi / 2, 0, 0), mat=B.matiere_alpha("#dff1ff", 0.16, 0.05), ombre=False)
        with b.groupe((0, 0, 0), (0, 0, 0.7)):
            b.maille(geo.cylindre(0.1, 0.1, 0.3, 16), (0, -1.2, 0), c="#d9a13b", rug=0.3, metal=0.5)
            b.maille(geo.cylindre(0.17, 0.2, 1.7, 18), (0, -2.15, 0), c="#6b3f2a", rug=0.5)
    elif type_ == "ballon-foot":                            # rayon 0,55 ; taches noires : on le voit rouler
        b.maille(geo.sphere(0.55, 32, 20), (0, 0, 0), c="#fafafa", rug=0.45)
        o = (1 + math.sqrt(5)) / 2
        for v in [(0, s, t * o) for s in (-1, 1) for t in (-1, 1)] + [(s, t * o, 0) for s in (-1, 1) for t in (-1, 1)] + [(t * o, 0, s) for s in (-1, 1) for t in (-1, 1)]:
            n = math.sqrt(sum(q * q for q in v))
            x, y, z = (q / n for q in v)
            lot.ajouter(geo.sphere(0.2, 12, 8), base @ T(0.545 * x, 0.545 * y, 0.545 * z) @ R(0, math.atan2(x, z), 0) @ R(-math.asin(y), 0, 0) @ S(1, 1, 0.12), geo.matiere("#1b1e27", 0.45))
    elif type_ == "papillon":
        c = couleur or "#ff8a1f"
        b.maille(geo.capsule(0.05, 0.4, 6, 10), (0, 0, 0), (0.5, 0, 0), "#2a2320", 0.6)
        for s in (-1, 1):
            with b.groupe((0, 0, 0), (0.25, 0, s * 0.35)):
                b.bloc((0.62, 0.56, 0.04), (s * 0.36, 0.22, 0), c, r=0.018, rot=(0, 0, s * 0.3))
                b.bloc((0.44, 0.4, 0.04), (s * 0.27, -0.2, 0), "#ffc53a", r=0.018, rot=(0, 0, -s * 0.3))
                b.bloc((0.2, 0.18, 0.05), (s * 0.44, 0.26, 0), "#fff6dc", r=0.02)
            b.bloc((0.02, 0.26, 0.02), (s * 0.08, 0.36, 0.05), "#2a2320", r=0.005, rot=(0, 0, -s * 0.4))
    elif type_ in ("caddie", "caddie-plein"):
        _caddie(b)
        if type_ == "caddie-plein":
            for i in range(26):
                e = i // 9
                x, z = -0.7 + 0.7 * (i % 3) + 0.2 * (random(f"cx{i}") - 0.5), -1.0 + 1.0 * ((i // 3) % 3) + 0.2 * (random(f"cz{i}") - 0.5)
                _kit(lot, base @ T(x * (1 - 0.1 * e), 1.4 + 0.75 * e, z * (1 - 0.12 * e)) @ R(0, 6 * random(f"cr{i}"), 0), JOUETS[i % len(JOUETS)], 1.05)
    elif type_ == "col-brode":                              # tissu 2,3 x 1,15 ; brodé vers +z
        b.bloc((2.36, 1.2, 0.16), (0, 0, -0.05), N.LAINE_F, r=0.07, rug=1.0)
        b.bloc((2.16, 1.0, 0.06), (0, 0.0, 0.05), "#f0dfb8", r=0.025, rug=1.0)
        for s in (-1, 1):                                   # points de couture tout autour
            for i in range(17):
                b.bloc((0.075, 0.022, 0.02), (-1.0 + i * 0.125, s * 0.44, 0.085), "#a9743a", r=0.005, rug=1.0)
            for i in range(7):
                b.bloc((0.022, 0.075, 0.02), (s * 1.0, -0.37 + i * 0.125, 0.085), "#a9743a", r=0.005, rug=1.0)
        # le petit 1 au fil rouge : points obliques serrés, un peu irréguliers
        fil = "#c8281e"
        for i in range(15):
            y = -0.27 + i * 0.039
            b.bloc((0.15, 0.03, 0.035), (0.03 + 0.012 * (random(f"br{i}") - 0.5), y, 0.09), fil, r=0.012, rot=(0, 0, 0.28), rug=0.8)
        for i in range(6):
            b.bloc((0.12, 0.03, 0.035), (-0.03 - i * 0.026, 0.25 - i * 0.031, 0.09), fil, r=0.012, rot=(0, 0, 0.95), rug=0.8)
        for i in range(8):
            b.bloc((0.03, 0.09, 0.035), (-0.14 + i * 0.048, -0.29, 0.09), fil, r=0.012, rot=(0, 0, 0.2), rug=0.8)
        b.bloc((0.02, 0.3, 0.02), (0.24, -0.36, 0.1), fil, r=0.006, rot=(0, 0, 0.5), rug=0.8)      # le fil qui dépasse
    else:
        return False
    return True


# ---------------- passants (rue, cour… : tout décor autre que le mur) ----------------
def passants(d, liste):
    """Réglage `passants` d'un plan : [{"places": [[x, z, rot°], …] ou {"file": [x, z, pas, n]}, "numeros": [...], "expr", "anim", "graine", "va": [dx, dz] sur tout le plan, "serpente"}]."""
    import decors_mur
    for j, f in enumerate(liste):
        places = f["places"]
        if isinstance(places, dict):
            x, z, pas, n = places["file"]
            s = f.get("serpente", 0.4)
            places = [[x + s * math.sin(i * 1.1), z - pas * i, 12 * (random(f"pf{j}{i}") - 0.5)] for i in range(n)]
        for i, (x, z, rot) in enumerate(places):
            g = f.get("graine", 90 * j) + i
            num = f.get("numeros")
            ex, an = f.get("expr", ["content", "neutre", "content", "rire"]), f.get("anim", "idle")
            t = decors_mur.passant(g, num[i % len(num)] if num else None)
            d.gens.append({"tenue": t, "pos": (x, 0, z), "rot": math.radians(rot), "expr": ex if isinstance(ex, str) else choisir(ex, f"pe{g}"),
                           "anim": an if isinstance(an, str) else choisir(an, f"pa{g}"), "graine": g, "depart": (x, z), "va": f.get("va")})
    if any(g.get("va") for g in d.gens):
        base = d.poser

        def poser(frame):
            for g in d.gens:
                if g.get("va"):
                    u = frame / max(1, d.duree)
                    g["pos"] = (g["depart"][0] + g["va"][0] * u, 0, g["depart"][1] + g["va"][1] * u)
            base(frame)
        d.poser = poser


# ---------------- supermarché ----------------
RAYON = ("can", "carton", "bottle-oil", "honey", "bag", "soda-bottle", "peanut-butter", "bottle-ketchup", "carton-small", "can-small", "chocolate", "bread", "pizza-box", "soda-can", "bottle-musterd", "bowl-cereal")


def _rayon(b, lot, m, l, cle):
    """Rayonnage plein, face vers +z ; largeur l, hauteur 6,4."""
    b.pile.append(m)
    b.bloc((l, 6.6, 0.2), (0, 3.3, -0.6), "#dfe5ea", r=0.03)
    for s in (-1, 1):
        b.bloc((0.16, 6.7, 1.4), (s * l / 2, 3.35, 0), "#c9d1d8", r=0.04)
    for e, y in enumerate((0.35, 1.95, 3.45, 4.95)):
        b.bloc((l, 0.14, 1.4), (0, y, 0), "#f2f5f7", r=0.03)
        b.bloc((l, 0.24, 0.06), (0, y, 0.72), ["#d8342c", "#f2b632", "#2f6fb5", "#3f9a5a"][e], r=0.02)
        n = int(l / 1.02)
        for i in range(n):
            x = -l / 2 + l * (i + 0.5) / n
            _kit(lot, b.m @ T(x, y + 0.08, 0.1) @ R(0, 0.5 * (random(f"{cle}{e}{i}") - 0.5), 0), "food/" + choisir(list(RAYON), f"{cle}p{e}{i // 2}"), 1.02)
            if i % 2 == 0:
                b.bloc((0.4, 0.2, 0.02), (x, y, 0.76), "#ffffff", r=0.01)
    b.pile.pop()


def supermarche(scene, collection, texte=None, **_):
    d = decors.Decor(scene, collection)
    b = d.b
    B.piece(d, "#e8f0ee", B.texture_carrelage("#eef0ee"), (8, 10), mur_haut="#ffffff", plinthe="#2f6fb5", plafond="#f1f3f4")
    B.lumiere_interieur(scene, collection, d.fond, soleil_p=(9, 14, 14))
    _rayon(b, d.lot, T(0, 0, -6.1), 9.2, "f")
    for s in (-1, 1):
        for k, z in enumerate((-2.4, 3.4)):
            _rayon(b, d.lot, T(s * 6.1, 0, z) @ R(0, -s * math.pi / 2, 0), 5.4, f"c{s}{k}")
    B.panneau(d, texte or "RAYON 3", (4.2, 1.05), T(0, 7.55, -5.0), fond="#d8342c", couleur="#ffffff")
    for x in (-3, 3):
        for z in (-2, 5):
            B.plafonnier(b, (x, 8.4, z))
    return d
