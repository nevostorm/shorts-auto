"""
Fils rouges (vidéo « le fil rouge ») : fils animés d'un plan (`Fil`) et fils du décor (`FilsMonde`).
Repère three.js. Un fil = un tube dont les sommets sont recalculés à chaque image.

Champ `fils` d'un plan (liste) :
  chemin   : points traversés. Chaque point = [x, y, z] ou "perso:D" / "perso:G" (poignet) / "perso:M" (entre les paumes)
  tension  : 0 (tout mou) → 1 (droit), nombre ou [[seconde, valeur], …]
  coups    : secondes (depuis le début du plan) où un coup ARRIVE au premier point ; l'onde remonte le fil depuis l'autre bout
  sens     : "arrive" (défaut) ou "part" (l'onde part du premier point : le héros tire)
  tremble  : amplitude de vibration (fil trop tendu), nombre ou [[seconde, valeur], …]
  rayon    : 0,07 par défaut
  porte    : objets accrochés : {"type": "panier", "u": [0.1, 0.9], "couleur": …} (u = part du fil, départ → arrivée)
  part     : true = tous les temps ci-dessus sont des fractions du plan (0 → 1) au lieu de secondes
  pousse   : [début, fin] en fraction du plan : le fil pousse depuis le premier point
  apparait : fraction du plan avant laquelle le fil est invisible
Le fil ne traverse jamais le sol : il se pose dessus (decor.hauteur_sol).
"""
import math

import numpy as np
import bpy
from mathutils import Vector

import geo
import objets
from geo import T, R

ROUGE = "#e3202c"
FPS = 30
_C3 = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)


def poignets(specs, perso):
    """Poignets (« D », « G ») du personnage reliés à un fil du plan."""
    return sorted({q.split(":")[1] for s in specs or [] for q in s["chemin"]
                   if isinstance(q, str) and q.split(":")[0] == perso and q.split(":")[1] in "DG"})


def matiere_fil(nuit):
    return geo.matiere(ROUGE, 0.55, emission="#ff2a30", force_emission=0.75 if nuit else 0.22)


def valeur(v, t, defaut):
    """Nombre, ou liste [[seconde, valeur], …] interpolée."""
    if v is None:
        return defaut
    if isinstance(v, (int, float)):
        return v
    return float(np.interp(t, [a for a, _ in v], [b for _, b in v]))


def _tube(nom, n_fils, n_pts, cotes, mat, collection):
    """Maillage de n_fils tubes de n_pts anneaux (sommets à remplir ensuite)."""
    f = np.arange(n_fils)[:, None, None] * n_pts * cotes
    i = np.arange(n_pts - 1)[None, :, None] * cotes
    j = np.arange(cotes)[None, None, :]
    j2 = (j + 1) % cotes
    q = np.stack(np.broadcast_arrays(f + i + j, f + i + j2, f + i + cotes + j2, f + i + cotes + j), -1).reshape(-1, 4)
    me = bpy.data.meshes.new(nom)
    me.vertices.add(n_fils * n_pts * cotes)
    me.loops.add(q.size)
    me.polygons.add(len(q))
    me.loops.foreach_set("vertex_index", q.astype(np.int32).ravel())
    me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(q), dtype=bool))
    me.update(calc_edges=True)
    me.materials.append(mat)
    ob = bpy.data.objects.new(nom, me)
    collection.objects.link(ob)
    return ob


def _ecrire(ob, V):
    ob.data.vertices.foreach_set("co", (V.reshape(-1, 3) @ _C3.T).astype(np.float32).ravel())
    ob.data.update()
    ob.update_tag()


class FilsMonde:
    """Les centaines de fils qui traversent le Vide : A et B = extrémités, creux = flèche au milieu."""
    N, COTES = 22, 5

    def __init__(self, collection, nuit, rayon=0.045):
        self.A, self.B, self.creux, self.phase = [], [], [], []
        self.col, self.nuit, self.rayon, self.ob = collection, nuit, rayon, None

    def ajouter(self, a, b, creux, phase):
        self.A.append(tuple(a)); self.B.append(tuple(b)); self.creux.append(creux); self.phase.append(phase)

    def poser(self, frame):
        if not self.A:
            return
        if self.ob is None:
            self.ob = _tube("fils-monde", len(self.A), self.N, self.COTES, matiere_fil(self.nuit), self.col)
            self.a, self.b = np.array(self.A, float), np.array(self.B, float)
            self.c, self.ph = np.array(self.creux), np.array(self.phase)
        u = np.linspace(0, 1, self.N)
        ventre = 4 * u * (1 - u)
        P = self.a[:, None] + (self.b - self.a)[:, None] * u[None, :, None]
        vent = np.sin(frame * 0.05 + self.ph)
        P[..., 1] -= (self.c * (1 + 0.06 * vent))[:, None] * ventre
        P[..., 2] += (0.12 * np.sin(frame * 0.037 + self.ph * 2))[:, None] * ventre
        t = np.gradient(P, axis=1)
        t /= np.linalg.norm(t, axis=-1, keepdims=True)
        n1 = np.cross(t, [0, 0, 1.0])
        n1 /= np.linalg.norm(n1, axis=-1, keepdims=True)
        n2 = np.cross(t, n1)
        a = 2 * math.pi * np.arange(self.COTES) / self.COTES
        V = P[:, :, None] + self.rayon * (np.cos(a)[None, None, :, None] * n1[:, :, None] + np.sin(a)[None, None, :, None] * n2[:, :, None])
        _ecrire(self.ob, V)


class Fil:
    N, COTES = 260, 8

    def __init__(self, spec, collection, decor, persos):
        self.s, self.decor, self.persos = spec, decor, persos
        self.rayon = spec.get("rayon", 0.07)
        self.ob = _tube("fil", 1, self.N, self.COTES, matiere_fil(decor.nuit), collection)
        self.porte = []
        for i, o in enumerate(spec.get("porte") or []):
            lot = geo.Lot(f"porte-{i}")
            objets.construire(lot, o["type"], o.get("couleur"))
            self.porte.append((o, lot.objet(collection)))

    def _noeuds(self):
        return [np.array(self.persos[q.split(":")[0]].point(q.split(":")[1])[:] if isinstance(q, str) else q, float)
                for q in self.s["chemin"]]

    def courbe(self, f, duree):
        """Points du fil à l'image f (N points, espacés régulièrement)."""
        t = f / FPS
        # temps donnés en fraction du plan → secondes
        e = duree / FPS if self.s.get("part") else 1.0
        cle = lambda v: [[x * e, y] for x, y in v] if isinstance(v, list) else v
        coups = [c * e for c in self.s.get("coups") or []]
        nds = self._noeuds()
        tension = valeur(cle(self.s.get("tension")), t, 0.9)
        morceaux = []
        for i, (a, b) in enumerate(zip(nds, nds[1:])):
            u = np.linspace(0, 1, 120)[:, None]
            P = a + (b - a) * u
            lg = np.linalg.norm(b - a)
            horiz = math.hypot(b[0] - a[0], b[2] - a[2])
            ventre = (4 * u * (1 - u))[:, 0]
            P[:, 1] -= ventre * horiz * ((1 - tension) * 0.55 + 0.004)
            # fil mou : il serpente (sur le côté à plat, en travers quand il pend)
            mou = (1 - tension) ** 1.5
            onde = np.sin(u[:, 0] * lg * 0.55 + i * 2 + f * 0.03) * ventre * mou
            P[:, 2] += onde * 0.9
            P[:, 0] += np.sin(u[:, 0] * lg * 0.37 + 1 + f * 0.022) * ventre * mou * (lg - horiz) / max(lg, 1e-6) * 1.1
            morceaux.append(P if i == 0 else P[1:])
        P = np.concatenate(morceaux)
        # rééchantillonnage régulier
        d = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))))
        self.longueur = L = d[-1]
        # les 40 premières unités (celles qu'on voit de près) reçoivent les trois quarts des points
        pres = min(L, 40.0)
        n1 = self.N * 3 // 4
        s = np.linspace(0, L, self.N) if L <= 40 else np.concatenate((np.linspace(0, pres, n1, endpoint=False), np.linspace(pres, L, self.N - n1)))
        P = np.stack([np.interp(s, d, P[:, k]) for k in range(3)], 1)
        # angles adoucis (bord de la falaise) : moyenne sur ~1 unité, extrémités intactes
        Q = np.stack([np.mean([np.interp(np.clip(s + dd, 0, L), s, P[:, k]) for dd in np.linspace(-0.55, 0.55, 7)], 0) for k in range(3)], 1)
        w = (np.clip(s / 0.8, 0, 1) * np.clip((L - s) / 0.8, 0, 1))[:, None] * (0.0 if any(isinstance(q, str) and q.endswith(":M") for q in self.s["chemin"][1:]) else 1.0)
        P = P * (1 - w) + Q * w
        attache = np.clip(s / 0.8, 0, 1) * np.clip((L - s) / 0.8, 0, 1)
        dep = np.zeros(len(s))
        tr = valeur(cle(self.s.get("tremble")), t, 0)
        if tr:
            dep += tr * np.sin(s * 1.3) * math.sin(f * 2.4)
        # coups : bosse qui court le long du fil (12 images de trajet sur 22 unités), puis petite vibration
        for tc in coups:
            k = (t - tc) / 0.4
            pos = -k * 22 if self.s.get("sens", "arrive") == "arrive" else (k * 22)
            if -1 <= k <= 1 and 0 <= pos <= L:
                dep += 0.75 * np.exp(-((s - pos) / 0.75) ** 2)
            if self.s.get("sens", "arrive") == "arrive" and 0 <= t - tc < 0.35:
                dep += 0.22 * (1 - (t - tc) / 0.35) * np.sin(s * 1.6) * math.cos((t - tc) * 60)
        tg = np.gradient(P, axis=0)
        tg /= np.maximum(np.linalg.norm(tg, axis=1, keepdims=True), 1e-9)
        # déplacement perpendiculaire au fil : vers le haut à plat, vers l'extérieur de la falaise quand il pend
        dir_ = np.array([0, 1.0, 0]) - tg * tg[:, 1:2]
        ext = np.array([1.0 if P[-1, 0] < 0 else -1.0, 0, 0])
        w = np.abs(tg[:, 1:2]) ** 4
        dir_ = dir_ * (1 - w) + ext * w
        P = P + dir_ * (dep * attache)[:, None]
        # se pose sur le sol
        for i in range(len(P)):
            h = self.decor.hauteur_sol(P[i, 0], P[i, 2]) if hasattr(self.decor, "hauteur_sol") else 0.0
            if h is not None and P[i, 1] < h + self.rayon and P[i, 1] > h - 6:
                P[i, 1] = h + self.rayon
        return P

    def poser(self, f, duree):
        k = f / max(1, duree)
        self.ob.hide_render = k < self.s.get("apparait", 0)
        P = self.courbe(f, duree)
        if self.s.get("pousse"):
            a, b = self.s["pousse"]
            q = max(0.004, min(1.0, (k - a) / max(1e-6, b - a)))
            x = np.linspace(0, 1, len(P))
            P = np.stack([np.interp(x * q, x, P[:, c]) for c in range(3)], 1)
        t = np.gradient(P, axis=0)
        t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
        # repère transporté le long du fil (pas de torsion, même quand il pend à la verticale)
        n = np.cross(t[0], [0, 0, 1.0])
        if np.linalg.norm(n) < 0.1:
            n = np.cross(t[0], [1.0, 0, 0])
        N1 = np.zeros_like(P)
        for i in range(len(P)):
            n = n - t[i] * n.dot(t[i])
            n /= max(np.linalg.norm(n), 1e-9)
            N1[i] = n
        N2 = np.cross(t, N1)
        a = 2 * math.pi * np.arange(self.COTES) / self.COTES
        V = P[:, None] + self.rayon * (np.cos(a)[None, :, None] * N1[:, None] + np.sin(a)[None, :, None] * N2[:, None])
        _ecrire(self.ob, V)
        d = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))))
        for i, (o, ob) in enumerate(self.porte):
            u = o.get("u", 0.5)
            if isinstance(u, list):
                k = max(0.0, min(1.0, f / max(1, duree)))
                u = u[0] + (u[1] - u[0]) * k
            q = [float(np.interp(u * d[-1], d, P[:, k])) for k in range(3)]
            j = min(len(P) - 1, int(np.searchsorted(d, u * d[-1])))
            ob.matrix_world = geo.vers_blender(T(*q) @ R(0, math.atan2(-t[j][2], t[j][0]), 0.07 * math.sin(f * 0.13 + i)))
