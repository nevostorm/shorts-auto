"""Étalonnage doux, plan par plan (demande de Pierre du 22/12 : luminosité et contraste soignés).
Détecte les coupes, mesure chaque plan (sans la zone des sous-titres) et corrige seulement ce qui en a besoin :
  - plan sombre (médiane des sujets basse) : ombres remontées, blancs et noirs inchangés ;
  - plan pâle (peu de noirs, image délavée) : contraste et saturation un peu renforcés.
Usage : python scripts/etalonner.py <video> [--garder 111,48]   → affiche les réglages (aucun fichier écrit)
Dans finaliser.py : --etalonner [--garder-sombre secondes]. « garder » = instants (s) de plans sombres voulus (nuit, ombre)."""
import subprocess
import sys

import cv2
import numpy as np

L, H = 180, 320


def plans(video):
    """[(image de début, image de fin exclue, luminances, saturation)]"""
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"scale={L}:{H}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    bornes, prec, petites, n = [0], None, [], 0
    while len(b := p.stdout.read(L * H * 3)) == L * H * 3:
        im = np.frombuffer(b, np.uint8).reshape(H, L, 3)
        haut = im[: int(H * 0.62)]  # sous-titres au tiers bas exclus
        hist = cv2.calcHist([haut], [0, 1, 2], None, [8, 8, 8], [0, 256] * 3).ravel() / haut[..., 0].size
        if prec is not None:
            ecart = np.abs(hist - prec[0]).sum() / 2 + np.abs(haut.astype(np.int16) - prec[1]).mean() / 60
            if ecart > 0.75 and n - bornes[-1] > 8:
                bornes.append(n)
        prec = (hist, haut.astype(np.int16))
        petites.append(im[::4, ::4].copy())
        n += 1
    p.wait()
    return [(a, b, np.stack(petites[a:b])) for a, b in zip(bornes, bornes[1:] + [n])]


def reglages(video, garder=(), ips=30):
    sortie = []
    for a, b, ims in plans(video):
        y = (ims @ np.array([0.114, 0.587, 0.299]))[:, : int(ims.shape[1] * 0.62)]
        moy, p10, p50 = y.mean(), np.percentile(y, 10), np.percentile(y, 50)
        if any(a <= g * ips < b for g in garder):
            continue
        if moy < 122 and p10 < 45:  # sombre : jusqu'à +16 % de la plage dans les ombres
            f = min(1.0, (122 - moy) / 35 + 0.25)
            sortie.append((a, b, "sombre", f, f"curves=all='0/0 0.12/{0.12 + 0.055 * f:.3f} 0.35/{0.35 + 0.085 * f:.3f} 0.7/{0.7 + 0.035 * f:.3f} 1/1'"))
        elif moy > 175 and p10 > 80:  # pâle : noirs plus francs, couleurs plus présentes
            f = min(1.0, (moy - 175) / 20 + 0.35)
            sortie.append((a, b, "pâle", f, f"curves=all='0/0 0.25/{0.25 - 0.045 * f:.3f} 0.6/{0.6 - 0.05 * f:.3f} 0.85/{0.85 - 0.02 * f:.3f} 1/1',eq=saturation={1 + 0.15 * f:.2f}"))
    return sortie


def filtre(regs):
    """Chaîne ffmpeg : chaque correction n'agit que sur ses images."""
    return ",".join(",".join(f"{x}{':' if '=' in x else '='}enable='between(n,{a},{b - 1})'" for x in f.split(",")) for a, b, _, _, f in regs)


if __name__ == "__main__":
    g = [float(x) for x in sys.argv[sys.argv.index("--garder") + 1].split(",")] if "--garder" in sys.argv else []
    for a, b, quoi, f, _ in reglages(sys.argv[1], g):
        print(f"{a / 30:6.2f}-{b / 30:6.2f} s  {quoi} {f:.2f}")
