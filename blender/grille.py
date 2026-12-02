"""
Grille qualité / temps sur un vrai plan (défaut : plan 1 de super-pouvoir, décor place + foule).

  python blender/grille.py <props.json> <dossier> [plan=1] [image=60]

Chaque réglage rend 3 images consécutives dans un même processus (comme une machine de la chaîne) :
la 1re paie la mise en place, les suivantes montrent le temps « en régime ».
Qualité = SSIM (luminance) contre une référence 1080p à 128 échantillons, + planche visuelle (visage, foule, sol).
Résultat : <dossier>/grille.json, <dossier>/grille.md, <dossier>/planche-grille.jpg
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import uniform_filter

ICI = Path(__file__).parent
PROPS = sys.argv[1]
DOSSIER = Path(sys.argv[2])
PLAN = int(sys.argv[3]) if len(sys.argv) > 3 else 1
IMG = int(sys.argv[4]) if len(sys.argv) > 4 else 60
POLICE = ICI.parent / "public/polices/Poppins-ExtraBold.ttf"

# (nom, options de plan.py)
REGLAGES = [
    ("ref-1080p-128", ["--res", "1", "--ech", "128", "--seuil", "0.005"]),
    ("540p-16", ["--res", "0.5", "--ech", "16"]),
    ("540p-32", ["--res", "0.5", "--ech", "32"]),
    ("720p-8", ["--res", "0.667", "--ech", "8"]),
    ("720p-16", ["--res", "0.667", "--ech", "16"]),
    ("720p-24", ["--res", "0.667", "--ech", "24"]),
    ("720p-32", ["--res", "0.667", "--ech", "32"]),
    ("720p-64", ["--res", "0.667", "--ech", "64"]),
    ("1080p-4", ["--res", "1", "--ech", "4"]),
    ("1080p-8", ["--res", "1", "--ech", "8"]),
    ("1080p-16", ["--res", "1", "--ech", "16"]),
    ("1080p-32", ["--res", "1", "--ech", "32"]),
    ("720p-24-foule-figee", ["--res", "0.667", "--ech", "24", "--foule-figee"]),
    ("720p-24-sans-persistance", ["--res", "0.667", "--ech", "24", "--sans-persistance"]),
    ("720p-24-prefiltre-rapide", ["--res", "0.667", "--ech", "24", "--prefiltre", "FAST"]),
    ("720p-24-rebonds-3", ["--res", "0.667", "--ech", "24", "--rebonds", "3"]),
]
# zones (x0, y0, x1, y1) en pixels 1080×1920 pour la planche : visage du héros, foule, sol lointain
ZONES = {"heros": (430, 820, 650, 1040), "foule": (680, 700, 1000, 960), "sol": (40, 1120, 360, 1380)}


def ssim(a, b):
    a = a.astype(np.float64)
    b = b.astype(np.float64)
    C1, C2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    mu_a, mu_b = uniform_filter(a, 7), uniform_filter(b, 7)
    va = uniform_filter(a * a, 7) - mu_a ** 2
    vb = uniform_filter(b * b, 7) - mu_b ** 2
    cab = uniform_filter(a * b, 7) - mu_a * mu_b
    s = ((2 * mu_a * mu_b + C1) * (2 * cab + C2)) / ((mu_a ** 2 + mu_b ** 2 + C1) * (va + vb + C2))
    return float(s.mean())


def lum(chemin):
    return np.asarray(Image.open(chemin).convert("L"))


def main():
    DOSSIER.mkdir(parents=True, exist_ok=True)
    res_path = DOSSIER / "grille.json"
    res = json.loads(res_path.read_text()) if res_path.exists() else {}
    for nom, opts in REGLAGES:
        if nom in res:
            continue
        sortie = DOSSIER / nom
        n = 1 if nom.startswith("ref") else 3
        cmd = [sys.executable, str(ICI / "plan.py"), PROPS, str(PLAN), str(sortie), "--images", f"{IMG}:{IMG + n}"] + opts
        print(">>", nom, flush=True)
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        t = json.loads((sortie / "temps.json").read_text())
        res[nom] = {"options": opts, "construction_s": t["construction_s"], "temps_s": t["temps_s"]}
        res_path.write_text(json.dumps(res, indent=1))
        print("   ", t["temps_s"], flush=True)

    ref = lum(DOSSIER / "ref-1080p-128" / f"{IMG:04d}.png")
    duree = json.loads((DOSSIER / "ref-1080p-128" / "temps.json").read_text())["duree_images"]
    for nom, r in res.items():
        im = lum(DOSSIER / nom / f"{IMG:04d}.png")
        r["ssim"] = round(ssim(im, ref), 4)
        r["ssim_zones"] = {z: round(ssim(im[y0:y1, x0:x1], ref[y0:y1, x0:x1]), 4) for z, (x0, y0, x1, y1) in ZONES.items()}
        ts = r["temps_s"]
        r["regime_s"] = round(sum(ts[1:]) / len(ts[1:]), 1) if len(ts) > 1 else ts[0]
    res_path.write_text(json.dumps(res, indent=1))

    # tableau
    lignes = ["| réglage | 1re image (s) | en régime (s/image) | SSIM image | SSIM visage | SSIM foule | SSIM sol |",
              "|---|---|---|---|---|---|---|"]
    for nom, r in res.items():
        z = r["ssim_zones"]
        lignes.append(f"| {nom} | {r['temps_s'][0]} | {r['regime_s']} | {r['ssim']} | {z['heros']} | {z['foule']} | {z['sol']} |")
    (DOSSIER / "grille.md").write_text("\n".join(lignes) + "\n")
    print("\n".join(lignes))

    # planche : une ligne par réglage, les 3 zones agrandies ×1,5
    noms = list(res)
    zw = [int((x1 - x0) * 1.5) for (x0, y0, x1, y1) in ZONES.values()]
    zh = max(int((y1 - y0) * 1.5) for (x0, y0, x1, y1) in ZONES.values())
    marge = 330
    W = marge + sum(zw) + 10 * len(zw)
    planche = Image.new("RGB", (W, len(noms) * (zh + 10) + 10), "#1b2a3a")
    d = ImageDraw.Draw(planche)
    f = ImageFont.truetype(str(POLICE), 24)
    f2 = ImageFont.truetype(str(POLICE), 19)
    for i, nom in enumerate(noms):
        r = res[nom]
        y = 10 + i * (zh + 10)
        d.text((14, y + 20), nom, font=f, fill="white")
        d.text((14, y + 70), f"{r['regime_s']} s/image", font=f2, fill="#ffd27a")
        d.text((14, y + 100), f"SSIM {r['ssim']}", font=f2, fill="#9fd3ff")
        im = Image.open(DOSSIER / nom / f"{IMG:04d}.png")
        x = marge
        for (x0, y0, x1, y1), w in zip(ZONES.values(), zw):
            planche.paste(im.crop((x0, y0, x1, y1)).resize((w, int((y1 - y0) * 1.5)), Image.LANCZOS), (x, y))
            x += w + 10
    planche.save(DOSSIER / "planche-grille.jpg", quality=90)
    print("durée du plan :", duree, "images")


if __name__ == "__main__":
    main()
