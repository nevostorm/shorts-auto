"""
Décors : portage de src/decors/*.tsx (étape 2 : la place ; les 21 autres au chantier 3 de la migration).

Chaque décor = un lot statique (un seul objet Blender) + lumière + ciel + figurants.
Tout est en repère three.js (y en haut) comme le reste du dossier.
"""
import math
import numpy as np
import bpy
from mathutils import Vector

import geo
from geo import T, R, S, matiere
from hasard import random
from personnage import Personnage


def choisir(liste, cle):
    return liste[int(random(cle) * len(liste))]


# ---------------- briques (commun.tsx) ----------------
class Briques:
    """Ajoute des formes dans un lot, avec une pile de repères (comme les <group> de React)."""

    def __init__(self, lot):
        self.lot = lot
        self.pile = [T()]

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

    def bloc(self, t, p=(0, 0, 0), c="#888888", r=0.06, rot=(0, 0, 0), rug=0.85, metal=0.0, emissif=None):
        rr = min(r, min(t) / 2 - 0.001)
        mat = matiere(c, rug, metal, emissif, 1.4 if emissif else 0.0)
        self.lot.ajouter(geo.bloc_arrondi(t, rr, 3), self.m @ T(*p) @ R(*rot), mat)

    def maille(self, forme, p=(0, 0, 0), rot=(0, 0, 0), c="#888888", rug=1.0, metal=0.0):
        self.lot.ajouter(forme, self.m @ T(*p) @ R(*rot), matiere(c, rug, metal))


def lampadaire(b, p, nuit=False, cote=1):
    with b.groupe(p):
        b.bloc((0.5, 0.4, 0.5), (0, 0.2, 0), "#2c3038", r=0.08, rug=0.4, metal=0.4)
        b.bloc((0.22, 6.4, 0.22), (0, 3.3, 0), "#2c3038", r=0.08, rug=0.4, metal=0.4)
        b.bloc((1.4, 0.16, 0.16), (cote * 0.6, 6.45, 0), "#2c3038", r=0.06, rug=0.4, metal=0.4)
        b.bloc((0.7, 0.32, 0.55), (cote * 1.15, 6.3, 0), "#fff0c2" if nuit else "#dcdcdc",
               emissif="#ffd98a" if nuit else None, r=0.1)


# ---------------- maisons (Rue.tsx) ----------------
FACADES = ["#f3eee6", "#ecdcc6", "#dbe6ee", "#f1e2c2", "#ead3d0", "#dfe9d5", "#f6e7a8"]
VOLETS = ["#d9483b", "#2f6fb5", "#3f8f5a", "#e08a2e", "#6b4fa0"]
TOITS = ["#a24b3a", "#7a5a4a", "#5b6470", "#8c3f35"]
STORES = ["#d9483b", "#2f7fd8", "#3f8f5a", "#e8a530"]


def fenetre(b, p, volet, allumee, nuit):
    with b.groupe(p):
        b.bloc((1.5, 1.9, 0.14), c="#fafafa", r=0.05)
        b.bloc((1.22, 1.6, 0.06), (0, 0, 0.06), "#ffd98a" if allumee else "#1a2233" if nuit else "#3d5a80",
               emissif="#ffc46b" if allumee else None, rug=0.15, metal=0.2, r=0.03)
        b.bloc((0.08, 1.6, 0.04), (0, 0, 0.1), "#fafafa", r=0.02)
        b.bloc((1.22, 0.08, 0.04), (0, 0.15, 0.1), "#fafafa", r=0.02)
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
                       emissif="#ffb85a" if nuit else None, rug=0.1, metal=0.2, r=0.03)
                for i in range(7):
                    b.bloc((0.7, 0.12, 1.3), (-1.2 + i * 0.7, 3.15, 0.55), "#fafafa" if i % 2 else store, rot=(0.35, 0, 0), r=0.03)
                b.bloc((4.8, 0.55, 0.12), (0.9, 3.65, 0.02), store, r=0.05)
                b.bloc((1.2, 2.3, 0.14), (-2.6, 1.15 + 0.1, 0), "#6b4a35", r=0.05)
            else:
                b.bloc((1.5, 2.6, 0.16), (-W / 4, 1.3 + 0.2, 0), "#fafafa", r=0.05)
                b.bloc((1.2, 2.4, 0.1), (-W / 4, 1.3 + 0.1, 0.06), volet, r=0.04)
                b.maille(geo.sphere(0.07, 12, 8), (-W / 4 + 0.4, 1.4, 0.14), c="#e8b923", rug=0.3, metal=0.6)
                b.bloc((1.9, 0.2, 0.7), (-W / 4, 0.1, 0.3), "#c9c4bc", r=0.04)
                fenetre(b, (W / 4, 1.8, 0), volet, nuit, nuit and random(f"w0{seed}") > 0.4)
        for e in range(etages - 1):
            for dx in (-W / 4, W / 4):
                # clé identique au code TS : `w${seed}-${e}-${dx}` (dx affiché comme en JS : 1.85 / -1.85)
                fenetre(b, (dx, 4.9 + e * 3, fz), volet, nuit and random(f"w{seed}-{e}-{_js(dx)}") > 0.45, nuit)


def _js(v):
    return str(int(v)) if float(v).is_integer() else repr(v)


def fanions(b, de, a, n=14):
    couleurs = ["#e74c3c", "#f1c40f", "#2ecc71", "#3498db", "#9b59b6", "#ffffff"]
    ang = math.atan2(a[2] - de[2], a[0] - de[0])
    for i in range(n):
        k = (i + 0.5) / n
        fl = math.sin(k * math.pi) * 1.2
        pt = (de[0] + (a[0] - de[0]) * k, de[1] + (a[1] - de[1]) * k - fl, de[2] + (a[2] - de[2]) * k)
        b.maille(geo.cylindre(0, 0.32, 0.7, 3), pt, (0, -ang, math.pi), couleurs[i % len(couleurs)], rug=0.7)


def fontaine(b, p):
    with b.groupe(p):
        b.maille(geo.cylindre(3.2, 3.4, 1, 40), (0, 0.5, 0), c="#d8d2c6", rug=0.8)
        b.maille(geo.cylindre(2.9, 2.9, 0.1, 40), (0, 0.95, 0), c="#5fb3e0", rug=0.1, metal=0.1)
        b.maille(geo.cylindre(0.35, 0.5, 2.2, 20), (0, 2, 0), c="#d8d2c6")
        b.maille(geo.cylindre(1.3, 0.6, 0.5, 24), (0, 3.1, 0), c="#d8d2c6")


# ---------------- textures (textures.ts) ----------------
def _lin(c):
    c = np.asarray(c, float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def _hex(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def _teinte(h, v):
    """THREE.Color(h).multiplyScalar(v).getHexString() : multiplication en linéaire, arrondi en sRGB 8 bits."""
    return np.round(_srgb(_lin(_hex(h)) * v) * 255) / 255


def texture_paves(teinte="#c9c2b5"):
    img = np.zeros((512, 512, 3))
    img[:] = _hex("#8f887c")
    for r in range(8):
        for i in range(-1, 9):
            v = 0.9 + random(f"pv{r}{i}") * 0.16
            x0 = i * 64 + (r % 2) * 32 + 3
            y0 = r * 64 + 3
            img[y0:y0 + 58, max(0, x0):max(0, x0 + 58)] = _teinte(teinte, v)
    return img


def image_bpy(nom, rgb):
    h, w = rgb.shape[:2]
    im = bpy.data.images.new(nom, w, h, alpha=False)
    im.colorspace_settings.name = "sRGB"
    px = np.concatenate([rgb[::-1], np.ones((h, w, 1))], axis=2).astype(np.float32)
    im.pixels.foreach_set(px.ravel())
    im.pack()
    return im


def sol(collection, taille, p, image, repet, rug=0.85):
    """Plan horizontal texturé (Sol de mobilier.tsx) : texture répétée `repet` fois sur la taille."""
    l, h = taille
    me = bpy.data.meshes.new("sol")
    me.from_pydata([(-l / 2, -h / 2, 0), (l / 2, -h / 2, 0), (l / 2, h / 2, 0), (-l / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    ob = bpy.data.objects.new("sol", me)
    collection.objects.link(ob)
    ob.matrix_world = geo.vers_blender(T(*p))  # plan xz de three = plan xy de Blender
    m = bpy.data.materials.new("sol")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = rug
    bsdf.inputs["Specular IOR Level"].default_value = 0.3
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (repet[0] / 2, repet[1] / 2, 0)
    mp.inputs["Scale"].default_value = (repet[0] / l, repet[1] / h, 1)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = image
    tex.interpolation = "Cubic"
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    me.materials.append(m)
    return ob


# ---------------- ciel et lumière ----------------
def ciel(scene, haut, horizon, sol_hemi="#9a8f80", ciel_hemi="#dfefff", force_hemi=1.25, force_vu=1.0):
    """Fond vu par la caméra = dégradé à l'écran (comme scene.background de three : haut -> horizon à 75 %).
    Lumière du ciel = hemisphereLight (couleur du ciel vers le haut, du sol vers le bas)."""
    w = bpy.data.worlds.new("ciel")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    sortie = nt.nodes["World Output"]
    # lumière : mélange sol/ciel selon la direction (0,5·n.y + 0,5 de three)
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
    # fond vu : dégradé en coordonnées écran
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


def lumiere_jour(scene, collection, reglages):
    ciel(scene, "#4d9fea", "#d4ebfa", force_hemi=1.25 * reglages.get("hemi", 1.0))
    soleil(collection, (14, 24, 18), 2.6 * reglages.get("soleil", 1.0), "#fff3df", reglages.get("angle_soleil", 3.0))


# ---------------- figurants (figurants.ts) ----------------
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
            # Remotion : graine 0 pour tous les figurants (respiration et clignements synchrones)
            p.poser(frame, g["pos"], g["rot"], g["anim"], g["expr"], graine=0)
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


# ---------------- décors ----------------
class Decor:
    def __init__(self, scene, collection):
        self.scene = scene
        self.col = collection
        self.lot = geo.Lot("decor")
        self.b = Briques(self.lot)
        self.foule = None
        self.nuit = False

    def finir(self):
        self.objet = self.lot.objet(self.col)

    def poser(self, frame):
        if self.foule:
            self.foule.poser(frame)


def place(scene, collection, nuit=False, foule=16, humeur=None, reglages=None, n_visage_foule=256, foule_animee=True):
    reglages = reglages or {}
    d = Decor(scene, collection)
    d.nuit = nuit
    b = d.b
    if nuit:
        raise NotImplementedError("place-nuit : chantier 3")
    lumiere_jour(scene, collection, reglages)
    sol(collection, (100, 100), (0, 0, -10), image_bpy("paves", texture_paves()), (22, 22))
    for i, x in enumerate((-15, -7.5, 0, 7.5, 15)):
        maison(b, x, -22, 40 + i, nuit, 1, rotY=0)
    maison(b, -21, -12, 50, nuit, -1)
    maison(b, 21, -12, 51, nuit, 1)
    fontaine(b, (0, 0, -14))
    fanions(b, (-14, 9, -8), (14, 9, -8))
    fanions(b, (-14, 8.5, -16), (14, 8.5, -16))
    lampadaire(b, (-11, 0, -4), nuit, 1)
    lampadaire(b, (11, 0, -4), nuit, -1)
    d.finir()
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
    if gens:
        d.foule = Foule(collection, gens, n_visage_foule, foule_animee)
    return d


DECORS = {"place": place}
