"""
Briques communes des décors : portage de src/decors/commun.tsx, mobilier.tsx et textures.ts.

Repère three.js (y en haut, z vers la caméra) comme le reste du dossier.
Un décor = deux lots statiques : `lot` (porte des ombres) et `lot_so` (ombre={false} dans Remotion),
plus des objets à part pour les surfaces texturées (sols, panneaux) et les murs des pièces.
"""
import math
from pathlib import Path

import numpy as np
import bpy
from mathutils import Vector

import geo
from geo import T, R, S, matiere
from hasard import random

POLICES = Path(__file__).resolve().parent.parent / "public" / "polices"


def choisir(liste, cle):
    return liste[int(random(cle) * len(liste))]


# =====================================================================================
# matières particulières
# =====================================================================================
_speciales = {}


def matiere_plate(c, force=1.0):
    """meshBasicMaterial : couleur pleine vue par la caméra (insensible à la lumière) ;
    pour les rebonds, une surface diffuse ordinaire (elle n'éclaire pas la scène)."""
    cle = ("plate", c, force)
    if cle in _speciales:
        return _speciales[cle]
    m = bpy.data.materials.new(f"plate-{c}")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*geo.lineaire(c), 1)
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["Specular IOR Level"].default_value = 0.0
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*geo.lineaire(c), 1)
    em.inputs["Strength"].default_value = force
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
    nt.links.new(b.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    geo.transparence(m)
    _speciales[cle] = m
    return m


def matiere_alpha(c, opacite, rug=0.05, metal=0.0):
    """Matière semi-transparente (transparent + opacity de three) : vitrines, filets, vase."""
    cle = ("alpha", c, opacite, rug, metal)
    if cle in _speciales:
        return _speciales[cle]
    m = bpy.data.materials.new(f"alpha-{c}-{opacite}")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*geo.lineaire(c), 1)
    b.inputs["Roughness"].default_value = rug
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = 0.3
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = opacite
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(b.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    geo.transparence(m)
    _speciales[cle] = m
    return m


# =====================================================================================
# lots et briques
# =====================================================================================
class Briques:
    """Ajoute des formes dans un lot, avec une pile de repères (comme les <group> de React).
    `lot_so` reçoit les formes sans ombre portée (ombre={false} dans Remotion)."""

    def __init__(self, lot, lot_so=None):
        self.lot = lot
        self.lot_so = lot_so or lot
        self.pile = [T()]
        self.seg = 3  # finesse des arrondis (1 = objets lointains ou répétés : 5 fois moins de faces)

    @property
    def m(self):
        return self.pile[-1]

    def groupe(self, p=(0, 0, 0), rot=(0, 0, 0), echelle=1.0):
        outer = self

        class _G:
            def __enter__(self_):
                outer.pile.append(outer.m @ T(*p) @ R(*rot) @ S(echelle))

            def __exit__(self_, *a):
                outer.pile.pop()
        return _G()

    def _lot(self, ombre):
        return self.lot if ombre else self.lot_so

    def bloc(self, t, p=(0, 0, 0), c="#888888", r=0.06, rot=(0, 0, 0), rug=0.85, metal=0.0, emissif=None, ombre=True):
        rr = min(r, min(t) / 2 - 0.001)
        mat = matiere(c, rug, metal, emissif, 1.4 if emissif else 0.0)
        self._lot(ombre).ajouter(geo.bloc_arrondi(t, rr, self.seg), self.m @ T(*p) @ R(*rot), mat)

    def maille(self, forme, p=(0, 0, 0), rot=(0, 0, 0), c="#888888", rug=1.0, metal=0.0, mat=None, ombre=True,
               emissif=None, force=1.0, echelle=None):
        if mat is None:
            mat = matiere(c, rug, metal, emissif, force if emissif else 0.0)
        m = self.m @ T(*p) @ R(*rot)
        if echelle is not None:
            m = m @ S(*echelle)
        self._lot(ombre).ajouter(forme, m, mat)

    def boite(self, t, p=(0, 0, 0), c="#888888", rot=(0, 0, 0), rug=1.0, mat=None, ombre=True):
        """boxGeometry (arêtes vives)."""
        self.maille(geo.boite(t), p, rot, c, rug, mat=mat, ombre=ombre)

    def plan_sol(self, t, p, c, rug=1.0, mat=None, ombre=False):
        """planeGeometry couché au sol (rotation -π/2 en x)."""
        self.maille(geo.plan(*t), p, (-math.pi / 2, 0, 0), c, rug, mat=mat, ombre=ombre)


def fil_de_fer(b, V, aretes, ep, mat):
    """Matière wireframe de three : un fin barreau par arête (V en repère local du groupe courant)."""
    for i, j in aretes:
        a, c = np.asarray(V[i], float), np.asarray(V[j], float)
        d = c - a
        lg = float(np.linalg.norm(d))
        if lg < 1e-6:
            continue
        y = d / lg
        x = np.cross(y, [0, 0, 1.0]) if abs(y[2]) < 0.9 else np.cross(y, [1.0, 0, 0])
        x /= np.linalg.norm(x)
        z = np.cross(x, y)
        m = T(*((a + c) / 2))
        rot = np.eye(4)
        rot[:3, 0], rot[:3, 1], rot[:3, 2] = x, y, z
        from mathutils import Matrix
        b.lot_so.ajouter(geo.boite((ep, lg, ep)), b.m @ m @ Matrix(rot.tolist()), mat)


# =====================================================================================
# textures procédurales (textures.ts) : canevas 2D en numpy, sRGB comme le canvas du navigateur
# =====================================================================================
def _lin(c):
    c = np.asarray(c, float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def _hex(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def teinte(h, v):
    """THREE.Color(h).multiplyScalar(v).getHexString() : multiplication en linéaire, arrondi en sRGB 8 bits."""
    return np.round(_srgb(_lin(_hex(h)) * v) * 255) / 255


class Canevas:
    """fillRect avec anticrénelage (couverture des pixels), comme un canvas 2D."""

    def __init__(self, l, h, fond):
        self.img = np.zeros((h, l, 3))
        self.img[:] = _hex(fond) if isinstance(fond, str) else fond
        self.l, self.h = l, h

    def rect(self, x, y, w, h, couleur, alpha=1.0):
        c = _hex(couleur) if isinstance(couleur, str) else np.asarray(couleur, float)
        x0, x1 = max(0.0, x), min(float(self.l), x + w)
        y0, y1 = max(0.0, y), min(float(self.h), y + h)
        if x1 <= x0 or y1 <= y0:
            return
        i0, i1 = int(math.floor(x0)), int(math.ceil(x1))
        j0, j1 = int(math.floor(y0)), int(math.ceil(y1))
        cx = np.clip(np.minimum(np.arange(i0, i1) + 1, x1) - np.maximum(np.arange(i0, i1), x0), 0, 1)
        cy = np.clip(np.minimum(np.arange(j0, j1) + 1, y1) - np.maximum(np.arange(j0, j1), y0), 0, 1)
        a = (cy[:, None] * cx[None, :] * alpha)[..., None]
        zone = self.img[j0:j1, i0:i1]
        self.img[j0:j1, i0:i1] = zone * (1 - a) + c * a

    def contour(self, x, y, w, h, lw, couleur, alpha):
        d = lw / 2
        self.rect(x - d, y - d, w + lw, lw, couleur, alpha)
        self.rect(x - d, y + h - d, w + lw, lw, couleur, alpha)
        self.rect(x - d, y + d, lw, h - lw, couleur, alpha)
        self.rect(x + w - d, y + d, lw, h - lw, couleur, alpha)


_images = {}


def image_bpy(nom, rgb):
    if nom in _images:
        return _images[nom]
    h, w = rgb.shape[:2]
    im = bpy.data.images.new(nom, w, h, alpha=rgb.shape[2] == 4)
    im.colorspace_settings.name = "sRGB"
    if rgb.shape[2] == 3:
        rgb = np.concatenate([rgb, np.ones((h, w, 1))], axis=2)
    else:
        im.alpha_mode = "STRAIGHT"
    im.pixels.foreach_set(rgb[::-1].astype(np.float32).ravel())
    im.pack()
    _images[nom] = im
    return im


def texture_parquet(t="#c8945e"):
    g = Canevas(512, 512, "#000000")
    for r in range(8):
        dec = (r % 2) * 128
        for i in range(-1, 3):
            g.rect(i * 256 + dec, r * 64, 256, 64, teinte(t, 0.88 + random(f"pq{r}{i}") * 0.2))
        g.rect(0, r * 64, 512, 2, "#000000", 0.18)
        for i in range(-1, 3):
            g.rect(i * 256 + dec, r * 64, 2, 64, "#000000", 0.18)
    return image_bpy(f"parquet{t}", g.img)


def texture_damier(a="#f2f2f0", b_="#2f3440"):
    g = Canevas(256, 256, a)
    for x in range(2):
        for y in range(2):
            g.rect(x * 128, y * 128, 128, 128, b_ if (x + y) % 2 else a)
    for x, y, w in ((0, 0, 256), (0, 0, 128), (128, 128, 128)):
        g.contour(x, y, w, w, 3, "#000000", 0.12)
    return image_bpy(f"damier{a}{b_}", g.img)


def texture_carrelage(t="#e9e4da"):
    g = Canevas(256, 256, t)
    g.contour(0, 0, 256, 256, 4, "#000000", 0.13)
    return image_bpy(f"carrelage{t}", g.img)


def texture_paves(t="#c9c2b5"):
    g = Canevas(512, 512, "#8f887c")
    for r in range(8):
        for i in range(-1, 9):
            g.rect(i * 64 + (r % 2) * 32 + 3, r * 64 + 3, 58, 58, teinte(t, 0.9 + random(f"pv{r}{i}") * 0.16))
    return image_bpy(f"paves{t}", g.img)


def _grains(g, n, cle, cx, cy, w, h, a_clair, a_sombre, taille):
    for i in range(n):
        clair = random(f"{cle}{i}") > 0.5
        g.rect(random(f"{cx}{i}") * taille, random(f"{cy}{i}") * taille, w, h,
               "#ffffff" if clair else "#000000", a_clair if clair else a_sombre)


def texture_bitume(t="#5a5f68"):
    g = Canevas(256, 256, t)
    _grains(g, 900, "bt", "bx", "by", 3, 3, 0.05, 0.07, 256)
    return image_bpy(f"bitume{t}", g.img)


def texture_moquette(t="#7d3b3b"):
    g = Canevas(128, 128, t)
    _grains(g, 500, "mq", "mx", "my", 2, 2, 0.05, 0.08, 128)
    return image_bpy(f"moquette{t}", g.img)


def texture_pelouse():
    g = Canevas(256, 256, "#4caf50")
    g.rect(0, 0, 256, 128, "#43a047")
    _grains(g, 1500, "pl", "px", "py", 2, 3, 0.05, 0.06, 256)
    return image_bpy("pelouse", g.img)


def texture_tartan():
    g = Canevas(128, 128, "#c2452f")
    _grains(g, 600, "tt", "tx", "ty", 2, 2, 0.05, 0.08, 128)
    return image_bpy("tartan", g.img)


# =====================================================================================
# surfaces texturées (objets à part, avec coordonnées UV)
# =====================================================================================
def _matiere_image(nom, image, rug, repet=None, taille=None, emissive=False, coord="UV"):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = rug
    bsdf.inputs["Specular IOR Level"].default_value = 0.3
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = image
    tex.interpolation = "Cubic"
    if repet:
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Location"].default_value = (repet[0] / 2, repet[1] / 2, 0)
        mp.inputs["Scale"].default_value = (repet[0] / taille[0], repet[1] / taille[1], 1)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    else:
        tex.extension = "CLIP"
        nt.links.new(tc.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if emissive:
        em = nt.nodes.new("ShaderNodeEmission")
        nt.links.new(tex.outputs["Color"], em.inputs["Color"])
        lp = nt.nodes.new("ShaderNodeLightPath")
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
        nt.links.new(bsdf.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    geo.transparence(m)
    return m


def _objet_plan(collection, nom, l, h, matrice_three, uv=False):
    me = bpy.data.meshes.new(nom)
    # plan xy de three, sommets écrits en repère Blender (x, -z, y) : (x, 0, y)
    me.from_pydata([(-l / 2, 0, -h / 2), (l / 2, 0, -h / 2), (l / 2, 0, h / 2), (-l / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    if uv:
        couche = me.uv_layers.new(name="UVMap")
        couche.data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
    ob = bpy.data.objects.new(nom, me)
    collection.objects.link(ob)
    # plan local xy de three -> repère Blender
    ob.matrix_world = geo.vers_blender(matrice_three)
    return ob


def sol(collection, taille, p, image, repet, rug=0.85):
    """Plan horizontal texturé (Sol de mobilier.tsx) : texture répétée `repet` fois sur la taille."""
    l, h = taille
    me = bpy.data.meshes.new("sol")
    me.from_pydata([(-l / 2, -h / 2, 0), (l / 2, -h / 2, 0), (l / 2, h / 2, 0), (-l / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    ob = bpy.data.objects.new("sol", me)
    collection.objects.link(ob)
    ob.matrix_world = geo.vers_blender(T(*p))  # plan xz de three = plan xy de Blender
    ob.data.materials.append(_matiere_image(f"sol-{image.name}", image, rug, repet, taille))
    return ob


# ---------- texte peint (Panneau) ----------
def _poids(police):
    return {"700": "Bold", "800": "ExtraBold", "900": "Black"}.get(str(police), "Black")


def image_panneau(texte, t, fond, couleur, bord, police, craie):
    import skia
    px = 256
    w, h = round(t[0] * px), round(t[1] * px)
    surf = skia.Surface(w, h)
    c = surf.getCanvas()
    c.clear(skia.Color4f(*_hex(fond), 1))
    if bord:
        lw = h * 0.06
        p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=lw, Color=skia.Color4f(*_hex(bord), 1))
        c.drawRect(skia.Rect.MakeXYWH(lw / 2, lw / 2, w - lw, h - lw), p)
    lignes = texte.split("\n")
    tf = skia.Typeface.MakeFromFile(str(POLICES / f"Poppins-{'Bold' if craie else _poids(police)}.ttf"))
    taille = h * 0.72 / len(lignes)
    f = skia.Font(tf, taille)
    plus = max(f.measureText(l) for l in lignes)
    if plus > w * 0.86:
        taille *= w * 0.86 / plus
    f = skia.Font(tf, taille)
    met = f.getMetrics()
    paint = skia.Paint(AntiAlias=True, Color=skia.Color4f(*_hex(couleur), 0.88 if craie else 1.0))
    for i, l in enumerate(lignes):
        cy = h / 2 + (i - (len(lignes) - 1) / 2) * taille * 1.12
        # textBaseline = "middle" : milieu du carré em
        base = cy - (met.fAscent + met.fDescent) / 2
        c.drawString(l, w / 2 - f.measureText(l) / 2, base, f, paint)
    a = surf.makeImageSnapshot().toarray()  # BGRA ou RGBA selon la plateforme
    rgb = a[..., :3].astype(np.float64) / 255
    if surf.imageInfo().colorType() == skia.kBGRA_8888_ColorType:
        rgb = rgb[..., ::-1]
    return rgb


def panneau(d, texte, t, repere, fond="#ffffff", couleur="#c62828", bord=None, police="900", craie=False,
            emissif=False, epaisseur=0.08):
    """Panneau de mobilier.tsx : boîte de fond + plan texturé (texte en Poppins).
    `repere` = matrice (repère three) du groupe du panneau, ex. T(0, 7.2, -6.85) ou d.b.m @ T(...)."""
    d.lot.ajouter(geo.boite((t[0], t[1], epaisseur)), repere @ T(0, 0, -epaisseur / 2), matiere(fond, 0.8))
    cle = f"{texte}|{t}|{fond}|{couleur}|{bord}|{police}|{craie}"
    img = image_bpy(f"panneau-{abs(hash(cle))}", image_panneau(texte, t, fond, couleur, bord, police, craie))
    ob = _objet_plan(d.col, "panneau", t[0], t[1], repere @ T(0, 0, 0.002), uv=True)
    ob.data.materials.append(_matiere_image(f"panneau-{texte[:12]}", img, 1.0 if craie else 0.7, emissive=emissif))
    return ob


# =====================================================================================
# lumières
# =====================================================================================
def ciel(scene, haut, horizon, sol_hemi="#9a8f80", ciel_hemi="#dfefff", force_hemi=1.25, force_vu=1.0):
    """Fond vu par la caméra = dégradé à l'écran (comme scene.background de three : haut -> horizon à 75 %).
    Lumière du ciel = hemisphereLight (couleur du ciel vers le haut, du sol vers le bas)."""
    w = bpy.data.worlds.new("ciel")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    sortie = nt.nodes["World Output"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    k = nt.nodes.new("ShaderNodeMapRange")
    k.inputs["From Min"].default_value = -1
    k.inputs["From Max"].default_value = 1
    nt.links.new(sep.outputs["Z"], k.inputs["Value"])
    mixc = nt.nodes.new("ShaderNodeMix")
    mixc.data_type = "RGBA"
    mixc.inputs["A"].default_value = (*geo.lineaire(sol_hemi), 1)
    mixc.inputs["B"].default_value = (*geo.lineaire(ciel_hemi), 1)
    nt.links.new(k.outputs["Result"], mixc.inputs["Factor"])
    bg = nt.nodes["Background"]
    nt.links.new(mixc.outputs["Result"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = force_hemi / math.pi
    sep2 = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Window"], sep2.inputs[0])
    k2 = nt.nodes.new("ShaderNodeMapRange")
    k2.inputs["From Min"].default_value = 0.25
    k2.inputs["From Max"].default_value = 1.0
    nt.links.new(sep2.outputs["Y"], k2.inputs["Value"])
    mix2 = nt.nodes.new("ShaderNodeMix")
    mix2.data_type = "RGBA"
    mix2.inputs["A"].default_value = (*geo.lineaire(horizon), 1)
    mix2.inputs["B"].default_value = (*geo.lineaire(haut), 1)
    nt.links.new(k2.outputs["Result"], mix2.inputs["Factor"])
    bg2 = nt.nodes.new("ShaderNodeBackground")
    bg2.name = "fond_vu"
    bg2.inputs["Strength"].default_value = force_vu
    nt.links.new(mix2.outputs["Result"], bg2.inputs["Color"])
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
    nt.links.new(bg.outputs[0], mix.inputs[1])
    nt.links.new(bg2.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], sortie.inputs["Surface"])


def soleil(collection, position_three, force, couleur, angle=3.0):
    l = bpy.data.lights.new("soleil", "SUN")
    l.energy = force
    l.color = geo.lineaire(couleur)
    l.angle = math.radians(angle)
    ob = bpy.data.objects.new("soleil", l)
    collection.objects.link(ob)
    d = (geo.CONV @ Vector((*position_three, 0))).to_3d()
    ob.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    return ob


def point(collection, p, intensite, couleur, distance=0.0, decay=2.0, rayon=0.1, portee_typique=6.0):
    """pointLight de three (candela, atténuation en 1/d^decay) -> lampe ponctuelle Cycles (W = 4π·cd).
    Pour decay ≠ 2, la puissance est compensée à la distance typique d'éclairage (`portee_typique`)."""
    l = bpy.data.lights.new("point", "POINT")
    e = intensite * 4 * math.pi
    if abs(decay - 2) > 1e-6:
        e *= portee_typique ** (2 - decay)
    if distance > 0:
        # fenêtre de three : (1 - (d/distance)^4)^2, prise à la distance typique
        e *= max(0.0, 1 - (portee_typique / distance) ** 4) ** 2
    l.energy = e
    l.color = geo.lineaire(couleur)
    l.shadow_soft_size = rayon
    ob = bpy.data.objects.new("point", l)
    collection.objects.link(ob)
    ob.location = (geo.CONV @ Vector((*p, 1))).to_3d()
    return ob


def lumiere_jour(scene, collection, reglages=None):
    reglages = reglages or {}
    ciel(scene, "#4d9fea", "#d4ebfa", force_hemi=1.25 * reglages.get("hemi", 1.0))
    soleil(collection, (14, 24, 18), 2.6 * reglages.get("soleil", 1.0), "#fff3df", reglages.get("angle_soleil", 3.0))


def lumiere_nuit(scene, collection, haut="#050814", horizon="#1b2240"):
    ciel(scene, haut, horizon, sol_hemi="#15161f", ciel_hemi="#5b6ea8", force_hemi=0.9)
    soleil(collection, (-12, 22, 14), 0.9, "#a9bcff", 4.0)
    point(collection, (0, 7.5, 7), 55, "#cfd9ff", 24, portee_typique=7)


def lumiere_interieur(scene, collection, fond, chaude=True, soleil_p=(-14, 14, 8), intensite=1.0):
    """LumiereInterieur de mobilier.tsx ; `fond` = couleur de fond de la pièce (scene.background)."""
    ciel(scene, fond, fond, sol_hemi="#8a7a68", ciel_hemi="#fff4e2" if chaude else "#eef4ff",
         force_hemi=1.5 * intensite)
    soleil(collection, soleil_p, 1.6 * intensite, "#ffe9c9" if chaude else "#f2f6ff", 4.0)
    point(collection, (0, 7.5, 6), 40 * intensite, "#fff0d8" if chaude else "#ffffff", 26, portee_typique=7)


# =====================================================================================
# mobilier urbain (commun.tsx)
# =====================================================================================
def lampadaire(b, p, nuit=False, cote=1, col=None):
    with b.groupe(p):
        b.bloc((0.5, 0.4, 0.5), (0, 0.2, 0), "#2c3038", r=0.08, rug=0.4, metal=0.4)
        b.bloc((0.22, 6.4, 0.22), (0, 3.3, 0), "#2c3038", r=0.08, rug=0.4, metal=0.4)
        b.bloc((1.4, 0.16, 0.16), (cote * 0.6, 6.45, 0), "#2c3038", r=0.06, rug=0.4, metal=0.4)
        b.bloc((0.7, 0.32, 0.55), (cote * 1.15, 6.3, 0), "#fff0c2" if nuit else "#dcdcdc",
               emissif="#ffd98a" if nuit else None, r=0.1, ombre=False)
        if nuit and col is not None:
            pt = b.m @ Vector((cote * 1.15, 5.8, 0, 1))
            point(col, tuple(pt[:3]), 30, "#ffcf8a", 16, 1.6, portee_typique=5.5)


def arbre(b, p, seed):
    vert = ["#4caf50", "#5bb84a", "#3f9e47"][int(random(f"a{seed}") * 3)]
    h = 1 + random(f"ah{seed}") * 0.6
    with b.groupe(p, echelle=h):
        b.bloc((0.45, 2.6, 0.45), (0, 1.3, 0), "#7a5536", r=0.1)
        b.bloc((2.6, 1.8, 2.6), (0, 3.2, 0), vert, r=0.45)
        b.bloc((1.9, 1.3, 1.9), (0.15, 4.4, -0.1), vert, r=0.4)
        b.bloc((1.3, 0.25, 1.3), (0, 0.12, 0), "#6d6a66", r=0.06)


def buisson(b, p):
    with b.groupe(p):
        b.bloc((1.6, 0.9, 1.0), (0, 0.45, 0), "#4a9e45", r=0.35)
        b.bloc((1.0, 0.7, 0.9), (0.5, 0.75, 0.05), "#56ad4e", r=0.3)


def banc(b, p, rotY=0.0):
    with b.groupe(p, (0, rotY, 0)):
        b.bloc((2.4, 0.12, 0.7), (0, 0.85, 0), "#9b6a3f", r=0.04)
        b.bloc((2.4, 0.6, 0.12), (0, 1.25, -0.32), "#9b6a3f", r=0.04)
        for x in (-1, 1):
            b.bloc((0.12, 0.85, 0.6), (x, 0.42, 0), "#2c3038", r=0.03, metal=0.4, rug=0.4)


def poubelle(b, p):
    with b.groupe(p):
        b.bloc((0.7, 1.0, 0.7), (0, 0.5, 0), "#2e7d4f", r=0.12)
        b.bloc((0.78, 0.12, 0.78), (0, 1.04, 0), "#24613d", r=0.05)


def voiture(b, p, seed, rotY=0.0):
    c = choisir(["#e5483b", "#2f7fd8", "#f2c230", "#f4f4f4", "#3a3f4a", "#47b36b"], f"car{seed}")
    with b.groupe(p, (0, rotY, 0)):
        b.bloc((2.3, 1.0, 4.4), (0, 0.9, 0), c, r=0.3, rug=0.35, metal=0.15)
        b.bloc((2.0, 0.85, 2.3), (0, 1.75, -0.2), c, r=0.28, rug=0.35, metal=0.15)
        b.bloc((2.04, 0.55, 2.0), (0, 1.8, -0.2), "#1f2a3a", r=0.12, rug=0.1, metal=0.3)
        for x in (-0.75, 0.75):
            b.bloc((0.45, 0.22, 0.06), (x, 1.05, 2.2), "#fff6d8", r=0.04)
        for x in (-1.1, 1.1):
            for z in (-1.35, 1.35):
                b.maille(geo.cylindre(0.45, 0.45, 0.35, 24), (x, 0.45, z), (0, 0, math.pi / 2), "#1b1b1b", 0.9)


def fanions(b, de, a, n=14):
    couleurs = ["#e74c3c", "#f1c40f", "#2ecc71", "#3498db", "#9b59b6", "#ffffff"]
    ang = math.atan2(a[2] - de[2], a[0] - de[0])
    for i in range(n):
        k = (i + 0.5) / n
        fl = math.sin(k * math.pi) * 1.2
        pt = (de[0] + (a[0] - de[0]) * k, de[1] + (a[1] - de[1]) * k - fl, de[2] + (a[2] - de[2]) * k)
        b.maille(geo.cylindre(0, 0.32, 0.7, 3), pt, (0, -ang, math.pi), couleurs[i % len(couleurs)], rug=0.7)


# =====================================================================================
# mobilier intérieur (mobilier.tsx)
# =====================================================================================
def piece(d, mur_bas, sol_image, sol_repet, mur_haut=None, plafond="#cfc8bc", plinthe="#ffffff",
          demi_largeur=10, fond=7, hauteur=8.5):
    """Pièce ouverte vers la caméra. Les murs et le plafond ne portent pas d'ombre (comme dans Remotion,
    où seul le décor « reçoit ») : le soleil et le ciel entrent quand même dans la pièce."""
    prof = 26
    zc = -fond + prof / 2
    haut = mur_haut or mur_bas
    lambris = 3 if mur_haut else hauteur
    d.fond = haut
    sol(d.col, (demi_largeur * 2, prof), (0, 0, zc), sol_image, sol_repet)
    murs = d.b_murs
    for p, rot, larg in (((0, 0, -fond), (0, 0, 0), demi_largeur * 2), ((-demi_largeur, 0, zc), (0, math.pi / 2, 0), prof),
                         ((demi_largeur, 0, zc), (0, -math.pi / 2, 0), prof)):
        with murs.groupe(p, rot):
            murs.maille(geo.plan(larg, lambris), (0, lambris / 2, 0), c=mur_bas, rug=0.9)
            if mur_haut:
                murs.maille(geo.plan(larg, hauteur - lambris), (0, lambris + (hauteur - lambris) / 2, 0), c=mur_haut, rug=0.95)
            murs.bloc((larg, 0.35, 0.1), (0, 0.17, 0.05), plinthe, r=0.02)
            if mur_haut:
                murs.bloc((larg, 0.14, 0.1), (0, lambris, 0.05), plinthe, r=0.02)
    murs.maille(geo.plan(demi_largeur * 2, prof), (0, hauteur, zc), (math.pi / 2, 0, 0), mat=matiere_plate(plafond))
    geo.regler_brouillard(haut, 60, 120)


def fenetre_mur(b, p, rot=(0, 0, 0), t=(3, 3.4), nuit=False):
    with b.groupe(p, rot):
        b.bloc((t[0] + 0.3, t[1] + 0.3, 0.2), c="#fafafa", r=0.05)
        b.maille(geo.plan(*t), (0, 0, 0.11), mat=matiere_plate("#1a2a52" if nuit else "#bfe3ff"))
        b.bloc((0.12, t[1], 0.1), (0, 0, 0.14), "#fafafa", r=0.03, ombre=False)
        b.bloc((t[0], 0.12, 0.1), (0, 0, 0.14), "#fafafa", r=0.03, ombre=False)
        b.bloc((t[0] + 0.6, 0.16, 0.45), (0, -t[1] / 2 - 0.2, 0.2), "#e8e8e8", r=0.04)


def horloge(b, p, rot=(0, 0, 0), r=0.7, heure=10, minute=10):
    aH = -((heure % 12) + minute / 60) * (math.pi / 6)
    aM = -minute * (math.pi / 30)
    with b.groupe(p, rot):
        b.maille(geo.cylindre(r + 0.08, r + 0.08, 0.14, 48), rot=(math.pi / 2, 0, 0), c="#2a2a2a", rug=0.4)
        b.maille(geo.disque(r, 48), (0, 0, 0.075), c="#fbfbf7", rug=0.6, ombre=False)
        for i in range(12):
            b.maille(geo.disque(r * 0.05, 12), (math.sin(i * math.pi / 6) * r * 0.82, math.cos(i * math.pi / 6) * r * 0.82, 0.08),
                     mat=matiere_plate("#222222"), ombre=False)
        with b.groupe((0, 0, 0.09), (0, 0, aH)):
            b.bloc((r * 0.08, r * 0.55, 0.02), (0, r * 0.25, 0), "#111111", r=0.01, ombre=False)
        with b.groupe((0, 0, 0.1), (0, 0, aM)):
            b.bloc((r * 0.05, r * 0.8, 0.02), (0, r * 0.37, 0), "#111111", r=0.01, ombre=False)


def affiche(b, p, seed, rot=(0, 0, 0), t=(1.6, 2.2)):
    couleurs = ["#f2b134", "#ed553b", "#20639b", "#3caea3", "#a05195", "#f95d6a"]
    c1 = choisir(couleurs, f"af{seed}")
    c2 = choisir(couleurs, f"af2{seed}")
    with b.groupe(p, rot):
        b.bloc((t[0], t[1], 0.05), c=c1, r=0.02, ombre=False)
        b.maille(geo.disque(t[0] * 0.28, 32), (0, t[1] * 0.1, 0.03), c=c2, rug=1.0, ombre=False)
        b.bloc((t[0] * 0.7, t[1] * 0.08, 0.02), (0, -t[1] * 0.3, 0.03), "#ffffff", r=0.01, ombre=False)


def plante(b, p, taille=1.0):
    with b.groupe(p, echelle=taille):
        b.bloc((0.9, 0.9, 0.9), (0, 0.45, 0), "#c46a3f", r=0.12)
        b.bloc((1.3, 1.2, 1.3), (0, 1.5, 0), "#4f9d4a", r=0.4)
        b.bloc((0.9, 0.9, 0.9), (0.1, 2.3, 0.05), "#5aad52", r=0.35)


def table(b, p, t=(2.4, 1.6), h=1.9, c="#b98552", rotY=0.0, pieds=None):
    with b.groupe(p, (0, rotY, 0)):
        b.bloc((t[0], 0.14, t[1]), (0, h, 0), c, r=0.04)
        for sx in (-1, 1):
            for sz in (-1, 1):
                b.bloc((0.14, h, 0.14), (sx * (t[0] / 2 - 0.15), h / 2, sz * (t[1] / 2 - 0.15)), pieds or c, r=0.04)


def chaise(b, p, rotY=0.0, c="#2f6fb5"):
    with b.groupe(p, (0, rotY, 0)):
        b.bloc((1.1, 0.12, 1.0), (0, 1.15, 0), c, r=0.04)
        b.bloc((1.1, 1.0, 0.12), (0, 1.7, -0.45), c, r=0.04)
        for sx in (-1, 1):
            for sz in (-1, 1):
                b.bloc((0.1, 1.15, 0.1), (sx * 0.45, 0.57, sz * 0.4), "#3a3d45", r=0.03, metal=0.3, rug=0.4)


def plafonnier(b, p, t=(2.4, 0.8)):
    b.plafonniers = True
    b.bloc((t[0], 0.12, t[1]), p, "#ffffff", emissif="#fff6e5", r=0.04, ombre=False)


def etagere(b, p, seed, rot=(0, 0, 0), l=3):
    couleurs = ["#c0392b", "#2980b9", "#27ae60", "#f39c12", "#8e44ad", "#16a085", "#d35400"]
    with b.groupe(p, rot):
        b.bloc((l, 4, 0.9), (0, 2, 0), "#a87648", r=0.05)
        for r, y in enumerate((0.9, 2.1, 3.3)):
            b.bloc((l - 0.2, 0.1, 0.8), (0, y - 0.45, 0.06), "#8e6239", r=0.02, ombre=False)
            for i in range(int(math.floor(l / 0.3)) - 1):
                h = 0.55 + random(f"liv{seed}{r}{i}") * 0.3
                if random(f"vide{seed}{r}{i}") > 0.82:
                    continue
                b.bloc((0.22, h, 0.6), (-l / 2 + 0.35 + i * 0.3, y - 0.4 + h / 2, 0.15),
                       couleurs[int(random(f"lc{seed}{r}{i}") * len(couleurs))], r=0.02, ombre=False)
