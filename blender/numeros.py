"""
Numéros lumineux (série « Le numéro 2 ») : le rang de naissance, qui brille sur la poitrine à travers les habits.

Tenue d'un personnage ou d'un figurant : "numero": 2. Deux états :
  normal : le chiffre brille doucement (crème, bord ambre, petit halo) ;
  allumé : champ "allume" du personnage dans le plan (0 à 1, ou {"de", "a", "u"}) : étreinte de deux enfants de la même mère,
           le chiffre s'embrase, des rayons sortent et une vraie lumière dorée éclaire autour. Jamais pour deux personnes sans lien.
Les mêmes chiffres servent aux cadres du Grand Mur (decors_mur.py).
"""
import math

import numpy as np
import bpy

import briques as B
import geo

CREME, AMBRE = "#fff4c8", "#ff9a1f"


def _skia_rgba(px, dessin):
    import skia
    surf = skia.Surface(px, px)
    c = surf.getCanvas()
    c.clear(skia.Color4f(0, 0, 0, 0))
    dessin(skia, c)
    a = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float64) / 255
    return a


def image_chiffre(n, px=384):
    """Chiffre crème bordé d'ambre + halo ; le carré fait 2 fois la hauteur du chiffre."""
    nom = f"numero-{n}"
    if nom in B._images:
        return B._images[nom]

    def trait(epais, plein):
        def d(skia, c):
            f = skia.Font(skia.Typeface.MakeFromFile(str(B.POLICES / "Poppins-Black.ttf")), px * (0.70 if n < 10 else 0.50))
            t = str(n)
            r = skia.Rect()
            f.measureText(t, skia.TextEncoding.kUTF8, r)
            p = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)
            if not plein:
                p.setStyle(skia.Paint.kStrokeAndFill_Style)
                p.setStrokeWidth(epais)
                p.setStrokeJoin(skia.Paint.kRound_Join)
            c.drawString(t, px / 2 - r.centerX(), px / 2 - r.centerY(), f, p)
        return _skia_rgba(px, d)[..., 3]
    from PIL import Image, ImageFilter
    chiffre, bord = trait(0, True), trait(px * 0.055, False)
    flou = np.zeros((px, px))
    for r, k in ((0.03, 0.5), (0.075, 0.55)):
        flou += k * np.asarray(Image.fromarray((bord * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(px * r)), float) / 255
    # le halo s'éteint avant le bord du carré
    y, x = np.mgrid[0:px, 0:px]
    d = np.hypot(x - px / 2, y - px / 2) / (px / 2)
    flou = np.clip(flou, 0, 1) * np.clip((1 - d) / 0.3, 0, 1)
    al = np.maximum(bord, 0.8 * flou)
    cr, am = B._hex(CREME), B._hex(AMBRE)
    rgb = am + (cr - am) * chiffre[..., None]
    return B.image_bpy(nom, np.concatenate([rgb, al[..., None]], axis=2))


def image_rayons(px=512):
    nom = "numero-rayons"
    if nom in B._images:
        return B._images[nom]
    y, x = np.mgrid[0:px, 0:px]
    dx, dy = (x + 0.5) / px * 2 - 1, (y + 0.5) / px * 2 - 1
    d, a = np.hypot(dx, dy), np.arctan2(dy, dx)
    ray = 0.5 + 0.5 * np.cos(a * 12)
    ray2 = 0.5 + 0.5 * np.cos(a * 7 + 1.1)
    fin = np.clip(1 - d, 0, 1)
    al = np.exp(-(d / 0.30) ** 2) * 0.6 + fin ** 1.6 * (0.42 * ray ** 5 + 0.28 * ray2 ** 6)
    al = np.clip(al, 0, 1) * np.clip(fin / 0.15, 0, 1)
    k = np.clip(d / 0.55, 0, 1)[..., None]
    rgb = B._hex("#fff3bf") + (B._hex("#ffb12e") - B._hex("#fff3bf")) * k
    return B.image_bpy(nom, np.concatenate([rgb, al[..., None]], axis=2))


def _matiere(nom, image, force, alpha=1.0):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    n, l = nt.nodes, nt.links
    n.remove(n["Principled BSDF"])
    tex = n.new("ShaderNodeTexImage")
    tex.image, tex.extension, tex.interpolation = image, "CLIP", "Cubic"
    em = n.new("ShaderNodeEmission")
    em.name = "lueur"
    em.inputs["Strength"].default_value = force
    l.new(tex.outputs["Color"], em.inputs["Color"])
    ka = n.new("ShaderNodeMath")
    ka.name, ka.operation = "opacite", "MULTIPLY"
    ka.inputs[1].default_value = alpha
    l.new(tex.outputs["Alpha"], ka.inputs[0])
    tr = n.new("ShaderNodeBsdfTransparent")
    mix = n.new("ShaderNodeMixShader")
    l.new(ka.outputs[0], mix.inputs["Fac"])
    l.new(tr.outputs[0], mix.inputs[1])
    l.new(em.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], n["Material Output"].inputs["Surface"])
    geo.transparence(m)
    m.cycles.emission_sampling = "NONE"      # la lumière portée vient des lampes, pas des chiffres (moins de bruit)
    return m


def matiere_chiffre(n, force=1.35):
    """Matière partagée d'un chiffre (cadres du mur, figurants)."""
    cle = ("numero", n, force)
    if cle not in B._speciales:
        B._speciales[cle] = _matiere(f"numero-{n}", image_chiffre(n), force)
    return B._speciales[cle]


def plaquer(lot, m, taille, mat, groupe=None):
    """Carré texturé (normale +z) dans un lot."""
    lot.ajouter(geo.plan(taille, taille), m, mat, groupe, lambda nl, Vf: (mat, [(v[0] / taille + 0.5, v[1] / taille + 0.5) for v in Vf]))


class NumeroPoitrine:
    """Chiffre d'un personnage : suit le buste, s'allume (poser_lueur)."""

    def __init__(self, perso, n, lot, repere, z):
        self.p, self.v = perso, -1
        self.z = z
        self.mat = _matiere(f"numero-{perso.nom}", image_chiffre(n), 1.35)
        plaquer(lot, repere @ geo.T(0, -0.02, z), 2.5, self.mat, "Spine2")
        self.rayons = self.lampe = None

    def _allumable(self):
        lot = geo.Lot(f"rayons-{self.p.nom}")
        self.mat_r = _matiere(f"rayons-{self.p.nom}", image_rayons(), 1.6, 0.0)
        plaquer(lot, geo.T(), 7.0, self.mat_r)
        self.rayons = lot.objet(self.p.col)
        self.rayons.visible_shadow = False
        self.lampe = B.point(self.p.col, (0, 0, 0), 1, "#ffc04d", rayon=0.35)

    def lueur(self, v):
        """À appeler après perso.poser()."""
        if v > 0.003 and self.rayons is None:
            self._allumable()
        if v != self.v:
            self.mat.node_tree.nodes["lueur"].inputs["Strength"].default_value = 1.35 + 1.2 * v
            self.v = v
        if self.rayons is None:
            return
        self.mat_r.node_tree.nodes["opacite"].inputs[1].default_value = v
        self.rayons.hide_render = self.lampe.hide_render = v < 0.003
        self.lampe.data.energy = 4 * math.pi * 11 * v
        p = self.p
        m = geo.CONV_INV @ p.arm.matrix_world @ p.pose_mat["Spine2"] @ p.os_rest["Spine2"].inverted() @ geo.CONV @ p.rest["torse"]
        self.rayons.matrix_world = geo.vers_blender(m @ geo.T(0, 0, self.z - 0.012) @ geo.S(0.55 + 0.45 * v))
        self.lampe.matrix_world = geo.vers_blender(m @ geo.T(0, 0, 1.5))
