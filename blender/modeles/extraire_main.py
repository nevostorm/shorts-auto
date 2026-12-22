"""Extrait la main de MakeHuman (base.obj, default.mhskel, default_weights.mhw : CC0) → modeles/main.npz.
Usage : python extraire_main.py <dossier des trois fichiers>. Repère de sortie : poignet à l'origine, doigts vers -y, paume vers -x, pouce côté +z, longueur 1."""
import json, sys
from pathlib import Path
import numpy as np
D = Path(sys.argv[1])
V, F, groupe, ok = [], [], "", True
for l in open(D / "base.obj"):
    m = l.split()
    if not m: continue
    if m[0] == "v": V.append([float(x) for x in m[1:4]])
    elif m[0] == "g": ok = m[1] == "body"
    elif m[0] == "f" and ok: F.append([int(x.split("/")[0]) - 1 for x in m[1:]])
V = np.array(V)
sk = json.load(open(D / "default.mhskel")); W = json.load(open(D / "default_weights.mhw"))["weights"]
art = lambda n: V[sk["joints"][n]].mean(0)
os_ = ["wrist.R"] + [f"metacarpal{i}.R" for i in range(1, 5)] + [f"finger{i}-{j}.R" for i in range(1, 6) for j in range(1, 4)]
bras = ["lowerarm02.R", "lowerarm01.R"]
P = np.zeros((len(V), len(os_)))
for k, n in enumerate(os_ + bras):
    for v, w in W.get(n, []): P[v, 0 if n in bras else k] += w
garde = P.sum(1) > 0.5
# avant-bras coupé court
po, k3 = art("wrist.R____head"), art("finger3-1.R____head")
f = (k3 - po) / np.linalg.norm(k3 - po); bout = art("finger3-3.R____tail"); L = np.linalg.norm(bout - po)
garde &= ((V - po) @ f) > -0.13 * L
c = art("finger2-1.R____head") - art("finger5-1.R____head"); c -= f * (c @ f); c /= np.linalg.norm(c)  # vers l'index
n = np.cross(f, c)
pouce = art("finger1-3.R____tail") - po
# la paume est du côté où le pouce descend / où les doigts plient au repos
pli = art("finger3-3.R____tail") - (art("finger3-1.R____head") + f * 0.5)
if (pli @ n) < 0: n = -n
A = np.stack([-n, -f, c])                       # lignes : x, y, z du repère de sortie
q = lambda X: ((X - po) @ A.T) / L
idx = np.full(len(V), -1); idx[garde] = np.arange(garde.sum())
faces = [[idx[i] for i in g] for g in F if all(garde[i] for i in g)]
if np.linalg.det(A) < 0: faces = [g[::-1] for g in faces]
Wn = P[garde]; Wn /= Wn.sum(1, keepdims=True)
tetes = np.array([q(art(n_ + "____head")) for n_ in os_]); fins = np.array([q(art(n_ + "____tail")) for n_ in os_])
np.savez_compressed(Path(__file__).parent / "main.npz", v=q(V[garde]).astype(np.float32), f=np.array(faces, np.int32), w=Wn.astype(np.float32), tetes=tetes, fins=fins, os=np.array(os_))
print(garde.sum(), "sommets", len(faces), "faces ; det", np.linalg.det(A))
for a, b, c_ in zip(os_, tetes.round(2), fins.round(2)): print(a, b, c_)
