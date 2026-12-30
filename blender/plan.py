"""
Rendu Blender d'un plan de script : portage de src/components/Scene.tsx (caméra, personnages) + timeline.ts.

  python blender/plan.py <props.json> <n° plan (1 = premier)> <dossier de sortie> [options]
    --images 0:123[:pas]   images du plan à rendre (défaut : tout le plan)
    --ech 24               échantillons Cycles
    --res 0.667            échelle de rendu (1 = 1080×1920) ; l'image est agrandie à 1080×1920 ensuite
    --seuil 0.01           seuil d'échantillonnage adaptatif (0 = désactivé)
    --foule-figee          figurants posés une seule fois (pas de respiration ni de clignement)
    --sans-persistance     désactive les données persistantes (reconstruction complète à chaque image)
    --rebonds 6            rebonds de lumière max
    --debruiteur oidn|aucun
  Sortie : <dossier>/<image 0000>.png (1080×1920, sans textes : sous-titres et texteEcran restent dans Remotion)
           <dossier>/temps.json (temps de construction et par image)
"""
import argparse
import json
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
import bpy
from mathutils import Vector
from PIL import Image

import geo
import rendu
import decors
import objets
import fils
import mots
from geo import T, R, S
from hasard import random
from personnage import Personnage
from poses import rebondi

FPS = 30
L, H = 1080, 1920


from timeline import timeline, vues  # noqa: E402  (timeline.ts, sans bpy : utilisé aussi par morceau.py decouper)


# ---------------- personnages : état à chaque image ----------------
def lisse(k):
    return k * k * (3 - 2 * k)


def borne(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def position_objet(o, f, duree):
    """Position d'un objet à l'image f (positionObjet de Scene.tsx)."""
    p = o["position"]
    d = o.get("deplacement")
    if not d:
        return tuple(p)
    d0 = d.get("debut", 0) * duree
    d1 = d.get("fin", 0.85) * duree
    k = lisse(borne((f - d0) / max(1, d1 - d0)))
    s = d.get("sautille")                   # True, ou hauteur (décalée selon la place : chaque poule son rythme)
    bond = (0.15 * abs(math.sin(f * 0.55)) if s is True else s * abs(math.sin(f * 0.5 + p[0] * 2.3 + p[2]))) if s and d0 <= f < d1 else 0
    v = d["vers"]
    if d.get("droit"):                      # vitesse constante (ballon tiré ou qui roule) au lieu d'un départ et d'un arrêt en douceur
        k = borne((f - d0) / max(1, d1 - d0))
    r = d.get("puis")                       # second trajet après le choc : {"vers", "fin", "bond"} (le ballon rebondit)
    if r and f > d1:
        q = borne((f - d1) / max(1, r["fin"] * duree - d1))
        w = r["vers"]
        return tuple(v[i] + (w[i] - v[i]) * q + (4 * r.get("bond", 1) * q * (1 - q) if i == 1 else 0) for i in range(3))
    return (p[0] + (v[0] - p[0]) * k, p[1] + (v[1] - p[1]) * k + bond, p[2] + (v[2] - p[2]) * k)


DECOR = None  # décor du plan en cours (personnages portés par une aiguille : champ « sur »)


def etat_porte(p, f, duree):
    """Personnage porté par une aiguille de l'horloge : "sur" = son nom, position et rotationY dans SON repère.
    "saut" = {debut, fin, vers (repère de la scène), bond (hauteur), rot (à l'arrivée), anim, apres} : il saute sur l'aiguille du repère."""
    n, s = p["sur"], p.get("saut")
    f0 = s["debut"] * duree if s else math.inf
    f1 = s["fin"] * duree if s else math.inf
    pos, lacet = DECOR.monde(n, min(f, f0), p["position"])
    rot, anim = math.radians(p.get("rotationY", 0)) + lacet, p.get("anim", "idle")
    if f >= f0:
        k = borne((f - f0) / max(1, f1 - f0))
        v = s["vers"]
        b = s.get("bond", 2.5) * 4 * k * (1 - k)
        pos = tuple(pos[i] + (v[i] - pos[i]) * k + (b if i == 1 else 0) for i in range(3))
        r1 = math.radians(s.get("rot", p.get("rotationY", 0)))
        rot += math.atan2(math.sin(r1 - rot), math.cos(r1 - rot)) * k
        anim = s.get("anim", "bras-leves") if k < 1 else s.get("apres", "idle")
    return {"pos": pos, "rotY": rot, "anim": anim, "en_mvt": f0 <= f < f1}


def etat_a(p, f, duree, tous, profondeur=0):
    if p.get("sur"):
        return etat_porte(p, f, duree)
    depart = tuple(p.get("position", (0, 0, 0)))
    pos = depart
    en_mvt, rot_mvt, anim_mvt = False, None, None
    dep = p.get("deplacement")
    if dep:
        d0 = dep.get("debut", 0) * duree
        d1 = dep.get("fin", 0.85) * duree
        k = lisse(borne((f - d0) / max(1, d1 - d0)))
        v = dep["vers"]
        pos = tuple(depart[i] + (v[i] - depart[i]) * k for i in range(3))
        en_mvt = d0 <= f < d1
        if en_mvt:
            # une montée ou une glissade garde l'orientation du personnage
            rot_mvt = None if p.get("rotationFixe") else math.atan2(v[0] - depart[0], v[2] - depart[2])
            anim_mvt = dep.get("anim", "marche")
    reac = p.get("reaction")
    reac_a = reac["a"] * duree if reac else math.inf
    anim_base = reac["anim"] if (f >= reac_a and reac and reac.get("anim")) else p.get("anim", "idle")
    rot = p.get("rotationY", 0) * math.pi / 180
    if p.get("regardeVers") and profondeur == 0:
        autre = next((x for x in tous if x["id"] == p["regardeVers"]), None)
        if autre:
            pa = etat_a(autre, f, duree, tous, 1)["pos"]
            rot = math.atan2(pa[0] - pos[0], pa[2] - pos[2])
    if p.get("bonds"):                      # "bonds": [hauteur, durée d'un bond en images, décalage] : il saute sur place ou en avançant, raide comme un joueur
        h, t, d0 = p["bonds"]
        u = ((f + d0) % t) / t
        pos = (pos[0], pos[1] + 4 * h * u * (1 - u), pos[2])
    return {"pos": pos, "rotY": rot_mvt if rot_mvt is not None else rot, "anim": anim_mvt or anim_base, "en_mvt": en_mvt}


def angle_lisse(angles):
    return math.atan2(sum(math.sin(a) for a in angles), sum(math.cos(a) for a in angles))


# ---------------- caméra ----------------
CADRAGES = {
    "large": (13, 3.6, 3.2, 0, 55),
    "moyen": (7.5, 4.3, 3.9, 0, 50),
    "gros-plan": (4.3, 4.8, 4.62, 0, 45),
    "tres-gros-plan": (3.2, 4.75, 4.7, 0, 38),
    "plongee": (7.5, 12, 2.4, 0, 50),
    "contre-plongee": (5.2, 0.8, 4.3, 0, 60),
    "profil": (7.5, 4.3, 3.9, 90, 50),
    "trois-quarts": (8, 4.7, 3.8, 35, 50),
    "dos": (9.5, 5.8, 3.8, 180, 50),
    "decor": (22, 8.5, 4, 0, 55),
    "objet": (3.4, 1.6, 0, 0, 40),
}


def ease_out_quad(t):
    return 1 - (1 - t) * (1 - t)


def camera_a(plan, f, etats, tailles):
    """Position, point visé et fov (vertical, degrés) : calculerCamera de Scene.tsx."""
    k = borne(f / max(1, plan["duree"]))
    mvt = plan.get("mouvement", "avant")
    positions = [e["pos"] for e in etats.values()]
    centre = tuple(sum(p[i] for p in positions) / len(positions) for i in range(3)) if positions else (0, 0, 0)
    amp = 0.1 if mvt == "secousse" else 0.25 * max(0, 1 - f / 14) if mvt == "choc" else 0
    tremble = ((random(f"sx{f}") - 0.5) * amp, (random(f"sy{f}") - 0.5) * amp, 0)

    if plan.get("camera"):
        # caméra libre (décors « monde visible ») : positions et points visés de départ et d'arrivée
        c = plan["camera"]
        q = lisse(k)
        entre = lambda v: v if not isinstance(v[0], list) else [v[0][i] + (v[-1][i] - v[0][i]) * q for i in range(3)]
        p, v = entre(c["de"]), entre(c["vers"])
        fv = c.get("fov", 50)
        fv = fv[0] + (fv[1] - fv[0]) * q if isinstance(fv, list) else fv
        return tuple(p[i] + tremble[i] for i in range(3)), tuple(v), fv

    if plan["cadrage"] == "epaule":
        de = etats.get(plan.get("epauleDe", ""), {}).get("pos", centre)
        if plan.get("cible") in etats:
            vers = etats[plan["cible"]]["pos"]
        else:
            vers = next((e["pos"] for i, e in etats.items() if i != plan.get("epauleDe")), centre)
        dx, dz = de[0] - vers[0], de[2] - vers[2]
        n = math.hypot(dx, dz) or 1
        dx, dz = dx / n, dz / n
        recul = 5.2 * (1 - 0.06 * lisse(k))
        cote = 2.3
        pos = (de[0] + dx * recul + dz * cote + tremble[0], 5.5 + tremble[1], de[2] + dz * recul - dx * cote)
        t_c = tailles.get(plan.get("cible", ""), 1)
        return pos, (vers[0], vers[1] + 4.2 * t_c, vers[2]), 36

    dist, h, vise, az, fov = CADRAGES[plan["cadrage"]]
    cible, az_base = centre, 0
    if plan.get("cible"):
        visee = etats.get(plan["cible"])
    else:
        visee = next(iter(etats.values())) if len(etats) == 1 else None
    if visee:
        cible, az_base = visee["pos"], visee["rotY"]
    objet = plan["cadrage"] == "objet"
    if objet and plan.get("objets"):
        os_ = [plan["objets"][plan["cibleObjet"]]] if plan.get("cibleObjet") is not None else plan["objets"]
        cible = tuple(sum(o["position"][i] for o in os_) / len(os_) for i in range(3))
        az_base = 0
    echelle = tailles.get(plan.get("cible") or next(iter(etats), ""), 1) if visee else 1
    if not visee and len(etats) > 1 and not objet:
        demi_larg = max(math.hypot(p[0] - centre[0], p[2] - centre[2]) for p in positions) + 1.9
        demi_fov_h = math.atan(math.tan(math.radians(fov / 2)) * (9 / 16))
        dist = max(dist, demi_larg / math.tan(demi_fov_h))
    if not objet:
        h *= echelle
        vise *= echelle
    if echelle < 1 and plan["cadrage"] != "decor":
        dist *= max(0.55, echelle)
    dist *= plan.get("zoom", 1)
    decalage = 0
    if mvt == "avant":
        dist *= 1 - 0.12 * ease_out_quad(k)
    elif mvt == "arriere":
        dist *= 0.82 + 0.22 * ease_out_quad(k)
    elif mvt == "orbite":
        az += -18 + 36 * lisse(k)
    elif mvt == "panoramique":
        decalage = -2.5 + 5 * lisse(k)
    elif mvt == "choc":
        dist *= 1 + 1.4 * (1 - borne(f / 7)) ** 3
    elif mvt == "monte":
        h += 3 * lisse(k)
        vise += 0.8 * lisse(k)
    a = az_base + math.radians(az)
    sx, sz = math.sin(a), math.cos(a)
    y0 = cible[1] if objet else 0
    pos = (cible[0] + sx * dist + tremble[0], y0 + h + tremble[1], cible[2] + sz * dist + tremble[2])
    vue = (cible[0] + sz * decalage, y0 + vise, cible[2] - sx * decalage)
    return pos, vue, fov


def placer_camera(ob, pos, cible, fov):
    p = (geo.CONV @ Vector((*pos, 1))).to_3d()
    c = (geo.CONV @ Vector((*cible, 1))).to_3d()
    ob.location = p
    ob.rotation_euler = (c - p).to_track_quat("-Z", "Y").to_euler()
    ob.data.sensor_fit = "VERTICAL"
    ob.data.angle_y = math.radians(fov)


# ---------------- post-traitement (Vignette de Scene.tsx) ----------------
def _smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def halo(rgb, intensite, seuil=0.8, lissage=0.025):
    """Bloom de Scene.tsx (luminanceThreshold 0.8, mipmapBlur) : les zones très claires débordent en halo."""
    from PIL import ImageFilter
    lum = rgb @ np.array([0.2126, 0.7152, 0.0722])
    masque = _smoothstep(seuil, seuil + lissage, lum)[..., None]
    clair = Image.fromarray((np.clip(rgb * masque, 0, 1) * 255 + 0.5).astype(np.uint8))
    h = rgb.shape[0]
    flou = np.zeros_like(rgb)
    rayons = [h / 1920 * r for r in (6, 12, 24, 48, 96)]
    for r in rayons:
        flou += np.asarray(clair.filter(ImageFilter.GaussianBlur(r)), dtype=np.float32) / 255
    return rgb + intensite * flou / len(rayons) * 2


def vignette(rgb, offset=0.35, sombre=0.22):
    h, w = rgb.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    d = np.hypot((x + 0.5) / w - 0.5, (y + 0.5) / h - 0.5)
    v = _smoothstep(0.8, offset * 0.799, d * (sombre + offset))
    return rgb * v[..., None]


# ---------------- scène ----------------
FONDU = 8


class RenduPlan:
    def __init__(self, script, n_plan, reglages, vue=None):
        self.script, self.n_plan = script, n_plan
        self.plans, self.mots = timeline(script)
        self.vues = vues(self.plans[n_plan - 1])            # coupes dans le plan (champ "coupes") : décor et personnages propres à chaque vue
        self.vue = vue
        if vue is None and len(self.vues) > 1:              # construite à la première image demandée
            self.r, self.plan, self.t_construction = reglages, self.plans[n_plan - 1], 0
            return
        self.vue = vue or 0
        self.plan = self.vues[self.vue]
        self._anims = {}
        self.r = reglages
        self.scene = rendu.nouvelle_scene()
        col = self.scene.collection
        t0 = time.time()
        self.decor = decors.construire(self.plan["decor"], self.scene, col, texte=self.plan.get("texteDecor"),
                                       foule_animee=not reglages.get("foule_figee"),
                                       n_visage_foule=reglages.get("visage_foule", 256),
                                       **(self.plan.get("reglagesDecor") or {}))
        self.decor.duree = self.plan["duree"]
        global DECOR
        DECOR = self.decor
        # objets posés dans le décor (plan.objets) : un seul lot statique
        # objets qui se déplacent (deplacement) : un objet Blender chacun, replacé à chaque image
        self.mobiles = []
        if self.plan.get("objets"):
            lot = geo.Lot("objets")
            for i, o in enumerate(self.plan["objets"]):
                rs = R(0, math.radians(o.get("rotationY", 0)), 0) @ S(o.get("taille", 1))
                if any(o.get(c) for c in ("deplacement", "porteur", "sur", "tourne", "chute", "visible")):
                    l2 = geo.Lot(f"objet-{i}")
                    objets.construire(l2, o["type"], o.get("couleur"), rs)
                    self.mobiles.append((o, l2.objet(col)))
                else:
                    objets.construire(lot, o["type"], o.get("couleur"), T(*o["position"]) @ rs)
            if lot.V:
                lot.objet(col)
        self.persos = {}
        for p in self.plan["personnages"]:
            tenue = dict(script["personnages"].get(p["id"], {}))
            if p.get("taille"):
                tenue["taille"] = p["taille"]  # taille propre à ce plan
            # bracelet de fil rouge : ajouté au poignet d'où part un fil du plan (ou demandé par "bracelet")
            liens = {f"fil-{m}" for m in fils.poignets(self.plan.get("fils"), p["id"])} | {f"fil-{m}" for m in p.get("bracelet", "")}
            if liens:
                tenue["accessoires"] = list(tenue.get("accessoires") or []) + sorted(liens)
            self.persos[p["id"]] = Personnage(p["id"], tenue, col,
                                              n_visage=reglages.get("visage", 1024))
        self.mots_tetes = mots.Mots(self)
        self.fils = [fils.Fil(s, col, self.decor, self.persos) for s in self.plan.get("fils") or []]
        self.cam = rendu.camera(self.scene, (0, 5, 20), (0, 4, 0), fov=50)
        self.cam.data.clip_end = getattr(self.decor, "portee", 300)
        # flou d'arrière-plan (champ "flou" du plan : ouverture, 0.1 léger, 0.25 marqué ; mise au point sur le point visé)
        self.flou = self.plan.get("flou", 0)
        if self.flou:
            self.cam.data.dof.use_dof = True
        ech = reglages.get("res", 1.0)
        rendu.reglages(self.scene, round(L * ech / 2) * 2, round(H * ech / 2) * 2, reglages.get("ech", 24))
        c = self.scene.cycles
        c.adaptive_threshold = reglages.get("seuil", 0.01)
        c.use_adaptive_sampling = reglages.get("seuil", 0.01) > 0
        c.max_bounces = reglages.get("rebonds", 6)
        c.use_denoising = reglages.get("debruiteur", "oidn") != "aucun"
        c.denoiser = "OPENIMAGEDENOISE"
        c.denoising_prefilter = reglages.get("prefiltre", "ACCURATE")
        c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
        # « mur » : sans arbre de lumières, image 2 fois plus rapide et plus proche de la référence à 64 éch. (mesuré le 27/12)
        c.use_light_tree = getattr(self.decor, "arbre_lumieres", True)
        self.scene.render.use_persistent_data = not reglages.get("sans_persistance")
        self.t_construction = time.time() - t0

    def parole(self, f):
        a = self.plan["debut"] + f
        m = next((m for m in self.mots if m["debut"] <= a < m["debut"] + m["duree"]), None)
        if not m:
            return 0.0
        return 0.35 + 0.65 * abs(math.sin((a - m["debut"]) / max(4, m["duree"]) * math.pi))

    def parle_lisse(self, f):
        """0 → 1 : part des images voisines (±9) où un mot est prononcé (gestes des mains pendant la parole)."""
        return lisse(sum(1 for d in range(-9, 10) if self.parole(f + d) > 0) / 19)

    def anim_a(self, p, f):
        """Geste du personnage p à l'image f (mis en cache : sert à retrouver le début de chaque geste)."""
        cle = (p["id"], f)
        if cle not in self._anims:
            self._anims[cle] = etat_a(p, f, self.plan["duree"], self.plan["personnages"])["anim"]
        return self._anims[cle]

    def poser(self, f):
        if not hasattr(self, "_anims"):
            self._anims = {}
        plan = self.plan
        duree = plan["duree"]
        tous = plan["personnages"]
        etats = {p["id"]: etat_a(p, f, duree, tous) for p in tous}
        tailles = {p["id"]: p.get("taille") or self.script["personnages"].get(p["id"], {}).get("taille", 1) or 1 for p in tous}
        vue = camera_a(plan, f, etats, tailles)
        placer_camera(self.cam, *vue)
        if self.flou:
            d = self.cam.data
            d.dof.focus_distance = max(1.0, math.dist(vue[0], vue[1]) - 0.7)  # le visage, un peu devant l'axe du corps
            d.dof.aperture_fstop = (d.lens / 1000) / (2 * self.flou)  # flou = rayon de l'ouverture, en unités de la scène
        self.decor.poser(f)
        for o, ob in self.mobiles:
            if o.get("porteur"):
                continue
            if o.get("sur"):  # objet accroché à un élément mobile du décor (main de la hotte)
                pos, lac = self.decor.monde(o["sur"], f, o["position"])
                ob.matrix_world = geo.vers_blender(T(*pos) @ R(0, lac, 0))
                continue
            pos = position_objet(o, f, duree)
            if o.get("visible"):                # "visible": [u0, u1]
                ob.hide_render = not o["visible"][0] <= f / duree < o["visible"][1]
            if o.get("tourne") or o.get("chute"):
                # "tourne": {"de", "a", "u"} en degrés (s'ajoute à rotationY) ; "chute": {"u", "angle", "haut"} : tombe à plat autour de son pied ("haut" = distance pied-origine)
                m = T(*pos)
                if o.get("tourne"):
                    q = o["tourne"]
                    m = m @ R(0, math.radians(q["de"] + (q["a"] - q["de"]) * rebondi(borne((f / duree - q["u"][0]) / (q["u"][1] - q["u"][0])))), 0)
                if o.get("chute"):
                    q = o["chute"]
                    k = borne((f / duree - q["u"][0]) / (q["u"][1] - q["u"][0]))
                    k = k * k if k < 1 else 1 - 0.05 * abs(math.sin((f / duree - q["u"][1]) * duree * 0.35)) * math.exp(-(f - q["u"][1] * duree) / 6)
                    a = math.radians(q.get("angle", 0))
                    m = m @ R(0, a, 0) @ R(math.pi / 2 * k, 0, 0) @ R(0, -a, 0) @ T(0, q.get("haut", 0), 0)
                    m = T(0, 0.2 * k, 0) @ m
                ob.matrix_world = geo.vers_blender(m)
                continue
            if o.get("roule"):                  # "roule": rayon → tourne selon la distance parcourue en z
                ob.matrix_world = geo.vers_blender(T(*pos) @ R((pos[2] - o["position"][2]) / o["roule"], 0, 0))
            elif isinstance(o.get("bat"), float):  # "bat": 0.3 = amplitude (corbeaux)
                ob.matrix_world = geo.vers_blender(T(pos[0], pos[1] + 0.2 * math.sin(f * 0.5 + pos[0]), pos[2]) @ S(1 - o["bat"] * abs(math.sin(f * 0.45 + o["position"][0])), 1, 1))
            elif o.get("bat"):                  # "bat" : ailes de papillon (écrasement en x) et petit vol en zigzag
                ob.matrix_world = geo.vers_blender(T(pos[0], pos[1] + 0.25 * math.sin(f * 0.35), pos[2]) @ S(0.45 + 0.55 * abs(math.sin(f * 0.8)), 1, 1))
            else:
                ob.location = (geo.CONV @ Vector((*pos, 1))).to_3d()
        parole = self.parole(f)
        for p in tous:
            e = etats[p["id"]]
            g_pose = len(p["id"])
            # début du geste actuel (gestes Mixamo joués une fois) et fondu depuis le geste précédent
            debut = f
            while debut > 0 and self.anim_a(p, debut - 1) == e["anim"]:
                debut -= 1
            fondu = None
            if 0 < f - debut + 1 <= FONDU and debut > 0:
                avant = self.anim_a(p, debut - 1)
                d = f - debut + 1
                debut_avant = debut - 1
                while debut_avant > 0 and self.anim_a(p, debut_avant - 1) == avant:
                    debut_avant -= 1
                fondu = (avant, debut_avant, rebondi((d - 0.5) / FONDU))
            rot = angle_lisse([etat_a(p, max(0, f - d), duree, tous)["rotY"] for d in (0, 2, 4, 6)])
            if p.get("fondu"):
                a0, a1 = duree * 0.15, duree * 0.75
                k = borne((f - a0) / max(1e-6, a1 - a0))
                opacite = p["fondu"]["de"] + (p["fondu"]["a"] - p["fondu"]["de"]) * k
            else:
                opacite = p.get("opacite", 1)
            if "couleur" in p:  # série « Passant » : 1 = normal, 0,3 = presque effacé ; nombre ou {"de", "a", "u"}
                c = p["couleur"]
                if isinstance(c, dict):
                    u0, u1 = c.get("u", (0.2, 0.8))
                    c = c["de"] + (c["a"] - c["de"]) * lisse(borne((f / duree - u0) / max(1e-6, u1 - u0)))
                opacite *= 0.25 + 0.75 * c if c >= 0.3 else c / 0.3 * 0.475   # le héros reste lisible, même à 0,3
                self.persos[p["id"]].paleur = 0.7 * (1 - c)
                if c >= 0.3:                                # "opaciteMin" : lisible devant un décor chargé (la pâleur reste celle de sa couleur)
                    opacite = max(opacite, p.get("opaciteMin", 0))
            reac = p.get("reaction")
            bascule = round(reac["a"] * duree) if reac and reac.get("expression") else None
            expr = reac["expression"] if bascule is not None and f >= bascule else p.get("expression", "neutre")
            pop = f - bascule if bascule is not None and f >= bascule else f
            graine = sum(ord(ch) for ch in p["id"])
            allume = p.get("allume", 0)  # numéro de naissance qui s'embrase : 0 à 1 ou {"de", "a", "u"} (numeros.py)
            if isinstance(allume, dict):
                u0, u1 = allume.get("u", (0.3, 0.5))
                allume = allume["de"] + (allume["a"] - allume["de"]) * lisse(borne((f / duree - u0) / max(1e-6, u1 - u0)))
            parle = p.get("parle") or plan.get("parlant") == p["id"]
            if p.get("sur") and hasattr(self.decor, "bascule"):
                self.persos[p["id"]].bascule = self.decor.bascule(f)
            self.persos[p["id"]].poser(f, e["pos"], rot, e["anim"], expr, graine=graine, regard=p.get("regard", 0),
                                       parole=max(parole, 0.01) if parle else 0,  # > 0 même entre deux mots : il parle
                                       pop=pop, debut=debut, fondu=fondu,
                                       graine_pose=g_pose, tient=p.get("tient"),
                                       geste_parole=self.parle_lisse(f) if parle else 0,
                                       couleur_objet=p.get("couleurObjet"), opacite=opacite, allume=allume)
        for o, ob in self.mobiles:
            if o.get("porteur"):  # objet qui descend se poser sur la tête d'un personnage, puis la suit ("pose": [u0, u1], "haut")
                q = self.persos[o["porteur"]]
                a0, a1 = o["pose"]
                k = lisse(borne((f / duree - a0) / (a1 - a0)))
                m = geo.CONV_INV @ q.arm.matrix_world @ q.pose_mat["Head"] @ q.os_rest["Head"].inverted() @ geo.CONV
                ob.matrix_world = geo.vers_blender(m @ q.rest["tete"] @ T(0, o.get("haut", 3) * (1 - k), 0))
        for fil in self.fils:
            fil.poser(f, duree)
        self.mots_tetes.poser(f)

    def rendre(self, f, chemin):
        if len(self.vues) > 1:                              # f = image du plan entier -> vue, puis image dans la vue
            d0 = self.vues[0]["debut"]
            v = max(i for i, q in enumerate(self.vues) if q["debut"] - d0 <= f)
            if v != self.vue:
                self.__init__(self.script, self.n_plan, self.r, v)
            f -= self.vues[v]["debut"] - d0
        self.poser(f)
        tmp = str(chemin) + ".brut.png"
        self.scene.render.filepath = tmp
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        dt = time.time() - t0
        im = Image.open(tmp).convert("RGB")
        if im.size != (L, H):
            im = im.resize((L, H), Image.LANCZOS)
        rgb = np.asarray(im, dtype=np.float32) / 255
        nuit = self.decor.nuit
        if nuit and self.r.get("halo", True):
            rgb = halo(rgb, self.plan.get("halo", 0.9))  # "halo" du plan : 0.12 avec les numéros lumineux, sinon ils brûlent
        if self.r.get("vignette", True):
            rgb = vignette(rgb, sombre=0.45 if nuit else 0.22)
        if self.plan.get("noir"):  # fondu au noir : "noir": [début, fin] en part du plan
            n0, n1 = self.plan["noir"]
            rgb = rgb * (1 - lisse(borne((f / self.plan["duree"] - n0) / max(1e-6, n1 - n0))))
        Image.fromarray((np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint8)).save(chemin)
        Path(tmp).unlink()
        return dt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("props")
    ap.add_argument("plan", type=int)
    ap.add_argument("sortie")
    ap.add_argument("--images", default=None)
    ap.add_argument("--ech", type=int, default=24)
    ap.add_argument("--res", type=float, default=0.667)
    ap.add_argument("--seuil", type=float, default=0.01)
    ap.add_argument("--rebonds", type=int, default=6)
    ap.add_argument("--foule-figee", action="store_true")
    ap.add_argument("--sans-persistance", action="store_true")
    ap.add_argument("--debruiteur", default="oidn")
    ap.add_argument("--prefiltre", default="ACCURATE")
    ap.add_argument("--visage", type=int, default=1024)
    a = ap.parse_args()
    props = json.loads(Path(a.props).read_text())
    script = props.get("script", props)
    reg = {"ech": a.ech, "res": a.res, "seuil": a.seuil, "rebonds": a.rebonds, "foule_figee": a.foule_figee,
           "sans_persistance": a.sans_persistance, "debruiteur": a.debruiteur, "prefiltre": a.prefiltre, "visage": a.visage}
    r = RenduPlan(script, a.plan, reg)
    duree = r.plan["duree"]
    if a.images:
        parts = [int(x) for x in a.images.split(":")]
        images = list(range(parts[0], min(duree, parts[1]), parts[2] if len(parts) > 2 else 1))
    else:
        images = list(range(duree))
    sortie = Path(a.sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    temps = []
    for f in images:
        dt = r.rendre(f, sortie / f"{f:04d}.png")
        temps.append(round(dt, 2))
        print(f"image {f}/{duree - 1} : {dt:.1f} s", flush=True)
    info = {"plan": a.plan, "duree_images": duree, "reglages": reg, "construction_s": round(r.t_construction, 2),
            "images": images, "temps_s": temps}
    (sortie / "temps.json").write_text(json.dumps(info, indent=1))
    print(json.dumps({k: v for k, v in info.items() if k not in ("images",)}))


if __name__ == "__main__":
    main()
