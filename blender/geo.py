"""
Géométrie de base pour Blender, dans le repère three.js du projet (y en haut, z vers la caméra).

Toutes les formes (blocs arrondis, sphères, cylindres…) sont calculées ici avec leurs normales
exactes, puis regroupées dans des « lots » (un lot = un objet Blender, plusieurs matières).
La conversion vers le repère Blender (z en haut) se fait une seule fois, à la création de l'objet.
"""
import math
import numpy as np
import bpy
from mathutils import Matrix, Euler, Vector

# three (x, y, z) -> Blender (x, -z, y)
CONV = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
CONV_INV = CONV.inverted()
_C3 = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)


# ---------- transformations (repère three) ----------
def T(x=0.0, y=0.0, z=0.0):
    return Matrix.Translation((x, y, z))


def R(x=0.0, y=0.0, z=0.0):
    """Rotation façon three.js (Euler 'XYZ' : matrice = Rx · Ry · Rz)."""
    return Euler((x, y, z), "XYZ").to_matrix().to_4x4()


def S(sx, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return Matrix.Diagonal((sx, sy, sz, 1.0))


def vers_blender(m):
    """Matrice exprimée en repère three -> même transformation en repère Blender."""
    return CONV @ m @ CONV_INV


# ---------- couleurs ----------
def lineaire(h):
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]


def assombrir(h, f):
    h = h.lstrip("#")
    return "#" + "".join(f"{max(0, min(255, round(int(h[i:i + 2], 16) * f))):02x}" for i in (0, 2, 4))


# ---------- matières ----------
_mats = {}


def matiere(c, rugosite=0.75, metal=0.0, emission=None, force_emission=0.0, basique=False):
    """Matière principled partagée (une par combinaison de réglages)."""
    cle = (c, round(rugosite, 3), round(metal, 3), emission, round(force_emission, 3), basique)
    if cle in _mats:
        return _mats[cle]
    m = bpy.data.materials.new(f"{c}-{rugosite:.2f}")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lineaire(c), 1)
    b.inputs["Roughness"].default_value = rugosite
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = 0.3
    if basique:
        # équivalent de meshBasicMaterial : couleur pleine, peu sensible à la lumière
        b.inputs["Emission Color"].default_value = (*lineaire(c), 1)
        b.inputs["Emission Strength"].default_value = 0.6
    elif emission:
        b.inputs["Emission Color"].default_value = (*lineaire(emission), 1)
        b.inputs["Emission Strength"].default_value = force_emission
    transparence(m)
    _mats[cle] = m
    return m


_BROUILLARD = {"couleur": "#ffffff", "pres": 1e8, "loin": 2e8, "haut": -1e8, "bas": -2e8, "nappe": None}


def regler_brouillard(couleur, pres, loin, haut=-1e8, bas=-2e8, nappe=None):
    """Brouillard linéaire de three.js (THREE.Fog) : smoothstep(pres, loin, profondeur vue), vu par la caméra
    seulement. Réglé par le décor ; vaut pour toutes les matières (groupe de nœuds partagé).
    `haut` / `bas` : brume d'altitude (décor des falaises) ; nulle au-dessus de y = haut, totale sous y = bas.
    `nappe` : brume de mer (décor océan), à demander AVANT la première matière : {pres, loin, haut, bas, force, relief, derive: [x, z]} ;
    couche basse aux bords irréguliers, qui s'épaissit avec la distance et laisse dépasser les toits."""
    _BROUILLARD.update(couleur=couleur, pres=pres, loin=loin, haut=haut, bas=bas, nappe=nappe)
    g = bpy.data.node_groups.get("brouillard")
    if g:
        _regler_groupe(g)


def _regler_groupe(g):
    g.nodes["couleur"].outputs[0].default_value = (*lineaire(_BROUILLARD["couleur"]), 1)
    g.nodes["profondeur"].inputs["From Min"].default_value = _BROUILLARD["pres"]
    g.nodes["profondeur"].inputs["From Max"].default_value = _BROUILLARD["loin"]
    g.nodes["altitude"].inputs["From Min"].default_value = -_BROUILLARD["haut"]
    g.nodes["altitude"].inputs["From Max"].default_value = -_BROUILLARD["bas"]
    n = _BROUILLARD["nappe"]
    if "n-force" in g.nodes:
        n = n or {"force": 0}
        g.nodes["n-force"].inputs[1].default_value = n.get("force", 1)
        g.nodes["n-prof"].inputs["From Min"].default_value = n.get("pres", 20)
        g.nodes["n-prof"].inputs["From Max"].default_value = n.get("loin", 120)
        g.nodes["n-alt"].inputs["From Min"].default_value = -n.get("haut", 6)
        g.nodes["n-alt"].inputs["From Max"].default_value = -n.get("bas", -2)
        g.nodes["n-relief"].inputs[1].default_value = n.get("relief", 8)
        dx, dz = n.get("derive", (0, 0))
        g.nodes["n-place"].inputs["Location"].default_value = (dx, -dz, 0)


def _groupe_brouillard():
    g = bpy.data.node_groups.get("brouillard")
    if g:
        return g
    g = bpy.data.node_groups.new("brouillard", "ShaderNodeTree")
    g.interface.new_socket("Shader", in_out="INPUT", socket_type="NodeSocketShader")
    g.interface.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    n = g.nodes
    ent = n.new("NodeGroupInput")
    sor = n.new("NodeGroupOutput")
    cam = n.new("ShaderNodeCameraData")
    mr = n.new("ShaderNodeMapRange")
    mr.name = "profondeur"
    mr.interpolation_type = "SMOOTHSTEP"
    lp = n.new("ShaderNodeLightPath")
    mul = n.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    coul = n.new("ShaderNodeRGB")
    coul.name = "couleur"
    em = n.new("ShaderNodeEmission")
    mix = n.new("ShaderNodeMixShader")
    g.links.new(cam.outputs["View Z Depth"], mr.inputs["Value"])
    pos = n.new("ShaderNodeNewGeometry")
    sep = n.new("ShaderNodeSeparateXYZ")
    neg = n.new("ShaderNodeMath")
    neg.operation = "MULTIPLY"
    neg.inputs[1].default_value = -1.0
    alt = n.new("ShaderNodeMapRange")
    alt.name = "altitude"
    alt.interpolation_type = "SMOOTHSTEP"
    maxi = n.new("ShaderNodeMath")
    maxi.operation = "MAXIMUM"
    g.links.new(pos.outputs["Position"], sep.inputs[0])
    g.links.new(sep.outputs["Z"], neg.inputs[0])
    g.links.new(neg.outputs[0], alt.inputs["Value"])
    g.links.new(mr.outputs["Result"], maxi.inputs[0])
    g.links.new(alt.outputs["Result"], maxi.inputs[1])
    total = maxi.outputs[0]
    if _BROUILLARD["nappe"]:
        def noeud(type_, nom, op=None):
            q = n.new(type_)
            q.name = nom
            if op:
                q.operation = op
            return q
        place = noeud("ShaderNodeMapping", "n-place")
        place.inputs["Scale"].default_value = (0.028, 0.028, 0.05)
        bruit = noeud("ShaderNodeTexNoise", "n-bruit")
        bruit.inputs["Scale"].default_value = 1.0
        bruit.inputs["Detail"].default_value = 2.0
        centre = noeud("ShaderNodeMath", "n-centre", "SUBTRACT")
        centre.inputs[1].default_value = 0.5
        relief = noeud("ShaderNodeMath", "n-relief", "MULTIPLY")
        hauteur = noeud("ShaderNodeMath", "n-hauteur", "SUBTRACT")
        alt2, prof2 = noeud("ShaderNodeMapRange", "n-alt"), noeud("ShaderNodeMapRange", "n-prof")
        alt2.interpolation_type = prof2.interpolation_type = "SMOOTHSTEP"
        prod, force = noeud("ShaderNodeMath", "n-prod", "MULTIPLY"), noeud("ShaderNodeMath", "n-force", "MULTIPLY")
        i1, i2 = noeud("ShaderNodeMath", "n-i1", "SUBTRACT"), noeud("ShaderNodeMath", "n-i2", "SUBTRACT")
        reste, fin = noeud("ShaderNodeMath", "n-reste", "MULTIPLY"), noeud("ShaderNodeMath", "n-fin", "SUBTRACT")
        for q in (i1, i2, fin):
            q.inputs[0].default_value = 1.0
        g.links.new(pos.outputs["Position"], place.inputs["Vector"])
        g.links.new(place.outputs[0], bruit.inputs["Vector"])
        g.links.new(bruit.outputs[0], centre.inputs[0])
        g.links.new(centre.outputs[0], relief.inputs[0])
        g.links.new(neg.outputs[0], hauteur.inputs[0])       # -y ...
        g.links.new(relief.outputs[0], hauteur.inputs[1])    # ... moins le relief : le dessus de la nappe ondule
        g.links.new(hauteur.outputs[0], alt2.inputs["Value"])
        g.links.new(cam.outputs["View Z Depth"], prof2.inputs["Value"])
        g.links.new(alt2.outputs["Result"], prod.inputs[0])
        g.links.new(prof2.outputs["Result"], prod.inputs[1])
        g.links.new(prod.outputs[0], force.inputs[0])
        g.links.new(maxi.outputs[0], i1.inputs[1])
        g.links.new(force.outputs[0], i2.inputs[1])
        g.links.new(i1.outputs[0], reste.inputs[0])
        g.links.new(i2.outputs[0], reste.inputs[1])
        g.links.new(reste.outputs[0], fin.inputs[1])
        total = fin.outputs[0]
    g.links.new(total, mul.inputs[0])
    g.links.new(lp.outputs["Is Camera Ray"], mul.inputs[1])
    g.links.new(coul.outputs[0], em.inputs["Color"])
    g.links.new(mul.outputs[0], mix.inputs["Fac"])
    g.links.new(ent.outputs[0], mix.inputs[1])
    g.links.new(em.outputs[0], mix.inputs[2])
    g.links.new(mix.outputs[0], sor.inputs[0])
    _regler_groupe(g)
    return g


def _une_couche(nt, fac):
    """Objet à moitié transparent : seule la surface la plus proche se voit (sinon on voit tous les blocs du corps
    empilés, comme aux rayons X). Sans effet sur un objet opaque (fac = 0)."""
    lp = nt.nodes.new("ShaderNodeLightPath")
    g = nt.nodes.new("ShaderNodeNewGeometry")

    def calcul(op, x, y):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((x, y)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    cache = calcul("MAXIMUM", calcul("GREATER_THAN", lp.outputs["Transparent Depth"], 0.5), g.outputs["Backfacing"])
    return calcul("MAXIMUM", fac, calcul("MULTIPLY", cache, calcul("GREATER_THAN", fac, 0.002)))


def transparence(m):
    """Opacité réglable par objet : propriété « transparence » de l'objet (0 = opaque, 1 = invisible).
    Une matière est partagée entre objets ; chaque objet garde sa propre valeur (opacite / fondu des plans).
    Ajoute aussi le brouillard du décor (avant la transparence : un objet invisible ne laisse pas de brume)."""
    nt = m.node_tree
    sortie = nt.nodes["Material Output"]
    shader = sortie.inputs["Surface"].links[0].from_socket
    gb = nt.nodes.new("ShaderNodeGroup")
    gb.node_tree = _groupe_brouillard()
    nt.links.new(shader, gb.inputs[0])
    shader = gb.outputs[0]
    # « paleur » (0 à 1) : l'objet perd ses couleurs, vers un gris bleuté (série « Passant » : qui ne sert à rien s'efface)
    pal = nt.nodes.new("ShaderNodeAttribute")
    pal.attribute_type = "OBJECT"
    pal.attribute_name = "paleur"
    gris = nt.nodes.new("ShaderNodeBsdfDiffuse")
    gris.inputs["Color"].default_value = (*lineaire("#c9d6ea"), 1)
    mp = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(pal.outputs["Fac"], mp.inputs["Fac"])
    nt.links.new(shader, mp.inputs[1])
    nt.links.new(gris.outputs[0], mp.inputs[2])
    shader = mp.outputs[0]
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_type = "OBJECT"
    attr.attribute_name = "transparence"
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(_une_couche(nt, attr.outputs["Fac"]), mix.inputs["Fac"])
    nt.links.new(shader, mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], sortie.inputs["Surface"])


# ---------- formes (sommets, normales, faces) en coordonnées locales ----------
_cache_formes = {}


def _grille_axe(h, r, seg, coupes=()):
    """Positions de la grille le long d'un axe de demi-longueur h, arrondi r."""
    if r <= 1e-4 or seg == 0:
        pts = [-h, h]
    else:
        pts = [-h + r - r * math.cos(math.pi / 2 * k / seg) for k in range(seg + 1)]
        pts += [h - r + r * math.sin(math.pi / 2 * k / seg) for k in range(seg + 1)]
    pts += [c for c in coupes if -h < c < h]
    return sorted(set(round(p, 6) for p in pts))


def bloc_arrondi(t, r, seg=4, coupes_y=()):
    """Boîte arrondie (comme RoundedBox de drei) : sommets, normales exactes, quads."""
    cle = ("bloc", tuple(round(v, 5) for v in t), round(r, 5), seg, tuple(coupes_y))
    if cle in _cache_formes:
        return _cache_formes[cle]
    hx, hy, hz = t[0] / 2, t[1] / 2, t[2] / 2
    r = max(0.0, min(r, min(hx, hy, hz) - 0.0005))
    gx, gy, gz = _grille_axe(hx, r, seg), _grille_axe(hy, r, seg, coupes_y), _grille_axe(hz, r, seg)
    ix, iy, iz = hx - r, hy - r, hz - r
    V, N, F = [], [], []

    def face(axe, signe, ga, gb):
        # axe fixé à ±demi-longueur, grille sur les deux autres axes
        base = len(V)
        for a in ga:
            for b in gb:
                p = [0.0, 0.0, 0.0]
                autres = [k for k in range(3) if k != axe]
                p[axe] = signe * (hx, hy, hz)[axe]
                p[autres[0]] = a
                p[autres[1]] = b
                q = [max(-ix, min(ix, p[0])), max(-iy, min(iy, p[1])), max(-iz, min(iz, p[2]))]
                d = [p[0] - q[0], p[1] - q[1], p[2] - q[2]]
                lg = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2)
                if lg < 1e-9:
                    n = [0.0, 0.0, 0.0]
                    n[axe] = float(signe)
                    v = p
                else:
                    n = [d[0] / lg, d[1] / lg, d[2] / lg]
                    v = [q[0] + n[0] * r, q[1] + n[1] * r, q[2] + n[2] * r]
                V.append(v)
                N.append(n)
        nb = len(gb)
        for i in range(len(ga) - 1):
            for j in range(nb - 1):
                a0 = base + i * nb + j
                quad = [a0, a0 + nb, a0 + nb + 1, a0 + 1]
                # orientation : normale vers l'extérieur
                if (signe > 0) == (axe == 1):
                    quad.reverse()
                F.append(quad)

    face(0, 1, gy, gz)
    face(0, -1, gy, gz)
    face(1, 1, gx, gz)
    face(1, -1, gx, gz)
    face(2, 1, gx, gy)
    face(2, -1, gx, gy)
    res = (np.array(V), np.array(N), F)
    _cache_formes[cle] = res
    return res


def sphere(rayon, seg_l=24, seg_h=16, theta=math.pi):
    """Comme SphereGeometry ; `theta` = thetaLength (math.pi / 2 : demi-sphère haute)."""
    cle = ("sphere", rayon, seg_l, seg_h, theta)
    if cle in _cache_formes:
        return _cache_formes[cle]
    V, N, F = [], [], []
    for i in range(seg_h + 1):
        th = theta * i / seg_h
        for j in range(seg_l + 1):
            ph = 2 * math.pi * j / seg_l
            n = [-math.cos(ph) * math.sin(th), math.cos(th), math.sin(ph) * math.sin(th)]
            N.append(n)
            V.append([rayon * c for c in n])
    w = seg_l + 1
    for i in range(seg_h):
        for j in range(seg_l):
            a = i * w + j
            F.append([a, a + w, a + w + 1, a + 1])
    res = (np.array(V), np.array(N), F)
    _cache_formes[cle] = res
    return res


def cylindre(r_haut, r_bas, hauteur, seg=16, bouchons=True, theta=2 * math.pi):
    """Comme CylinderGeometry (axe y). r_haut = 0 donne un cône ; `theta` = thetaLength (depuis +z, vers +x)."""
    cle = ("cyl", r_haut, r_bas, hauteur, seg, bouchons, theta)
    if cle in _cache_formes:
        return _cache_formes[cle]
    V, N, F = [], [], []
    h2 = hauteur / 2
    pente = (r_bas - r_haut) / hauteur
    for j in range(seg + 1):
        a = theta * j / seg
        s, c = math.sin(a), math.cos(a)
        n = np.array([s, pente, c])
        n = n / np.linalg.norm(n)
        V.append([r_haut * s, h2, r_haut * c])
        N.append(n)
        V.append([r_bas * s, -h2, r_bas * c])
        N.append(n)
    for j in range(seg):
        a = 2 * j
        F.append([a, a + 1, a + 3, a + 2])
    if bouchons:
        for y, rr, ny in ((h2, r_haut, 1), (-h2, r_bas, -1)):
            if rr <= 0:
                continue
            base = len(V)
            n_b = seg if theta >= 2 * math.pi - 1e-6 else seg + 1
            if n_b > seg:  # secteur : le centre ferme la part
                V.append([0, y, 0])
                N.append([0, ny, 0])
            for j in range(seg if n_b == seg else seg + 1):
                a = theta * j / seg
                V.append([rr * math.sin(a), y, rr * math.cos(a)])
                N.append([0, ny, 0])
            f = list(range(base, len(V)))
            F.append(f if ny > 0 else f[::-1])
    res = (np.array(V), np.array(N), F)
    _cache_formes[cle] = res
    return res


def tore(r, tube, seg_r=8, seg_t=24, arc=2 * math.pi):
    """Comme TorusGeometry (plan xy) ; `arc` = longueur de l'arc."""
    V, N, F = [], [], []
    for i in range(seg_r + 1):
        v = 2 * math.pi * i / seg_r
        for j in range(seg_t + 1):
            u = arc * j / seg_t
            c = np.array([r * math.cos(u), r * math.sin(u), 0])
            p = np.array([(r + tube * math.cos(v)) * math.cos(u), (r + tube * math.cos(v)) * math.sin(u), tube * math.sin(v)])
            V.append(p)
            n = p - c
            N.append(n / np.linalg.norm(n))
    w = seg_t + 1
    for i in range(seg_r):
        for j in range(seg_t):
            a = i * w + j
            F.append([a, a + 1, a + w + 1, a + w])
    return np.array(V), np.array(N), F


def octaedre(r):
    P = [(r, 0, 0), (-r, 0, 0), (0, r, 0), (0, -r, 0), (0, 0, r), (0, 0, -r)]
    tri = [(0, 2, 4), (0, 4, 3), (0, 3, 5), (0, 5, 2), (1, 2, 5), (1, 5, 3), (1, 3, 4), (1, 4, 2)]
    V, N, F = [], [], []
    for t in tri:
        a, b, c = (np.array(P[k], float) for k in t)
        n = np.cross(b - a, c - a)
        n /= np.linalg.norm(n)
        base = len(V)
        V += [a, b, c]
        N += [n, n, n]
        F.append([base, base + 1, base + 2])
    return np.array(V), np.array(N), F


def capsule(rayon, longueur, seg_cap=6, seg=14):
    """Comme CapsuleGeometry (axe y)."""
    V, N, F = [], [], []
    anneaux = []
    for i in range(seg_cap + 1):  # demi-sphère haute
        th = math.pi / 2 * i / seg_cap
        anneaux.append((longueur / 2, th))
    for i in range(seg_cap + 1):  # demi-sphère basse
        th = math.pi / 2 + math.pi / 2 * i / seg_cap
        anneaux.append((-longueur / 2, th))
    for yc, th in anneaux:
        for j in range(seg + 1):
            ph = 2 * math.pi * j / seg
            n = [math.sin(th) * math.sin(ph), math.cos(th), math.sin(th) * math.cos(ph)]
            N.append(n)
            V.append([rayon * n[0], yc + rayon * n[1], rayon * n[2]])
    w = seg + 1
    for i in range(len(anneaux) - 1):
        for j in range(seg):
            a = i * w + j
            F.append([a, a + w, a + w + 1, a + 1])
    return np.array(V), np.array(N), F


def disque(rayon, seg=32, debut=0.0, longueur=2 * math.pi):
    """Comme CircleGeometry (plan xy, normale +z)."""
    V = [[0, 0, 0]]
    for j in range(seg + 1):
        a = debut + longueur * j / seg
        V.append([rayon * math.cos(a), rayon * math.sin(a), 0])
    N = [[0, 0, 1]] * len(V)
    F = [[0, j, j + 1] for j in range(1, seg + 1)]
    return np.array(V, float), np.array(N, float), F


def anneau(r_int, r_ext, seg=4, debut=0.0):
    """Comme RingGeometry (plan xy)."""
    V = []
    for j in range(seg + 1):
        a = debut + 2 * math.pi * j / seg
        V.append([r_int * math.cos(a), r_int * math.sin(a), 0])
        V.append([r_ext * math.cos(a), r_ext * math.sin(a), 0])
    N = [[0, 0, 1]] * len(V)
    F = [[2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2] for j in range(seg)]
    return np.array(V, float), np.array(N, float), F


def plan(l, h):
    """Comme PlaneGeometry (plan xy, normale +z)."""
    V = [[-l / 2, -h / 2, 0], [l / 2, -h / 2, 0], [l / 2, h / 2, 0], [-l / 2, h / 2, 0]]
    return np.array(V, float), np.array([[0, 0, 1]] * 4, float), [[0, 1, 2, 3]]


def boite(t):
    return bloc_arrondi(t, 0.0, 0)


# ---------- lot : accumulation de formes -> un objet Blender ----------
class Lot:
    def __init__(self, nom):
        self.nom = nom
        self.V, self.N, self.F, self.M, self.G = [], [], [], [], []
        self.nb = 0
        self.mats = []
        self.groupes = []
        self.uv = []  # (indice de face, coordonnées uv par coin) pour les faces texturées

    def _mat(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def ajouter(self, forme, matrice, mat, groupe=None, filtre_face=None):
        """forme = (V, N, F) ; matrice en repère three (4x4) ; mat = matière Blender.
        filtre_face(normale_locale) -> autre matière ou None : permet de texturer certaines faces."""
        V, N, F = forme
        m = np.array(matrice)
        Vt = V @ m[:3, :3].T + m[:3, 3]
        # normales : inverse transposée
        nm = np.linalg.inv(m[:3, :3]).T
        Nt = N @ nm.T
        Nt /= np.maximum(np.linalg.norm(Nt, axis=1, keepdims=True), 1e-12)
        mi = self._mat(mat)
        # groupe : nom d'os (tous les sommets) ou fonction(sommets locaux) -> nom d'os par sommet
        if groupe is None:
            gi = None
        else:
            noms = groupe(V) if callable(groupe) else [groupe] * len(V)
            for g in noms:
                if g not in self.groupes:
                    self.groupes.append(g)
            gi = np.array([self.groupes.index(g) for g in noms], dtype=np.int32)
        base = self.nb
        self.V.append(Vt)
        self.N.append(Nt)
        for f in F:
            idx = [base + k for k in f]
            mf = mi
            if filtre_face is not None:
                nl = np.mean(N[list(f)], axis=0)
                autre = filtre_face(nl, V[list(f)])
                if autre is not None:
                    mf = self._mat(autre[0])
                    self.uv.append((len(self.F), autre[1]))
            self.F.append(idx)
            self.M.append(mf)
        self.G.append((base, len(V), gi))
        self.nb += len(V)

    def objet(self, collection, armature=None):
        """Crée l'objet Blender (repère Blender)."""
        V = np.concatenate(self.V) @ _C3.T if self.V else np.zeros((0, 3))
        N = np.concatenate(self.N) @ _C3.T if self.N else np.zeros((0, 3))
        me = bpy.data.meshes.new(self.nom)
        me.vertices.add(len(V))
        me.vertices.foreach_set("co", V.astype(np.float32).ravel())
        nbc = sum(len(f) for f in self.F)
        me.loops.add(nbc)
        me.polygons.add(len(self.F))
        boucles = np.fromiter((k for f in self.F for k in f), dtype=np.int32, count=nbc)
        me.loops.foreach_set("vertex_index", boucles)
        tailles = np.array([len(f) for f in self.F], dtype=np.int32)
        debuts = np.concatenate(([0], np.cumsum(tailles)[:-1])).astype(np.int32)
        me.polygons.foreach_set("loop_start", debuts)
        me.polygons.foreach_set("material_index", np.array(self.M, dtype=np.int32))
        me.polygons.foreach_set("use_smooth", np.ones(len(self.F), dtype=bool))
        me.update(calc_edges=True)
        me.validate(clean_customdata=False)
        me.normals_split_custom_set_from_vertices([tuple(n) for n in N])
        if self.uv:
            couche = me.uv_layers.new(name="UVMap")
            data = np.zeros((nbc, 2), dtype=np.float32)
            for fi, coords in self.uv:
                d = debuts[fi]
                data[d:d + len(coords)] = coords
            couche.data.foreach_set("uv", data.ravel())
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(self.nom, me)
        collection.objects.link(ob)
        if armature is not None:
            for g in self.groupes:
                ob.vertex_groups.new(name=g)
            for base, n, gi in self.G:
                if gi is None:
                    continue
                for k in np.unique(gi):
                    idx = (np.nonzero(gi == k)[0] + base).tolist()
                    ob.vertex_groups[int(k)].add(idx, 1.0, "REPLACE")
            mod = ob.modifiers.new("squelette", "ARMATURE")
            mod.object = armature
            ob.parent = armature
        return ob
