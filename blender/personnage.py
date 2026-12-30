"""
Personnage en blocs arrondis sur un squelette aux noms Mixamo.

Portage fidèle de src/components/Personnage.tsx : mêmes blocs, mêmes tailles, mêmes couleurs.
- Un seul maillage par personnage, chaque bloc rattaché à 100 % à un os (comme les pièces Roblox R15).
- Les bras et les jambes sont coupés au coude et au genou (os distincts) : invisible tant que le
  membre est droit, prêt pour les animations Mixamo (chantier 3).
- Le visage est un décalque (visage.py) plaqué sur l'avant de la tête : il reçoit la lumière.

Côtés : le code three appelle « G » le bras à x < 0 (gauche de l'écran). Le personnage regarde
la caméra, donc c'est sa main DROITE au sens Mixamo : brasG -> mixamorig:Right*, brasD -> Left*.
"""
import math
import numpy as np
import bpy
from mathutils import Matrix, Quaternion, Vector

import geo
import visage
import objets
import mixamo
from geo import T, R, S, matiere, assombrir
from poses import REPOS, gestes_parole, pose_de

HAUTEUR_TETE = 4.72
PX = "mixamorig:"

# os : nom -> (parent, tête, queue, repère qui le porte), coordonnées three, pose de référence
# repère : clé de reperes() ; (nom, côté) pour les membres. Côté +1 = x > 0 = Left (Mixamo).
OS = {
    "Hips": (None, (0, 2.05, 0), (0, 2.45, 0), "base"),
    "Spine": ("Hips", (0, 2.15, 0), (0, 2.6, 0), "buste"),
    "Spine1": ("Spine", (0, 2.6, 0), (0, 3.1, 0), "buste"),
    "Spine2": ("Spine1", (0, 3.1, 0), (0, 3.95, 0), "torse"),
    "Neck": ("Spine2", (0, 3.95, 0), (0, 4.09, 0), "buste"),
    "Head": ("Neck", (0, 4.09, 0), (0, 5.35, 0), "tete"),
}
for cote, nom in ((1, "Left"), (-1, "Right")):
    x = 1.52 * cote
    OS.update({
        f"{nom}Shoulder": ("Spine2", (0.55 * cote, 3.88, 0), (x, 3.88, 0), "torse"),
        f"{nom}Arm": (f"{nom}Shoulder", (x, 3.88, 0), (x, 3.08, 0), ("bras", cote)),
        f"{nom}ForeArm": (f"{nom}Arm", (x, 3.08, 0), (x, 2.31, 0), ("avbras", cote)),
        f"{nom}Hand": (f"{nom}ForeArm", (x, 2.31, 0), (x, 1.89, 0), ("avbras", cote)),
        f"{nom}UpLeg": ("Hips", (0.5 * cote, 2.05, 0), (0.5 * cote, 1.17, 0), ("jambe", cote)),
        f"{nom}Leg": (f"{nom}UpLeg", (0.5 * cote, 1.17, 0), (0.5 * cote, 0.28, 0), ("tibia", cote)),
        f"{nom}Foot": (f"{nom}Leg", (0.5 * cote, 0.28, 0), (0.5 * cote, 0.08, 0.45), ("tibia", cote)),
        f"{nom}ToeBase": (f"{nom}Foot", (0.5 * cote, 0.08, 0.45), (0.5 * cote, 0.08, 0.66), ("tibia", cote)),
    })
COTE_NOM = {1: "Left", -1: "Right"}


def reperes(P, respire=0.0, hoche=0.0, rebond=1.0):
    """Matrices (repère three, espace du personnage) des groupes de Personnage.tsx pour la pose P."""
    base = T(0, P.y, 0) @ T(0, 0, P.avance) @ R(P.couche, 0, P.roulis)
    buste = base @ T(0, 2.05, 0) @ R(P.buste[0], P.buste[1], 0)
    torse = buste @ T(0, 0.97 + respire, 0)
    tete = buste @ T(0, HAUTEUR_TETE - 2.05 + respire, 0) @ R(P.tete[0] + hoche, P.tete[1], P.tete[2]) @ S(rebond)
    r = {"base": base, "buste": buste, "torse": torse, "tete": tete}
    for cote in (-1, 1):
        avant, ecart, dedans = P.brasG if cote == -1 else P.brasD
        r[("bras", cote)] = torse @ T(cote * 1.52, 0.86, 0) @ R(0, -cote * dedans, cote * ecart) @ R(-avant, 0, 0)
        r[("bras_avant", cote)] = avant
        r[("jambe", cote)] = base @ T(cote * 0.5, 2.05, 0) @ R(-(P.jambeG if cote == -1 else P.jambeD), 0, 0)
        # coude (0,8 sous l'épaule) et genou (0,88 sous la hanche) : sans effet pour les gestes à membres droits
        r[("avbras", cote)] = r[("bras", cote)] @ T(0, -0.8, 0) @ R(-(P.coudeG if cote == -1 else P.coudeD), 0, P.rentreG if cote == -1 else 0) @ T(0, 0.8, 0)
        r[("tibia", cote)] = r[("jambe", cote)] @ T(0, -0.88, 0) @ R(P.genouG if cote == -1 else P.genouD, 0, 0) @ T(0, 0.88, 0)
        r[("bras_avant", cote)] = avant + (P.coudeG if cote == -1 else P.coudeD)
    return r


class Personnage:
    def __init__(self, nom, tenue, collection, n_visage=1024):
        self.nom = nom
        self.tenue = tenue or {}
        self.col = collection
        self.peau = self.tenue.get("peau", "#eab892")
        self.cache_visage = visage.Cache(n_visage)
        self.n = n_visage
        self.objets = {}
        self.numero = None
        self.rest = reperes(REPOS)
        self._armature()
        self._maillage()

    # ---------- squelette ----------
    paleur = 0.0  # 0 = couleurs normales, 1 = gris bleuté (posée par plan.py, champ « couleur » : effacement du « Passant »)
    bascule = None  # rotation ajoutée par un support mobile (échelle qui glisse), posée par plan.py

    def _armature(self):
        arm = bpy.data.armatures.new(f"squelette-{self.nom}")
        ob = bpy.data.objects.new(f"squelette-{self.nom}", arm)
        self.col.objects.link(ob)
        self.arm = ob
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.mode_set(mode="EDIT")
        eb = {}
        for nom, (parent, tete, queue, _) in OS.items():
            b = arm.edit_bones.new(PX + nom)
            b.head = (geo.CONV @ Vector((*tete, 1))).to_3d()
            b.tail = (geo.CONV @ Vector((*queue, 1))).to_3d()
            if parent:
                b.parent = eb[parent]
            eb[nom] = b
        bpy.ops.object.mode_set(mode="OBJECT")
        self.os_rest = {nom: arm.bones[PX + nom].matrix_local.copy() for nom in OS}

    # ---------- maillage ----------
    def _maillage(self):
        t = self.tenue
        peau = self.peau
        haut = t.get("haut", "#348ed7")
        bas = t.get("bas", "#23283c")
        chaussures = t.get("chaussures", "#2b2b2b")
        type_haut = t.get("typeHaut", "sweat")
        lot = geo.Lot(f"corps-{self.nom}")
        self.lot = lot
        rest = self.rest

        def bloc(taille, p, c, os_, repere, r=0.12, rot=(0, 0, 0), rug=0.75, coupes=(), filtre=None):
            rr = min(r, min(taille) / 2 - 0.001)
            mat = self._peau_bronzee() if c == peau and t.get("bronzage") else matiere(c, rug)
            lot.ajouter(geo.bloc_arrondi(taille, rr, 4, coupes), repere @ T(*p) @ R(*rot), mat, os_, filtre)

        # jambes (coupées au genou) + chaussures
        for cote in (-1, 1):
            n = COTE_NOM[cote]
            rj = rest[("jambe", cote)]
            # cuisse et tibia : deux blocs arrondis qui se chevauchent au genou (articulation nette une fois pliée) ;
            # le second est à peine plus fin (surfaces confondues = taches dans Cycles)
            bloc((0.96, 1.19, 0.96), (0, -0.585, 0), bas, f"{n}UpLeg", rj, r=0.14)
            bloc((0.952, 1.19, 0.952), (0, -1.175, 0), bas, f"{n}Leg", rj, r=0.14)
            bloc((1.0, 0.34, 1.16), (0, -1.88, 0.08), chaussures, f"{n}Foot", rj, r=0.13, rug=0.5)
            bloc((1.02, 0.09, 1.18), (0, -2.0, 0.08), "#f2f2f2", f"{n}Foot", rj, r=0.04)

        # torse et vêtement
        rt = rest["torse"]
        self._torse(bloc, rt, haut, type_haut)

        # bras (coupés au coude) + mains
        for cote in (-1, 1):
            n = COTE_NOM[cote]
            rb = rest[("bras", cote)]
            manche = peau if type_haut == "tshirt" else haut
            bloc((0.94, 1.12, 0.94), (0, -0.54, 0), manche, f"{n}Arm", rb, r=0.14)
            bloc((0.932, 1.1, 0.932), (0, -1.03, 0), manche, f"{n}ForeArm", rb, r=0.14)
            if type_haut == "armure":
                for t_, q, os_a, c in (((1.22, 0.62, 1.2), (cote * 0.06, -0.12, 0), "Arm", "#c3ccd8"), ((1.1, 0.3, 1.1), (cote * 0.03, -0.5, 0), "Arm", "#9aa5b5"),
                                       ((1.06, 0.72, 1.06), (0, -1.28, 0), "ForeArm", "#c3ccd8"), ((1.12, 0.14, 1.12), (0, -0.9, 0), "ForeArm", self.tenue.get("liseré", "#e2b23c"))):
                    lot.ajouter(geo.bloc_arrondi(t_, min(0.18, min(t_) / 2 - 0.001), 4), rb @ T(*q), matiere(c, 0.38, 0.22), f"{n}{os_a}")
            if type_haut == "tshirt":
                bloc((0.98, 0.6, 0.98), (0, -0.25, 0), haut, f"{n}Arm", rb, r=0.14)
            bloc((0.86, 0.42, 0.86), (0, -1.78, 0), peau, f"{n}Hand", rb, r=0.16)
            if type_haut == "vieux-pull":  # manches trop longues qui cachent les mains, coude rapiécé
                bloc((1.16, 1.2, 1.16), (0, -0.52, 0), haut, f"{n}Arm", rb, r=0.2, rug=1.0)
                bloc((1.14, 1.5, 1.14), (0, -1.32, 0), haut, f"{n}ForeArm", rb, r=0.2, rug=1.0)
                bloc((1.22, 0.26, 1.22), (0, -2.0, 0), assombrir(haut, 0.75), f"{n}ForeArm", rb, r=0.1, rug=1.0)
                bloc((0.62, 0.62, 0.05), (0, -1.05, 0.57), "#e8cf9a" if cote == 1 else "#7fa8c9", f"{n}ForeArm", rb, r=0.02, rug=1.0, rot=(0, 0, 0.15))
            if type_haut == "veste-tricot":  # la vieille veste du paquet (decors_numero2.py), un peu grande, usée aux coudes
                bloc((1.08, 1.16, 1.08), (0, -0.52, 0), haut, f"{n}Arm", rb, r=0.18, rug=1.0)
                bloc((1.06, 1.12, 1.06), (0, -1.1, 0), haut, f"{n}ForeArm", rb, r=0.18, rug=1.0)
                for i in range(6):
                    bloc((1.11, 0.07, 1.11), (0, -0.16 - i * 0.26, 0), assombrir(haut, 0.86) if i % 2 else "#dc9f42", f"{n}{'Arm' if i < 3 else 'ForeArm'}", rb, r=0.03, rug=1.0)
                bloc((1.14, 0.24, 1.14), (0, -1.62, 0), "#7a4a24", f"{n}ForeArm", rb, r=0.08, rug=1.0)
                bloc((0.06, 0.6, 0.6), (cote * 0.56, -1.04, -0.1), "#ead2a2", f"{n}ForeArm", rb, r=0.02, rug=1.0)
                bloc((0.62, 0.6, 0.06), (0, -1.04, 0.565), "#ead2a2", f"{n}ForeArm", rb, r=0.02, rug=1.0)
                for k in range(8):
                    a = k * math.pi / 4
                    bloc((0.1, 0.03, 0.03), (0.23 * math.cos(a), -1.04 + 0.23 * math.sin(a), 0.6), "#8c3f2a", f"{n}ForeArm", rb, r=0.006, rot=(0, 0, a))
                self.lot.ajouter(geo.disque(0.12, 7), rb @ T(0.02, -1.05, 0.6), matiere("#3a2415", 1.0), f"{n}ForeArm")
            if f"fil-{'D' if cote == 1 else 'G'}" in (t.get("accessoires") or []):
                # fil rouge noué au poignet : deux tours et un nœud devant
                for dy, e in ((-1.47, 1.04), (-1.36, 1.02)):
                    bloc((e, 0.12, e), (0, dy, 0), "#e3202c", f"{n}ForeArm", rb, r=0.055, rug=0.55)
                bloc((0.26, 0.24, 0.16), (0, -1.42, 0.55), "#e3202c", f"{n}ForeArm", rb, r=0.075, rug=0.55)

            if "bandages" in (t.get("accessoires") or []):  # mains et poignets bandés (la mère, « maison de ta mère »)
                bloc((0.94, 0.46, 0.94), (0, -1.76, 0), "#f7f1e6", f"{n}Hand", rb, r=0.15, rug=0.95)
                for dy, a, cb in ((-1.86, 0.10, "#e6dcc8"), (-1.7, -0.12, "#fffaf0"), (-1.5, 0.08, "#efe6d6"), (-1.34, -0.08, "#fffaf0")):
                    bloc((1.0, 0.13, 1.0), (0, dy, 0), cb, f"{n}Hand" if dy < -1.6 else f"{n}ForeArm", rb, r=0.05, rot=(0, 0, a), rug=0.95)

        # tête : faces avant texturées par le visage
        rh = rest["tete"]
        self.mat_visage = self._matiere_visage()

        def filtre_visage(nl, Vf):
            if nl[2] > 0.3:
                return self.mat_visage, [((v[0] + visage.DEMI) / (2 * visage.DEMI), (v[1] + visage.DEMI) / (2 * visage.DEMI)) for v in Vf]
            return None

        lot.ajouter(geo.bloc_arrondi((1.26, 1.26, 1.26), 0.22, 6), rh, self._peau_bronzee() if t.get("bronzage") else matiere(peau, 0.65), "Head", filtre_visage)
        self._cheveux(bloc, rh)
        for a in t.get("accessoires", []) or []:
            self._accessoire_tete(bloc, rh, a)

        self.corps = lot.objet(self.col, self.arm)
        if t.get("bronzage"):  # côté de chaque point du corps au repos (suit les gestes)
            at = self.corps.data.attributes.new("cote", "FLOAT", "POINT")
            at.data.foreach_set("value", np.concatenate(lot.V)[:, 0].astype(np.float32))
        for vg in self.corps.vertex_groups:
            vg.name = PX + vg.name

    def _noeud_bronzage(self, nt):
        """Couleur de peau : normale d'un côté, bronzée de l'autre (tenue "bronzage": couleur ; Kevin a dormi au soleil)."""
        at = nt.nodes.new("ShaderNodeAttribute")
        at.attribute_name = "cote"
        gt = nt.nodes.new("ShaderNodeMath")
        gt.operation = "GREATER_THAN"
        gt.inputs[1].default_value = 0.0
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs["A"].default_value = (*geo.lineaire(self.peau), 1)
        mix.inputs["B"].default_value = (*geo.lineaire(self.tenue["bronzage"]), 1)
        nt.links.new(at.outputs["Fac"], gt.inputs[0])
        nt.links.new(gt.outputs[0], mix.inputs["Factor"])
        return mix.outputs["Result"]

    def _peau_bronzee(self):
        if not hasattr(self, "_mat_bronze"):
            m = bpy.data.materials.new(f"peau-{self.nom}")
            m.use_nodes = True
            b = m.node_tree.nodes["Principled BSDF"]
            b.inputs["Roughness"].default_value = 0.65
            b.inputs["Specular IOR Level"].default_value = 0.3
            m.node_tree.links.new(self._noeud_bronzage(m.node_tree), b.inputs["Base Color"])
            geo.transparence(m)
            self._mat_bronze = m
        return self._mat_bronze

    def _torse(self, bloc, rt, haut, type_haut):
        sombre = assombrir(haut, 0.82)
        O = "Spine2"
        bloc((2, 2, 1), (0, 0, 0), haut, O, rt, r=0.16)
        if type_haut == "sweat":
            bloc((1.25, 0.5, 0.06), (0, -0.5, 0.5), sombre, O, rt, r=0.03)
            bloc((0.07, 0.5, 0.05), (-0.25, 0.55, 0.52), "#f4f4f4", O, rt, r=0.02)
            bloc((0.07, 0.5, 0.05), (0.25, 0.55, 0.52), "#f4f4f4", O, rt, r=0.02)
            bloc((1.5, 0.5, 0.55), (0, 0.95, -0.38), sombre, O, rt, r=0.2)
        elif type_haut == "tshirt":
            bloc((0.8, 0.12, 0.06), (0, 0.92, 0.48), sombre, O, rt, r=0.04)
        elif type_haut == "chemise":
            bloc((0.45, 0.25, 0.05), (-0.25, 0.85, 0.51), "#ffffff", O, rt, r=0.02, rot=(0, 0, -0.5))
            bloc((0.45, 0.25, 0.05), (0.25, 0.85, 0.51), "#ffffff", O, rt, r=0.02, rot=(0, 0, 0.5))
            for y in (0.4, 0, -0.4):
                self.lot.ajouter(geo.disque(0.05, 16), rt @ T(0, y, 0.52), matiere("#f0f0f0"), O)
        elif type_haut == "vieux-pull":  # hérité de l'aîné : trop grand, bouloché, troué, rapiécé
            bloc((2.36, 2.45, 1.32), (0, -0.2, 0), haut, O, rt, r=0.24, rug=1.0)
            bloc((2.44, 0.3, 1.4), (0, -1.36, 0), sombre, O, rt, r=0.12, rug=1.0)
            bloc((1.3, 0.24, 1.36), (0, 0.98, 0), sombre, O, rt, r=0.1, rug=1.0)
            bloc((0.6, 0.55, 0.05), (-0.78, -0.92, 0.66), "#e8cf9a", O, rt, r=0.02, rot=(0, 0, 0.2), rug=1.0)
            bloc((0.5, 0.45, 0.05), (0.86, 0.5, 0.66), "#7fa8c9", O, rt, r=0.02, rot=(0, 0, -0.25), rug=1.0)
            for x, y, r in ((0.8, -0.9, 0.2), (-0.86, 0.42, 0.14), (0.5, -1.12, 0.1)):
                self.lot.ajouter(geo.disque(r, 9), rt @ T(x, y, 0.668), matiere(assombrir(haut, 0.25), 1.0), O)
                bloc((r * 1.7, 0.035, 0.03), (x, y + r * 0.2, 0.675), haut, O, rt, r=0.01, rot=(0, 0, 0.4), rug=1.0)
        elif type_haut == "veste-tricot":
            brun = "#7a4a24"
            bloc((2.26, 2.24, 1.24), (0, -0.12, 0), haut, O, rt, r=0.2, rug=1.0)
            for i in range(9):  # côtes du tricot, tout autour
                bloc((2.29, 0.08, 1.27), (0, 0.78 - i * 0.215, 0), sombre if i % 2 else "#dc9f42", O, rt, r=0.03, rug=1.0)
            bloc((2.32, 0.28, 1.32), (0, -1.2, 0), brun, O, rt, r=0.1, rug=1.0)
            for s in (-1, 1):  # col rabattu, poches
                bloc((0.78, 0.34, 0.4), (s * 0.42, 0.98, 0.44), brun, O, rt, r=0.1, rot=(0, 0, s * 0.32), rug=1.0)
                bloc((0.62, 0.12, 0.08), (s * 0.66, -0.66, 0.64), brun, O, rt, r=0.03, rug=1.0)
            bloc((1.7, 0.42, 0.36), (0, 0.95, -0.52), brun, O, rt, r=0.12, rug=1.0)
            bloc((0.2, 0.5, 0.05), (0, 0.72, 0.64), brun, O, rt, r=0.02, rug=1.0)
            bloc((0.2, 0.42, 0.05), (0, -0.98, 0.65), brun, O, rt, r=0.02, rug=1.0)
        elif type_haut == "pyjama":  # rayures verticales, boutons, poche
            clair = "#fbf6ec"
            for x in (-0.78, -0.4, 0.4, 0.78):
                bloc((0.12, 1.86, 1.03), (x, 0, 0), clair, O, rt, r=0.03)
            bloc((0.5, 0.24, 0.05), (-0.22, 0.86, 0.52), clair, O, rt, r=0.02, rot=(0, 0, -0.5))
            bloc((0.5, 0.24, 0.05), (0.22, 0.86, 0.52), clair, O, rt, r=0.02, rot=(0, 0, 0.5))
            for y in (0.45, 0.05, -0.35, -0.75):
                self.lot.ajouter(geo.disque(0.07, 16), rt @ T(0, y, 0.52), matiere(clair), O)
        elif type_haut == "costume":
            bloc((0.55, 1.0, 0.05), (0, 0.48, 0.5), "#f6f6f6", O, rt, r=0.03)
            bloc((0.16, 0.9, 0.05), (0, 0.45, 0.53), "#c62d2d", O, rt, r=0.03)
            bloc((0.5, 1.15, 0.06), (-0.42, 0.4, 0.51), sombre, O, rt, r=0.03, rot=(0, 0, 0.22))
            bloc((0.5, 1.15, 0.06), (0.42, 0.4, 0.51), sombre, O, rt, r=0.03, rot=(0, 0, -0.22))
        elif type_haut == "tunique":  # village du « Passant » : encolure lacée, ceinture, pan qui descend sur les cuisses
            bloc((2.12, 0.95, 1.14), (0, -1.12, 0), haut, O, rt, r=0.14, rug=0.95)
            bloc((2.18, 0.16, 1.2), (0, -1.54, 0), sombre, O, rt, r=0.05, rug=0.95)
            bloc((2.14, 0.26, 1.16), (0, -0.68, 0), "#5b3a22", O, rt, r=0.06, rug=0.6)
            bloc((0.36, 0.34, 0.1), (0, -0.68, 0.58), "#d9a93a", O, rt, r=0.05, rug=0.35, )
            bloc((0.5, 0.62, 0.05), (0, 0.72, 0.5), "#f3e6cc", O, rt, r=0.02, rug=0.95)
            for y in (0.86, 0.68, 0.52):
                bloc((0.4, 0.05, 0.04), (0, y, 0.54), "#5b3a22", O, rt, r=0.01, rot=(0, 0, 0.35))
        elif type_haut == "armure":  # joueurs et garde : plastron, ventrière, épaulières (les bras restent en manches)
            clair, liseré = "#cfd8e4", self.tenue.get("liseré", "#e2b23c")
            fer = lambda t_, q, c=clair, r=0.12, rot=(0, 0, 0): self.lot.ajouter(geo.bloc_arrondi(t_, min(r, min(t_) / 2 - 0.001), 4), rt @ T(*q) @ R(*rot), matiere(c, 0.38, 0.22), O)
            fer((2.1, 1.3, 1.16), (0, 0.38, 0), r=0.24)
            fer((0.16, 1.1, 0.1), (0, 0.4, 0.58), liseré, 0.04)
            for i in range(3):
                fer((2.08 - 0.02 * i, 0.3, 1.12), (0, -0.42 - i * 0.26, 0), clair if i % 2 else "#9aa5b5", 0.08)
            fer((2.2, 0.2, 1.2), (0, -1.12, 0), liseré, 0.06)
            for s in (-1, 1):
                fer((0.72, 0.62, 0.3), (s * 0.62, -1.4, 0.44), clair, 0.1)
        acc = self.tenue.get("accessoires", []) or []
        devant = 0.60 if type_haut in ("sweat", "costume") else 0.70 if type_haut == "vieux-pull" else 0.69 if type_haut == "veste-tricot" else 0.575
        for a in acc:
            if a.startswith("tablier-"):  # tablier : "tablier-#couleur"
                c = a.split("-")[-1]
                bloc((1.5, 1.75, 0.08), (0, -0.2, 0.5), c, O, rt, r=0.03)
                bloc((2.06, 0.2, 1.06), (0, -0.72, 0), assombrir(c, 0.85), O, rt, r=0.05)
                for x in (-0.6, 0.6):
                    bloc((0.2, 0.42, 0.08), (x, 0.82, 0.5), c, O, rt, r=0.03)
                devant = 0.62
        if self.tenue.get("numero"):  # rang de naissance qui brille à travers les habits (numeros.py)
            import numeros
            self.numero = numeros.NumeroPoitrine(self, self.tenue["numero"], self.lot, rt, devant)
        if "sifflet" in acc:
            g = rt @ T(0, 0.35, 0.53)
            bloc((0.05, 0.75, 0.03), (-0.25, 0.35, 0), "#c0392b", O, g, r=0.01, rot=(0, 0, 0.5))
            bloc((0.05, 0.75, 0.03), (0.25, 0.35, 0), "#c0392b", O, g, r=0.01, rot=(0, 0, -0.5))
            bloc((0.32, 0.18, 0.16), (0, -0.02, 0.05), "#d0d0d0", O, g, r=0.06, rug=0.2)
        if "echarpe-maire" in acc:
            g = rt @ T(0, 0, 0.53) @ R(0, 0, -0.75)
            bloc((0.14, 2.7, 0.04), (-0.14, 0, 0), "#1f4fb5", O, g, r=0.02)
            bloc((0.14, 2.7, 0.04), (0, 0, 0.005), "#f6f6f6", O, g, r=0.02)
            bloc((0.14, 2.7, 0.04), (0.14, 0, 0), "#d32a2a", O, g, r=0.02)

    def _cheveux(self, bloc, rh):
        t = self.tenue
        c = t.get("cheveux", "#4a2f1d")
        style = t.get("coiffure", "courte")
        H = "Head"
        if style == "aucune":
            return
        if style == "boucles":
            bloc((1.34, 0.3, 1.34), (0, 0.5, -0.02), c, H, rh, r=0.12)
            bloc((1.34, 0.9, 0.3), (0, 0.12, -0.55), c, H, rh, r=0.12)
            pts = [(-0.42, 0.66, 0.3), (0, 0.72, 0.34), (0.42, 0.66, 0.3), (-0.45, 0.7, -0.1), (0, 0.78, -0.05),
                   (0.45, 0.7, -0.1), (-0.4, 0.62, -0.45), (0.05, 0.66, -0.48), (0.42, 0.62, -0.45)]
            for i, pt in enumerate(pts):
                bloc((0.52, 0.34, 0.52), pt, c if i % 2 else assombrir(c, 0.85), H, rh, r=0.15)
        elif style == "chignon":
            bloc((1.34, 0.3, 1.34), (0, 0.55, -0.03), c, H, rh, r=0.14)
            bloc((1.34, 0.75, 0.3), (0, 0.2, -0.55), c, H, rh, r=0.12)
            self.lot.ajouter(geo.sphere(0.36, 24, 16), rh @ T(0, 0.92, -0.15), matiere(c, 0.8), H)
        elif style == "longue":
            bloc((1.36, 0.34, 1.36), (0, 0.54, -0.02), c, H, rh, r=0.15)
            bloc((1.36, 1.7, 0.32), (0, -0.2, -0.56), c, H, rh, r=0.14)
            bloc((0.2, 1.4, 1.1), (-0.66, -0.1, -0.1), c, H, rh, r=0.08)
            bloc((0.2, 1.4, 1.1), (0.66, -0.1, -0.1), c, H, rh, r=0.08)
        elif style == "bol":
            bloc((1.42, 0.42, 1.42), (0, 0.56, -0.02), c, H, rh, r=0.2)
            bloc((1.42, 0.26, 0.14), (0, 0.36, 0.66), c, H, rh, r=0.06)
            bloc((0.14, 0.7, 1.42), (-0.7, 0.2, -0.02), c, H, rh, r=0.06)
            bloc((0.14, 0.7, 1.42), (0.7, 0.2, -0.02), c, H, rh, r=0.06)
            bloc((1.42, 0.7, 0.14), (0, 0.2, -0.7), c, H, rh, r=0.06)
        else:  # courte
            bloc((1.36, 0.38, 1.36), (0, 0.54, -0.02), c, H, rh, r=0.16)
            bloc((1.36, 0.85, 0.3), (0, 0.18, -0.55), c, H, rh, r=0.12)
            bloc((0.55, 0.22, 0.2), (-0.3, 0.52, 0.6), c, H, rh, r=0.08, rot=(0, 0, 0.15))
            bloc((0.2, 0.55, 1.0), (-0.64, 0.2, -0.12), c, H, rh, r=0.08)
            bloc((0.2, 0.55, 1.0), (0.64, 0.2, -0.12), c, H, rh, r=0.08)

    def _accessoire_tete(self, bloc, rh, a):
        H = "Head"
        if a == "lunettes":
            g = rh @ T(0, 0.08, 0.645)
            noir = matiere("#1a1a1a", basique=True)
            for x in (-0.23, 0.23):
                self.lot.ajouter(geo.anneau(0.2, 0.25, 4), g @ T(x, 0, 0) @ R(0, 0, math.pi / 4), noir, H)
            self.lot.ajouter(geo.plan(0.14, 0.04), g, noir, H)
        elif a == "moustache":
            g = rh @ T(0, -0.07, 0.64)
            bloc((0.24, 0.09, 0.04), (-0.12, 0, 0), "#2a1c14", H, g, r=0.03, rot=(0, 0, 0.18))
            bloc((0.24, 0.09, 0.04), (0.12, 0, 0), "#2a1c14", H, g, r=0.03, rot=(0, 0, -0.18))
        elif a == "casquette" or a.startswith("casquette-"):  # rouge, ou "casquette-#couleur"
            c = a.split("-")[-1] if "#" in a else "#d8342c"
            bloc((1.38, 0.42, 1.38), (0, 0.6, 0), c, H, rh, r=0.18)
            bloc((1.05, 0.08, 0.55), (0, 0.44, 0.88), assombrir(c, 0.84), H, rh, r=0.03)
        elif a.startswith("bonnet-nuit-"):  # bonnet de nuit qui retombe sur le côté : "bonnet-nuit-#couleur"
            c = a.split("-")[-1]
            bloc((1.46, 0.3, 1.46), (0, 0.5, 0), "#fbf6ec", H, rh, r=0.12)
            for x, y, w, r in ((0, 0.78, 1.3, 0), (0.12, 1.08, 1.02, -0.2), (0.36, 1.3, 0.76, -0.6), (0.68, 1.34, 0.54, -1.2), (0.92, 1.14, 0.4, -1.9)):
                bloc((w, 0.42, w), (x, y, -0.05), c, H, rh, r=0.16, rot=(0, 0, r))
            self.lot.ajouter(geo.sphere(0.22, 16, 12), rh @ T(1.02, 0.86, -0.05), matiere("#fbf6ec", 1.0), H)
        elif a.startswith("bonnet-"):  # bonnet d'hiver à pompon : "bonnet-#couleur"
            c = a.split("-")[-1]
            bloc((1.42, 0.62, 1.42), (0, 0.72, 0), c, H, rh, r=0.26)
            bloc((1.5, 0.3, 1.5), (0, 0.46, 0), "#fafafa", H, rh, r=0.12)
            self.lot.ajouter(geo.sphere(0.27, 16, 12), rh @ T(0, 1.18, 0), matiere("#fafafa", 1.0), H)
        elif a == "casque":  # casque audio du maire (horloge)
            bloc((1.62, 0.16, 0.34), (0, 0.86, 0), "#23262e", H, rh, r=0.07)
            for x in (-1, 1):
                bloc((0.16, 0.95, 0.3), (x * 0.78, 0.42, 0), "#23262e", H, rh, r=0.06)
                bloc((0.34, 0.78, 0.78), (x * 0.82, 0.0, 0), "#e2382c", H, rh, r=0.14)
                bloc((0.12, 0.5, 0.5), (x * 1.0, 0.0, 0), "#23262e", H, rh, r=0.05)
        elif a.startswith("echarpe-vent"):  # écharpe soufflée à l'horizontale vers l'arrière : "echarpe-vent-#couleur"
            c = a.split("-")[-1] if "#" in a else "#f1c40f"
            bloc((1.5, 0.42, 1.5), (0, -0.68, 0), c, H, rh, r=0.16)
            for j, x in enumerate((-0.42, 0.42)):
                for i in range(6 - j):
                    bloc((0.56, 0.2, 0.8), (x, -0.62 + 0.1 * math.sin(i * 1.3 + j * 2), -1.0 - i * 0.6), c if i < 5 - j else "#fafafa",
                         H, rh, r=0.05, rot=(0.21 * math.cos(i * 1.3 + j * 2), 0, 0))
        elif a.startswith("chapeau-paille"):
            for (w, h_, y, c) in ((2.5, 0.14, 0.52, "#e3bd62"), (1.46, 0.62, 0.82, "#ecca74"), (1.5, 0.18, 0.62, a.split("-")[-1] if "#" in a else "#b5473c")):
                bloc((w, h_, w), (0, y, 0), c, H, rh, r=0.12, rug=0.95)
        elif a.startswith("chapeau-sorciere"):  # large bord, pointe cassée, ruban : "chapeau-sorciere-#ruban"
            c, c2 = "#4a3270", "#3c2860"
            bloc((2.7, 0.14, 2.6), (0, 0.5, 0), c, H, rh, r=0.06, rug=0.95)
            bloc((1.5, 0.24, 1.46), (0, 0.66, 0), a.split("-")[-1] if "#" in a else "#9ad14f", H, rh, r=0.06, rug=0.95)
            for i, (w, x) in enumerate(((1.42, 0), (1.12, 0.03), (0.82, 0.1), (0.52, 0.26), (0.3, 0.5))):
                bloc((w, 0.52, w), (x, 0.92 + i * 0.4, -0.04 * i), c if i % 2 else c2, H, rh, r=0.14, rot=(0, 0, -0.09 * i), rug=0.95)
        elif a.startswith("coiffe-"):  # fichu noué : "coiffe-#couleur"
            c = a.split("-")[-1]
            bloc((1.48, 0.62, 1.46), (0, 0.5, -0.06), c, H, rh, r=0.2, rug=0.95)
            bloc((1.46, 1.0, 0.34), (0, 0.06, -0.62), c, H, rh, r=0.14, rug=0.95)
            for s in (-1, 1):
                bloc((0.16, 0.95, 0.7), (s * 0.69, 0.06, -0.28), c, H, rh, r=0.06, rug=0.95)
        elif a.startswith("capuche-"):  # capuchon et col : "capuche-#couleur"
            c = a.split("-")[-1]
            bloc((1.56, 0.5, 1.5), (0, 0.6, -0.05), c, H, rh, r=0.2, rug=0.95)
            bloc((1.54, 1.3, 0.36), (0, 0.06, -0.64), c, H, rh, r=0.16, rug=0.95)
            for s in (-1, 1):
                bloc((0.2, 1.3, 1.2), (s * 0.72, 0.04, -0.1), c, H, rh, r=0.08, rug=0.95)
            bloc((2.3, 0.4, 1.4), (0, 3.86, 0), assombrir(c, 0.85), "Spine2", T(), r=0.16, rug=0.95)
        elif a.startswith("casque-fer") or a.startswith("heaume"):
            # casque-fer = chapeau de fer du garde ; heaume-#panache = casque de joueur, visage dégagé, grand panache
            def fer(t_, q, c="#c3ccd8", r=0.12, rot=(0, 0, 0)):
                self.lot.ajouter(geo.bloc_arrondi(t_, min(r, min(t_) / 2 - 0.001), 4), rh @ T(*q) @ R(*rot), matiere(c, 0.38, 0.22), H)
            fer((1.5, 0.6, 1.5), (0, 0.66, 0), r=0.26)
            if a.startswith("casque-fer"):
                fer((2.1, 0.12, 2.1), (0, 0.42, 0), "#9aa5b5", 0.05)
            else:
                fer((1.56, 0.2, 1.56), (0, 0.44, 0), "#e2b23c", 0.07)
                fer((1.5, 1.3, 0.3), (0, 0.0, -0.62), r=0.12)
                for s in (-1, 1):
                    fer((0.18, 1.1, 1.15), (s * 0.7, -0.06, -0.12), r=0.07)
                c = a.split("-")[-1] if "#" in a else "#d8342c"
                for i in range(6):
                    bloc((0.26, 0.62 - 0.03 * i, 0.42), (0, 1.16 - 0.03 * i * i, 0.42 - i * 0.28), c if i % 2 else assombrir(c, 0.85), H, rh, r=0.1, rot=(-0.25 - 0.18 * i, 0, 0), rug=0.95)
        elif a == "cartable":
            g = T(0, 3.05, -0.72)
            bloc((1.35, 1.5, 0.6), (0, 0, 0), "#e07a2e", "Spine2", g, r=0.16)
            bloc((1.38, 0.62, 0.66), (0, 0.48, -0.02), "#b95d1c", "Spine2", g, r=0.14)
            bloc((0.2, 0.3, 0.08), (0, 0.12, -0.35), "#f4d06a", "Spine2", g, r=0.03)
        elif a == "coiffe-infirmiere":
            bloc((1.1, 0.35, 0.9), (0, 0.78, 0.05), "#ffffff", H, rh, r=0.1)
            bloc((0.3, 0.22, 0.05), (0, 0.8, 0.52), "#e74c3c", H, rh, r=0.02)
            bloc((0.08, 0.22, 0.05), (0, 0.8, 0.55), "#ffffff", H, rh, r=0.01)
            bloc((0.22, 0.08, 0.05), (0, 0.8, 0.55), "#ffffff", H, rh, r=0.01)
        elif a == "kepi":
            bloc((1.42, 0.55, 1.42), (0, 0.66, 0), "#1f3a8a", H, rh, r=0.1)
            bloc((1.44, 0.14, 1.44), (0, 0.45, 0), "#c8283a", H, rh, r=0.04)
            bloc((1.05, 0.07, 0.5), (0, 0.38, 0.86), "#111111", H, rh, r=0.03, rug=0.3)
            bloc((0.22, 0.22, 0.05), (0, 0.7, 0.72), "#e8b923", H, rh, r=0.04, rug=0.3)

    # ---------- visage ----------
    def _matiere_visage(self):
        img = bpy.data.images.new(f"visage-{self.nom}", self.n, self.n, alpha=True)
        img.colorspace_settings.name = "sRGB"
        img.alpha_mode = "STRAIGHT"
        self.image_visage = img
        m = bpy.data.materials.new(f"visage-{self.nom}")
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        b.inputs["Roughness"].default_value = 0.65
        b.inputs["Specular IOR Level"].default_value = 0.3
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        tex.interpolation = "Cubic"
        tex.extension = "CLIP"
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs["A"].default_value = (*geo.lineaire(self.peau), 1)
        if self.tenue.get("bronzage"):
            nt.links.new(self._noeud_bronzage(nt), mix.inputs["A"])
        nt.links.new(tex.outputs["Alpha"], mix.inputs["Factor"])
        nt.links.new(tex.outputs["Color"], mix.inputs["B"])
        nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
        # les traits restent lisibles dans l'ombre (comme le visage « dessiné » actuel), sans briller
        em = nt.nodes.new("ShaderNodeMath")
        em.operation = "MULTIPLY"
        em.inputs[1].default_value = 0.7
        nt.links.new(tex.outputs["Alpha"], em.inputs[0])
        nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
        nt.links.new(em.outputs[0], b.inputs["Emission Strength"])
        geo.transparence(m)
        return m

    def _maj_visage(self, expression, frame, graine, regard, parole):
        a = self.cache_visage.image(expression, self.peau, frame, graine, regard, parole)
        if getattr(self, "_derniere_image", None) is a:
            return
        self._derniere_image = a
        px = (a[::-1].astype(np.float32) / 255.0).ravel()
        self.image_visage.pixels.foreach_set(px)
        self.image_visage.update()
        # sans ce signal, Cycles (données persistantes) garde le visage de la 1re image rendue pendant tout le plan :
        # ni clignement, ni bouche qui parle, ni changement d'expression (découvert le 21/12 sur le fil rouge)
        self.image_visage.update_tag()

    # ---------- objet tenu ----------
    def _objet(self, type_, couleur):
        cle = (type_, couleur)
        if cle not in self.objets:
            lot = geo.Lot(f"{self.nom}-{type_}")
            objets.construire(lot, type_, couleur)
            ob = lot.objet(self.col)
            self.objets[cle] = ob
        return self.objets[cle]

    # ---------- pose à une image ----------
    def _mats_procedural(self, P, respire, hoche, rebond):
        """Matrices des os (espace du squelette) pour une pose procédurale (poses.py)."""
        rp = reperes(P, respire, hoche, rebond)
        return {nom: geo.vers_blender(rp[rep] @ self.rest[rep].inverted()) @ self.os_rest[nom]
                for nom, (_, _, _, rep) in OS.items()}, rp

    def _mats_mixamo(self, anim, f, decalage, hoche, rebond):
        """Matrices des os pour l'image f d'un geste Mixamo (voir mixamo.py pour la transposition)."""
        q, h, dirs = mixamo.image(anim, f, decalage)
        mats = {}
        for i, nom in enumerate(OS):
            parent = OS[nom][0]
            r0 = self.os_rest[nom]
            u = r0.col[1].to_3d().normalized()
            # membres : amenés dans la direction de l'os Mixamo. Tronc, tête et pieds : seul le mouvement compte
            # (chez Mixamo l'os de la tête penche vers l'avant et celui du pied vers le bas même au repos :
            # s'aligner dessus faisait piquer du nez et des pieds tous nos personnages, visible de profil)
            c = u.rotation_difference(Vector(dirs[i])) if nom.startswith(("Left", "Right")) and not nom.endswith(("Foot", "ToeBase")) else Quaternion()
            rot = Quaternion(q[i]) @ c @ r0.to_quaternion()
            if parent is None:
                tete = r0.translation + Vector(h) * r0.translation.z
            else:
                tete = (mats[parent] @ self.os_rest[parent].inverted() @ r0).translation
            m = rot.to_matrix().to_4x4()
            m.translation = tete
            mats[nom] = m
        if hoche or rebond != 1:
            mats["Head"] = mats["Head"] @ Matrix.Rotation(hoche, 4, "X") @ Matrix.Diagonal((rebond, rebond, rebond, 1))
        return mats

    def _source(self, anim, f, debut, graine, pose, geste_parole, respire, hoche, rebond):
        """Matrices des os pour le geste `anim` (Mixamo s'il existe, sinon procédural)."""
        if pose is None and mixamo.a_geste(anim):
            # geste lancé pendant le plan : il part de son début (victoire : les bras montent) ;
            # geste tenu depuis le début du plan : départ décalé selon le personnage (foule variée)
            mats = self._mats_mixamo(anim, f - debut, graine * 13 if debut == 0 else 0, hoche, rebond)
            if geste_parole > 0 and anim == "assis" and mixamo.a_geste("parle"):
                # assis qui parle : geste Mixamo « parle » (personnage assis qui discute avec les mains)
                mats = melanger_mats(mats, self._mats_mixamo("parle", f, graine * 13, hoche, rebond), geste_parole)
            elif geste_parole > 0 and anim == "idle":
                # debout qui parle : les bras prennent les gestes de parole procéduraux (le reste du corps garde Mixamo)
                P = gestes_parole(pose_de("idle", f, graine), "idle", 1.0, f, graine)
                bras = self._mats_procedural(P, respire, hoche, rebond)[0]
                mats = melanger_mats(mats, bras, geste_parole * 0.85, os_=BRAS)
            return mats
        P = gestes_parole(pose or pose_de(anim, f, graine), anim, geste_parole, f, graine)
        return self._mats_procedural(P, respire, hoche, rebond)[0]

    def poser(self, frame, position=(0, 0, 0), rotation_y=0.0, anim="idle", expression="neutre", graine=0,
              regard=0.0, parole=0.0, pop=99, pose=None, tient=None, couleur_objet=None, visible=True, opacite=1.0,
              geste_parole=0.0, debut=0, fondu=None, graine_pose=None, allume=0.0):
        """fondu = (geste précédent, début de ce geste, k 0→1) pendant une transition de geste ;
        debut = image où le geste actuel a commencé (gestes Mixamo joués une fois) ;
        graine_pose = graine des gestes (défaut : len de l'id, comme plan.py)."""
        visible = visible and opacite > 0.003
        self.arm.hide_render = not visible
        self.corps.hide_render = not visible
        tr = 1.0 - max(0.0, min(1.0, opacite))
        if self.corps.get("transparence") != tr:
            self.corps["transparence"] = tr
            self.corps.update_tag()
        if self.corps.get("paleur", 0.0) != self.paleur:
            self.corps["paleur"] = self.paleur
            self.corps.update_tag()
        g = graine if graine_pose is None else graine_pose
        respire = math.sin((frame + graine * 7) / 12) * 0.025
        rebond = 1 + math.sin((pop / 12) * math.pi) * 0.09 * (1 - pop / 12) if pop < 12 else 1
        hoche = parole * 0.04 * math.sin(frame * 0.6)
        clip = pose is None and mixamo.a_geste(anim)
        tremble = math.sin(frame * 2.1) * 0.05 if anim == "tremble" and not clip else 0
        e = self.tenue.get("taille", 1) or 1
        racine = T(position[0] + tremble, position[1], position[2]) @ (self.bascule or T()) @ R(0, rotation_y, 0) @ S(e)
        self.arm.matrix_world = geo.vers_blender(racine)

        pose_mat = self._source(anim, frame, debut, g, pose, geste_parole, respire, hoche, rebond)
        if fondu:
            avant, debut_avant, k = fondu
            if k < 1:
                pa = self._source(avant, frame, debut_avant, g, None, geste_parole, respire, hoche, rebond)
                pose_mat = melanger_mats(pa, pose_mat, k)
        # chaque os part du bout de son parent (après un fondu, les positions interpolées divergeraient)
        for nom, (parent, _, _, _) in OS.items():
            if parent is not None:
                pose_mat[nom].translation = (pose_mat[parent] @ self.os_rest[parent].inverted() @ self.os_rest[nom]).translation
        pb = self.arm.pose.bones
        for nom, (parent, _, _, _) in OS.items():
            if parent is None:
                pb[PX + nom].matrix_basis = self.os_rest[nom].inverted() @ pose_mat[nom]
            else:
                ref = pose_mat[parent] @ self.os_rest[parent].inverted() @ self.os_rest[nom]
                pb[PX + nom].matrix_basis = ref.inverted() @ pose_mat[nom]

        self.pose_mat = pose_mat
        if self.numero:
            self.numero.lueur(allume)
        self._maj_visage(expression, frame, graine, regard, parole)

        # objet dans la main droite du code (x > 0, os Left*) ; à deux mains, recentré devant le corps
        for ob in self.objets.values():
            ob.hide_render = True
        if tient and visible:
            ob = self._objet(tient, couleur_objet)
            ob.hide_render = False
            ob["transparence"] = self.corps["transparence"]
            ob["paleur"] = self.paleur
            deux = anim in ("tend", "lit")
            if clip and not deux:
                # suit la main (point de prise au bout de la main), mais reste droit (téléphone, trophée, ballon…)
                main, cote = ("RightHand", -1) if anim in MAIN_DROITE else ("LeftHand", 1)
                delta = geo.CONV_INV @ pose_mat[main] @ self.os_rest[main].inverted() @ geo.CONV
                prise = (delta @ self.rest[("bras", cote)] @ T(0, -2.15, 0.15)).translation
                m = racine @ T(*prise)
            else:
                P = gestes_parole(pose or pose_de(anim, frame, g), anim, geste_parole, frame, g)
                rp = reperes(P, respire, hoche, rebond)
                avant = rp[("bras_avant", 1)]
                m = racine @ rp[("avbras", 1)] @ T(-0.75 if deux else 0, -2.15, 0.25 if deux else 0.15) @ R(avant, 0, 0)
            ob.matrix_world = geo.vers_blender(m)


    def point(self, main):
        """Point d'attache du fil après poser(), repère three du monde : "D" (x > 0) ou "G" = poignet, "M" = entre les paumes."""
        def os_vers(nom, p):
            m = geo.CONV_INV @ self.arm.matrix_world @ self.pose_mat[nom] @ self.os_rest[nom].inverted() @ geo.CONV
            return (m @ Vector((*p, 1))).to_3d()
        if main == "M":
            return (os_vers("LeftHand", (1.52, 1.95, 0.1)) + os_vers("RightHand", (-1.52, 1.95, 0.1))) / 2
        c = 1 if main == "D" else -1
        return os_vers("LeftForeArm" if c == 1 else "RightForeArm", (c * 1.52, 2.46, 0.55))


# gestes Mixamo où l'objet est dans l'autre main (os Right*, x < 0)
MAIN_DROITE = {"telephone"}
BRAS = {f"{c}{n}" for c in ("Left", "Right") for n in ("Shoulder", "Arm", "ForeArm", "Hand")}


def melanger_mats(a, b, k, os_=None):
    """Fondu os par os entre deux poses (k peut dépasser 1 légèrement : geste qui va un peu trop loin).
    os_ : n'appliquer le fondu qu'à ces os (les autres gardent a ; positions recalculées le long de la chaîne)."""
    out = {}
    for nom in a:
        if os_ is not None and nom not in os_:
            out[nom] = a[nom].copy()
            continue
        ma, mb = a[nom], b[nom]
        qa, qb = ma.to_quaternion(), mb.to_quaternion()
        if qa.dot(qb) < 0:
            qb.negate()
        d = qa.rotation_difference(qb)
        ax, ang = d.to_axis_angle()
        q = qa @ Quaternion(ax, ang * k)
        m = q.to_matrix().to_4x4()
        m.translation = ma.translation.lerp(mb.translation, k)
        out[nom] = m
    return out
