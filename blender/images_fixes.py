"""Images fixes d'un script (planche des plans à valider AVANT tout rendu), une machine = une part des plans.
  python blender/images_fixes.py scripts/<h>.json <part i> <sur n> <dossier> [--plans 1,5,12@0.3] [--ech 8] [--res 0.5]
`12@0.3` = plan 12 à 30 % de sa durée (défaut 0.5). Sortie : <dossier>/<plan>-<instant>.jpg, sans textes."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from timeline import timeline  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("script")
ap.add_argument("i", type=int)
ap.add_argument("n", type=int)
ap.add_argument("sortie")
ap.add_argument("--plans", default="")
ap.add_argument("--ech", default="8")
ap.add_argument("--res", default="0.5")
a = ap.parse_args()
s = json.loads(Path(a.script).read_text())
plans, _ = timeline(s.get("script", s))
liste = [x.partition("@") for x in a.plans.split(",") if x] or [(str(k + 1), "", "") for k in range(len(plans))]
Path(a.sortie).mkdir(parents=True, exist_ok=True)
rate = []
for num, _, u in liste[a.i::a.n]:
    d, u = plans[int(num) - 1]["duree"], float(u or 0.5)
    f = min(d - 1, int(d * u))
    t = Path(a.sortie) / f"brut-{num}-{f}"
    r = subprocess.run([sys.executable, str(ICI / "plan.py"), a.script, num, str(t), "--images", f"{f}:{f + 1}", "--ech", a.ech, "--res", a.res])
    if r.returncode or not (t / f"{f:04d}.png").exists():
        rate.append(num)
        continue
    from PIL import Image
    Image.open(t / f"{f:04d}.png").resize((720, 1280), Image.LANCZOS).save(Path(a.sortie) / f"{int(num):02d}-{int(u * 100):02d}.jpg", quality=90)
    for x in t.iterdir():
        x.unlink()
    t.rmdir()
if rate:
    print("::error::plans en échec :", ", ".join(rate))
    sys.exit(1)
