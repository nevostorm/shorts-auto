"""
Animations Mixamo sur nos personnages (chantier 3).

Les FBX de Mixamo ne sont PAS dans le dépôt (public) : Pierre les garde ; on n'y met que les
mouvements déjà transposés sur notre squelette (blender/mixamo/gestes.npz), régénérables par :
  python blender/mixamo.py convertir <dossier des .fbx> [blender/mixamo/gestes.npz]
  python blender/mixamo.py recaler      (hauteurs au sol seulement, sans les FBX)

Transposition « par directions » (robuste aux poses de repos différentes : Mixamo est en T, nos
bras pendent le long du corps) : pour chaque os, D(t) = rotation monde de l'os Mixamo à l'image t
par rapport à SA pose de repos. On amène d'abord notre os dans la direction de repos Mixamo
(correction C = rotation minimale entre les deux directions), puis on applique D(t).
Ainsi chaque membre pointe exactement dans la direction du membre Mixamo, quelles que soient
les proportions (nos blocs sont plus trapus). Les hanches suivent la hauteur Mixamo mise à
l'échelle de nos jambes (pieds au sol) ; leur déplacement horizontal est retiré (la scène gère les
déplacements), sauf pour les gestes « une fois » (chute, etc.).

Désactiver : variable d'environnement MIXAMO=0 (retour aux gestes procéduraux de poses.py).
"""
import math
import os
import sys
from pathlib import Path

import numpy as np

ICI = Path(__file__).parent
sys.path.insert(0, str(ICI))
FICHIER = ICI / "mixamo" / "gestes.npz"

# os transposés (même liste et même ordre que personnage.OS)
OS = ["Hips", "Spine", "Spine1", "Spine2", "Neck", "Head"] + [
    f"{c}{n}" for c in ("Left", "Right")
    for n in ("Shoulder", "Arm", "ForeArm", "Hand", "UpLeg", "Leg", "Foot", "ToeBase")]
# direction de repos d'un os = vers la tête de cet os enfant (côté Mixamo)
ENFANT = {"Hips": "Spine", "Spine": "Spine1", "Spine1": "Spine2", "Spine2": "Neck", "Neck": "Head", "Head": "HeadTop_End"}
for _c in ("Left", "Right"):
    ENFANT.update({f"{_c}Shoulder": f"{_c}Arm", f"{_c}Arm": f"{_c}ForeArm", f"{_c}ForeArm": f"{_c}Hand",
                   f"{_c}Hand": f"{_c}HandMiddle1", f"{_c}UpLeg": f"{_c}Leg", f"{_c}Leg": f"{_c}Foot",
                   f"{_c}Foot": f"{_c}ToeBase", f"{_c}ToeBase": f"{_c}Toe_End"})

# Réglages par geste. boucle : le geste tourne en rond (départ décalé selon le personnage) ;
# sinon il est joué une fois depuis le début du geste puis reste sur sa dernière image.
# debut/fin : images Mixamo gardées (pour couper une entrée ou une sortie inutile).
REGLAGES = {
    "idle": {},
    "marche": {},
    "court": {},
    # course qui s'arrête, mains sur les genoux : on garde l'arrêt et l'essoufflement, joués une fois
    "essouffle": {"fichier": "court-fatigue", "boucle": False, "debut": 96},
    "salut": {},
    "applaudit": {},
    "haussement": {},
    "reflechit": {},
    "telephone": {"fin": 250},  # après, il tourne le dos à la caméra
    "moque": {},
    "agenouille": {},
    "assis": {},
    "allonge": {},
    "lance": {},
    "danse": {},
    "tremble": {},
    "saute": {},
    "victoire": {},
    "parle": {},  # assis qui parle : utilisé quand un personnage « assis » parle
    # le fichier « pointe » est un personnage accroupi qui se cache les yeux (pas un doigt pointé) :
    # nouveau geste « accroupi » ; « pointe » reste procédural
    "accroupi": {"fichier": "pointe"},
    # le fichier « tombe » est une chute dans le vide (à plat ventre, en l'air) : nouveau geste « chute » ;
    # « tombe » (tomber à la renverse) reste procédural
    "chute": {"fichier": "tombe", "en_l_air": True},
    # ajoutés le 22/12 (noms neufs : les gestes calculés `pointe`, `tombe`, `tire`, `grimpe` ne changent pas)
    "montre": {"boucle": False, "fin": 40},  # montre du doigt, bras gardé tendu
    "trebuche": {"boucle": False, "lacet_fixe": "debut"},          # recule en trébuchant puis tombe assis
    "se-releve": {"boucle": False, "lacet_fixe": "fin"},         # se relève du sol
    "regarde-derriere": {"boucle": False},  # se retourne pour regarder derrière lui
    "pleure": {"debut": 28, "fin": 165, "raccord": 15},  # la tête dans les mains
    "pousse": {},                           # pousse un objet lourd, sur place (à combiner avec un déplacement)
    "tire-corde": {"debut": 112, "fin": 288, "raccord": 12},                       # tire une corde à deux mains
    "suspendu": {"en_l_air": True},         # accroché par les mains, dans le vide
    "echelle": {"en_l_air": True},          # grimpe à une échelle, sur place
}

# ======================= conversion FBX -> gestes.npz (une fois) =======================
def convertir(dossier, sortie=FICHIER):
    import bpy
    from mathutils import Vector
    donnees = {}
    for nom_geste, reg in REGLAGES.items():
        f = Path(dossier) / f"{reg.get('fichier', nom_geste)}.fbx"
        if not f.exists():
            print("absent :", f.name)
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.fbx(filepath=str(f))
        arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
        a, b = (int(x) for x in arm.animation_data.action.frame_range)
        a = max(a, reg.get("debut", a))
        boucle = reg.get("boucle", True)
        b = min(b, reg.get("fin", b))
        sc = bpy.context.scene
        mw = arm.matrix_world
        os_m = {o: arm.data.bones["mixamorig:" + o] for o in OS}
        rest_q = {o: (mw @ os_m[o].matrix_local).to_3x3().normalized().to_quaternion() for o in OS}
        dirs = []
        for o in OS:
            t = (mw @ arm.data.bones["mixamorig:" + o].matrix_local).translation
            e = (mw @ arm.data.bones["mixamorig:" + ENFANT[o]].matrix_local).translation
            dirs.append(tuple((e - t).normalized()))
        h0 = (mw @ os_m["Hips"].matrix_local).translation.copy()
        rots, hanches = [], []
        for fr in range(a, b + 1):
            sc.frame_set(fr)
            pb = arm.pose.bones
            ligne = []
            for o in OS:
                q = (mw @ pb["mixamorig:" + o].matrix).to_3x3().normalized().to_quaternion()
                d = q @ rest_q[o].inverted()
                ligne.append((d.w, d.x, d.y, d.z))
            rots.append(ligne)
            h = (mw @ pb["mixamorig:Hips"].matrix).translation
            hanches.append(tuple((h - h0) / h0.z))  # en hauteurs de hanches
        rots = np.array(rots, np.float32)
        hanches = np.array(hanches, np.float32)
        rots, hanches = _face_camera(rots, hanches, boucle, fixe=reg.get("lacet_fixe", False))
        # quaternions continus (pas de saut de signe : le fondu reste propre)
        for i in range(1, len(rots)):
            s = np.sign(np.sum(rots[i] * rots[i - 1], axis=1, keepdims=True))
            rots[i] *= np.where(s == 0, 1, s)
        if k := reg.get("raccord", 0):  # boucle recoupée : la fin se fond dans le début sur k images
            u = (np.arange(k) / k)[:, None]
            m = rots[-k:] * (1 - u[..., None]) + rots[:k] * np.sign(np.sum(rots[-k:] * rots[:k], -1, keepdims=True)) * u[..., None]
            rots = np.concatenate([m / np.linalg.norm(m, axis=-1, keepdims=True), rots[k:-k]]).astype(np.float32)
            hanches = np.concatenate([hanches[-k:] * (1 - u) + hanches[:k] * u, hanches[k:-k]]).astype(np.float32)
        if boucle:
            hanches[:, 0:2] = 0.0  # sur place (x, y Blender = horizontal)
            if reg.get("en_l_air"):  # échelle : on retire la montée, la scène gère le déplacement
                hanches[:, 2] -= np.linspace(0, hanches[-1, 2] - hanches[0, 2], len(hanches))
        else:
            hanches[:, 0:2] -= hanches[0, 0:2]
        donnees[f"{nom_geste}.rot"] = rots
        donnees[f"{nom_geste}.hanches"] = hanches
        donnees[f"{nom_geste}.dirs"] = np.array(dirs, np.float32)
        print(f"{nom_geste:12s} {f.name:20s} {b - a + 1:5d} images")
    _caler_sol(donnees)
    Path(sortie).parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(sortie, **donnees)
    print("->", sortie, f"{Path(sortie).stat().st_size / 1e6:.2f} Mo")


def _quat_mul(a, b):
    w1, x1, y1, z1 = np.moveaxis(a, -1, 0)
    w2, x2, y2, z2 = np.moveaxis(b, -1, 0)
    return np.stack([w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2, w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
                     w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2], -1)


def _face_camera(rots, hanches, boucle, demi=15, fixe=False):
    """Retire la dérive de l'orientation du corps (lissée sur ±demi images) : le personnage garde la
    direction voulue par la scène (rotationY) ; les balancements naturels restent."""
    q = rots[:, 0]  # hanches
    w, x, y, z = q.T
    # vecteur « avant » (0, -1, 0) tourné par q
    fx = 2 * (x * y - w * z) * -1
    fy = (1 - 2 * (x * x + z * z)) * -1
    lacet = np.unwrap(np.arctan2(fx, -fy))
    if fixe:  # chute, relevé : le corps se couche, son « avant » n'a plus de sens ; on garde celui du départ (ou de la fin)
        lacet = np.full_like(lacet, lacet[0] if fixe == "debut" else lacet[-1])
    n = len(lacet)
    k = np.ones(2 * demi + 1) / (2 * demi + 1)
    if boucle and n > 2 * demi:
        ext = np.concatenate([lacet[-demi:] - (lacet[-1] - lacet[0]), lacet, lacet[:demi] + (lacet[-1] - lacet[0])])
        lisse_ = np.convolve(ext, k, "valid")
    else:
        lisse_ = np.convolve(np.pad(lacet, demi, mode="edge"), k, "valid")
    c = np.stack([np.cos(-lisse_ / 2), 0 * lisse_, 0 * lisse_, np.sin(-lisse_ / 2)], -1).astype(np.float32)
    rots = _quat_mul(c[:, None, :], rots).astype(np.float32)
    ca, sa = np.cos(-lisse_), np.sin(-lisse_)
    hx, hy = hanches[:, 0].copy(), hanches[:, 1].copy()
    hanches[:, 0] = ca * hx - sa * hy
    hanches[:, 1] = sa * hx + ca * hy
    return rots, hanches


def _caler_sol(donnees):
    """Hauteur ajoutée par geste (unités du personnage) pour poser le corps sur le sol : le point le plus bas
    de notre personnage (10e centile sur le geste) est ramené à 0. Gestes « en_l_air » : non calés."""
    global _cache
    import bpy
    import rendu
    from personnage import Personnage
    _cache = {}
    for k, v in donnees.items():
        g, champ = k.rsplit(".", 1)
        _cache.setdefault(g, {})[champ] = v
    for g in _cache:
        _cache[g]["sol"] = np.zeros(1, np.float32)
    sc = rendu.nouvelle_scene()
    p = Personnage("calage", {"coiffure": "courte"}, sc.collection, n_visage=64)
    for g in list(_cache):
        if REGLAGES[g].get("en_l_air"):
            donnees[f"{g}.sol"] = np.zeros(1, np.float32)
            continue
        n = len(_cache[g]["rot"])
        bas = []
        for f in np.linspace(0, n - 1, min(n, 24)).astype(int):
            p.poser(int(f), (0, 0, 0), 0, g, graine_pose=0)
            dg = bpy.context.evaluated_depsgraph_get()
            dg.update()
            ob = p.corps.evaluated_get(dg)
            me = ob.to_mesh()
            co = np.empty(len(me.vertices) * 3)
            me.vertices.foreach_get("co", co)
            co = co.reshape(-1, 3)
            mw = np.array(ob.matrix_world)
            bas.append((co @ mw[:3, :3].T + mw[:3, 3])[:, 2].min())
            ob.to_mesh_clear()
        donnees[f"{g}.sol"] = np.array([-np.percentile(bas, 10)], np.float32)
        print(f"  sol {g:12s} {donnees[f'{g}.sol'][0]:+.2f}")
    _cache = None


# ======================= lecture au rendu =======================
_cache = None


def actif():
    return os.environ.get("MIXAMO", "1") != "0" and FICHIER.exists()


def _charger():
    global _cache
    if _cache is None:
        z = np.load(FICHIER)
        _cache = {}
        for k in z.files:
            g, champ = k.rsplit(".", 1)
            _cache.setdefault(g, {})[champ] = z[k]
    return _cache


def a_geste(anim):
    return actif() and anim in _charger()


def image(anim, f, decalage=0):
    """(rotations [n_os, 4] wxyz, hanches [3]) du geste `anim` à l'image f du geste (f >= 0).
    Interpolation entre images ; en boucle, f + decalage tourne sur la longueur du geste."""
    g = _charger()[anim]
    n = len(g["rot"])
    if REGLAGES.get(anim, {}).get("boucle", True):
        x = (f + decalage) % n
        i0 = int(x)
        i1 = (i0 + 1) % n
    else:
        x = min(max(f, 0.0), n - 1)
        i0 = int(x)
        i1 = min(i0 + 1, n - 1)
    k = x - i0
    q0, q1 = g["rot"][i0], g["rot"][i1]
    s = np.sign(np.sum(q0 * q1, axis=1, keepdims=True))
    q = q0 * (1 - k) + q1 * np.where(s == 0, 1, s) * k  # nlerp : écart d'une image, suffisant
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    h = g["hanches"][i0] * (1 - k) + g["hanches"][i1] * k
    h = h.copy()
    h[2] += g["sol"][0] / 2.05 if "sol" in g else 0.0  # sol en unités ; hanches en hauteurs de hanches (2,05)
    return q, h, g["dirs"]


def longueur(anim):
    return len(_charger()[anim]["rot"])


def recaler(fichier=FICHIER):
    """Recalcule seulement la hauteur au sol de chaque geste (après un changement de corps ou de transposition)."""
    z = np.load(fichier)
    donnees = {k: z[k] for k in z.files}
    _caler_sol(donnees)
    np.savez_compressed(fichier, **donnees)


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "convertir":
        convertir(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else FICHIER)
    elif len(sys.argv) == 2 and sys.argv[1] == "recaler":
        recaler()
    else:
        print(__doc__)
