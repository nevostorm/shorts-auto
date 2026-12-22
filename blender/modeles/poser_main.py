"""Calcule les poses de la main (pince, ouverte, stylo) → modeles/main-poses.npz (rotations par os). Besoin de scipy, une seule fois."""
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
ICI = Path(__file__).parent
D = np.load(ICI / "main.npz")
OS = [str(o)[:-2] for o in D["os"]]; T0, F0 = D["tetes"], D["fins"]
PARENT = {f"finger{i}-1": ("wrist" if i == 1 else f"metacarpal{i-1}") for i in range(1, 6)}
PARENT |= {f"finger{i}-{j}": f"finger{i}-{j-1}" for i in range(1, 6) for j in (2, 3)} | {f"metacarpal{i}": "wrist" for i in range(1, 5)}
rad = np.radians
def chaine(rot):
    """rot : os → matrice 3x3 locale. Renvoie os → (R, t) appliqué aux points de repos."""
    M = {}
    for k, o in enumerate(OS):
        Rl = rot.get(o, np.eye(3)); p = T0[k]
        loc = (Rl, p - Rl @ p)
        if o in PARENT:
            A, a = M[PARENT[o]]; loc = (A @ loc[0], A @ loc[1] + a)
        M[o] = loc
    return M
def plie(i, a, b, c, ecart=0):
    k = OS.index(f"finger{i}-1"); d = F0[k] - T0[k]; d = d / np.linalg.norm(d)
    ax = np.cross(d, [-1, 0, 0]); ax /= np.linalg.norm(ax)
    R1 = Ro.from_rotvec(ax * rad(a)) * Ro.from_euler("x", rad(ecart))
    return {f"finger{i}-1": R1.as_matrix(), f"finger{i}-2": Ro.from_rotvec(ax * rad(b)).as_matrix(), f"finger{i}-3": Ro.from_rotvec(ax * rad(c)).as_matrix()}
kp = OS.index("finger1-2"); dp = F0[kp] - T0[kp]; dp /= np.linalg.norm(dp)
axp = np.cross(dp, [-0.3, 0, -1.0]); axp /= np.linalg.norm(axp)   # flexion du pouce : vers la paume et l'index
def pouce(x):
    return {"finger1-1": Ro.from_rotvec(x[:3]).as_matrix(), "finger1-2": Ro.from_rotvec(axp * x[3]).as_matrix(), "finger1-3": Ro.from_rotvec(axp * x[4]).as_matrix()}
def bout(M, o):
    k = OS.index(o); R, t = M[o]; return R @ F0[k] + t, R @ ((F0[k] - T0[k]) / np.linalg.norm(F0[k] - T0[k]))
def cout(x, prior):
    M = chaine({**plie(2, *np.degrees(x[5:8]), 0), **pouce(x)})
    a, da = bout(M, "finger1-3"); b, db = bout(M, "finger2-3")
    e = b - a
    return np.concatenate([[8 * (np.linalg.norm(e) - 0.085), 3 * e[1], 3 * (e[2] - 0.01)], 0.5 * (da - np.array([0.35, -0.9, 0.0]) / 0.966), 0.5 * (db - np.array([-0.5, -0.86, 0])),
                           0.35 * x[:3], 0.6 * (x[3:5] - rad(prior[:2])), 0.5 * (x[5:8] - rad(prior[2:]))])
pr = np.array([12, 18, 42, 38, 12])
r = least_squares(cout, np.concatenate([[0, 0, 0], rad(pr)]), args=(pr,), bounds=([-1.2] * 3 + [-0.1, -0.1, 0.2, 0.2, 0], [1.2] * 3 + [0.8, 1.0, 1.4, 1.5, 0.7]))
x = r.x; print("coût", r.cost, "pouce", np.degrees(x[:5]).round(), "index", np.degrees(x[5:8]).round())
pince = {**pouce(x), **plie(2, *np.degrees(x[5:8])), **plie(3, 46, 48, 26), **plie(4, 50, 54, 30), **plie(5, 44, 50, 30)}
ouverte = {**pouce([0, 0, 0.0, rad(6), rad(8)]), **plie(2, 6, 14, 8, 3), **plie(3, 10, 16, 10), **plie(4, 14, 18, 10), **plie(5, 14, 20, 10, -4)}
M = chaine(pince); a, _ = bout(M, "finger1-3"); b, _ = bout(M, "finger2-3"); print("bouts", a.round(3), b.round(3))
sortie = {f"{n}.{o}": Ro.from_matrix(p.get(o, np.eye(3))).as_rotvec() for n, p in (("pince", pince), ("ouverte", ouverte)) for o in OS}
np.savez(ICI / "main-poses.npz", point=(a + b) / 2, **sortie)
