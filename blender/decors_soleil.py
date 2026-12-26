"""
Décor « soleil » (vidéo « une dispute bloque le soleil ») : une place en haut d'une ville en pente, face à la mer et à un soleil géant.
`soleil` = la ville ; `soleil-enface` = la ville de l'autre côté de la Terre (murs blancs, toits bleus, palmiers) ; `cave` = la cave du maire.

Repère : la place est à y = 0, x de -17 à 17, z de -20 (balustrade, côté soleil) à 27 (mairie). La ville descend vers -z, la mer est au bout.
Le soleil est vers -z, décalé de AZ degrés vers la gauche ; les ombres partent donc vers +z et un peu vers la droite.
Horloge de la place : pied en HORLOGE ; son ombre (un grand O) s'arrête au point BOUT ; ligne de craie juste après.
Maison du HÉROS : à droite, z = 0 ; balcon : place du personnage BALCON, rotationY 270. Porte de la cave : devant la mairie, sortie en CAVE, rotationY 180.

Réglages (`reglagesDecor`) ; * = valeur fixe, [départ, vitesse/s] ou {"de", "a", "u", "mode"} (voir decors_horloge._val) :
  haut    : * 1 = soleil bloqué (défaut) ; 0 = couché, nuit étoilée ; entre les deux il descend (ciel, ombres et lampes suivent)
  craie   : True = ligne de craie + 11 bâtons (un par jour) ; False avant le plan 8
  foules  : [{"centre": [x, z], "n", "rayon", "vers": [x, z] (ce qu'ils regardent), "pyjama": bool, "anim", "expr" (ou liste), "lampe": bool}]
  draps   : True = couvertures accrochées aux fenêtres pour dormir (défaut)         lampe : [x, y, z, intensité, couleur] ou liste
  sans_arbre : n° d'un arbre de la place à retirer (1 = devant le balcon du héros, gêne le plan 21)
Cave : `porte` : * 0 (fermée, un trait de lumière) à 1 (ouverte)
"""
import math

import numpy as np
import bpy
from mathutils import Matrix, Vector

import geo
from geo import T, R
from hasard import random
import briques as B
from briques import choisir
import decors
import decors_ocean as O
from decors_horloge import _val
from decors_falaises import _pignon, _modele, _instance

AZ = math.radians(14)
RAYON = math.radians(11)               # rayon apparent du soleil
VU_HAUT, VU_BAS = 13.0, -12.5          # hauteur du centre du disque (degrés) : bloqué, couché
HORLOGE = (-5.0, -17.0)
H_CADRAN, R_CADRAN = 5.35, 1.3
BALCON = (15.6, 6.5, 0.0)
CAVE = (-8.5, 24.0)
PROF, ETAGES = 17.0, 8                # terrasses : profondeur, nombre
MARCHES = [0.0, 8.0] + [2.6] * (ETAGES - 1)          # hauteur de chaque marche (la 1re est haute : ses toits ne font pas d'ombre sur la place)
MER = -sum(MARCHES) - 2.0
LOIN = 3000


def elevation(haut):
    """Hauteur du soleil (degrés) pour la lumière : un peu plus haute que le disque, jamais sous 2,5."""
    return max(2.5, VU_BAS + (VU_HAUT - VU_BAS) * haut + 2.0)


def bout_ombre(haut=1.0, r=R_CADRAN, a=0.0):
    """Point du bord de l'ombre du cadran (x, z) ; a = 0 : le bout, ± pi/2 : les côtés."""
    k = 1 / math.tan(math.radians(elevation(haut)))
    l = (H_CADRAN + r * math.cos(a)) * k
    w = r * math.sin(a)
    return HORLOGE[0] + l * math.sin(AZ) + w * math.cos(AZ), HORLOGE[1] + l * math.cos(AZ) - w * math.sin(AZ)


BOUT = bout_ombre()

JOUR = dict(ciel=[(0.0, "#ffdc94"), (0.10, "#ffcd8c"), (0.25, "#f8bd9c"), (0.44, "#93bfea"), (0.85, "#3f8bd8")], brume="#ffdf96",
            sol="#c39a72", dessus="#e6e6ff", hemi=1.2, eau="#3f8fae")
NUIT = dict(ciel=[(0.0, "#46609c"), (0.12, "#354f8d"), (0.30, "#26397a"), (0.55, "#182660"), (0.95, "#0e1745")], brume="#3a5290",
            sol="#333c62", dessus="#8ea2e0", hemi=0.95, eau="#1c3c70")
PALETTES = {
    False: (O.PEINTURES, O.PORTES, O.TOITS),
    True: (["#f6f2ea", "#fbf7f0", "#efe9df", "#f8f1e4", "#f2f2f0", "#f7efe6"], ["#2f6fb5", "#d8903a", "#2f8f8a", "#2f6fb5", "#b5473c", "#2f8f8a"],
           ["#3c78b8", "#2f5f9e", "#4a8cc4", "#35699f", "#3f86a8", "#2d5a94"]),
}


def _mel(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(geo.lineaire(a), geo.lineaire(b))) + (1,)


def _doux(a, b, x):
    k = max(0.0, min(1.0, (x - a) / (b - a)))
    return k * k * (3 - 2 * k)


# =====================================================================================
# ciel, soleil, étoiles
# =====================================================================================
class Ciel:
    def __init__(self, scene, col):
        w = bpy.data.worlds.new("ciel-soleil")
        scene.world = w
        w.use_nodes = True
        nt = w.node_tree
        n, l = nt.nodes, nt.links
        tc = n.new("ShaderNodeTexCoord")
        sep = n.new("ShaderNodeSeparateXYZ")
        l.new(tc.outputs["Generated"], sep.inputs[0])

        def rampe(c):
            cr = n.new("ShaderNodeValToRGB")
            e = cr.color_ramp.elements
            while len(e) < len(c):
                e.new(0.5)
            for _ in range(2):
                for q, (u, h) in zip(e, c):
                    q.position, q.color = u, (*geo.lineaire(h), 1)
            l.new(sep.outputs["Z"], cr.inputs[0])
            return cr
        rj, rn = rampe(JOUR["ciel"]), rampe(NUIT["ciel"])
        self.mix = n.new("ShaderNodeMix")
        self.mix.data_type = "RGBA"
        l.new(rj.outputs[0], self.mix.inputs["A"])
        l.new(rn.outputs[0], self.mix.inputs["B"])
        # lueur autour du soleil
        self.dir = n.new("ShaderNodeVectorMath")
        self.dir.operation = "DOT_PRODUCT"
        l.new(tc.outputs["Generated"], self.dir.inputs[0])
        pw = n.new("ShaderNodeMath")
        pw.operation = "POWER"
        pw.inputs[1].default_value = 20
        mx = n.new("ShaderNodeMath")
        mx.operation = "MAXIMUM"
        mx.inputs[1].default_value = 0
        l.new(self.dir.outputs["Value"], mx.inputs[0])
        l.new(mx.outputs[0], pw.inputs[0])
        self.lueur = n.new("ShaderNodeMath")
        self.lueur.operation = "MULTIPLY"
        l.new(pw.outputs[0], self.lueur.inputs[0])
        self.chaud = n.new("ShaderNodeMix")
        self.chaud.data_type = "RGBA"
        l.new(self.lueur.outputs[0], self.chaud.inputs["Factor"])
        l.new(self.mix.outputs["Result"], self.chaud.inputs["A"])
        self.chaud.inputs["B"].default_value = (*geo.lineaire("#ffdf8e"), 1)
        vu = n.new("ShaderNodeBackground")
        vu.name = "fond_vu"
        l.new(self.chaud.outputs["Result"], vu.inputs["Color"])
        # lumière du ciel
        k = n.new("ShaderNodeMapRange")
        k.inputs["From Min"].default_value = -1
        l.new(sep.outputs["Z"], k.inputs["Value"])
        self.hemi = n.new("ShaderNodeMix")
        self.hemi.data_type = "RGBA"
        l.new(k.outputs["Result"], self.hemi.inputs["Factor"])
        self.bg = n["Background"]
        l.new(self.hemi.outputs["Result"], self.bg.inputs["Color"])
        lp = n.new("ShaderNodeLightPath")
        ou = n.new("ShaderNodeMath")
        ou.operation = "MAXIMUM"
        l.new(lp.outputs["Is Camera Ray"], ou.inputs[0])
        l.new(lp.outputs["Is Glossy Ray"], ou.inputs[1])
        ms = n.new("ShaderNodeMixShader")
        l.new(ou.outputs[0], ms.inputs["Fac"])
        l.new(self.bg.outputs[0], ms.inputs[1])
        l.new(vu.outputs[0], ms.inputs[2])
        l.new(ms.outputs[0], n["World Output"].inputs["Surface"])
        self.w = w

        self.lampe = B.soleil(col, (0, 1, -1), 3.0, "#ffd79a", 0.7)
        self.lune = B.soleil(col, (-10, 16, 9), 1.0, "#b4c6ff", 3.0)
        self.disque = self._disque(col)
        self.etoiles = self._etoiles(col)

    @staticmethod
    def _emission(nom, couleur, force):
        m = bpy.data.materials.new(nom)
        m.use_nodes = True
        nt = m.node_tree
        n, l = nt.nodes, nt.links
        n.remove(n["Principled BSDF"])
        em = n.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*geo.lineaire(couleur), 1)
        em.inputs["Strength"].default_value = force
        at = n.new("ShaderNodeAttribute")
        at.attribute_type, at.attribute_name = "OBJECT", "force"
        tr = n.new("ShaderNodeBsdfTransparent")
        mix = n.new("ShaderNodeMixShader")
        l.new(at.outputs["Fac"], mix.inputs["Fac"])
        l.new(tr.outputs[0], mix.inputs[1])
        l.new(em.outputs[0], mix.inputs[2])
        l.new(mix.outputs[0], n["Material Output"].inputs["Surface"])
        return m, em

    def _poser_objet(self, col, nom, V, F, mats, idx=None):
        me = bpy.data.meshes.new(nom)
        me.from_pydata(V, [], F)
        for m in mats:
            me.materials.append(m)
        if idx:
            me.polygons.foreach_set("material_index", idx)
        ob = bpy.data.objects.new(nom, me)
        col.objects.link(ob)
        ob.visible_shadow = ob.visible_diffuse = False
        ob["force"] = 1.0
        return ob

    def _disque(self, col):
        """Disque du soleil, plus clair au centre (trois anneaux), face à la caméra ; rayon 1."""
        n = 96
        mats, V, F, idx = [], [(0, 0, 0)], [], []
        self.em_soleil = []
        for i, (r, c, f) in enumerate(((0.80, "#fff6cf", 1.25), (0.93, "#ffeeb0", 1.15), (1.0, "#ffdf86", 1.08))):
            m, em = self._emission(f"soleil{i}", c, f)
            self.em_soleil.append((em, c))
            mats.append(m)
            base = len(V)
            V += [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), 0) for k in range(n)]
            for k in range(n):
                k2 = (k + 1) % n
                F.append((0, base + k, base + k2) if i == 0 else (base - n + k, base + k, base + k2, base - n + k2))
                idx.append(i)
        return self._poser_objet(col, "disque-soleil", V, F, mats, idx)

    def _etoiles(self, col):
        V, F, idx = [], [], []
        for i in range(950):
            az, el = random(f"ea{i}") * 2 * math.pi, math.asin(0.05 + 0.93 * random(f"ee{i}"))
            d = Vector((math.cos(el) * math.sin(az), math.cos(el) * math.cos(az), math.sin(el)))
            u = d.cross(Vector((0, 0, 1))).normalized()
            v = d.cross(u)
            t = 0.0013 + 0.0032 * random(f"et{i}") ** 3
            b = len(V)
            V += [tuple(d + (u * a + v * c) * t) for a, c in ((-1, 0), (0, -1), (1, 0), (0, 1))]
            F.append((b, b + 1, b + 2, b + 3))
            idx.append(int(random(f"ec{i}") * 3))
        mats = [self._emission(f"etoile{i}", c, f)[0] for i, (c, f) in enumerate((("#ffffff", 1.2), ("#dfe8ff", 0.9), ("#fff0cf", 1.0)))]
        return self._poser_objet(col, "etoiles", V, F, mats, idx)

    def poser(self, haut, cam):
        nuit = 1 - _doux(0.08, 0.50, haut)
        soir = 1 - _doux(0.45, 0.95, haut)          # le disque et la lumière rougissent en descendant
        vu = math.radians(VU_BAS + (VU_HAUT - VU_BAS) * haut)
        d = Vector((-math.sin(AZ) * math.cos(vu), math.cos(AZ) * math.cos(vu), math.sin(vu)))   # repère Blender (y = -z)
        self.mix.inputs["Factor"].default_value = nuit
        self.dir.inputs[1].default_value = d
        self.lueur.inputs[1].default_value = 0.85 * (1 - nuit)
        self.chaud.inputs["B"].default_value = _mel("#ffe39a", "#ff9a55", soir)
        self.hemi.inputs["A"].default_value = _mel(JOUR["sol"], NUIT["sol"], nuit)
        self.hemi.inputs["B"].default_value = _mel(JOUR["dessus"], NUIT["dessus"], nuit)
        self.bg.inputs["Strength"].default_value = (JOUR["hemi"] + (NUIT["hemi"] - JOUR["hemi"]) * nuit) / math.pi
        el = math.radians(elevation(haut))
        vers = Vector((-math.sin(AZ) * math.cos(el), math.cos(AZ) * math.cos(el), math.sin(el)))
        self.lampe.rotation_euler = (-vers).to_track_quat("-Z", "Y").to_euler()
        self.lampe.data.energy = 4.6 * _doux(0.10, 0.62, haut)
        self.lampe.data.color = _mel("#ffd9a0", "#ff9a5c", soir)[:3]
        self.lampe.hide_render = self.lampe.data.energy < 0.01
        self.lune.data.energy = 1.15 * nuit
        self.lune.hide_render = nuit < 0.02
        for em, c in self.em_soleil:
            em.inputs["Color"].default_value = _mel(c, ("#ffa63a", "#ff8a30", "#ff6f26")[self.em_soleil.index((em, c))], soir * 0.9)
        p = cam.location if cam else Vector((0, 0, 0))
        self.disque.matrix_world = Matrix.Translation(p + d * LOIN) @ (-d).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(LOIN * math.tan(RAYON), 4)
        self.disque.hide_render = vu < -RAYON
        self.etoiles.matrix_world = Matrix.Translation(p) @ Matrix.Scale(LOIN * 0.97, 4)
        self.etoiles["force"] = float(nuit ** 2)
        self.etoiles.hide_render = nuit < 0.03
        self.etoiles.update_tag()
        return nuit


# =====================================================================================
# ville
# =====================================================================================
def _maison(enface, v, etages, allumee=True):
    def dessin(b):
        garde = O.PEINTURES, O.PORTES, O.TOITS
        O.PEINTURES, O.PORTES, O.TOITS = PALETTES[enface]
        try:
            O._maison_pleine(b, v, allumee, etages)
        finally:
            O.PEINTURES, O.PORTES, O.TOITS = garde
    return dessin


def _drap(b, p, c, c2, ry=0.0):
    """Couverture clouée devant une fenêtre pour faire le noir."""
    with b.groupe(p, (0, ry, 0)):
        b.bloc((3.5, 3.5, 0.14), (0, 0, 0), c, r=0.06, rug=0.98, rot=(0, 0, 0.03))
        for i in range(3):
            b.bloc((3.52, 0.34, 0.16), (0, -1.1 + i * 1.1, 0.01), c2, r=0.05, rug=0.98, rot=(0, 0, 0.03))
        for s in (-1, 1):
            b.maille(geo.sphere(0.1, 10, 8), (s * 1.6, 1.6 + s * 0.04, 0.12), c="#3a3f48", rug=0.4, metal=0.5)


def _horloge(b):
    fonte = "#2f3947"
    with b.groupe((HORLOGE[0], 0, HORLOGE[1]), (0, AZ, 0)):
        b.maille(geo.cylindre(0.8, 1.0, 0.5, 24), (0, 0.25, 0), c=fonte, rug=0.45, metal=0.3)
        b.maille(geo.cylindre(0.2, 0.3, H_CADRAN - R_CADRAN - 0.3, 16), (0, (H_CADRAN - R_CADRAN + 0.6) / 2, 0), c=fonte, rug=0.45, metal=0.3)
        b.maille(geo.cylindre(R_CADRAN, R_CADRAN, 0.5, 48), (0, H_CADRAN, 0), (math.pi / 2, 0, 0), c=fonte, rug=0.45, metal=0.3)
        for s in (-1, 1):
            with b.groupe((0, H_CADRAN, s * 0.27), (0, 0 if s > 0 else math.pi, 0)):
                b.maille(geo.disque(R_CADRAN - 0.16, 48), c="#fffaf0", rug=0.6)
                for i in range(12):
                    a = i * math.pi / 6
                    b.bloc((0.07, 0.24 if i % 3 == 0 else 0.13, 0.03), (0.95 * math.sin(a), 0.95 * math.cos(a), 0.02), "#2b2f38", r=0.01, rot=(0, 0, -a))
                for a, l, e in ((-1.65, 0.5, 0.11), (-0.35, 0.78, 0.07)):      # 3 h 10... du matin
                    b.bloc((e, l, 0.03), (math.sin(-a) * l / 2, math.cos(a) * l / 2, 0.04), "#c8392f", r=0.01, rot=(0, 0, a))


def _craie(b):
    """Ligne de craie au bord de l'ombre + onze bâtons."""
    mat = geo.matiere("#ffffff", 1.0, 0.0, "#ffffff", 0.25)
    pts = [bout_ombre(1.0, R_CADRAN + 0.075, a) for a in np.linspace(-1.35, 1.35, 46)]
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        dx, dz = q[0] - p[0], q[1] - p[1]
        l = math.hypot(dx, dz)
        e = 0.17 + 0.05 * random(f"cr{i}")
        b.maille(geo.boite((l + 0.05, 0.02, e)), ((p[0] + q[0]) / 2, 0.022, (p[1] + q[1]) / 2 + 0.03 * (random(f"cz{i}") - 0.5)), (0, -math.atan2(dz, dx), 0), mat=mat, ombre=False)
    for i in range(11):      # deux paquets de cinq (quatre bâtons barrés) et un
        g, k = divmod(i, 5)
        x, z = BOUT[0] - 2.0 + g * 1.75, BOUT[1] + 1.5
        t, rot, px = ((1.75, -0.95, x + 0.52) if k == 4 else (1.05, 1.5 + 0.12 * (random(f"cb{i}") - 0.5), x + k * 0.34))
        b.maille(geo.boite((t if k == 4 else 1.05, 0.02, 0.13)), (px, 0.024, z), (0, rot if k != 4 else 0.42, 0), mat=mat, ombre=False)


def _mairie(d, enface=False):
    b = d.b
    z = 32.5
    with b.groupe((0, 0, z), (0, math.pi, 0)):
        b.bloc((25, 1.6, 10), (0, 0.8, 0), "#cfc4b2", r=0.12)
        for i in range(4):
            b.bloc((11, 0.42, 0.95), (3.0, 0.2 + i * 0.4, 8.2 - i * 0.9 + 0.0), "#ddd3c1", r=0.06)
        b.bloc((11, 1.6, 1.8), (3.0, 0.78, 5.2), "#ddd3c1", r=0.06)
        b.bloc((23, 11, 8.6), (0, 7.0, 0), "#f0e3c9", r=0.12)
        b.bloc((24, 0.7, 9.6), (0, 12.6, 0), "#fbf6ec", r=0.12)
        b.maille(_pignon(24, 9.6, 0.01), (0, 12.9, 0), c="#f0e3c9")
        for i, (l, y) in enumerate(((18, 13.6), (13, 14.9), (8, 16.2))):
            b.bloc((l, 1.4, 8.6 - i), (0, y, 0), PALETTES[enface][2][0 if i % 2 else 2 if not enface else 1], r=0.16)
        for x in (-9.5, -5.2, 5.2 - 4.4, 5.2, 9.5):
            b.maille(geo.cylindre(0.55, 0.62, 10.2, 24), (x, 6.9, 4.7), c="#fbf6ec", rug=0.8)
            b.bloc((1.5, 0.5, 1.5), (x, 12.0, 4.7), "#fbf6ec", r=0.08)
            b.bloc((1.5, 0.5, 1.5), (x, 1.85, 4.7), "#fbf6ec", r=0.08)
        b.bloc((3.6, 6.4, 0.3), (3.0, 4.8, 4.35), "#fbf6ec", r=0.08)
        for s in (-1, 1):
            b.bloc((1.45, 5.8, 0.3), (3.0 + s * 0.75, 4.5, 4.45), "#2f5f9e", r=0.06)
        for x in (-7.3, -2.2, 7.4):
            O._fenetre(b, (x, 7.6, 4.35), (2.4, 3.6), volet=None)
        # porte de la cave : basse, en bois, sous une arche de pierre (à gauche de l'escalier vu du soleil)
        with b.groupe((-CAVE[0], 0, 5.0)):
            b.bloc((4.2, 6.0, 1.2), (0, 3.0, 0.1), "#a99b8e", r=0.2)
            b.bloc((3.0, 5.2, 0.5), (0, 2.6, 0.6), "#2b2320", r=0.05)
            for i in range(4):
                b.bloc((0.68, 4.9, 0.2), (-1.06 + i * 0.71, 2.5, 0.85), O.BOIS[i], r=0.05)
            for y in (1.2, 3.9):
                b.bloc((2.9, 0.3, 0.12), (0, y, 0.98), "#3a3f48", r=0.04, rug=0.4, metal=0.5)
            b.maille(geo.sphere(0.16, 12, 8), (1.0, 2.6, 1.08), c="#d8a634", rug=0.3, metal=0.7)
        m = b.m
    B.panneau(d, "MAIRIE", (6.4, 1.3), m @ T(3.0, 10.2, 5.5), "#fbf6ec", "#2f5f9e")
    B.panneau(d, "CAVE", (2.2, 0.7), m @ T(-CAVE[0], 5.55, 5.78), "#e9dcc3", "#6b4a35")


def _balcon(b, x, z, y=6.2):
    """Balcon du héros, façade vers -x."""
    b.bloc((3.6, 0.35, 5.4), (x, y, z), "#e3d8c5", r=0.1)
    for s in (-1, 1):
        b.bloc((0.5, 1.2, 0.5), (x + 1.2, y - 0.7, z + s * 2.0), "#c9bca6", r=0.1)
    fer = "#2f3947"
    for zz in np.linspace(-2.55, 2.55, 10):
        b.bloc((0.1, 1.7, 0.1), (x - 1.65, y + 1.0, z + zz), fer, r=0.03, rug=0.4, metal=0.4)
    for s in (-1, 1):
        for xx in np.linspace(-1.2, 1.4, 5):
            b.bloc((0.1, 1.7, 0.1), (x + xx, y + 1.0, z + s * 2.55), fer, r=0.03, rug=0.4, metal=0.4)
        b.bloc((3.4, 0.16, 0.18), (x, y + 1.9, z + s * 2.55), fer, r=0.05, rug=0.4, metal=0.4)
    b.bloc((0.18, 0.16, 5.3), (x - 1.65, y + 1.9, z), fer, r=0.05, rug=0.4, metal=0.4)


def _palmier(b, p, seed):
    with b.groupe(p):
        x, a = 0.0, 0.10 * (1 if random(f"pa{seed}") > 0.5 else -1)
        for i in range(8):
            b.maille(geo.cylindre(0.3 - i * 0.012, 0.36 - i * 0.012, 1.05, 12), (x, 0.5 + i * 0.95, 0), (0, 0, -a), c="#a8845a" if i % 2 else "#97744c", rug=0.95)
            x += math.sin(a) * 0.95
        for i in range(8):
            with b.groupe((x, 8.0, 0), (0, i * math.pi / 4 + 0.3, 0)):
                for k in range(4):
                    b.bloc((0.9 - 0.13 * k, 0.12, 1.15), (0, 0.35 - 0.17 * k * k, 0.6 + k * 0.95), "#4fa35a" if i % 2 else "#3f9150", r=0.05, rot=(0.12 + 0.33 * k, 0, 0))


def _pyjama(i):
    t = dict(decors.figurant(1200 + i))
    c = choisir(["#7fa8e0", "#e79ab0", "#8fcfae", "#f0cf78", "#b8a0e0", "#f3a878"], f"pj{i}")
    t.update(typeHaut="pyjama", haut=c, bas=c, chaussures=choisir(["#f2f2f2", "#d98873", "#6d8fc4"], f"pc{i}"),
             accessoires=[f"bonnet-nuit-{geo.assombrir(c, 0.8)}"] if random(f"pb{i}") > 0.45 else [])
    return t


def soleil(scene, collection, enface=False, haut=1, craie=True, foules=(), draps=True, lampe=None, sans_arbre=None, texte=None, **_):
    d = decors.Decor(scene, collection, False)
    d.duree, d.portee = 90, 9000
    geo.regler_brouillard(JOUR["brume"], 60, 900)
    ciel = Ciel(scene, collection)
    b, col = d.b, d.col
    vitre = geo.matiere("#ffd98a", 0.2, 0.0, "#ffbe62", 1.4)      # carreaux des maisons (éteints le jour)
    for q in ([lampe] if lampe and not isinstance(lampe[0], (list, tuple)) else lampe or []):
        B.point(col, tuple(q[:3]), q[3], q[4] if len(q) > 4 else "#ffd9a8", rayon=0.8)

    # --- place
    B.sol(col, (36, 48.4), (0, 0, 3.9), B.texture_paves("#e2d3b8" if not enface else "#e9e2d2"), (8.6, 11.6))
    b.bloc((37, 30, 48.6), (0, -15.06, 3.9), "#b9a98f", r=0.2, rug=0.95)
    for s in (-1, 1):                                                  # trottoirs
        b.bloc((1.6, 0.3, 44), (s * 17.2, 0.1, 3.0), "#d6c7ad", r=0.08)
    ouverture = 3.6
    for i in range(-11, 12):                                           # balustrade côté mer, ouverte au milieu (escalier)
        x = i * 1.55
        if abs(x - 0.0) > ouverture:
            b.maille(geo.cylindre(0.24, 0.3, 1.5, 12), (x, 0.95, -19.6), c="#f3ead9", rug=0.85)
    for s in (-1, 1):
        l = 18.2 - ouverture
        b.bloc((l, 0.3, 0.9), (s * (ouverture + l / 2), 1.8, -19.6), "#fbf4e6", r=0.08)
        b.bloc((l, 0.35, 0.9), (s * (ouverture + l / 2), 0.15, -19.6), "#e6dac4", r=0.08)
        b.bloc((1.1, 2.4, 1.1), (s * ouverture, 1.2, -19.6), "#fbf4e6", r=0.1)
        b.maille(geo.sphere(0.55, 20, 14), (s * ouverture, 2.9, -19.6), c="#fbf4e6", rug=0.8)
    _horloge(b)
    if craie:
        _craie(b)
    _mairie(d, enface)

    # --- maisons autour de la place
    mods = {(v, e): _modele(col, f"sol-{v}-{e}", _maison(enface, v, e)) for v in range(6) for e in (1, 2)}
    for s in (-1, 1):
        for i, z in enumerate((-12.6, 0, 12.6, 25.2)):
            v = (i * 2 + (1 if s > 0 else 4)) % 6
            e = 2 if (s > 0 and i in (1, 3)) or (s < 0 and i in (0, 2)) else 1
            _instance(col, mods[(v, e)], T(s * 22.2, 0, z) @ R(0, -s * math.pi / 2, 0))
            if draps and not enface:                                   # façade : x local -> z ; f = 4,55 devant
                f = 22.2 - O.D / 2 - 0.42
                c, c2 = [("#7d9fd0", "#f4ead6"), ("#c8697a", "#f2d9a8"), ("#6fae8c", "#f4ead6"), ("#e0b04e", "#a24b3a")][(i + (s > 0)) % 4]
                if not (s > 0 and i == 1):
                    _drap(b, (s * f, 3.9, z + s * 2.3), c, c2, -s * math.pi / 2)
                if e == 2 and i != 1:
                    _drap(b, (s * f, 9.3, z - s * 2.7), c2, c, -s * math.pi / 2)
    _balcon(b, BALCON[0], BALCON[2])
    for i, (x, z) in enumerate(((-14.2, -6.3), (14.2, 6.6), (-14.2, 19), (14.4, -17.2))):
        if i == sans_arbre:
            continue
        if enface:
            _palmier(b, (x, 0, z), i)
        else:
            B.arbre(b, (x, 0, z), 50 + i)
    B.banc(b, (-14.6, 0, 6.3), math.pi / 2)
    pieds = [(-13.6, -13.5, 1), (13.6, -9.0, -1), (-13.6, 12.6, 1), (13.6, 14.5, -1)]
    lampes, lueurs = [], []
    verre = geo.matiere("#fff0c2", 0.85, 0.0, "#ffd98a", 1.4)
    for x, z, c in pieds:
        B.lampadaire(b, (x, 0, z), True, c, None)
        lampes.append(B.point(col, (x + c * 1.15, 5.7, z), 1, "#ffcf8a", rayon=0.25))
        lueurs.append((x + c * 1.15, 6.2, z, 1.7, 0.6))
    for x, z in ((-6.3, -19.2), (6.4, -19.2)):                        # jardinières
        b.bloc((3.2, 0.9, 1.1), (x, 0.45, z + 0.9), "#b0603f", r=0.1)
        for k in range(5):
            b.maille(geo.sphere(0.33, 12, 9), (x - 1.2 + k * 0.6, 1.1 + 0.12 * (k % 2), z + 0.9), c=["#e2574c", "#f4c95d", "#f08fb0"][k % 3], rug=0.9)

    # --- ville en terrasses jusqu'à la mer ; l'escalier descend droit vers le soleil
    axe = lambda z: math.tan(AZ) * (z + 20)
    herbe = ["#94b86a", "#86ad62"] if not enface else ["#d9cba6", "#cfc09a"]
    for k in range(1, ETAGES + 1):
        y, z0 = -sum(MARCHES[:k + 1]), -20 - PROF * (k - 1)
        b.bloc((420, 30, PROF + 0.6), (axe(z0), y - 15, z0 - PROF / 2), herbe[k % 2], r=0.15, rug=0.95)
        b.bloc((420, 0.7, 1.0), (axe(z0), y + 0.2, z0 - PROF + 0.1), "#d8cbb4", r=0.12)
        x0 = axe(z0 - PROF / 2)
        b.bloc((7.6, 0.24, PROF + 1), (x0, y + 0.02, z0 - PROF / 2), "#e2d5bd", r=0.05)
        n = 12 if k == 1 else 5
        for i in range(n):                                             # volée de marches le long du mur de la terrasse
            yy = y + MARCHES[k] * (1 - (i + 0.5) / n)
            b.bloc((7.2, 0.72, 0.95), (axe(z0) - 0.2 * i * math.tan(AZ), yy - 0.35, z0 - 0.3 - i * 0.72), "#efe3cd" if i % 2 else "#e3d5bb", r=0.05)
        for q in (-1, 1):                                              # réverbères de l'escalier (la nuit, la ville scintille)
            B.lampadaire(b, (x0 + q * 4.6, y, z0 - PROF * (0.55 + 0.2 * q)), True, q, None)
            lueurs.append((x0 + q * 5.75, y + 6.3, z0 - PROF * (0.55 + 0.2 * q), 2.0 + 0.25 * k, 0.85))
        x = -13 * (4 + k)
        i = 0
        while x < 13 * (4 + k):
            xx = x + (random(f"tx{k}{i}") - 0.5) * 2.4
            if abs(xx) > 10.2:
                e = 1 if k == 1 or random(f"te{k}{i}") > 0.45 else 2
                _instance(col, mods[(int(random(f"tv{k}{i}") * 6), e)],
                          T(x0 + xx, y, z0 - 9.6 + (random(f"tz{k}{i}") - 0.5) * 2) @ R(0, (random(f"tr{k}{i}") - 0.5) * 0.35, 0))
            if abs(xx) > 10.2 and random(f"tl{k}{i}") > 0.35:                # lumières de la ville entre les toits
                lueurs.append((x0 + xx + 5.9, y + 9.6 + 1.6 * random(f"th{k}{i}"), z0 - 6.5, 1.8 + 0.3 * k, 0.75))
            if random(f"ta{k}{i}") > 0.55 and abs(xx + 6.8) > 6.5:
                if enface:
                    _palmier(b, (x0 + xx + 6.8, y, z0 - 6.5), k * 20 + i)
                else:
                    B.arbre(b, (x0 + xx + 6.8, y, z0 - 6.5), k * 20 + i)
            x += 13.4
            i += 1
    # versants derrière la place (vus quand on regarde vers la mairie)
    for k, (z, y) in enumerate(((46, 5), (62, 13))):
        b.bloc((260, y + 30, 40), (0, (y - 30) / 2, z + 12), herbe[k], r=0.8, rug=0.95)
        for i in range(-7, 8):
            _instance(col, mods[((i * 7 + k * 3) % 6, 1 + (i + k) % 2)], T(i * 14.5 + k * 6, y, z) @ R(0, math.pi + 0.2 * (random(f"tv2{k}{i}") - 0.5), 0))
    for s in (-1, 1):                                                  # et sur les côtés
        b.bloc((60, 30, 70), (s * 48.6, -15.03, 14), herbe[0], r=0.4, rug=0.95)
        for i in range(4):
            _instance(col, mods[((i * 3 + 2) % 6, 1 + i % 2)], T(s * 38, 0, -14 + i * 15) @ R(0, -s * math.pi / 2, 0))

    # --- mer
    eau = O._matiere_eau(JOUR["eau"])
    eau.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.22
    me = bpy.data.meshes.new("mer")
    zb = -20 - PROF * ETAGES + 4
    me.from_pydata([(-6000, -zb, MER), (6000, -zb, MER), (6000, 8000, MER), (-6000, 8000, MER)], [], [(0, 1, 2, 3)])
    mer = bpy.data.objects.new("mer", me)
    me.materials.append(eau)
    collection.objects.link(mer)

    # --- lueurs de la ville, la nuit
    halo, halos = O._matiere_halo(), []
    for x, y, z, r, f in lueurs:
        me = bpy.data.meshes.new("lueur")
        me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
        me.materials.append(halo)
        ob = bpy.data.objects.new("lueur", me)
        collection.objects.link(ob)
        ob.visible_shadow = ob.visible_diffuse = False
        halos.append((ob, Matrix.Translation((x, -z, y)), r, f))

    # --- foules
    lumignons = []
    for j, f in enumerate(foules):
        cx, cz = f["centre"]
        vx, vz = f.get("vers", BOUT)
        for i in range(f.get("n", 10)):
            a, r = i * 2.39996 + j, f.get("rayon", 5) * math.sqrt((i + 0.6) / f.get("n", 10))
            x, z = cx + r * math.cos(a), cz + r * math.sin(a) * f.get("aplat", 1)
            ex = f.get("expr", ["neutre", "endormi", "triste", "gene"])
            g = 40 * j + i
            d.gens.append({"tenue": _pyjama(g) if f.get("pyjama", True) else decors.figurant(1500 + g), "pos": (x, 0, z),
                           "rot": math.atan2(vx - x, vz - z) + (random(f"fr{g}") - 0.5) * 0.4, "expr": ex if isinstance(ex, str) else choisir(ex, f"fe{g}"),
                           "anim": f.get("anim", "idle"), "graine": g})
    if any(f.get("anim") != "allonge" for f in foules):
        decors.ecarter(d.gens, 3.3)
    for g in d.gens:
        if any(f.get("lampe") for f in foules) and g["graine"] % 3 == 0:
            r = g["rot"]
            lumignons.append(B.point(col, (g["pos"][0] + 1.4 * math.sin(r), 3.0, g["pos"][2] + 1.4 * math.cos(r)), 3.5, "#ffc27a", rayon=0.3))
    base = d.poser

    def poser(frame):
        h = _val(haut, frame / 30, d.duree)
        base(frame)
        n = ciel.poser(h, scene.camera)
        soir = 1 - _doux(0.45, 0.95, h)
        c = tuple(x + (y - x) * n for x, y in zip(_mel(JOUR["brume"], "#f0a066", soir), _mel(NUIT["brume"], NUIT["brume"], 0)))
        geo.regler_brouillard(JOUR["brume"], 60, 900)
        bpy.data.node_groups["brouillard"].nodes["couleur"].outputs[0].default_value = c
        eau.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = _mel(JOUR["eau"], NUIT["eau"], n)
        eau.node_tree.nodes["rides"].inputs["W"].default_value = frame * 0.012
        a = _doux(0.25, 0.6, n)
        for m, clair, sombre in ((vitre, "#ffd98a", "#8fb0c4"), (verre, "#fff0c2", "#e6e4dc")):
            p = m.node_tree.nodes["Principled BSDF"]
            p.inputs["Emission Strength"].default_value = 1.4 * a
            p.inputs["Base Color"].default_value = _mel(sombre, clair, a)
        for l in lampes:
            l.data.energy = 4 * math.pi * 17 * a
            l.hide_render = a < 0.02
        if not isinstance(haut, (dict, list, tuple)):      # halo et vignette de nuit : seulement si toute la scène est de nuit
            d.nuit = n > 0.9
        cam = scene.camera
        tourne = cam.rotation_euler.to_matrix().to_4x4() if cam else Matrix.Identity(4)
        for ob, m, r, f in halos:
            ob.hide_render = a < 0.02
            ob["force"] = float(f * a)
            ob.matrix_world = m @ tourne @ Matrix.Scale(r, 4)
            ob.update_tag()
        for l in lumignons:
            l.hide_render = a < 0.02
    d.poser = poser
    return d


# =====================================================================================
# cave du maire : le seul endroit noir de la ville
# =====================================================================================
def cave(scene, collection, porte=0, lampe=None, **_):
    d = decors.Decor(scene, collection, True)
    d.duree, d.portee = 90, 200
    geo.regler_brouillard("#0b1024", 14, 60)
    B.ciel(scene, "#070a18", "#070a18", sol_hemi="#1a2040", ciel_hemi="#5568b0", force_hemi=1.5)
    b = d.b
    L, P, H = 15.0, 24.0, 8.4
    F = -6.5                                    # mur du fond
    B.sol(collection, (L, P), (0, 0, F + P / 2), B.texture_paves("#7d7a86"), (3.6, 5.8))

    def mur(t, p, ry):
        n = int(t / 2.1)
        with b.groupe(p, (0, ry, 0)):
            for r in range(6):
                for i in range(-1, n + 1):
                    x = -t / 2 + (i + 0.5 + 0.5 * (r % 2)) * t / n
                    b.bloc((t / n - 0.06, H / 6 - 0.06, 0.8 + 0.18 * random(f"mc{p}{r}{i}")), (x, (r + 0.5) * H / 6, 0),
                           choisir(["#6b6878", "#5f5d6e", "#777486"], f"mm{p}{r}{i}"), r=0.14, rug=0.95)
    mur(L, (0, 0, F), 0)
    mur(P, (-L / 2, 0, F + P / 2), math.pi / 2)
    mur(P, (L / 2, 0, F + P / 2), math.pi / 2)
    b.bloc((L + 1, 0.6, P + 1), (0, H + 0.3, F + P / 2), "#4d4b5a", r=0.1)
    for x in (-4.5, 0, 4.5):
        b.bloc((0.7, 0.8, P), (x, H - 0.3, F + P / 2), "#5e432e", r=0.1)
    # escalier et porte, au fond à droite
    for i in range(6):
        b.bloc((4.0, 0.5 + i * 0.5, 0.9), (4.6, (0.5 + i * 0.5) / 2, -1.0 - i * 0.85), "#74717f", r=0.08)
    zp, y = F + 0.5, 3.0
    b.bloc((3.6, 5.2, 0.3), (4.6, y + 2.5, zp), "#3b2b20", r=0.06)
    lot = geo.Lot("porte-cave")
    bp = B.Briques(lot)
    for i in range(4):
        bp.bloc((0.74, 4.7, 0.2), (0.4 + i * 0.77, 2.35, 0), O.BOIS[i], r=0.05)
    for yy in (0.9, 3.7):
        bp.bloc((3.0, 0.26, 0.1), (1.55, yy, 0.13), "#3a3f48", r=0.03)
    vantail = lot.objet(collection)
    or_ = geo.matiere("#ffd98a", 0.6, 0.0, "#ffd07a", 3.0)
    b.maille(geo.boite((3.2, 0.09, 0.06)), (4.6, y + 0.06, zp + 0.24), mat=or_, ombre=False)       # la lumière passe sous la porte
    b.maille(geo.boite((0.07, 4.8, 0.06)), (6.2, y + 2.4, zp + 0.24), mat=or_, ombre=False)
    b.maille(geo.boite((3.1, 4.7, 0.02)), (4.6, y + 2.4, zp + 0.17), mat=or_, ombre=False)
    B.point(collection, (4.6, y + 0.4, zp + 1.0), 16.0, "#ffc87a", rayon=0.3)
    B.point(collection, (-3.0, 7.0, 7.5), 135, "#9db0ff", rayon=1.2)
    jour = B.point(collection, (4.6, y + 3, zp + 1.6), 1, "#ffd9a0", rayon=0.8)
    # tonneaux, caisses, étagère, toile
    for x, z, h in ((-6.0, -4.6, 0), (-3.9, -5.2, 0), (-5.0, -4.9, 2.5)):
        b.maille(geo.cylindre(1.0, 1.0, 2.4, 20), (x, 1.2 + h, z), c="#7a5233", rug=0.9)
        for yy in (0.35, 2.05):
            b.maille(geo.cylindre(1.05, 1.05, 0.18, 20), (x, yy + h, z), c="#3a3f48", rug=0.5, metal=0.4)
    for x, y0, z, t in ((-6.2, 0, 1.6, 1.9), (-6.3, 1.9, 1.5, 1.4), (6.2, 0, 3.2, 1.8)):
        b.bloc((t, t, t), (x, y0 + t / 2, z), "#8a6238", r=0.07, rot=(0, x + z, 0))
        for q in (0.18, 0.82):
            b.bloc((t + 0.06, t * 0.13, t + 0.06), (x, y0 + t * q, z), "#6b4a2c", r=0.03, rot=(0, x + z, 0))
    for q in ([lampe] if lampe and not isinstance(lampe[0], (list, tuple)) else lampe or []):
        B.point(collection, tuple(q[:3]), q[3], q[4] if len(q) > 4 else "#ffd9a8", rayon=0.8)
    base = d.poser

    def poser(frame):
        base(frame)
        v = _val(porte, frame / 30, d.duree)
        vantail.matrix_world = geo.vers_blender(T(3.05, y, zp + 0.3) @ R(0, -v * 1.9, 0))
        jour.data.energy = 4 * math.pi * 60 * v
        jour.hide_render = v < 0.01
    d.poser = poser
    return d
