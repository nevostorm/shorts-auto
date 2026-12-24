"""
Décor « océan » (vidéo « la maison de ta mère ») : une ville au bord d'un océan de brume, une maison-île par mère.
Trois heures : `ocean-matin` (soleil), `ocean-soir` (crépuscule, le monde du début), `ocean-nuit` (la barque, la maison éteinte).

Repère : le quai est à z > 0 (sol y = 0, bord à z = 0), la mer part vers -z (niveau MER). Les façades de la ville regardent la mer (-z).
Maison du HÉROS : centre (0, 0, 10.5), creuse et meublée ; fenêtre à volets côté mer, perron jusqu'au bord du quai.
Maison-île : repère local = centre de la maison, façade et perron vers +z (vers la ville), bord du perron à z = PERRON.
  → pour qu'elle touche le quai : "pos": [x, -PERRON - 0.15].

Réglages (`reglagesDecor`) ; * = valeur fixe, [départ, vitesse/s] ou {"de", "a", "u", "mode"} (voir decors_horloge._val) :
  iles      : nombre de maisons-îles du fond (46), à `ecart` (24) au moins l'une de l'autre ;      vide : [x0, x1, z0, z1] zone sans maison du fond (ou liste de zones)
  avance    : * décalage en z de toutes les maisons du fond (< 0 : elles s'éloignent ; > 0 : elles reviennent)
  rament    : True = rames en mouvement sur les maisons du fond ; meres : nombre de mères visibles, sur les plus proches (0)
  maisons   : maisons-îles nommées : [{"nom", "modele": 0-5 ou "maman", "pos": [x*, z*], "lacet": degrés, "lampe": 0..1*,
              "rames": "posees" | "rame" (suit la mère, geste `rame` à la place RAMEUSE) | None, "amarre": [x, z] de la bitte du quai}]
              personnages dessus : "sur": nom, position dans le repère de la maison
              modèle "maman" : creuse, meublée (fauteuil), `traits` : 1055 traits sur le mur de droite ; `porte` : 0..1*
  barque    : {"pos": [x*, z*], "lacet": degrés*, "rame": bool, "lanterne": 0..1*} ; héros : "sur": "barque", position ASSIS, geste `rame`
              (il rame dos à la direction : la barque avance vers -z quand lacet = 0)
  volets    : 0 (fermés) à 1* (ouverts), maison du héros       chambre : * lumière dans la chambre du héros (0.6)
  brume     : force de la nappe (1) ; brume_haut : hauteur du dessus de la nappe ; vue : distance où tout disparaît (selon l'heure)
  lueurs    : lampes perdues dans la brume, très loin (140 le soir, 0 sinon)
  sillage   : 0 à 1, traînées d'écume derrière les maisons qui s'éloignent (à moins de 130) ; arbres : False = quai dégagé
              (maison nommée : `lumiere`: False = pas de vraie lampe, moins de calcul)
  habitants : figurants sur le quai (0) ; lampe : [x, y, z, intensité, couleur] ou liste : lampes d'appoint
"""
import math

import numpy as np
import bpy
from mathutils import Matrix, Vector

import geo
from geo import T, R, S
from hasard import random
import briques as B
from briques import choisir
import decors
from decors_horloge import _val
from decors_falaises import _pignon, _modele, _instance
from personnage import Personnage, reperes
from poses import pose_de

MER = -2.7
W, D, H = 11.0, 9.0, 7.6      # maison : largeur, profondeur, hauteur des murs
PERRON = 9.6                  # bord du perron (repère de la maison)
RAMEUSE = (0.0, 0.0, 6.2)     # place de la mère qui rame (repère de la maison)
TOLETS = (5.15, 0.3, 7.6)     # sous la main courante ; appui des rames sur le perron (± x)
ASSIS = (0.0, 0.1, 0.5)       # place du rameur dans la barque
NB_TRAITS = 1055
DERNIER = (W / 2, 3.69, -4.0)   # dernier trait (repère de la maison) ; le héros se place en (7.65, 0.05, -1.95), geste `touche-mur`, rotationY 270

PEINTURES = ["#e9c98f", "#d98873", "#8fb5a4", "#e8ddc8", "#c9808c", "#8aa6c4"]
PORTES = ["#2f6a73", "#f0e2c4", "#b5473c", "#3f7f8c", "#f3ead6", "#d8903a"]
TOITS = ["#a24b3a", "#5b6470", "#8c3f35", "#7a5a4a", "#4e6a78", "#93503c"]
ROCHES = ["#8d8a93", "#7d7a86", "#9c98a0", "#74727f"]
BOIS = ["#a87547", "#9b6a3f", "#b38252", "#936238"]
HERBES = ["#7fb765", "#6fa85a", "#8cc072"]

HEURES = {
    # ciel : couleurs de l'horizon vers le haut (hauteur 0..1 du regard) ; brume = couleur du brouillard
    "matin": dict(ciel=[(0.0, "#ffe6c9"), (0.07, "#ffdcb4"), (0.22, "#bfe0f2"), (0.6, "#5fb0ea")], brume="#fbe3cd", sol_hemi="#a99c90", ciel_hemi="#e8f1ff",
                  hemi=1.15, soleil=((16, 15, -9), 3.0, "#ffdfb0"), eau="#1f7f92", pres=60, loin=330, nappe=(26, 150, 5.0, -3.0), halo=0.35),
    "soir": dict(ciel=[(0.0, "#c9a9c6"), (0.05, "#f0b2a2"), (0.17, "#a487bd"), (0.5, "#37468f")], brume="#aa9cc9", sol_hemi="#6d6488", ciel_hemi="#b9b6ea",
                 hemi=1.15, soleil=((-15, 11, 7), 2.1, "#ffb58a"), eau="#2f6390", pres=60, loin=360, nappe=(24, 125, 4.5, -3.2), halo=1.0),
    "nuit": dict(ciel=[(0.0, "#5b74a8"), (0.16, "#566ea3"), (0.42, "#3a4f8b"), (0.9, "#1c2a63")], brume="#5b74a8", sol_hemi="#3a4468", ciel_hemi="#93a9e2",
                 hemi=1.15, soleil=((-9, 16, 13), 1.15, "#b9ccff"), eau="#1b4670", pres=16, loin=95, nappe=(8, 45, 5.0, -3.0), halo=1.1),
}


# =====================================================================================
# matières
# =====================================================================================
def _matiere_halo():
    """Disque de lumière chaude autour d'une lampe (vu par la caméra et les reflets, hors brouillard).
    Propriété d'objet « force » : 0 = éteint."""
    m = bpy.data.materials.new("halo-lampe")
    m.use_nodes = True
    nt = m.node_tree
    n, l = nt.nodes, nt.links
    n.remove(n["Principled BSDF"])
    tc = n.new("ShaderNodeTexCoord")
    lg = n.new("ShaderNodeVectorMath")
    lg.operation = "LENGTH"
    l.new(tc.outputs["Object"], lg.inputs[0])
    inv = n.new("ShaderNodeMath")
    inv.operation, inv.use_clamp = "SUBTRACT", True
    inv.inputs[0].default_value = 1.0
    l.new(lg.outputs["Value"], inv.inputs[1])
    pw = n.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 2.6
    l.new(inv.outputs[0], pw.inputs[0])
    at = n.new("ShaderNodeAttribute")
    at.attribute_type, at.attribute_name = "OBJECT", "force"
    mu = n.new("ShaderNodeMath")
    mu.operation, mu.use_clamp = "MULTIPLY", True
    l.new(pw.outputs[0], mu.inputs[0])
    l.new(at.outputs["Fac"], mu.inputs[1])
    cr = n.new("ShaderNodeValToRGB")
    e = cr.color_ramp.elements
    e[0].position, e[0].color = 0.0, (*geo.lineaire("#ff9a3c"), 1)
    e[1].position, e[1].color = 0.75, (*geo.lineaire("#fff0c4"), 1)
    l.new(mu.outputs[0], cr.inputs[0])
    em = n.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.15
    l.new(cr.outputs[0], em.inputs["Color"])
    tr = n.new("ShaderNodeBsdfTransparent")
    mix = n.new("ShaderNodeMixShader")
    l.new(mu.outputs[0], mix.inputs[0])
    l.new(tr.outputs[0], mix.inputs[1])
    l.new(em.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], n["Material Output"].inputs["Surface"])
    return m


def _matiere_eau(couleur):
    m = bpy.data.materials.new("eau")
    m.use_nodes = True
    nt = m.node_tree
    n, l = nt.nodes, nt.links
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*geo.lineaire(couleur), 1)
    b.inputs["Roughness"].default_value = 0.13
    b.inputs["Specular IOR Level"].default_value = 0.6
    pos = n.new("ShaderNodeNewGeometry")
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.32, 0.6, 1)
    l.new(pos.outputs["Position"], mp.inputs["Vector"])
    br = n.new("ShaderNodeTexNoise")
    br.noise_dimensions = "4D"
    br.name = "rides"
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Detail"].default_value = 1.5
    l.new(mp.outputs[0], br.inputs["Vector"])
    bu = n.new("ShaderNodeBump")
    bu.inputs["Strength"].default_value = 0.55
    bu.inputs["Distance"].default_value = 0.35
    l.new(br.outputs[0], bu.inputs["Height"])
    l.new(bu.outputs[0], b.inputs["Normal"])
    geo.transparence(m)
    return m


# =====================================================================================
# mer
# =====================================================================================
def houle(x, z, t):
    """Hauteur de la mer (écart à MER) ; sert aussi à faire flotter les maisons et la barque."""
    return (0.20 * np.sin(0.42 * x + 0.23 * z + 1.1 * t) + 0.16 * np.sin(-0.27 * x + 0.51 * z + 1.45 * t + 1.3)
            + 0.09 * np.sin(0.93 * x - 0.35 * z + 2.0 * t + 0.4))


class Mer:
    def __init__(self, collection, couleur):
        # maille fine près du quai, large au loin
        u = np.linspace(-1, 1, 171)
        xs = 70 * u + 330 * u ** 3 * np.abs(u)
        v = np.linspace(0, 1, 190)
        zs = 14 - 120 * v - 470 * v ** 3
        X, Z = np.meshgrid(xs, zs)
        self.X, self.Z = X.ravel(), Z.ravel()
        nx, nz = len(xs), len(zs)
        i = np.arange(nz - 1)[:, None] * nx + np.arange(nx - 1)[None, :]
        i = i.ravel()
        F = np.stack([i, i + nx, i + nx + 1, i + 1], 1)[:, ::-1]
        me = bpy.data.meshes.new("mer")
        me.from_pydata(np.stack([self.X, -self.Z, self.X * 0], 1).tolist(), [], F.tolist())
        me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
        if me.polygons[0].normal.z < 0:
            me.flip_normals()
        self.ob = bpy.data.objects.new("mer", me)
        collection.objects.link(self.ob)
        self.mat = _matiere_eau(couleur)
        me.materials.append(self.mat)
        self.co = np.stack([self.X, -self.Z, self.X * 0], 1).astype(np.float32)

    def poser(self, t):
        self.co[:, 2] = MER + houle(self.X, self.Z, t)
        self.ob.data.vertices.foreach_set("co", self.co.ravel())
        self.ob.data.update()
        self.ob.data.update_tag()
        self.mat.node_tree.nodes["rides"].inputs["W"].default_value = t * 0.45


class Sillage:
    """Traînée d'écume derrière une maison qui s'éloigne (du perron vers la ville) : on voit qu'elle bouge, même sur une image fixe."""
    NU, NV = 60, 28

    def __init__(self, collection, longueur, force):
        nu, nv = self.NU, self.NV
        u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv), indexing="ij")
        self.lx = v * (5.6 + 7.5 * u)                       # s'ouvre en V
        self.lz = PERRON - 1.2 + u * longueur
        i = (np.arange(nu - 1)[:, None] * nv + np.arange(nv - 1)[None, :]).ravel()
        F = np.stack([i, i + nv, i + nv + 1, i + 1], 1)
        me = bpy.data.meshes.new("sillage")
        me.from_pydata(np.zeros((nu * nv, 3)).tolist(), [], F.tolist())
        me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
        bord = np.exp(-((np.abs(v) - 0.88) / 0.075) ** 2)
        milieu = 0.5 * np.exp(-(v / 0.5) ** 4) * (1 - u) ** 2.5
        a = force * (1 - u) ** 1.1 * np.minimum(1, u * 12) * np.maximum(bord, milieu)
        at = me.attributes.new("ecume", "FLOAT", "POINT")
        at.data.foreach_set("value", a.ravel().astype(np.float32))
        uv = me.attributes.new("trame", "FLOAT_VECTOR", "POINT")
        uv.data.foreach_set("vector", np.stack([self.lx, self.lz, 0 * u], -1).ravel().astype(np.float32))
        me.materials.append(self._matiere())
        self.ob = bpy.data.objects.new("sillage", me)
        self.ob.visible_shadow = False
        collection.objects.link(self.ob)

    @staticmethod
    def _matiere():
        m = bpy.data.materials.get("ecume")
        if m:
            return m
        m = bpy.data.materials.new("ecume")
        m.use_nodes = True
        n, l = m.node_tree.nodes, m.node_tree.links
        b = n["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*geo.lineaire("#eef4ff"), 1)
        b.inputs["Roughness"].default_value = 0.9
        a, t = n.new("ShaderNodeAttribute"), n.new("ShaderNodeAttribute")
        a.attribute_name, t.attribute_name = "ecume", "trame"
        br = n.new("ShaderNodeTexNoise")
        br.noise_dimensions, br.name = "4D", "bulles"
        br.inputs["Scale"].default_value, br.inputs["Detail"].default_value = 0.75, 3
        seuil = n.new("ShaderNodeMapRange")
        seuil.inputs["From Min"].default_value, seuil.inputs["From Max"].default_value = 0.40, 0.58
        mu = n.new("ShaderNodeMath")
        mu.operation, mu.use_clamp = "MULTIPLY", True
        l.new(t.outputs["Vector"], br.inputs["Vector"])
        l.new(br.outputs[0], seuil.inputs["Value"])
        l.new(seuil.outputs[0], mu.inputs[0])
        l.new(a.outputs["Fac"], mu.inputs[1])
        l.new(mu.outputs[0], b.inputs["Alpha"])
        geo.transparence(m)
        return m

    def poser(self, x, z, lacet, t):
        c, s = math.cos(lacet), math.sin(lacet)
        X, Z = x + c * self.lx + s * self.lz, z - s * self.lx + c * self.lz
        co = np.stack([X, -Z, MER + houle(X, Z, t) + 0.1], -1)
        me = self.ob.data
        me.vertices.foreach_set("co", co.ravel().astype(np.float32))
        me.update()
        me.update_tag()
        me.materials[0].node_tree.nodes["bulles"].inputs["W"].default_value = t * 0.25


# =====================================================================================
# maisons
# =====================================================================================
def _fenetre(b, p, t=(2.6, 3.0), volet=None, allumee=True, ry=0.0, cadre=True):
    w, h = t
    with b.groupe(p, (0, ry, 0)):
        b.bloc((w + 0.4, h + 0.4, 0.18), c="#fbf6ec", r=0.06)
        b.bloc((w, h, 0.08), (0, 0, 0.08), "#ffd98a" if allumee else "#22304a", emissif="#ffbe62" if allumee else None, rug=0.2, r=0.03, ombre=False)
        b.bloc((0.13, h, 0.08), (0, 0, 0.12), "#fbf6ec", r=0.02, ombre=False)
        b.bloc((w, 0.13, 0.08), (0, 0.2, 0.12), "#fbf6ec", r=0.02, ombre=False)
        b.bloc((w + 0.9, 0.22, 0.5), (0, -h / 2 - 0.25, 0.18), "#efe6d4", r=0.06)
        if volet:
            for s in (-1, 1):
                _volet(b, (s * (w / 2 + 0.72), 0, 0.08), (1.0, h + 0.25), volet)


def _volet(b, p, t, c):
    """Volet à lattes."""
    w, h = t
    fonce = geo.assombrir(c, 0.8)
    with b.groupe(p):
        b.bloc((w, h, 0.12), c=fonce, r=0.05)
        n = max(3, int(h / 0.5))
        for i in range(n):
            b.bloc((w - 0.22, h / n * 0.72, 0.1), (0, -h / 2 + (i + 0.5) * h / n, 0.06), c, r=0.04)


def _toit(b, w, d, y, c, pente=0.72, debord=0.75):
    """Toit à deux pans, rangées de tuiles ; faîte le long de x."""
    lg = (d / 2 + debord) / math.cos(pente)
    haut = math.tan(pente) * (d / 2)
    n = 6
    for s in (-1, 1):
        with b.groupe((0, y + haut, 0), (s * pente, 0, 0)):
            for i in range(n):
                l = lg / n
                b.bloc((w + 1.3, 0.34, l + 0.22), (0, 0.13 + 0.015 * i, s * (l * (i + 0.5))), c if i % 2 else geo.assombrir(c, 0.9), r=0.09,
                       rot=(s * 0.075, 0, 0))
    b.bloc((w + 1.4, 0.42, 0.6), (0, y + haut + 0.22, 0), geo.assombrir(c, 0.8), r=0.14)
    return haut


def _planches(b, t, p, c, axe="x"):
    """Mur en planches horizontales : t = (l, h, e) ; p = centre du bas."""
    l, h, e = t
    n = max(1, round(h / 0.95))
    for i in range(n):
        ci = c if i % 2 else geo.assombrir(c, 0.955)
        b.bloc((l, h / n + 0.02, e), (p[0], p[1] + (i + 0.5) * h / n, p[2]), ci, r=0.07, rug=0.9)


def _cheminee(b, y, x=3.0, z=-1.6):
    b.bloc((1.2, 3.4, 1.2), (x, y, z), "#b0705a", r=0.1)
    b.bloc((1.5, 0.35, 1.5), (x, y + 1.7, z), "#e6ddcf", r=0.08)


def _maison_pleine(b, i, allumee=True, etages=None):
    """Maison ordinaire (façade vers +z, porte à gauche), style i."""
    c, p, t = PEINTURES[i % 6], PORTES[i % 6], TOITS[i % 6]
    et = etages or (2 if i % 3 == 1 else 1)
    h = H + (et - 1) * 5.4
    b.bloc((W + 0.3, 0.7, D + 0.3), (0, 0.25, 0), "#a9a39b", r=0.1)
    _planches(b, (W, h, D), (0, 0, 0), c)
    haut = _toit(b, W, D, h, t)
    b.maille(_pignon(W - 0.02, D, haut), (0, h, 0), c=geo.assombrir(c, 0.93), rug=0.9)
    _cheminee(b, h + haut * 0.75, 3.0 if i % 2 else -3.0)
    for x in (-W / 2, W / 2):
        for z in (-D / 2, D / 2):
            b.bloc((0.5, h, 0.5), (x, h / 2, z), "#fbf6ec", r=0.08)
    f = D / 2 + 0.05
    _porte_cadre(b, (-2.6, 0, f))
    with b.groupe((-2.6, 0, f)):
        _porte(b, p)
    _fenetre(b, (2.3, 3.9, f), volet=p, allumee=allumee)
    for e in range(1, et):
        for x in (-2.7, 2.7):
            _fenetre(b, (x, 3.9 + e * 5.4, f), volet=p, allumee=allumee and random(f"oe{i}{e}{x}") > 0.35)
    for s in (-1, 1):
        for e in range(et):
            _fenetre(b, (s * (W / 2 + 0.05), 3.9 + e * 5.4, 0.3), volet=p, allumee=allumee and random(f"os{i}{e}{s}") > 0.4, ry=s * math.pi / 2)
    _applique(b, (-0.55, 5.6, f), allumee)


def _applique(b, p, allumee=True):
    """Lanterne au mur, à côté de la porte."""
    x, y, z = p
    b.bloc((0.14, 0.14, 0.8), (x, y + 0.62, z + 0.35), "#2c3038", r=0.04, metal=0.4, rug=0.4)
    b.bloc((0.62, 0.14, 0.62), (x, y + 0.45, z + 0.62), "#2c3038", r=0.05, metal=0.4, rug=0.4)
    b.bloc((0.46, 0.66, 0.46), (x, y + 0.05, z + 0.62), "#ffe2a0" if allumee else "#59617a", emissif="#ffc46b" if allumee else None, r=0.1, ombre=False)
    b.bloc((0.56, 0.12, 0.56), (x, y - 0.32, z + 0.62), "#2c3038", r=0.04, metal=0.4, rug=0.4)


def _porte_cadre(b, p):
    x, y, z = p
    for s in (-1, 1):
        b.bloc((0.32, 6.1, 0.3), (x + s * 1.55, y + 3.05, z + 0.05), "#fbf6ec", r=0.06)
    b.bloc((3.5, 0.4, 0.4), (x, y + 6.15, z + 0.08), "#fbf6ec", r=0.08)


def _porte(b, c):
    """Battant de porte, centré en x, posé à y = 0, face vers +z."""
    b.bloc((2.8, 5.9, 0.22), (0, 2.97, 0.02), c, r=0.06, rug=0.6)
    b.bloc((1.9, 1.9, 0.1), (0, 1.5, 0.13), geo.assombrir(c, 0.86), r=0.05)
    b.bloc((1.7, 1.9, 0.1), (0, 4.4, 0.12), "#fbf6ec", r=0.05)
    b.bloc((1.4, 1.6, 0.06), (0, 4.4, 0.16), "#33486a", r=0.04, rug=0.15)
    b.maille(geo.sphere(0.17, 16, 12), (1.05, 2.9, 0.26), c="#e8b923", rug=0.3, metal=0.6)


FEN = (2.25, 4.1, 3.6, 3.8)   # fenêtre de la maison creuse : x, y du centre, largeur, hauteur


def _maison_creuse(b, c, toit, papier, sol):
    """Maison creuse (on filme dedans) : façade +z avec une porte à gauche (vide) et une grande fenêtre (vide) à droite."""
    e, f = 0.35, D / 2
    b.bloc((W + 0.3, 0.7, D + 0.3), (0, -0.2, 0), "#a9a39b", r=0.1)
    # façade en morceaux autour de la porte (x -4.05..-1.15, h 6) et de la fenêtre
    fx, fy, fw, fh = FEN
    g, d_ = fx - fw / 2, fx + fw / 2
    for (x0, x1, y0, y1) in ((-W / 2, -4.05, 0, H), (-4.05, -1.15, 6.0, H), (-1.15, g, 0, H), (d_, W / 2, 0, H), (g, d_, 0, fy - fh / 2), (g, d_, fy + fh / 2, H)):
        n = max(1, round((y1 - y0) / 0.95))
        for i in range(n):
            y = y0 + (i + 0.5) * (y1 - y0) / n
            b.bloc((x1 - x0 + 0.02, (y1 - y0) / n + 0.02, e), ((x0 + x1) / 2, y, f - e / 2), c if int(y / 0.95) % 2 else geo.assombrir(c, 0.955), r=0.03, rug=0.9)
    _planches(b, (W, H, e), (0, 0, -f + e / 2), c)
    for s in (-1, 1):
        for i in range(8):
            b.bloc((e, H / 8 + 0.02, D), (s * (W / 2 - e / 2), (i + 0.5) * H / 8, 0), c if i % 2 else geo.assombrir(c, 0.955), r=0.07, rug=0.9)
        for z in (-f, f):
            b.bloc((0.5, H, 0.5), (s * W / 2, H / 2, z), "#fbf6ec", r=0.08)
    # intérieur : papier peint, plancher, plafond à poutres
    ix, iz = W / 2 - e - 0.03, f - e - 0.03
    b.maille(geo.plan(2 * ix, H), (0, H / 2, -iz), c=papier, rug=0.95)
    for s in (-1, 1):
        b.maille(geo.plan(2 * iz, H), (-s * ix, H / 2, 0), (0, s * math.pi / 2, 0), papier, 0.95)
        b.bloc((0.12, 0.45, 2 * iz), (s * (ix - 0.06), 0.42, 0), "#fbf6ec", r=0.03)
    b.bloc((2 * ix, 0.45, 0.12), (0, 0.42, -iz + 0.06), "#fbf6ec", r=0.03)
    for i in range(11):
        b.bloc((2 * ix / 11 - 0.03, 0.2, 2 * iz), (-ix + (i + 0.5) * 2 * ix / 11, 0.08, 0), sol if i % 2 else geo.assombrir(sol, 0.93), r=0.03, rug=0.6)
    b.bloc((W - 0.1, 0.2, D - 0.1), (0, H + 0.05, 0), "#e9dcc4", r=0.03)
    for i in range(4):
        b.bloc((0.4, 0.45, 2 * iz), (-3.9 + i * 2.6, H - 0.2, 0), "#8a5f3b", r=0.06)
    haut = _toit(b, W, D, H, toit)
    b.maille(_pignon(W - 0.02, D, haut), (0, H, 0), c=geo.assombrir(c, 0.93), rug=0.9)
    _cheminee(b, H + haut * 0.75, -3.0)
    # cadres
    _porte_cadre(b, (-2.6, 0, f))
    for s in (-1, 1):
        b.bloc((0.26, fh + 0.5, e + 0.22), (fx + s * (fw / 2 + 0.05), fy, f - e / 2 + 0.02), "#fbf6ec", r=0.05)
        b.bloc((fw + 0.62, 0.3, e + 0.3 + (0.5 if s < 0 else 0)), (fx, fy + s * (fh / 2 + 0.05), f - e / 2 + (0.2 if s < 0 else 0.02)), "#fbf6ec", r=0.05)


def _croisillons(b):
    fx, fy, fw, fh = FEN
    b.bloc((0.15, fh, 0.12), (fx, fy, D / 2 - 0.25), "#fbf6ec", r=0.03)
    b.bloc((fw, 0.15, 0.12), (fx, fy + 0.35, D / 2 - 0.25), "#fbf6ec", r=0.03)


def _cadre_photo(b, p, t, c, ry=0.0):
    with b.groupe(p, (0, ry, 0)):
        b.bloc((t[0], t[1], 0.12), c="#7a5030", r=0.03)
        b.bloc((t[0] - 0.3, t[1] - 0.3, 0.06), (0, 0, 0.06), c, r=0.02)


def _meubles_maman(b):
    """Fauteuil au fond à droite (la mère : position (1.7, 0.75, -1.9), geste `assis-blesse`), lampadaire, photos de son fils, téléphone."""
    b.plan_sol((6.4, 5.4), (0.6, 0.2, -0.6), "#b5574f", 1.0)
    b.plan_sol((5.6, 4.6), (0.6, 0.215, -0.6), "#d9a06a", 1.0)
    with b.groupe((1.7, 0.18, -2.4)):
        c = "#5e8a7d"
        b.bloc((3.2, 1.0, 2.5), (0, 0.75, 0), c, r=0.25)
        b.bloc((3.4, 4.3, 0.8), (0, 2.5, -1.1), c, r=0.35)
        for s in (-1, 1):
            b.bloc((0.8, 2.0, 2.6), (s * 1.9, 1.25, 0.05), geo.assombrir(c, 0.92), r=0.32)
            b.bloc((0.25, 0.35, 0.25), (s * 1.6, 0.15, 1.0), "#6b4a35", r=0.05)
        b.bloc((1.7, 1.2, 0.35), (0, 3.4, -0.62), "#f4e8d2", r=0.14)
    # guéridon, téléphone, lampe éteinte
    b.maille(geo.cylindre(1.0, 1.0, 0.16, 32), (-1.45, 2.2, -2.7), c="#8a5f3b", rug=0.5)
    b.maille(geo.cylindre(0.14, 0.45, 2.1, 16), (-1.45, 1.1, -2.7), c="#8a5f3b", rug=0.5)
    import objets
    objets.construire(b.lot, "telephone-fixe", None, b.m @ T(-1.45, 2.28, -2.6) @ R(0, 0.25, 0))
    _cadre_photo(b, (-1.6, 5.5, -D / 2 + 0.45), (1.7, 2.0), "#8fc1dd")
    _cadre_photo(b, (0.5, 5.9, -D / 2 + 0.45), (1.3, 1.3), "#f0c27a")
    _cadre_photo(b, (3.3, 5.7, -D / 2 + 0.45), (1.5, 1.8), "#a8d0a0")
    for x, y, t in ((-1.6, 5.35, 1.0), (3.3, 5.55, 0.85)):   # le fils sur les photos
        with b.groupe((x, y, -D / 2 + 0.56), echelle=t):
            b.bloc((0.8, 0.6, 0.05), (0, -0.42, 0), "#348ed7", r=0.05)
            b.bloc((0.5, 0.5, 0.06), (0, 0.15, 0.01), "#eab892", r=0.08)
            b.bloc((0.56, 0.2, 0.07), (0, 0.4, 0.02), "#5a3a22", r=0.06)
    # buffet à gauche, assiettes
    b.bloc((1.5, 2.6, 3.4), (-4.2, 1.45, -1.6), "#8a5f3b", r=0.08)
    b.bloc((1.6, 0.18, 3.6), (-4.2, 2.8, -1.6), "#a87547", r=0.05)
    for i in range(3):
        b.maille(geo.cylindre(0.42, 0.3, 0.1, 24), (-4.15, 2.95, -2.7 + i * 1.05), c=["#f4efe4", "#8aa6c4", "#f4efe4"][i], rug=0.3)
    B.plante(b, (4.2, 0.18, 2.4), 0.8)


def _meubles_heros(b):
    """Chambre du héros : lit, table et téléphone sous la fenêtre."""
    b.plan_sol((5.5, 4.4), (0.8, 0.2, -0.2), "#3f6f8f", 1.0)
    with b.groupe((-3.2, 0.15, -1.6)):
        b.bloc((3.0, 0.8, 5.0), (0, 0.4, 0), "#8a5f3b", r=0.08)
        b.bloc((2.8, 0.5, 4.8), (0, 0.95, 0), "#f4f4f4", r=0.16)
        b.bloc((2.95, 0.35, 3.3), (0, 1.2, 0.8), "#c65a4a", r=0.15)
        b.bloc((2.0, 0.45, 0.9), (0, 1.4, -1.8), "#ffffff", r=0.2)
        b.bloc((3.1, 2.3, 0.3), (0, 1.1, -2.5), "#6b4a35", r=0.08)
    b.bloc((1.5, 2.0, 1.3), (4.1, 1.1, -3.2), "#8a5f3b", r=0.08)
    b.maille(geo.cylindre(0.35, 0.6, 0.75, 20), (4.1, 2.85, -3.2), c="#fff1d0", rug=1.0)
    B.affiche(b, (0.6, 5.2, -D / 2 + 0.42), 12, t=(1.8, 2.4))


def _traits(b, combien=NB_TRAITS):
    """Un trait de craie par nuit, par paquets de cinq, sur le mur de droite (x = +W/2), colonne par colonne
    (vu de l'extérieur : de gauche, +z, à droite, -z). 211 paquets = 1 055 traits ; la dernière colonne s'arrête à hauteur de main (DERNIER)."""
    lignes, colonnes, l, h = 12, 18, 0.472, 0.56
    craie = geo.matiere("#fdf8ea", 1.0, 0, "#fdf8ea", 0.25)
    with b.groupe((W / 2 + 0.012, 0, 0), (0, math.pi / 2, 0)):   # x local = -z de la maison
        for k in range(math.ceil(combien / 5)):
            col, lig = k // lignes, k % lignes
            x0 = -colonnes * l / 2 + col * l + 0.03
            y0 = H - 0.55 - lig * h
            for j in range(min(5, combien - k * 5)):
                g = f"tr{k}{j}"
                dx, dy, dr = (random(g + "x") - 0.5) * 0.02, (random(g + "y") - 0.5) * 0.05, (random(g + "r") - 0.5) * 0.12
                if j < 4:
                    p, rz, lg = (x0 + 0.04 + j * 0.092 + dx, y0 + dy, 0), dr, 0.38
                else:
                    p, rz, lg = (x0 + 0.18, y0 + dy, 0.004), -0.85 + dr, 0.5
                b.maille(geo.boite((0.034, lg, 0.022)), p, (0, 0, rz), mat=craie, ombre=False)


# =====================================================================================
# îles
# =====================================================================================
def _rocher(b, v, demi=(7.6, 6.6), avant=4.9):
    """Socle : rochers arrondis, herbe dessus (y = 0), qui plongent dans la mer."""
    dx, dz = demi
    b.bloc((2 * dx - 0.6, 1.0, dz + avant - 0.4), (0, -0.52, (avant - dz) / 2), choisir(HERBES, f"oh{v}"), r=0.4, rug=0.95)
    n = 20
    for r_, (y, ech) in enumerate(((-1.75, 1.0), (-3.2, 1.1), (-4.8, 1.0))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * r_) / n
            ca, sa = math.cos(a), math.sin(a)
            k = 1 / max(abs(ca), abs(sa)) ** 0.75      # entre l'ellipse et le rectangle
            x, z = dx * ca * k * ech * 0.93, (dz * sa * k * ech * 0.93)
            if z > avant - 0.5:
                z = avant - 0.5 + 0.12 * (z - avant)
            t = 2.3 + random(f"or{v}{r_}{i}") * 1.1
            b.bloc((t * 1.15, 1.9, t), (x, y + random(f"oy{v}{r_}{i}") * 0.5, z), choisir(ROCHES, f"oc{v}{r_}{i}"), r=0.5, rot=(0, -a, 0), rug=0.95)
    b.bloc((2 * dx - 2, 4, 2 * dz - 2.6), (0, -3.0, -0.6), ROCHES[1], r=0.5)


def _perron(b, amarre=True):
    """Ponton de bois devant la porte, y = 0 au-dessus, de la façade à z = PERRON ; garde-corps, pieux, bouées."""
    z0 = 4.4
    n = 9
    for i in range(n):
        l = (PERRON - z0) / n
        b.bloc((10.6, 0.3, l - 0.05), (0, -0.12, z0 + (i + 0.5) * l), BOIS[i % 4], r=0.05, rug=0.85)
    b.bloc((10.2, 0.4, 0.4), (0, -0.45, PERRON - 0.4), "#7a5030", r=0.06)
    for x in (-4.9, 4.9):
        for z in (5.2, PERRON - 0.35):
            b.maille(geo.cylindre(0.3, 0.34, 6.2, 16), (x, -1.4 - (0.6 if z < 6 else 0), z), c="#7a5030", rug=0.9)
        b.maille(geo.sphere(0.34, 16, 10), (x, 1.72, PERRON - 0.35), c="#efe6d4", rug=0.7)
        b.bloc((0.16, 0.2, PERRON - 5.4), (x, 1.05, (PERRON + 4.9) / 2 - 0.1), "#a87547", r=0.05)
    # pneus et bouée
    for x in (-2.6, 2.6):
        b.maille(geo.tore(0.55, 0.22, 10, 24), (x, -0.95, PERRON + 0.02), c="#2b2d35", rug=0.8)


def _ile(b, v, allumee=True):
    """Maison-île ordinaire, modèle v (0 à 5)."""
    _rocher(b, v)
    _perron(b)
    _maison_pleine(b, v, allumee)
    if v % 2 == 0:
        B.arbre(b, (-6.6, 0, 0.6 if v else -2), 80 + v)
    else:
        B.buisson(b, (6.5, 0, 2.6))
        B.buisson(b, (6.6, 0, -1.5))
    for i in range(5):  # pots de fleurs sur le perron
        x = 0.4 + i * 0.95
        if v % 3 != 1 or i < 2:
            b.maille(geo.cylindre(0.3, 0.22, 0.45, 14), (x, 0.24, 5.05), c="#c8643c", rug=0.8)
            b.bloc((0.55, 0.45, 0.5), (x, 0.65, 5.05), ["#e2574c", "#f3c14b", "#e98fb0", "#ffffff", "#9c74c9"][(i + v) % 5], r=0.2)


def _ile_maman(b, traits):
    """La maison de la mère du héros (bleu canard, porte crème)."""
    _rocher(b, 9)
    _perron(b)
    c = "#3a7583"
    _maison_creuse(b, c, "#a24b3a", "#e8cfa6", "#9b6a3f")
    _croisillons(b)
    _meubles_maman(b)
    # tolets du perron, tabouret de rame usé
    for s in (-1, 1):
        x, y, z = TOLETS
        b.bloc((0.3, 0.5, 0.5), (s * x, y - 0.15, z), "#6b4a35", r=0.06)
        for dz in (-0.24, 0.24):
            b.bloc((0.12, 0.6, 0.12), (s * x, y + 0.25, z + dz), "#3a3f4a", r=0.04, metal=0.5, rug=0.4)
    b.bloc((1.9, 0.85, 1.1), (0, 0.45, RAMEUSE[2] - 0.35), "#8a5f3b", r=0.08)
    # passerelle le long du mur aux traits
    for i in range(9):
        b.bloc((2.7, 0.3, 0.98), (W / 2 + 1.45, -0.1, 4.0 - i), BOIS[(i + 1) % 4], r=0.05, rug=0.85)
    b.bloc((0.9, 0.5, 0.6), (W / 2 + 0.55, 0.3, -4.2), "#efe6d4", r=0.1)                      # boîte de craies
    for i in range(4):
        b.bloc((0.09, 0.09, 0.4), (W / 2 + 0.3 + i * 0.17, 0.6, -4.2), "#fdf8ea", r=0.02, rot=(0, 0.3 * i, 0))
    B.arbre(b, (-6.9, 0, -1.6), 77)
    if traits:
        _traits(b, traits)


def _quille(u):
    """Demi-largeur et hauteur du fond / du bord de la barque à l'abscisse u (-1 arrière, 1 avant)."""
    w = 1.75 * (1 - abs(u) ** 2.4 * (0.93 if u < 0 else 0.55))
    fond = -0.55 + 0.55 * abs(u) ** 3
    bord = 0.95 + 0.5 * abs(u) ** 2.5
    return max(w, 0.09), fond, bord


def _coque(ep=0.0):
    """Surface de la coque (extérieure, ou intérieure si ep > 0) : l'avant pointe vers -z."""
    nu, nv = 28, 14
    V = []
    for i in range(nu + 1):
        u = -1 + 2 * i / nu
        w, f, h = _quille(u)
        w, f = max(0.03, w - ep), f + ep
        for j in range(nv + 1):
            a = -math.pi / 2 + math.pi * j / nv
            sa, ca = math.sin(a), math.cos(a)
            x = w * math.copysign(abs(sa) ** 0.62, sa)
            y = h - (h - f) * ca ** 0.62 if ca > 1e-6 else h
            V.append([x, y, u * (3.9 - ep)])
    V = np.array(V)
    G = V.reshape(nu + 1, nv + 1, 3)
    n = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1))
    n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
    # vers l'extérieur (le bas de la coque regarde -y)
    if n[nu // 2, nv // 2, 1] > 0:
        n = -n
    F = []
    k = nv + 1
    for i in range(nu):
        for j in range(nv):
            a = i * k + j
            F.append([a, a + 1, a + k + 1, a + k])
    if ep:
        n = -n
        F = [f[::-1] for f in F]
    # sens des faces d'accord avec les normales
    q = F[len(F) // 2]
    fn = np.cross(V[q[1]] - V[q[0]], V[q[2]] - V[q[0]])
    if fn @ n.reshape(-1, 3)[q[0]] < 0:
        F = [f[::-1] for f in F]
    return V, n.reshape(-1, 3), F


TOLETS_B = (1.78, 1.25, 1.45)   # tolets de la barque (± x) ; le rameur est assis en z = ASSIS[2] et regarde +z


def _barque(b):
    b.maille(_coque(), c="#c8503f", rug=0.55)
    b.maille(_coque(0.14), c="#b98552", rug=0.8)
    for s in (-1, 1):     # plat-bord blanc
        pts = [(s * (_quille(-1 + i / 9)[0] - 0.05), _quille(-1 + i / 9)[2] + 0.02, (-1 + i / 9) * 3.86) for i in range(19)]
        for p, q in zip(pts, pts[1:]):
            d = np.subtract(q, p)
            lg = float(np.linalg.norm(d))
            b.bloc((0.26, 0.16, lg + 0.1), tuple(np.add(p, q) / 2), "#f6efe0", r=0.06, rot=(-math.asin(d[1] / lg), math.atan2(d[0], d[2]), 0))
        x, y, z = TOLETS_B
        b.bloc((0.3, 0.3, 0.5), (s * (x - 0.05), 1.05, z), "#8a5f3b", r=0.06)
        for dz in (-0.18, 0.18):
            b.bloc((0.1, 0.42, 0.1), (s * x, y + 0.08, z + dz), "#3a3f4a", r=0.03, metal=0.5, rug=0.4)
    for z, w in ((-0.05, 3.2), (2.6, 2.0), (-2.4, 2.4)):
        b.bloc((w, 0.16, 0.95), (0, 0.72, z), "#a87547", r=0.05)
    b.bloc((2.2, 0.12, 5.4), (0, -0.05, 0), "#936238", r=0.04)
    b.bloc((1.5, 1.3, 0.2), (0, 0.82, 3.86), "#b98552", r=0.12)     # tableau arrière
    b.bloc((1.7, 0.18, 0.3), (0, 1.47, 3.86), "#f6efe0", r=0.06)
    # lanterne au bout d'une perche, à l'arrière, devant le rameur (elle éclaire son visage)
    x, y, z = LANTERNE
    b.bloc((0.13, 4.0, 0.13), (x, 2.7, z + 0.75), "#6b4a35", r=0.05)
    b.bloc((0.11, 0.11, 0.95), (x, y + 0.75, z + 0.35), "#6b4a35", r=0.04)
    for dy, h in ((0.45, 0.14), (-0.44, 0.12)):
        b.bloc((0.7, h, 0.7), (x, y + dy, z), "#2c3038", r=0.05, metal=0.4, rug=0.4)


LANTERNE = (1.3, 3.75, 2.55)


def _modele_rame(b, use=False, l=11.0):
    """Rame le long de -y : poignée à y = 0, pale à y = -l. `use` = poignée usée jusqu'au bois (celles de la mère)."""
    b.maille(geo.cylindre(0.15, 0.15, l - 1.6, 14), (0, -(l - 1.6) / 2 - 1.5 * use, 0), c="#c8503f" if use else "#d9a866", rug=0.6) if not use else \
        b.maille(geo.cylindre(0.15, 0.15, l - 5.2, 14), (0, -3.8 - (l - 5.2) / 2, 0), c="#c8503f", rug=0.6)
    if use:   # peinture partie : bois nu, creusé là où elle met les mains, tissu taché
        for y0, y1, r0, r1, c in ((0.25, -0.35, 0.17, 0.16, "#c99a66"), (-0.35, -0.95, 0.16, 0.095, "#ecd3a8"), (-0.95, -1.75, 0.095, 0.1, "#f3dfba"),
                                  (-1.75, -2.4, 0.1, 0.145, "#ecd3a8"), (-2.4, -3.85, 0.145, 0.15, "#d3a673")):
            b.maille(geo.cylindre(r0, r1, y0 - y1, 16), (0, (y0 + y1) / 2, 0), c=c, rug=0.95)
        for i in range(9):   # écailles de peinture qui restent
            a, y = i * 2.4, -2.3 - i * 0.17
            b.bloc((0.12, 0.2 + 0.03 * i, 0.1), (0.1 * math.sin(a), y, 0.1 * math.cos(a)), "#c8503f", r=0.03, rot=(0, a, 0))
        for i in range(4):
            b.maille(geo.tore(0.13, 0.035, 8, 18), (0, -0.98 - i * 0.075, 0), (math.pi / 2 + 0.12 * (-1) ** i, 0, 0), "#f3ebdc" if i % 2 else "#d9b9a4", 1.0)
    b.bloc((1.0, 2.7, 0.13), (0, -l + 0.6, 0), "#c8503f" if use else "#d9a866", r=0.06)
    b.bloc((1.02, 0.45, 0.15), (0, -l - 0.5, 0), "#f6efe0", r=0.06)


def _mains(f, taille=1.0):
    """Position des deux mains du geste `rame` à l'image f (repère du personnage)."""
    rp = reperes(pose_de("rame", f))
    return {c: (rp[("avbras", c)] @ Vector((0, -1.95, 0, 1))).to_3d() * taille for c in (-1, 1)}


def _axe(h, t):
    """Matrice d'une rame : poignée en h, passe par le tolet t."""
    h, t = Vector(h), Vector(t)
    y = (h - t).normalized()
    x = y.cross(Vector((0, 1, 0))).normalized()
    z = x.cross(y)
    m = Matrix.Identity(4)
    for i, v in enumerate((x, y, z)):
        for j in range(3):
            m[j][i] = v[j]
    return T(*h) @ m


def _coup_de_rame(f, s, place, tolet):
    """Rame du côté s pour le geste `rame` : suit la main ; la pale descend quand la main monte."""
    h = Vector(place) + _mains(f)[s]
    t = Vector((s * tolet[0], tolet[1], tolet[2]))
    q = _axe(h, t)
    return q @ T(0, 0.45, 0)     # la poignée dépasse un peu de la main


# =====================================================================================
# le décor
# =====================================================================================
def _quai(d, heure, nuit, arbres=True):
    b, col = d.b, d.col
    allume = heure != "matin"
    paves = B.texture_paves({"nuit": "#7f86a0", "soir": "#b9a9b4"}.get(heure, "#d3c8b4"))
    B.sol(col, (320, 24.6), (0, 0.0, 13.7), paves, (74, 5.6))
    n = 0
    for i in range(-32, 32):     # margelle et mur du quai
        x = i * 5 + 2.5
        b.bloc((4.94, 0.6, 1.5), (x, -0.22, 0.7), "#e3d8c5" if i % 2 else "#d8ccb7", r=0.12)
        for r in range(3):
            xx = x + (2.5 if r % 2 else 0)
            b.bloc((4.94, 1.5, 1.6), (xx, -1.25 - r * 1.45, 0.95 + 0.12 * random(f"qz{i}{r}")), choisir(["#a99b8e", "#9a8d82", "#b5a698"], f"qc{i}{r}"), r=0.16, rug=0.95)
    for i in range(-5, 6):       # bittes d'amarrage
        x = i * 14 + 7
        b.maille(geo.cylindre(0.42, 0.36, 1.1, 20), (x, 0.55, 1.0), c="#2f343f", rug=0.4, metal=0.5)
        b.maille(geo.cylindre(0.6, 0.6, 0.28, 20), (x, 1.15, 1.0), c="#2f343f", rug=0.4, metal=0.5)
    # premier rang de maisons, face à la mer (la place du milieu est la maison du héros)
    mods = [_modele(col, f"ville{v}", lambda b_, v=v: _maison_pleine(b_, v, allume, 1 + (v % 2 == 1))) for v in range(6)]
    for i in range(-6, 7):
        if i:
            _instance(col, mods[(i * 5 + 1) % 6], T(i * 15.2, 0, 13.2) @ R(0, math.pi, 0))
            if arbres and abs(i) < 5:
                B.arbre(b, (i * 15.2 - math.copysign(7.6, i), 0, 8.2), 30 + i)
    # colline : deux autres rangs
    for k, (z, y) in enumerate(((31, 7), (47, 15))):
        b.bloc((330, y + 4, 40), (0, y - (y + 4) / 2, z + 12), "#7fae62" if heure == "matin" else "#5f7f6a" if heure == "soir" else "#33505a", r=0.8, rug=0.95)
        for i in range(-8, 9):
            _instance(col, mods[(i * 7 + k * 3) % 6], T(i * 15 + k * 7, y, z) @ R(0, math.pi + 0.1 * (random(f"vl{k}{i}") - 0.5), 0))
    for i in range(-5, 6):
        x = i * 14
        if i:
            B.lampadaire(b, (x + (2 if i > 0 else -2), 0, 2.6), allume, -1 if i > 0 else 1, col if abs(i) < 3 else None)
    for x in (-23, 22):
        B.banc(b, (x, 0, 7.4), math.pi)
    # caisses, casiers, filets
    for x, z, t in ((-10.6, 2.4, 1.3), (-11.9, 2.7, 1.1), (-11.2, 2.5, 0.9), (30, 2.2, 1.3)):
        y = 1.3 if t == 0.9 else 0
        b.bloc((t, t, t), (x, y + t / 2, z), "#b98552", r=0.06, rot=(0, x, 0))
        for q in (0.2, 0.8):
            b.bloc((t + 0.06, t * 0.12, t + 0.06), (x, y + t * q, z), "#8a5f3b", r=0.03, rot=(0, x, 0))


def _maison_heros(d, volets_init):
    """Maison creuse du héros (façade vers la mer) + perron ; renvoie les deux volets (objets articulés)."""
    b = d.b
    pose = T(0, 0, 10.5) @ R(0, math.pi, 0)
    with b.groupe((0, 0.02, 10.5), (0, math.pi, 0)):
        _maison_creuse(b, "#e8ddc8", "#5b6470", "#a9bccb", "#a87547")
        _croisillons(b)
        _meubles_heros(b)
        with b.groupe((-2.6, 0, D / 2)):
            _porte(b, "#2f5f9e")
        _applique(b, (-0.55, 5.6, D / 2 + 0.05), d.heure != "matin")
        n = 7
        for i in range(n):      # perron : planches jusqu'au bord du quai
            l = (10.3 - D / 2) / n
            b.bloc((10.6, 0.26, l - 0.05), (0, 0.06, D / 2 + (i + 0.5) * l), BOIS[(i + 2) % 4], r=0.05, rug=0.85)
        b.maille(geo.cylindre(0.34, 0.26, 0.55, 16), (5.0, 0.45, D / 2 + 0.7), c="#c8643c", rug=0.8)
        b.bloc((0.8, 0.8, 0.7), (5.0, 1.05, D / 2 + 0.7), "#6fa85a", r=0.25)
    fx, fy, fw, fh = FEN
    vs = []
    for s in (-1, 1):
        lot = geo.Lot(f"volet{s}")
        bv = B.Briques(lot)
        _volet(bv, (-s * (fw / 4 + 0.02), 0, 0.06), (fw / 2 + 0.03, fh + 0.2), "#2f5f9e")
        bv.maille(geo.cylindre(0.05, 0.05, 0.5, 8), (-s * (fw / 2 - 0.25), 0, 0.2), c="#2c3038", rug=0.4, metal=0.5)
        vs.append((s, lot.objet(d.col), pose @ T(fx + s * (fw / 2 + 0.05), fy, D / 2 + 0.16)))
    return vs


def _ciel(scene, h):
    """Ciel réel (selon la hauteur du regard, pas de l'écran) : la mer se fond dans l'horizon. Vu aussi par les reflets."""
    B.ciel(scene, h["ciel"][-1][1], h["ciel"][0][1], sol_hemi=h["sol_hemi"], ciel_hemi=h["ciel_hemi"], force_hemi=h["hemi"])
    nt = scene.world.node_tree
    fond = nt.nodes["fond_vu"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    cr = nt.nodes.new("ShaderNodeValToRGB")
    e = cr.color_ramp.elements
    while len(e) < len(h["ciel"]):
        e.new(0.5)
    for q, (u, c) in zip(e, h["ciel"]):
        q.position, q.color = u, (*geo.lineaire(c), 1)
    for q, (u, c) in zip(e, h["ciel"]):    # les positions peuvent se réordonner
        q.position, q.color = u, (*geo.lineaire(c), 1)
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], cr.inputs[0])
    nt.links.new(cr.outputs[0], fond.inputs["Color"])
    # caméra OU reflet
    lp = next(n for n in nt.nodes if n.type == "LIGHT_PATH")
    mix = next(n for n in nt.nodes if n.type == "MIX_SHADER")
    mx = nt.nodes.new("ShaderNodeMath")
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
    nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1])
    nt.links.new(mx.outputs[0], mix.inputs["Fac"])


def _tenue_mere(i):
    """Une mère du fond : cheveux gris ou bruns, chignon ou longs."""
    t = dict(decors.figurant(900 + i))
    t.update(coiffure=["chignon", "longue", "chignon", "boucles"][i % 4], cheveux=choisir(["#b9b4ae", "#8f8a86", "#6b4a35", "#d9d4cc", "#4a2f1d"], f"mc{i}"),
             typeHaut="chemise", accessoires=["lunettes"] if i % 3 == 0 else [])
    return t


def ocean(scene, collection, heure="soir", iles=46, ecart=24, vide=None, avance=0, rament=False, meres=0, maisons=(), barque=None, volets=0,
          chambre=0.6, brume=1.0, brume_haut=None, vue=None, habitants=0, lampe=None, lueurs=None, sillage=0, arbres=True, traits=NB_TRAITS, humeur=None, porte=0, **_):
    nuit = heure == "nuit"
    h = HEURES[heure]
    d = decors.Decor(scene, collection, nuit)
    d.duree, d.heure, d.portee = 90, heure, 900
    npres, nloin, nhaut, nbas = h["nappe"]
    if vue:
        k = vue / h["loin"]
        npres, nloin = npres * k, nloin * k
    base_nappe = dict(pres=npres, loin=nloin, haut=brume_haut if brume_haut is not None else nhaut, bas=nbas, force=0.97 * brume, relief=11)
    pres, loin = h["pres"] * (vue / h["loin"] if vue else 1), vue or h["loin"]
    geo.regler_brouillard(h["brume"], pres, loin, nappe=base_nappe)
    _ciel(scene, h)
    B.soleil(collection, *h["soleil"], 3.0)
    for q in ([lampe] if lampe and not isinstance(lampe[0], (list, tuple)) else lampe or []):
        B.point(collection, tuple(q[:3]), q[3], q[4] if len(q) > 4 else "#ffd9a8", rayon=0.8)
    b = d.b
    mer = Mer(collection, h["eau"])
    _quai(d, heure, nuit, arbres)
    vs = _maison_heros(d, volets)
    lampe_ch = B.point(collection, (1.6, 5.6, 11.5), 1, "#ffd9a8", rayon=0.4)

    mat_halo = _matiere_halo()
    halos = []        # (objet, fonction(frame) -> (position, force, rayon))

    def halo(place):
        me = bpy.data.meshes.new("halo")
        me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
        me.materials.append(mat_halo)
        ob = bpy.data.objects.new("halo", me)
        collection.objects.link(ob)
        ob.visible_shadow = ob.visible_diffuse = False
        halos.append((ob, place))

    # --- maisons-îles
    besoin = {m.get("modele", 0) for m in maisons} | set(range(6))
    mods = {v: _modele(collection, f"ile{v}", lambda b_, v=v: _ile(b_, v, heure != "matin")) for v in besoin if v != "maman"}
    if "maman" in besoin:
        mods["maman"] = _modele(collection, "ile-maman", lambda b_: _ile_maman(b_, traits))
    rame_simple = _modele(collection, "rame", lambda b_: _modele_rame(b_, False, 11.5))
    rame_usee = _modele(collection, "rame-usee", lambda b_: _modele_rame(b_, True, 11.5))

    nommees = []
    for i, m in enumerate(maisons):
        nommees.append({"lacet": 0, "lampe": 1, "rames": None, "modele": 0, **m, "graine": 40 + i})
    zones = [vide] if vide and not isinstance(vide[0], (list, tuple)) else list(vide or [])
    fond = []
    k = 0
    while len(fond) < iles and k < 9000:
        u = random(f"ip{k}")
        z = -23 - 285 * u ** 1.1
        x = (random(f"ix{k}") - 0.5) * (40 - z * 1.0)
        k += 1
        if any(z0 < z < z1 and x0 < x < x1 for x0, x1, z0, z1 in zones):
            continue
        if any((x - q["pos"][0]) ** 2 + ((z - q["pos"][1]) * 0.9) ** 2 < ecart ** 2 for q in fond):
            continue
        if any((x - _val(q["pos"][0], 0)) ** 2 + (z - _val(q["pos"][1], 0)) ** 2 < 22 ** 2 for q in nommees):
            continue
        fond.append({"nom": f"_{len(fond)}", "modele": int(random(f"im{k}") * 6), "pos": [x, z], "lacet": (random(f"il{k}") - 0.5) * 40, "lampe": 1,
                     "rames": "rame" if rament else None, "graine": len(fond), "fond": True})
    fond.sort(key=lambda q: -q["pos"][1])

    def repere(m, frame):
        t = frame / 30
        v = lambda q: _val(q, t, d.duree)
        x, z = v(m["pos"][0]), v(m["pos"][1]) + (v(avance) if m.get("fond") else 0)
        g = m["graine"]
        # elle flotte : monte avec la houle et tangue un peu ; presque immobile quand elle touche le quai
        amp = 0.35 if z > -PERRON - 0.6 else 1.0
        dy = 0.55 * amp * float(houle(x, z, t))
        return (T(x, dy, z) @ R(0.010 * amp * math.sin(t * 0.8 + g), math.radians(v(m["lacet"])), 0.012 * amp * math.sin(t * 0.63 + g * 2)))

    lampes_murales = []
    for m in nommees + fond:
        m["ob"] = bpy.data.objects.new(m["nom"], mods[m["modele"]].data)
        collection.objects.link(m["ob"])
        m["rames_ob"] = []
        if m["rames"]:
            for s in (-1, 1):
                o = bpy.data.objects.new("rame", (rame_usee if m["modele"] == "maman" else rame_simple).data)
                collection.objects.link(o)
                m["rames_ob"].append((s, o))
        if m["modele"] == "maman":
            lot = geo.Lot("porte-maman")
            bp = B.Briques(lot)
            with bp.groupe((1.4, 0, 0)):
                _porte(bp, "#f0e2c4")
            m["porte_ob"] = lot.objet(collection)
            m["lampe_ob"] = B.point(collection, (0, 0, 0), 1, "#ffc98a", rayon=0.5)
            lot = geo.Lot("lanterne-maman")
            _applique(B.Briques(lot), (-0.55, 5.6, D / 2 + 0.05), True)
            lot2 = geo.Lot("lanterne-maman-eteinte")
            _applique(B.Briques(lot2), (-0.55, 5.6, D / 2 + 0.05), False)
            m["lanternes"] = (lot.objet(collection), lot2.objet(collection))

        def place(frame, m=m):
            p = (repere(m, frame) @ Vector((-0.55, 5.65, D / 2 + 0.9, 1))).to_3d()
            loin_ = max(0.0, -p.z)
            return p, _val(m["lampe"], frame / 30, d.duree) * h["halo"] * (0.8 if loin_ < 60 else 0.95), 2.9 + min(5.0, loin_ * 0.03)
        halo(place)
        if m["modele"] != "maman" and not m.get("fond") and heure != "matin" and m.get("lumiere", True):   # lumière réelle sur les perrons nommés
            lp = B.point(collection, (0, 0, 0), 9, "#ffc98a", rayon=0.3)
            lampes_murales.append((lp, m))

    # --- des centaines d'autres, trop loin pour voir autre chose que leur lampe
    for i in range(lueurs if lueurs is not None else 140 if heure == "soir" and iles else 0):
        z = -120 - 420 * random(f"lz{i}") ** 0.8
        x = (random(f"lx{i}") - 0.5) * (70 - z * 0.95)
        y = 3.0 + random(f"ly{i}") * 3
        halo(lambda frame, x=x, y=y, z=z, i=i: (Vector((x, y + 0.3 * math.sin(frame * 0.03 + i), z + _val(avance, frame / 30, d.duree))),
                                               0.85 + 0.15 * math.sin(frame * 0.11 + i * 2), 1.6 - z * 0.0065))

    if sillage:
        for m in nommees + fond:
            if _val(m["pos"][1], 0) > -130:
                m["sillage"] = Sillage(collection, 24, sillage)

    # --- mères visibles
    gens = []
    for i, m in enumerate(fond[:meres]):
        gens.append((Personnage(f"mere{i}", _tenue_mere(i), collection, n_visage=256), m, i))

    # --- barque
    b_ob = b_rames = b_lum = None
    if barque:
        lot = geo.Lot("barque")
        _barque(B.Briques(lot))
        b_ob = lot.objet(collection)
        lot = geo.Lot("verre-lanterne")
        lot.ajouter(geo.bloc_arrondi((0.5, 0.74, 0.5), 0.12, 3), T(*LANTERNE), geo.matiere("#ffe2a0", 0.5, 0, "#ffc46b", 1.3))
        verre = lot.objet(collection)
        verre.parent = b_ob
        verre.visible_shadow = False
        b_mod = _modele(collection, "rame-barque", lambda b_: _modele_rame(b_, False, 7.2))
        b_rames = []
        for s in (-1, 1):
            o = bpy.data.objects.new("rame-b", b_mod.data)
            collection.objects.link(o)
            b_rames.append((s, o))
        b_lum = B.point(collection, (0, 0, 0), 1, "#ffc27a", rayon=0.35)

    def repere_barque(frame):
        t = frame / 30
        v = lambda q: _val(q, t, d.duree)
        x, z = v(barque["pos"][0]), v(barque["pos"][1])
        e = 0.9
        dy = float(houle(x, z, t))
        rx = math.atan2(float(houle(x, z + 3, t) - houle(x, z - 3, t)), 6) * 0.6
        rz = math.atan2(float(houle(x + 2, z, t) - houle(x - 2, z, t)), 4) * 0.6
        return T(x, MER + 0.1 + dy * e, z) @ R(-rx, math.radians(v(barque.get("lacet", 0))), rz)

    if barque:
        halo(lambda frame: ((repere_barque(frame) @ Vector((*LANTERNE, 1))).to_3d(), 0.6 * _val(barque.get("lanterne", 1), frame / 30, d.duree), 2.3))

    # --- amarres
    cordes = []
    for m in nommees:
        if m.get("amarre"):
            cu = bpy.data.curves.new("amarre", "CURVE")
            cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 0.13, 3
            sp = cu.splines.new("POLY")
            sp.points.add(24)
            cu.materials.append(geo.matiere("#d8bd8c", 0.95))
            ob = bpy.data.objects.new("amarre", cu)
            collection.objects.link(ob)
            cordes.append((m, sp, cu))

    # --- habitants du quai
    for i in range(habitants):
        x = (i - habitants / 2) * 4.6 + (random(f"qh{i}") - 0.5) * 2.5
        if abs(x) < 6:
            x = math.copysign(7 + random(f"qh2{i}") * 3, x or 1)
        d.gens.append({"tenue": decors.figurant(760 + i), "pos": (x, 0, 2.2 + random(f"qi{i}") * 3), "rot": math.pi + (random(f"qr{i}") - 0.5) * 0.8,
                       "expr": humeur or choisir(["triste", "neutre", "neutre"], f"qe{i}"), "anim": "salut" if random(f"qa{i}") > 0.7 else "idle", "graine": i})
    decors.ecarter(d.gens, 1.9)

    par_nom = {m["nom"]: m for m in nommees + fond}

    def monde(nom, frame, pos):
        m = repere_barque(frame) if nom == "barque" else repere(par_nom[nom], frame)
        return tuple((m @ T(*pos)).translation), math.atan2(m[0][2], m[0][0])
    d.monde = monde
    base = d.poser

    def poser(frame):
        t = frame / 30
        v = lambda q: _val(q, t, d.duree)
        base(frame)
        geo.regler_brouillard(h["brume"], pres, loin, nappe={**base_nappe, "derive": (t * 0.02, t * 0.008)})
        mer.poser(t)
        for s, ob, m in vs:
            ob.matrix_world = geo.vers_blender(m @ R(0, s * v(volets) * 2.75, 0))
        lampe_ch.data.energy = 4 * math.pi * 14 * v(chambre)
        for m in nommees + fond:
            r = repere(m, frame)
            m["ob"].matrix_world = geo.vers_blender(r)
            if "sillage" in m:
                m["sillage"].poser(v(m["pos"][0]), v(m["pos"][1]) + (v(avance) if m.get("fond") else 0), math.radians(v(m["lacet"])), t)
            for s, o in m["rames_ob"]:
                if m["rames"] == "rame":
                    q = _coup_de_rame(frame + (m["graine"] * 17 if m.get("fond") else 0), s, RAMEUSE, TOLETS)
                else:   # posées sur le perron, poignées appuyées sur le tabouret, pales au ras de l'eau
                    q = _axe((s * 0.5, 1.05, RAMEUSE[2] - 0.35), (s * TOLETS[0], TOLETS[1], TOLETS[2]))
                o.matrix_world = geo.vers_blender(r @ q)
            if "porte_ob" in m:
                m["porte_ob"].matrix_world = geo.vers_blender(r @ T(-4.0, 0, D / 2) @ R(0, v(porte) * 1.7, 0))
                a = v(m["lampe"])
                m["lampe_ob"].data.energy = 4 * math.pi * 16 * a
                m["lampe_ob"].location = (geo.CONV @ (r @ Vector((0.2, 5.6, 0.4, 1)))).to_3d()
                for o, vu in zip(m["lanternes"], (a > 0.3, a <= 0.3)):
                    o.matrix_world = geo.vers_blender(r)
                    o.hide_render = not vu
        for lp, m in lampes_murales:
            lp.location = (geo.CONV @ (repere(m, frame) @ Vector((-0.55, 5.2, D / 2 + 2.0, 1)))).to_3d()
            lp.data.energy = 4 * math.pi * 9 * v(m["lampe"])
        for p, m, i in gens:
            g = m["graine"] * 17
            if rament:
                pos, lac = monde(m["nom"], frame, RAMEUSE)
                p.poser(frame + g, pos, lac, "rame", "determine" if i % 3 else "content", graine=i, graine_pose=0)
            else:
                pos, lac = monde(m["nom"], frame, (1.6, 0.03, 7.2))
                p.poser(frame, pos, lac, "salut" if i % 3 == 1 else "idle", "triste" if i % 2 else "neutre", graine=i)
        if barque:
            r = repere_barque(frame)
            b_ob.matrix_world = geo.vers_blender(r)
            for s, o in b_rames:
                if barque.get("rame", True):
                    q = _coup_de_rame(frame, s, ASSIS, TOLETS_B)
                else:
                    q = _axe((s * 0.6, 1.6, 2.0), (s * TOLETS_B[0], TOLETS_B[1], TOLETS_B[2]))
                o.matrix_world = geo.vers_blender(r @ q)
            b_lum.location = (geo.CONV @ (r @ Vector((*LANTERNE, 1)))).to_3d()
            b_lum.data.energy = 4 * math.pi * 11 * v(barque.get("lanterne", 1))
        for m, sp, cu in cordes:
            a = Vector((m["amarre"][0], 0.75, m["amarre"][1]))
            q = (repere(m, frame) @ Vector((-4.9 if m["amarre"][0] < _val(m["pos"][0], t, d.duree) else 4.9, 1.2, PERRON - 0.35, 1))).to_3d()
            creux = max(0.25, 2.2 - 0.03 * (a - q).length)
            for i, pt in enumerate(sp.points):
                k = i / (len(sp.points) - 1)
                w = a.lerp(q, k)
                w.y -= creux * 4 * k * (1 - k)
                pt.co = (w.x, -w.z, w.y, 1)
            cu.update_tag()
        cam = scene.camera
        rot = cam.rotation_euler.to_matrix().to_4x4() if cam else Matrix.Identity(4)
        for ob, place in halos:
            p, f, ray = place(frame)
            ob.hide_render = f <= 0.01
            ob["force"] = float(f)
            ob.matrix_world = Matrix.Translation((geo.CONV @ Vector((*p, 1))).to_3d()) @ rot @ Matrix.Scale(ray, 4)
            ob.update_tag()
    d.poser = poser
    return d
