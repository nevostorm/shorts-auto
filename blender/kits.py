"""Objets 3D des packs Kenney (CC0, https://kenney.nl) : lecture directe des .glb de `blender/kits/<pack>/`.
Dans un plan : {"type": "kit:food/burger", "position": [...], "taille": 3} ; la taille est ramenée à `TAILLE` (plus grand côté = 1)
puis multipliée par la `taille` de l'objet : taille 5.4 = la taille d'un personnage. L'objet est posé au sol, centré.
Liste : `python blender/kits.py [mot]`. Packs : food, train, furniture, nature, car."""
import json
import struct
from functools import lru_cache
from pathlib import Path

import numpy as np

DOSSIER = Path(__file__).resolve().parent / "kits"
TYPES = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
NB = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def _hex_lineaire(c):
    """Couleur glTF (linéaire) vers hexadécimal sRGB."""
    c = np.clip(np.array(c[:3], float), 0, 1)
    s = np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
    return "#%02x%02x%02x" % tuple(int(round(v * 255)) for v in s)


def _matrice(n):
    if "matrix" in n:
        return np.array(n["matrix"], float).reshape(4, 4).T
    x, y, z, w = n.get("rotation", (0, 0, 0, 1))
    r = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                  [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                  [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    m = np.eye(4)
    m[:3, :3] = r * np.array(n.get("scale", (1, 1, 1)), float)
    m[:3, 3] = n.get("translation", (0, 0, 0))
    return m


@lru_cache(None)
def charger(nom):
    """« pack/objet » → liste de (couleur, (sommets, normales, faces)), repère three.js, plus grand côté = 1, posé à y = 0."""
    b = (DOSSIER / f"{nom}.glb").read_bytes()
    lg = struct.unpack("<I", b[12:16])[0]
    g, bin_ = json.loads(b[20:20 + lg]), b[28 + lg:]

    def lire(i):
        a = g["accessors"][i]
        v = g["bufferViews"][a["bufferView"]]
        t, n = np.dtype(TYPES[a["componentType"]]), NB[a["type"]]
        d, pas = v.get("byteOffset", 0) + a.get("byteOffset", 0), v.get("byteStride") or t.itemsize * n
        x = np.lib.stride_tricks.as_strided(np.frombuffer(bin_, "u1")[d:], (a["count"], t.itemsize * n), (pas, 1)).copy()
        x = x.view(t).reshape(a["count"], n).astype(float)
        return x / np.iinfo(t).max if a.get("normalized") else x

    @lru_cache(None)
    def image(i):
        import io
        from PIL import Image
        im = g["images"][i]
        if "uri" in im:
            src = DOSSIER / nom.split("/")[0] / Path(im["uri"]).name
        else:
            v = g["bufferViews"][im["bufferView"]]
            src = io.BytesIO(bin_[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]])
        return np.asarray(Image.open(src).convert("RGB"))

    parts = {}

    def visiter(i, m):
        n = g["nodes"][i]
        m = m @ _matrice(n)
        for p in g["meshes"][n["mesh"]]["primitives"] if "mesh" in n else ():
            at = p["attributes"]
            V = lire(at["POSITION"]) @ m[:3, :3].T + m[:3, 3]
            N = lire(at["NORMAL"]) @ np.linalg.inv(m[:3, :3])
            N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
            F = (lire(p["indices"]).astype(int).ravel() if "indices" in p else np.arange(len(V))).reshape(-1, 3)
            pbr = g["materials"][p["material"]].get("pbrMetallicRoughness", {}) if "material" in p else {}
            if "baseColorTexture" in pbr and "TEXCOORD_0" in at:  # palette : une couleur par triangle
                im = image(g["textures"][pbr["baseColorTexture"]["index"]]["source"])
                uv = lire(at["TEXCOORD_0"])[F].mean(1) % 1.0
                px = im[np.minimum((uv[:, 1] * im.shape[0]).astype(int), im.shape[0] - 1), np.minimum((uv[:, 0] * im.shape[1]).astype(int), im.shape[1] - 1)]
                px = (px // 6) * 6 + 3  # regroupe les teintes presque égales
                cles = np.array(["#%02x%02x%02x" % tuple(c) for c in px])
            else:
                cles = np.full(len(F), _hex_lineaire(pbr.get("baseColorFactor", (0.8, 0.8, 0.8))))
            for c in np.unique(cles):
                f = F[cles == c]
                parts.setdefault(str(c), []).append((V[f].reshape(-1, 3), N[f].reshape(-1, 3)))
        for e in n.get("children", ()):
            visiter(e, m)

    for i in g["scenes"][g.get("scene", 0)]["nodes"]:
        visiter(i, np.eye(4))
    tout = np.concatenate([v for l in parts.values() for v, _ in l])
    a, z = tout.min(0), tout.max(0)
    centre, k = np.array([(a[0] + z[0]) / 2, a[1], (a[2] + z[2]) / 2]), 1 / (z - a).max()
    r = []
    for c, l in parts.items():
        V, N = (np.concatenate(x) for x in zip(*l))
        r.append((c, ((V - centre) * k, N, [[i, i + 1, i + 2] for i in range(0, len(V), 3)])))
    return r


def ajouter(lot, nom, base):
    from geo import matiere
    for c, forme in charger(nom):
        lot.ajouter(forme, base, matiere(c, 0.65))


if __name__ == "__main__":
    import sys
    mot = sys.argv[1] if len(sys.argv) > 1 else ""
    print(*(str(p.relative_to(DOSSIER))[:-4] for p in sorted(DOSSIER.glob("*/*.glb")) if mot in str(p)), sep="\n")
