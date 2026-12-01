"""
Essai de rendu Blender (Cycles) : mêmes personnages en blocs que le projet, trois plans de test.
  python3 scene.py <plan: place|chambre|grosplan> <sortie.png> [largeur] [echantillons]
"""
import sys, math, random
from pathlib import Path
import bpy, bmesh
from mathutils import Vector, Euler
from PIL import Image, ImageDraw

ICI = Path(__file__).parent
PLAN = sys.argv[1]
SORTIE = sys.argv[2]
LARGEUR = int(sys.argv[3]) if len(sys.argv) > 3 else 540
ECH = int(sys.argv[4]) if len(sys.argv) > 4 else 64
random.seed(4)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
col = scene.collection

# ---------- utilitaires ----------
def hexa(h, a=1.0):
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (*lin, a)

_mats = {}
def mat(couleur, rug=0.55, spec=0.35, sss=0.0):
    k = (couleur, rug, spec, sss)
    if k in _mats:
        return _mats[k]
    m = bpy.data.materials.new(couleur)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hexa(couleur)
    b.inputs["Roughness"].default_value = rug
    b.inputs["Specular IOR Level"].default_value = spec
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.3, 0.15, 0.1)
        b.inputs["Subsurface Scale"].default_value = 0.05
    _mats[k] = m
    return m

def three(p):
    """Coordonnées three.js (y en haut, z vers la caméra) -> Blender (z en haut, -y vers la caméra)."""
    return Vector((p[0], -p[2], p[1]))

def bloc(t, p=(0, 0, 0), c="#888888", r=0.1, parent=None, rot=(0, 0, 0), rug=0.55, m=None, segments=4):
    """Bloc arrondi : t et p en repère three.js, relatifs au parent."""
    sx, sy, sz = t[0], t[2], t[1]
    me = bpy.data.meshes.new("bloc")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= sx; v.co.y *= sy; v.co.z *= sz
    bm.to_mesh(me); bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    o = bpy.data.objects.new("bloc", me)
    col.objects.link(o)
    o.location = three(p)
    o.rotation_euler = Euler((rot[0], -rot[2], rot[1]))
    rr = min(r, min(t) / 2 - 0.002)
    if rr > 0.004:
        bev = o.modifiers.new("arrondi", "BEVEL")
        bev.width = rr
        bev.segments = segments
        bev.limit_method = "NONE"
        bev.harden_normals = False
    o.data.materials.append(m or mat(c, rug))
    if parent:
        o.parent = parent
    return o

def pivot(p=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    e = bpy.data.objects.new("pivot", None)
    col.objects.link(e)
    e.location = three(p)
    e.rotation_euler = Euler((rot[0], -rot[2], rot[1]))
    if parent:
        e.parent = parent
    return e

def assombrir(h, f):
    h = h.lstrip("#")
    return "#" + "".join(f"{max(0, min(255, int(int(h[i:i+2], 16) * f))):02x}" for i in (0, 2, 4))

# ---------- visage dessiné (texture) ----------
def visage(expr, peau, nom):
    S = 1024
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    N = (22, 22, 22, 255)
    def oeil(cx, cy, r, pup, paup=0.0, regard=(0, 0)):
        r *= 1.15; pup *= 1.15
        d.ellipse([cx - r, cy - r * 1.15, cx + r, cy + r * 1.15], fill=(255, 255, 255, 255), outline=N, width=14)
        if pup:
            px, py = cx + regard[0] * r * 0.3, cy + regard[1] * r * 0.3
            d.ellipse([px - pup, py - pup * 1.1, px + pup, py + pup * 1.1], fill=N)
            d.ellipse([px - pup * 0.15 - pup * 0.3, py - pup * 0.55 - pup * 0.3, px - pup * 0.15 + pup * 0.3, py - pup * 0.55 + pup * 0.3], fill=(255, 255, 255, 255))
        if paup:
            hp = r * 2.3 * paup
            d.rectangle([cx - r - 8, cy - r * 1.15 - 8, cx + r + 8, cy - r * 1.15 + hp], fill=peau)
            d.line([cx - r, cy - r * 1.15 + hp, cx + r, cy - r * 1.15 + hp], fill=N, width=16)
    def sourcil(cx, cy, ang, l=150):
        dx, dy = math.cos(ang) * l / 2, -math.sin(ang) * l / 2
        d.line([cx - dx, cy - dy, cx + dx, cy + dy], fill=N, width=34)
        for x, y in ((cx - dx, cy - dy), (cx + dx, cy + dy)):
            d.ellipse([x - 17, y - 17, x + 17, y + 17], fill=N)
    def joues(alpha=110):
        for cx in (S * 0.22, S * 0.78):
            d.ellipse([cx - 90, S * 0.62 - 45, cx + 90, S * 0.62 + 45], fill=(240, 110, 110, alpha))
    yO, xG, xD = S * 0.47, S * 0.32, S * 0.68
    if expr == "surpris":
        oeil(xG, yO, 105, 48); oeil(xD, yO, 105, 48)
        sourcil(xG, S * 0.24, 0.1); sourcil(xD, S * 0.24, -0.1)
        d.ellipse([S * 0.45, S * 0.69, S * 0.55, S * 0.81], fill=(110, 30, 30, 255), outline=N, width=14)
    elif expr == "gene":
        oeil(xG, yO, 85, 44, regard=(0.6, 0.3)); oeil(xD, yO, 85, 44, regard=(0.6, 0.3))
        sourcil(xG, S * 0.29, 0.3); sourcil(xD, S * 0.29, -0.3)
        pts = [(S * 0.36 + i * 12, S * 0.75 + math.sin(i / 3.0) * 16) for i in range(26)]
        d.line(pts, fill=N, width=20, joint="curve")
        joues(150)
        d.polygon([(S * 0.86, S * 0.18), (S * 0.82, S * 0.30), (S * 0.90, S * 0.30)], fill=(120, 190, 255, 255))
        d.ellipse([S * 0.82 - 2, S * 0.27, S * 0.90 + 2, S * 0.35], fill=(120, 190, 255, 255))
    elif expr == "triste":
        oeil(xG, yO, 88, 52, paup=0.22, regard=(0, 0.4)); oeil(xD, yO, 88, 52, paup=0.22, regard=(0, 0.4))
        sourcil(xG, S * 0.28, 0.35); sourcil(xD, S * 0.28, -0.35)
        d.arc([S * 0.38, S * 0.74, S * 0.62, S * 0.92], 200, 340, fill=N, width=22)
        d.ellipse([xG - 22, yO + 110, xG + 22, yO + 175], fill=(120, 190, 255, 255))
    elif expr == "fier":
        oeil(xG, yO, 85, 46, paup=0.42); oeil(xD, yO, 85, 46, paup=0.42)
        sourcil(xG, S * 0.27, 0.12); sourcil(xD, S * 0.27, -0.12)
        d.arc([S * 0.36, S * 0.58, S * 0.66, S * 0.80], 20, 120, fill=N, width=22)
    else:  # content
        oeil(xG, yO, 88, 48); oeil(xD, yO, 88, 48)
        sourcil(xG, S * 0.26, 0.12); sourcil(xD, S * 0.26, -0.12)
        d.chord([S * 0.36, S * 0.58, S * 0.64, S * 0.84], 0, 180, fill=(110, 30, 30, 255), outline=N, width=14)
        joues()
    chemin = ICI / f"visage-{nom}.png"
    im.save(chemin)
    img = bpy.data.images.load(str(chemin))
    m = bpy.data.materials.new("visage-" + nom)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(tx.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.6
    return m

def plan_visage(m, parent, z=0.634):
    bpy.ops.mesh.primitive_plane_add(size=1.12)
    o = bpy.context.active_object
    bpy.context.collection.objects.unlink(o) if o.name in bpy.context.collection.objects else None
    if o.name not in col.objects:
        col.objects.link(o)
    o.rotation_euler = (math.pi / 2, 0, 0)
    o.location = three((0, 0, z))
    o.data.materials.append(m)
    o.parent = parent
    o.visible_shadow = False
    return o

# ---------- personnage ----------
def personnage(nom, tenue, pos, rotY=0.0, expr="content", bras=((0.1, 0.12), (0.1, 0.12)), tete=(0, 0, 0), echelle=1.0):
    peau = tenue.get("peau", "#eab892"); haut = tenue.get("haut", "#348ed7"); bas = tenue.get("bas", "#23283c")
    chauss = tenue.get("chaussures", "#2b2b2b"); typ = tenue.get("typeHaut", "tshirt")
    racine = pivot(pos, rot=(0, rotY, 0))
    racine.scale = (echelle,) * 3
    mpeau = mat(peau, 0.5, 0.4, sss=0.15)
    for cote in (-1, 1):
        j = pivot((cote * 0.5, 2.05, 0), racine)
        bloc((0.96, 1.78, 0.96), (0, -0.88, 0), bas, 0.14, j, rug=0.8)
        bloc((1.0, 0.34, 1.16), (0, -1.88, 0.08), chauss, 0.13, j, rug=0.45)
        bloc((1.02, 0.09, 1.18), (0, -2.0, 0.08), "#f2f2f2", 0.04, j)
    buste = pivot((0, 2.05, 0), racine)
    torse = pivot((0, 0.97, 0), buste)
    sombre = assombrir(haut, 0.72)
    bloc((2, 2, 1), (0, 0, 0), haut, 0.16, torse, rug=0.85)
    if typ == "sweat":
        bloc((1.25, 0.5, 0.06), (0, -0.5, 0.5), sombre, 0.03, torse)
        bloc((0.07, 0.5, 0.05), (-0.25, 0.55, 0.52), "#f4f4f4", 0.02, torse)
        bloc((0.07, 0.5, 0.05), (0.25, 0.55, 0.52), "#f4f4f4", 0.02, torse)
        bloc((1.5, 0.5, 0.55), (0, 0.95, -0.38), sombre, 0.2, torse)
    elif typ == "costume":
        bloc((0.55, 1.0, 0.05), (0, 0.48, 0.5), "#f6f6f6", 0.03, torse)
        bloc((0.16, 0.9, 0.05), (0, 0.45, 0.53), "#c62d2d", 0.03, torse)
        bloc((0.5, 1.15, 0.06), (-0.42, 0.4, 0.51), sombre, 0.03, torse, rot=(0, 0, 0.22))
        bloc((0.5, 1.15, 0.06), (0.42, 0.4, 0.51), sombre, 0.03, torse, rot=(0, 0, -0.22))
    else:
        bloc((0.8, 0.12, 0.06), (0, 0.92, 0.48), sombre, 0.04, torse)
    if "echarpe" in tenue.get("accessoires", []):
        e = pivot((0, 0.05, 0), torse, rot=(0, 0, 0.62))
        for k, cc in enumerate(("#1f4fb5", "#f6f6f6", "#d32a2a")):
            bloc((0.2, 2.75, 1.06), (-0.2 + k * 0.2, 0, 0), cc, 0.03, e, rug=0.5)
    for cote, (avant, ecart) in zip((-1, 1), bras):
        a = pivot((cote * 1.52, 0.86, 0), torse, rot=(0, 0, cote * ecart))
        a2 = pivot((0, 0, 0), a, rot=(-avant, 0, 0))
        bloc((0.94, 1.6, 0.94), (0, -0.78, 0), peau if typ == "tshirt" else haut, 0.14, a2, m=mpeau if typ == "tshirt" else None, rug=0.85)
        if typ == "tshirt":
            bloc((0.98, 0.6, 0.98), (0, -0.25, 0), haut, 0.14, a2, rug=0.85)
        bloc((0.86, 0.42, 0.86), (0, -1.78, 0), peau, 0.16, a2, m=mpeau)
    t = pivot((0, 4.72 - 2.05, 0), buste, rot=tete)
    bloc((1.26, 1.26, 1.26), (0, 0, 0), peau, 0.24, t, m=mpeau, segments=6)
    plan_visage(visage(expr, peau, nom), t)
    c = tenue.get("cheveux", "#4a2f1d"); sty = tenue.get("coiffure", "courte")
    if sty == "boucles":
        bloc((1.34, 0.3, 1.34), (0, 0.5, -0.02), c, 0.12, t, rug=0.9)
        bloc((1.34, 0.9, 0.3), (0, 0.12, -0.55), c, 0.12, t, rug=0.9)
        pts = [(-0.42, 0.66, 0.3), (0, 0.72, 0.34), (0.42, 0.66, 0.3), (-0.45, 0.7, -0.1), (0, 0.78, -0.05), (0.45, 0.7, -0.1), (-0.4, 0.62, -0.45), (0.05, 0.66, -0.48), (0.42, 0.62, -0.45)]
        for i, p in enumerate(pts):
            bloc((0.52, 0.34, 0.52), p, c if i % 2 else assombrir(c, 0.85), 0.15, t, rug=0.9)
    elif sty == "longue":
        bloc((1.36, 0.34, 1.36), (0, 0.54, -0.02), c, 0.15, t, rug=0.9)
        bloc((1.36, 1.7, 0.32), (0, -0.2, -0.56), c, 0.14, t, rug=0.9)
        bloc((0.2, 1.4, 1.1), (-0.66, -0.1, -0.1), c, 0.08, t, rug=0.9)
        bloc((0.2, 1.4, 1.1), (0.66, -0.1, -0.1), c, 0.08, t, rug=0.9)
    else:
        bloc((1.36, 0.38, 1.36), (0, 0.54, -0.02), c, 0.16, t, rug=0.9)
        bloc((1.36, 0.85, 0.3), (0, 0.18, -0.55), c, 0.12, t, rug=0.9)
        bloc((0.55, 0.22, 0.2), (-0.3, 0.52, 0.6), c, 0.08, t, rot=(0, 0, 0.15), rug=0.9)
        bloc((0.2, 0.55, 1.0), (-0.64, 0.2, -0.12), c, 0.08, t, rug=0.9)
        bloc((0.2, 0.55, 1.0), (0.64, 0.2, -0.12), c, 0.08, t, rug=0.9)
    if "moustache" in tenue.get("accessoires", []):
        m2 = pivot((0, -0.2, 0.66), t)
        bloc((0.26, 0.1, 0.05), (-0.13, 0, 0), "#5a5a5a", 0.03, m2, rot=(0, 0, 0.18))
        bloc((0.26, 0.1, 0.05), (0.13, 0, 0), "#5a5a5a", 0.03, m2, rot=(0, 0, -0.18))
    return racine

HEROS = {"peau": "#eab892", "haut": "#348ed7", "typeHaut": "sweat", "bas": "#23283c", "cheveux": "#5a3a22", "coiffure": "boucles"}
MAIRE = {"peau": "#e8b996", "haut": "#2c3e50", "typeHaut": "costume", "bas": "#2c3e50", "cheveux": "#9a9a9a", "coiffure": "courte", "accessoires": ["echarpe", "moustache"]}
FOULE = [
    {"peau": "#f0c9a8", "haut": "#9b59b6", "cheveux": "#a0442b", "coiffure": "longue"},
    {"peau": "#b97a56", "haut": "#f39c12", "typeHaut": "sweat", "cheveux": "#1a1a1a"},
    {"peau": "#f6d2b8", "haut": "#e74c3c", "cheveux": "#e2c27a", "coiffure": "boucles"},
    {"peau": "#8d5a3c", "haut": "#2ecc71", "cheveux": "#1a1a1a"},
    {"peau": "#eab892", "haut": "#e84393", "cheveux": "#3b2a1a", "coiffure": "longue"},
    {"peau": "#d9a27c", "haut": "#1abc9c", "typeHaut": "sweat", "cheveux": "#7a4a26"},
    {"peau": "#f0c9a8", "haut": "#f1c40f", "cheveux": "#5a3a22", "coiffure": "boucles"},
]

# ---------- matériaux procéduraux ----------
def mat_paves():
    m = bpy.data.materials.new("paves"); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = hexa("#b9b2a6"); br.inputs["Color2"].default_value = hexa("#a59d90")
    br.inputs["Mortar"].default_value = hexa("#8a8378"); br.inputs["Scale"].default_value = 0.9
    br.inputs["Mortar Size"].default_value = 0.025; br.inputs["Brick Width"].default_value = 0.9; br.inputs["Row Height"].default_value = 0.45
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.85
    return m

def mat_parquet():
    m = bpy.data.materials.new("parquet"); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = hexa("#b57a48"); br.inputs["Color2"].default_value = hexa("#a06538")
    br.inputs["Mortar"].default_value = hexa("#6e4526"); br.inputs["Scale"].default_value = 0.35
    br.inputs["Mortar Size"].default_value = 0.008; br.inputs["Brick Width"].default_value = 3.0; br.inputs["Row Height"].default_value = 0.35
    br.offset = 0.37
    tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.4
    return m

def sol(taille, m, z=0.0):
    o = bloc((taille, 0.2, taille), (0, -0.1 + z, 0), r=0, m=m)
    return o

# ---------- décors ----------
def facade(x, z, larg, haut, couleur, toit="#b5523b", rotY=0.0, prof=3.0):
    p = pivot((x, 0, z), rot=(0, rotY, 0))
    bloc((larg, haut, prof), (0, haut / 2, 0), couleur, 0.06, p, rug=0.9)
    bloc((larg + 0.5, 0.5, prof + 0.6), (0, haut + 0.25, 0.1), toit, 0.08, p, rug=0.8)
    bloc((larg + 0.3, 1.4, prof - 0.4), (0, haut + 1.0, -0.2), toit, 0.08, p, rot=(0.0, 0, 0), rug=0.8)
    nb = max(2, int(larg / 2.2))
    for e in range(int((haut - 1) / 3.2)):
        for i in range(nb):
            wx = -larg / 2 + larg / nb * (i + 0.5); wy = 3.2 + e * 3.2
            if wy + 1.2 > haut: continue
            bloc((1.15, 1.6, 0.12), (wx, wy, prof / 2 + 0.02), "#f3efe6", 0.03, p)
            bloc((0.95, 1.4, 0.12), (wx, wy, prof / 2 + 0.06), "#2f4f6f", 0.01, p, rug=0.08)
            for s in (-1, 1):
                bloc((0.45, 1.6, 0.08), (wx + s * 0.85, wy, prof / 2 + 0.06), "#3e7cb1", 0.02, p, rug=0.6)
    bloc((1.4, 2.6, 0.14), (0, 1.3, prof / 2 + 0.03), "#6b3e26", 0.04, p, rug=0.6)
    return p

def guirlande(x1, x2, z, h):
    cols = ["#e74c3c", "#3498db", "#f1c40f", "#2ecc71", "#9b59b6"]
    n = int(abs(x2 - x1) / 1.0)
    for i in range(n):
        t = i / n; x = x1 + (x2 - x1) * t; y = h - math.sin(t * math.pi) * 1.4
        o = bloc((0.45, 0.6, 0.04), (x, y - 0.3, z), cols[i % 5], 0.0, rug=0.6)
        o.rotation_euler = (0, 0, 0)

def ciel(force=1.0, soleil_elev=35, soleil_rot=30):
    w = bpy.data.worlds.new("ciel"); scene.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.5; ramp.color_ramp.elements[0].color = hexa("#cfe8fb")
    ramp.color_ramp.elements[1].position = 0.57; ramp.color_ramp.elements[1].color = hexa("#3d97ee")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.35 * force
    # ciel vu par la caméra plus lumineux que la lumière qu'il diffuse (rendu « dessin animé »)
    bg2 = nt.nodes.new("ShaderNodeBackground"); bg2.inputs["Strength"].default_value = 1.6
    sep2 = nt.nodes.new("ShaderNodeSeparateXYZ"); ramp2 = nt.nodes.new("ShaderNodeValToRGB")
    ramp2.color_ramp.elements[0].position = 0.3; ramp2.color_ramp.elements[0].color = hexa("#bfe2fb")
    ramp2.color_ramp.elements[1].position = 1.0; ramp2.color_ramp.elements[1].color = hexa("#2b7fe0")
    nt.links.new(tc.outputs["Window"], sep2.inputs[0]); nt.links.new(sep2.outputs["Y"], ramp2.inputs["Fac"])
    nt.links.new(ramp2.outputs["Color"], bg2.inputs["Color"])
    lp = nt.nodes.new("ShaderNodeLightPath"); mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
    nt.links.new(bg.outputs[0], mix.inputs[1]); nt.links.new(bg2.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes["World Output"].inputs["Surface"])

def soleil(elev=35, azim=30, force=4.0, angle=3.0, couleur=(1.0, 0.95, 0.88)):
    l = bpy.data.lights.new("soleil", "SUN"); l.energy = force; l.angle = math.radians(angle); l.color = couleur
    o = bpy.data.objects.new("soleil", l); col.objects.link(o)
    o.rotation_euler = Euler((math.radians(90 - elev), 0, math.radians(azim)))

def camera(pos3, cible3, focale=35, ouverture=None, dist_net=None):
    c = bpy.data.cameras.new("cam"); c.lens = focale; c.sensor_width = 36
    o = bpy.data.objects.new("cam", c); col.objects.link(o); scene.camera = o
    o.location = three(pos3)
    d = three(cible3) - o.location
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if ouverture:
        c.dof.use_dof = True; c.dof.aperture_fstop = ouverture
        c.dof.focus_distance = dist_net or d.length

# ---------- plans ----------
if PLAN == "place":
    sol(80, mat_paves())
    ciel(1.6); soleil(42, -40, 5.5, 2.0)
    # mairie au centre, avec drapeau
    facade(0, -15.5, 9, 13, "#f5efe0", toit="#4a5a6a")
    bloc((0.15, 4, 0.15), (0, 15.5, -13.8), "#dddddd", 0.03)
    for k, cc in enumerate(("#1f4fb5", "#f6f6f6", "#d32a2a")): bloc((0.6, 1.2, 0.05), (0.38 + k * 0.6, 16.8, -13.8), cc, 0.01)
    # arbres et lampadaires
    for x in (-11, 11):
        bloc((0.6, 4, 0.6), (x, 2, -9), "#6b4a2f", 0.1)
        for dx, dy, dz, tt in ((0, 5.2, 0, 3.2), (-0.9, 4.6, 0.5, 2.2), (0.9, 4.8, -0.4, 2.4)):
            bloc((tt, tt * 0.9, tt), (x + dx, dy, -9 + dz), "#4caf50" if dx else "#43a047", 0.6, rug=0.9)
    for x in (-6.5, 6.5):
        bloc((0.25, 5.5, 0.25), (x, 2.75, -4), "#2c3e50", 0.05)
        bloc((0.8, 0.6, 0.8), (x, 5.7, -4), "#2c3e50", 0.1)
    # estrade de la cérémonie
    bloc((7, 0.5, 3.5), (0, 0.25, -1.2), "#8e5a3a", 0.08, rug=0.6)
    bloc((7.2, 0.12, 0.1), (0, 0.45, 0.55), "#d32a2a", 0.02)
    couleurs = ["#f2d7a6", "#e8b4a0", "#cfe0e8", "#f5e6c4", "#d9c8e6", "#f0c9a0"]
    x = -22
    for i in range(9):
        l = random.choice([5.5, 6.5, 7.5]); h = random.choice([9, 10.5, 12])
        facade(x + l / 2, -16, l, h, couleurs[i % 6]); x += l + 0.1
    for k in (-1, 1):
        for i in range(3):
            facade(k * 16, -8 + i * 7, 6.5, 10, couleurs[(i + 2) % 6], rotY=-k * math.pi / 2)
    guirlande(-12, 12, -10, 9)
    personnage("maire", MAIRE, (1.6, 0.5, -0.6), rotY=-0.35, expr="fier", bras=((0.15, 0.1), (0.15, 0.1)))
    personnage("heros", HEROS, (-1.6, 0, 1.2), rotY=0.45, expr="gene", bras=((0.1, 0.1), (0.1, 0.1)), tete=(0, 0.15, 0))
    for i, tn in enumerate(FOULE * 2):
        fx = -9.5 + i * 1.4 + random.uniform(-0.3, 0.3); fz = -5.5 - (i % 3) * 1.9 + random.uniform(-0.4, 0.4)
        personnage(f"f{i}", tn, (fx, 0, fz), rotY=random.uniform(-0.3, 0.3), expr=random.choice(["content", "surpris", "fier"]), echelle=random.uniform(0.9, 1.05))
    camera((0.5, 4.6, 15.5), (0, 4.6, 0), focale=35, ouverture=2.8)
elif PLAN in ("chambre", "grosplan"):
    sol(14, mat_parquet())
    mur = "#a9c7e3"
    bloc((14, 9, 0.4), (0, 4.5, -5), mur, 0.02, rug=0.95)        # mur du fond
    bloc((0.4, 9, 14), (-6.5, 4.5, 2), mur, 0.02, rug=0.95)       # mur gauche
    bloc((0.4, 9, 14), (6.5, 4.5, 2), mur, 0.02, rug=0.95)        # mur droit (fenêtre)
    bloc((14, 0.4, 14), (0, 9, 2), "#f4f4f4", 0.02)                # plafond
    bloc((14, 0.5, 0.15), (0, 0.25, -4.75), "#ffffff", 0.02)       # plinthe
    # fenêtre (trou simulé : panneau lumineux + cadre)
    fen = bpy.data.lights.new("fenetre", "AREA"); fen.shape = "RECTANGLE"; fen.size = 3.0; fen.size_y = 3.6; fen.energy = 2600; fen.color = (1.0, 0.93, 0.82)
    fo = bpy.data.objects.new("fenetre", fen); col.objects.link(fo); fo.location = three((6.2, 4.6, 0.5)); fo.rotation_euler = (0, math.radians(-90), 0)
    bloc((0.2, 3.8, 3.2), (6.25, 4.6, 0.5), "#fff6e0", 0.0, m=None)
    me = bpy.data.materials.new("vitre"); me.use_nodes = True
    em = me.node_tree.nodes["Principled BSDF"]; em.inputs["Emission Color"].default_value = (1, 0.95, 0.85, 1); em.inputs["Emission Strength"].default_value = 3.0
    bloc((0.1, 3.6, 3.0), (6.2, 4.6, 0.5), m=me, r=0)
    for dy in (-1.9, 1.9): bloc((0.3, 0.2, 3.4), (6.15, 4.6 + dy, 0.5), "#ffffff", 0.04)
    for dz in (-1.6, 1.6): bloc((0.3, 3.8, 0.2), (6.15, 4.6, 0.5 + dz), "#ffffff", 0.04)
    bloc((0.3, 3.8, 0.12), (6.15, 4.6, 0.5), "#ffffff", 0.03)
    # lit
    bloc((3.6, 1.0, 6.0), (-4.3, 0.7, -1.8), "#8a5a3a", 0.1, rug=0.6)
    bloc((3.4, 0.6, 5.6), (-4.3, 1.45, -1.7), "#f5f5f5", 0.25, rug=0.9)
    bloc((3.45, 0.35, 3.6), (-4.3, 1.8, -0.6), "#e67e22", 0.2, rug=0.95)
    bloc((2.4, 0.6, 1.2), (-4.3, 1.95, -3.9), "#ffffff", 0.28, rug=0.95)
    bloc((3.8, 3.0, 0.4), (-4.3, 1.5, -4.75), "#6e4526", 0.1, rug=0.6)
    # bureau + lampe + livres
    bloc((3.2, 0.2, 1.6), (3.5, 2.6, -3.8), "#c8955f", 0.05, rug=0.5)
    for dx in (-1.4, 1.4): bloc((0.2, 2.5, 1.4), (3.5 + dx, 1.25, -3.8), "#c8955f", 0.04)
    bloc((0.5, 0.15, 0.5), (4.6, 2.78, -3.9), "#2c3e50", 0.05); bloc((0.1, 1.0, 0.1), (4.6, 3.3, -3.9), "#2c3e50", 0.03)
    bloc((0.7, 0.5, 0.7), (4.5, 3.8, -3.7), "#f1c40f", 0.15)
    for i, cc in enumerate(["#c0392b", "#2980b9", "#27ae60", "#8e44ad"]):
        bloc((0.25, 0.9, 0.7), (2.3 + i * 0.28, 3.15, -4.0), cc, 0.03)
    # posters
    bloc((1.8, 2.4, 0.06), (-1.2, 5.6, -4.78), "#e74c3c", 0.03); bloc((1.4, 1.0, 0.07), (-1.2, 6.0, -4.75), "#f1c40f", 0.2)
    bloc((1.6, 1.6, 0.06), (1.6, 6.0, -4.78), "#2c3e50", 0.03); bloc((0.9, 0.9, 0.07), (1.6, 6.0, -4.74), "#3498db", 0.4)
    # tapis
    tap = bpy.data.materials.new("tapis"); tap.use_nodes = True
    tn = tap.node_tree; tb = tn.nodes["Principled BSDF"]; ch = tn.nodes.new("ShaderNodeTexChecker")
    ch.inputs["Color1"].default_value = hexa("#e9d8a6"); ch.inputs["Color2"].default_value = hexa("#d9b88a"); ch.inputs["Scale"].default_value = 3
    tn.links.new(ch.outputs["Color"], tb.inputs["Base Color"]); tb.inputs["Roughness"].default_value = 1.0
    bloc((5, 0.06, 3.6), (0.5, 0.03, 0.5), m=tap, r=0.02)
    # chaussettes au sol (clin d'œil à l'histoire)
    for i in range(7):
        cp = pivot((-1.6 + i * 0.6 + random.uniform(-0.1, 0.1), 0, 2.2 + random.uniform(-0.4, 0.4)), rot=(0, random.uniform(0, 3), 0))
        bloc((0.38, 0.75, 0.38), (0, 0.55, 0), "#d0312d", 0.12, cp)
        bloc((0.44, 0.18, 0.44), (0, 0.9, 0), "#f4f4f4", 0.08, cp)
        bloc((0.38, 0.32, 0.62), (0, 0.16, 0.12), "#d0312d", 0.12, cp)
        bloc((0.4, 0.34, 0.16), (0, 0.17, 0.4), "#f4f4f4", 0.07, cp)
    w = bpy.data.worlds.new("ciel"); scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.8, 0.85, 1.0, 1); w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35
    pl = bpy.data.lights.new("plafonnier", "AREA"); pl.size = 3.0; pl.energy = 700; pl.color = (1.0, 0.92, 0.8)
    po = bpy.data.objects.new("plafonnier", pl); col.objects.link(po); po.location = three((0, 8.7, 0))
    # lumière d'appoint douce côté caméra (éclairage « 3 points »)
    ap = bpy.data.lights.new("appoint", "AREA"); ap.size = 4; ap.energy = 900 if PLAN == "chambre" else 260; ap.color = (1.0, 0.95, 0.9)
    ao = bpy.data.objects.new("appoint", ap); col.objects.link(ao)
    ao.location = three((-3, 6.5, 9) if PLAN == "chambre" else (-2.5, 5.6, 5.5))
    ao.rotation_euler = (three((0, 4, 1)) - ao.location).to_track_quat("-Z", "Y").to_euler()
    if PLAN == "chambre":
        personnage("heros", HEROS, (0, 0, 1), rotY=-0.2, expr="gene", bras=((0.1, 0.1), (0.1, 0.1)))
        camera((0.5, 4.6, 12.5), (0, 3.4, 0), focale=28, ouverture=5.6)
    else:
        personnage("heros", HEROS, (0, 0, 1), rotY=-0.25, expr="triste", tete=(0.12, 0, 0))
        camera((0.7, 4.95, 6.3), (0, 4.45, 1), focale=50, ouverture=2.0)

# ---------- rendu ----------
r = scene.render
r.engine = "CYCLES"
r.resolution_x = LARGEUR; r.resolution_y = int(LARGEUR * 16 / 9)
scene.cycles.samples = ECH
scene.cycles.use_denoising = True
scene.cycles.use_adaptive_sampling = True
scene.cycles.max_bounces = 6
scene.cycles.adaptive_threshold = 0.01
scene.render.use_persistent_data = True
scene.cycles.device = "CPU"
try:
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Punchy"
    scene.view_settings.exposure = -0.2 if PLAN == "place" else 0.0
except Exception:
    pass
r.filepath = SORTIE
r.image_settings.file_format = "PNG"
bpy.ops.render.render(write_still=True)
print("ok", SORTIE)
