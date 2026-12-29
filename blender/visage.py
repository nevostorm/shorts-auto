"""
Visage « décalque » : portage fidèle de src/components/Visage.tsx en dessin 2D (skia).

Le visage est dessiné dans une image carrée qui couvre l'avant de la tête
(x, y de -DEMI à +DEMI, en unités de la scène, origine au centre de la tête),
puis plaqué sur la tête dans Blender. Il reçoit donc la lumière de la scène.

Tous les réglages (E), positions et tailles sont recopiés tels quels du code three.js :
toute évolution du style se fait ici.
"""
import math
import numpy as np
import skia

NOIR = "#161616"
DEMI = 0.63  # demi-côté de la tête (1,26)

# ---------- réglages des expressions (identiques à Visage.tsx) ----------
E = {
    "neutre": dict(oeil="rond", taille=0.12, pupille=0.065, sourcils=(0.05, -0.05), bouche="sourire", tailleBouche=0.09),
    "content": dict(oeil="rond", taille=0.12, pupille=0.068, paupiereBas=0.2, sourcils=(0.12, -0.12), hauteurSourcils=(0.35, 0.35), bouche="grand-sourire", tailleBouche=0.15, effets=["joues"]),
    "rire": dict(oeil="ferme-heureux", taille=0.12, pupille=0.06, sourcils=(0.18, -0.18), hauteurSourcils=(0.36, 0.36), bouche="grand-sourire", tailleBouche=0.2, effets=["joues"]),
    "peur": dict(oeil="rond", taille=0.15, pupille=0.035, sourcils=(0.38, -0.38), hauteurSourcils=(0.38, 0.38), bouche="vague", tailleBouche=0.13, effets=["sueur"], regardNerveux=True),
    "terrifie": dict(oeil="rond", taille=0.17, pupille=0.022, sourcils=(0.45, -0.45), hauteurSourcils=(0.42, 0.42), bouche="cri", tailleBouche=0.15, effets=["sueur"], regardNerveux=True),
    "surpris": dict(oeil="rond", taille=0.155, pupille=0.055, sourcils=(0.08, -0.08), hauteurSourcils=(0.42, 0.42), bouche="o", tailleBouche=0.085),
    "choque": dict(oeil="rond", taille=0.17, pupille=0.0, sourcils=(0.05, -0.05), hauteurSourcils=(0.45, 0.45), bouche="cri", tailleBouche=0.13),
    "colere": dict(oeil="rond", taille=0.11, pupille=0.07, paupiere=0.3, sourcils=(-0.45, 0.45), hauteurSourcils=(0.25, 0.25), bouche="moue", tailleBouche=0.11),
    "furieux": dict(oeil="rond", taille=0.115, pupille=0.05, paupiere=0.35, sourcils=(-0.6, 0.6), hauteurSourcils=(0.24, 0.24), bouche="serre", tailleBouche=0.16, effets=["veine", "rougeur"]),
    "triste": dict(oeil="rond", taille=0.12, pupille=0.075, paupiere=0.25, sourcils=(0.32, -0.32), hauteurSourcils=(0.33, 0.33), bouche="moue", tailleBouche=0.1, effets=["larmes"]),
    "pleure": dict(oeil="ferme", taille=0.12, pupille=0.07, sourcils=(0.42, -0.42), hauteurSourcils=(0.35, 0.35), bouche="cri", tailleBouche=0.12, effets=["torrent"]),
    "degout": dict(oeil="rond", taille=0.11, pupille=0.065, paupiere=0.35, paupiereBas=0.25, sourcils=(-0.25, 0.3), hauteurSourcils=(0.28, 0.36), bouche="langue", tailleBouche=0.15, effets=["rougeur"]),
    "malicieux": dict(oeil="rond", taille=0.115, pupille=0.06, paupiere=0.4, sourcils=(-0.35, -0.15), hauteurSourcils=(0.28, 0.4), bouche="coin", tailleBouche=0.14),
    "gene": dict(oeil="rond", taille=0.115, pupille=0.06, sourcils=(0.3, -0.3), hauteurSourcils=(0.34, 0.34), bouche="vague", tailleBouche=0.1, effets=["rougeur", "sueur"]),
    "amoureux": dict(oeil="coeur", taille=0.14, pupille=0, sourcils=(0.15, -0.15), hauteurSourcils=(0.38, 0.38), bouche="grand-sourire", tailleBouche=0.13, effets=["rougeur"]),
    "confus": dict(oeil="rond", taille=0.12, pupille=0.06, sourcils=(0.0, -0.35), hauteurSourcils=(0.3, 0.42), bouche="vague", tailleBouche=0.11),
    "fier": dict(oeil="rond", taille=0.115, pupille=0.065, paupiere=0.45, sourcils=(0.1, -0.1), hauteurSourcils=(0.33, 0.33), bouche="coin", tailleBouche=0.15),
    "endormi": dict(oeil="ferme", taille=0.12, pupille=0.06, sourcils=(0.05, -0.05), bouche="o", tailleBouche=0.05),
    "etourdi": dict(oeil="spirale", taille=0.14, pupille=0, sourcils=(0.25, -0.25), hauteurSourcils=(0.38, 0.38), bouche="vague", tailleBouche=0.12),
    "determine": dict(oeil="rond", taille=0.115, pupille=0.07, paupiere=0.2, sourcils=(-0.35, 0.35), hauteurSourcils=(0.27, 0.27), bouche="coin", tailleBouche=0.12),
    "crispe": dict(oeil="ferme", taille=0.13, pupille=0.07, sourcils=(-0.3, 0.3), hauteurSourcils=(0.24, 0.24), bouche="serre", tailleBouche=0.13, effets=["sueur"]),
    "ko": dict(oeil="croix", taille=0.12, pupille=0, sourcils=(0.2, -0.2), bouche="langue", tailleBouche=0.1),
}
EXPRESSIONS = list(E.keys())


# ---------- outils de dessin ----------
def _couleur(hexa, a=1.0):
    h = hexa.lstrip("#")
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(round(255 * max(0, min(1, a)))))


def _peinture(c, a=1.0, trait=None):
    p = skia.Paint(AntiAlias=True, Color=_couleur(c, a))
    if trait is not None:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(trait)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    return p


def _catmull_rom(points, n=48):
    """Courbe centripète comme THREE.CatmullRomCurve3 (non fermée), échantillonnée en n segments."""
    pts = [np.array(p, float) for p in points]
    if len(pts) == 2:
        return [tuple(pts[0] + (pts[1] - pts[0]) * i / n) for i in range(n + 1)]
    m = len(pts) - 1
    out = []
    for i in range(n + 1):
        t = i / n
        p = m * t
        k = min(int(math.floor(p)), m - 1)
        w = p - k
        p0 = pts[k - 1] if k > 0 else pts[0] * 2 - pts[1]
        p1, p2 = pts[k], pts[k + 1]
        p3 = pts[k + 2] if k + 2 <= m else pts[m] * 2 - pts[m - 1]
        dt0 = max(np.sum((p1 - p0) ** 2) ** 0.25, 1e-4)
        dt1 = max(np.sum((p2 - p1) ** 2) ** 0.25, 1e-4)
        dt2 = max(np.sum((p3 - p2) ** 2) ** 0.25, 1e-4)
        if dt1 < 1e-4:
            dt1 = 1.0
        if dt0 < 1e-4:
            dt0 = dt1
        if dt2 < 1e-4:
            dt2 = dt1
        t1 = (p1 - p0) / dt0 - (p2 - p0) / (dt0 + dt1) + (p2 - p1) / dt1
        t2 = (p2 - p1) / dt1 - (p3 - p1) / (dt1 + dt2) + (p3 - p2) / dt2
        t1 *= dt1
        t2 *= dt1
        c0, c1 = p1, t1
        c2 = -3 * p1 + 3 * p2 - 2 * t1 - t2
        c3 = 2 * p1 - 2 * p2 + t1 + t2
        out.append(tuple(c0 + c1 * w + c2 * w * w + c3 * w * w * w))
    return out


class Toile:
    """Canevas en unités de la scène (y vers le haut), avec pile de transformations."""

    def __init__(self, n):
        self.n = n
        self.surface = skia.Surface(skia.ImageInfo.Make(n, n, skia.kRGBA_8888_ColorType, skia.kUnpremul_AlphaType))
        self.c = self.surface.getCanvas()
        self.c.clear(skia.Color(0, 0, 0, 0))
        s = n / (2 * DEMI)
        self.c.translate(n / 2, n / 2)
        self.c.scale(s, -s)

    def groupe(self, x=0.0, y=0.0, rot=0.0, sx=1.0, sy=1.0):
        toile = self

        class _G:
            def __enter__(self_):
                toile.c.save()
                toile.c.translate(x, y)
                if rot:
                    toile.c.rotate(math.degrees(rot))
                if sx != 1 or sy != 1:
                    toile.c.scale(sx, sy)

            def __exit__(self_, *a):
                toile.c.restore()

        return _G()

    def disque(self, x, y, r, c, a=1.0):
        self.c.drawCircle(x, y, r, _peinture(c, a))

    def secteur(self, x, y, r, debut, longueur, c, a=1.0):
        """circleGeometry(r, _, debut, longueur) : part de disque (angles trigonométriques, y en haut)."""
        path = skia.Path()
        path.moveTo(x, y)
        n = 40
        for i in range(n + 1):
            t = debut + longueur * i / n
            path.lineTo(x + r * math.cos(t), y + r * math.sin(t))
        path.close()
        self.c.drawPath(path, _peinture(c, a))

    def rect(self, x, y, l, h, c, a=1.0, rayon=0.0):
        r = skia.Rect.MakeXYWH(x - l / 2, y - h / 2, l, h)
        if rayon > 0:
            self.c.drawRoundRect(r, rayon, rayon, _peinture(c, a))
        else:
            self.c.drawRect(r, _peinture(c, a))

    def tube(self, points, epaisseur, c, a=1.0, x=0.0, y=0.0):
        pts = _catmull_rom(points)
        path = skia.Path()
        path.moveTo(pts[0][0] + x, pts[0][1] + y)
        for px, py in pts[1:]:
            path.lineTo(px + x, py + y)
        self.c.drawPath(path, _peinture(c, a, trait=2 * epaisseur))

    def forme(self, path, c, a=1.0):
        self.c.drawPath(path, _peinture(c, a))

    def tableau(self):
        """Image RGBA (uint8, lignes de haut en bas)."""
        img = self.surface.makeImageSnapshot()
        return np.array(img.toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType), dtype=np.uint8)


def _segment_cercle(R, couverture, depuis_le_haut):
    k = min(0.999, max(0.001, couverture))
    yc = R * (1 - 2 * k)
    a = math.asin(yc / R)
    path = skia.Path()
    if depuis_le_haut:
        t0, t1 = a, math.pi - a
    else:
        t0, t1 = math.pi + a, 2 * math.pi - a
    n = 32
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        (path.moveTo if i == 0 else path.lineTo)(R * math.cos(t), R * math.sin(t))
    path.close()
    return path


def _coeur(r):
    p = skia.Path()
    p.moveTo(0, -r)
    p.cubicTo(r * 1.4, -r * 0.1, r * 0.9, r * 1.1, 0, r * 0.45)
    p.cubicTo(-r * 0.9, r * 1.1, -r * 1.4, -r * 0.1, 0, -r)
    return p


def _goutte():
    p = skia.Path()
    p.moveTo(0, 0.09)
    p.cubicTo(0.05, 0.01, 0.06, -0.05, 0, -0.06)
    p.cubicTo(-0.06, -0.05, -0.05, 0.01, 0, 0.09)
    return p


# ---------- éléments ----------
def _oeil(t, x, r, regard, cligne, peau, cote):
    R = r["taille"]
    oe = r["oeil"]
    if oe == "ferme-heureux":
        return t.tube([(-0.1, -0.02), (0, 0.07), (0.1, -0.02)], 0.026, NOIR, x=x, y=0.06)
    if oe == "ferme":
        return t.tube([(-0.1, 0.03), (0, -0.04), (0.1, 0.03)], 0.026, NOIR, x=x, y=0.06)
    if oe == "coeur":
        with t.groupe(x, 0.08):
            t.forme(_coeur(R), "#ff3b6b")
        return
    if oe == "croix":
        t.tube([(-0.09, -0.09), (0.09, 0.09)], 0.025, NOIR, x=x, y=0.08)
        t.tube([(-0.09, 0.09), (0.09, -0.09)], 0.025, NOIR, x=x, y=0.08)
        return
    if oe == "spirale":
        pts = []
        for i in range(60):
            a = i * 0.32 * cote
            rr = 0.012 + i * 0.0022
            pts.append((math.cos(a) * rr, math.sin(a) * rr))
        with t.groupe(x, 0.08):
            t.disque(0, 0, R + 0.02, NOIR)
            t.disque(0, 0, R, "#ffffff")
            t.tube(pts, 0.012, NOIR)
        return
    if cligne >= 0.9:
        return t.tube([(-0.1, 0.0), (0, -0.03), (0.1, 0.0)], 0.024, NOIR, x=x, y=0.06)
    haut = max(r.get("paupiere", 0), cligne)
    bas = 0 if cligne > 0.5 else r.get("paupiereBas", 0)
    Rp = R + 0.03
    y_corde = Rp * (1 - 2 * min(haut, 0.999))
    largeur_corde = 2 * math.sqrt(max(0, Rp * Rp - y_corde * y_corde)) + 0.01
    with t.groupe(x, 0.08):
        t.disque(0, 0, R + 0.026, NOIR)
        t.disque(0, 0, R, "#ffffff")
        pu = r["pupille"]
        if pu > 0:
            px, py = regard[0] * R * 0.4, regard[1] * R * 0.3 - 0.008
            t.disque(px, py, pu, NOIR)
            t.disque(px + pu * 0.42, regard[1] * R * 0.3 + pu * 0.4, max(0.011, pu * 0.3), "#ffffff")
        if haut > 0.02:
            t.forme(_segment_cercle(Rp, haut, True), peau)
            t.rect(0, y_corde, largeur_corde, 0.028, NOIR)
        if bas > 0.02:
            t.forme(_segment_cercle(Rp, bas, False), peau)


def _sourcil(t, x, angle, y):
    with t.groupe(x, y, rot=angle):
        t.rect(0, 0, 0.25, 0.06, NOIR, rayon=0.0025)


def _bouche_ouverte(t, l, h):
    with t.groupe(sy=h / l):
        t.secteur(0, 0, l + 0.024, math.pi, math.pi, NOIR)
        t.secteur(0, -0.01, l * 0.9, math.pi, math.pi, "#6e1a20")
        t.rect(0, -l * 0.12, l * 1.5, l * 0.22, "#ffffff")
        t.secteur(0, -l * 0.62, l * 0.42, 0, math.pi, "#e0525b")


def _ovale(t, rx, ry, dents=False):
    with t.groupe(sy=ry / rx):
        t.disque(0, 0, rx + 0.022, NOIR)
        t.disque(0, 0, rx * 0.86, "#6e1a20")
        if dents:
            t.rect(0, rx * 0.62, rx * 1.3, rx * 0.3, "#ffffff")
        t.secteur(0, -rx * 0.45, rx * 0.45, 0, math.pi, "#e0525b")


def _bouche(t, r, parole, frame):
    tb = r.get("tailleBouche", 0.12)
    b = r["bouche"]
    fermee = b in ("ligne", "sourire", "moue", "vague", "coin", "serre")
    if parole > 0.05 and fermee:
        with t.groupe(0, -0.2):
            _ovale(t, max(0.08, tb * 0.85), 0.03 + parole * 0.09)
        return
    if b == "ligne":
        t.tube([(-tb, 0), (tb, 0)], 0.026, NOIR, y=-0.2)
    elif b == "sourire":
        t.tube([(-tb, 0.03), (-tb * 0.5, -0.015), (0, -0.025), (tb * 0.5, -0.015), (tb, 0.03)], 0.026, NOIR, y=-0.18)
    elif b == "moue":
        t.tube([(-tb, -0.03), (-tb * 0.5, 0.015), (0, 0.025), (tb * 0.5, 0.015), (tb, -0.03)], 0.026, NOIR, y=-0.27)
    elif b == "vague":
        amp = 0.022
        pts = [(-tb + (i * 2 * tb) / 6, amp if i % 2 else -amp) for i in range(7)]
        t.tube(pts, 0.024, NOIR, y=-0.24)
    elif b == "coin":
        t.tube([(-tb * 0.8, -0.01), (0, -0.02), (tb * 0.6, 0.0), (tb, 0.06)], 0.026, NOIR, x=0.02, y=-0.2)
    elif b == "grand-sourire":
        with t.groupe(0, -0.12):
            _bouche_ouverte(t, tb, tb * (0.45 + parole * 0.65 if parole > 0 else 0.95))
    elif b == "cri":
        with t.groupe(0, -0.27):
            # celui qui parle (parole > 0) ouvre et ferme la bouche au rythme des mots, même en criant
            _ovale(t, tb * 0.85, tb * (0.35 + parole * 0.95 if parole > 0 else 1.15 + math.sin(frame * 0.9) * 0.06), dents=parole == 0 or parole > 0.45)
    elif b == "o":
        with t.groupe(0, -0.25):
            _ovale(t, tb, tb * (0.4 + parole * 0.9 if parole > 0 else 1.2))
    elif b == "langue":
        with t.groupe(0, -0.22):
            t.tube([(-tb, 0.01), (-tb * 0.3, -0.01), (tb * 0.4, -0.005), (tb, 0.02)], 0.026, NOIR)
            with t.groupe(tb * 0.15, -0.005, sy=1.35):
                # ordre de profondeur du code d'origine : contour noir, langue, sillon
                t.secteur(0, 0, 0.108, math.pi, math.pi, NOIR)
                t.secteur(0, 0, 0.085, math.pi, math.pi, "#e0525b")
                t.rect(0, -0.03, 0.012, 0.05, "#b83a44")
    elif b == "serre":
        with t.groupe(0, -0.25):
            t.rect(0, 0, tb * 2 + 0.05, 0.13, NOIR)
            t.rect(0, 0, tb * 2, 0.09, "#ffffff")
            for k in (-0.5, 0, 0.5):
                t.rect(k * tb, 0, 0.014, 0.09, NOIR)
            t.rect(0, 0, tb * 2, 0.012, NOIR)


def _effets_dessous(t, effets):
    """Effets posés à plat sur la peau (sous les traits)."""
    if "joues" in effets:
        for x in (-0.37, 0.37):
            t.disque(x, -0.1, 0.08, "#ff8a8a", 0.4)
    if "rougeur" in effets:
        for x in (-0.34, 0.34):
            with t.groupe(x, -0.08):
                t.disque(0, 0, 0.12, "#ff5e6c", 0.38)
                for dx in (-0.05, 0, 0.05):
                    with t.groupe(dx, 0, rot=-0.5):
                        t.rect(0, 0, 0.014, 0.08, "#d93a4a", 0.7)


def _effets_dessus(t, effets, frame):
    if "sueur" in effets:
        with t.groupe(0.48, 0.3 - ((frame % 45) / 45) * 0.25):
            t.forme(_goutte(), "#7cc8ff")
    if "larmes" in effets:
        t.disque(-0.27, -0.06 - ((frame % 40) / 40) * 0.12, 0.035, "#6cc4ff")
    if "torrent" in effets:
        for x in (-0.23, 0.23):
            t.rect(x, -0.2, 0.08, 0.42, "#6cc4ff", 0.9)
            t.rect(x, -0.15 - (frame % 10) * 0.01, 0.025, 0.22, "#d6f0ff", 0.8)
    if "veine" in effets:
        s = 1 + math.sin(frame / 3) * 0.12
        with t.groupe(0.38, 0.44, sx=s, sy=s):
            for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2):
                with t.groupe(rot=a):
                    t.tube([(0.02, 0.025), (0.06, 0.06)], 0.016, "#d61f2c")


# ---------- état du visage à une image donnée ----------
def etat(expression, frame=0, graine=0, regard=0.0, parole=0.0):
    """Paramètres qui changent l'image du visage (sert aussi de clé de cache)."""
    r = E.get(expression, E["neutre"])
    cycle = ((frame + graine * 37) % 97 + 97) % 97
    cligne = (0.6, 1, 1, 0.5)[cycle] if r["oeil"] == "rond" and cycle < 4 else 0
    nerveux = round(math.sin(frame * 0.23 + graine) * 2) / 2 if r.get("regardNerveux") else 0
    effets = r.get("effets", [])
    # seules les parties animées dépendent de l'image
    anim = []
    if "sueur" in effets:
        anim.append(frame % 45)
    if "larmes" in effets:
        anim.append(frame % 40)
    if "torrent" in effets:
        anim.append(frame % 10)
    if "veine" in effets:
        anim.append(round(math.sin(frame / 3), 3))
    if r["bouche"] == "cri":
        anim.append(round(math.sin(frame * 0.9), 3))
    return (expression, cligne, round(regard + nerveux * 0.8, 3), round(parole, 2), tuple(anim), frame)


def dessiner(expression, peau, frame=0, graine=0, regard=0.0, parole=0.0, n=1024):
    """Image RGBA (uint8, n×n, lignes de haut en bas) du visage."""
    r = E.get(expression, E["neutre"])
    cycle = ((frame + graine * 37) % 97 + 97) % 97
    cligne = (0.6, 1, 1, 0.5)[cycle] if r["oeil"] == "rond" and cycle < 4 else 0
    nerveux = round(math.sin(frame * 0.23 + graine) * 2) / 2 if r.get("regardNerveux") else 0
    reg = (regard + nerveux * 0.8, 0)
    sg, sd = r["sourcils"]
    hg, hd = r.get("hauteurSourcils", (0.32, 0.32))
    effets = r.get("effets", [])
    t = Toile(n)
    _effets_dessous(t, effets)
    _oeil(t, -0.23, r, reg, cligne, peau, -1)
    _oeil(t, 0.23, r, reg, cligne, peau, 1)
    _sourcil(t, -0.23, sg, hg)
    _sourcil(t, 0.23, sd, hd)
    _bouche(t, r, parole, frame)
    _effets_dessus(t, effets, frame)
    return t.tableau()


class Cache:
    """Évite de redessiner un visage identique (la plupart des images se répètent)."""

    def __init__(self, n=1024):
        self.n = n
        self.d = {}

    def image(self, expression, peau, frame=0, graine=0, regard=0.0, parole=0.0):
        cle = (peau,) + etat(expression, frame, graine, regard, parole)[:-1]
        if cle not in self.d:
            if len(self.d) > 400:
                self.d.clear()
            self.d[cle] = dessiner(expression, peau, frame, graine, regard, parole, self.n)
        return self.d[cle]


if __name__ == "__main__":
    # aperçu rapide : toutes les expressions sur une image
    import sys
    from PIL import Image

    n = 256
    cols = 6
    lignes = math.ceil(len(EXPRESSIONS) / cols)
    planche = Image.new("RGBA", (cols * n, lignes * n), (234, 184, 146, 255))
    for i, e in enumerate(EXPRESSIONS):
        im = Image.fromarray(dessiner(e, "#eab892", graine=i * 7 + 50, n=n), "RGBA")
        planche.alpha_composite(im, ((i % cols) * n, (i // cols) * n))
    planche.save(sys.argv[1] if len(sys.argv) > 1 else "visages.png")
