"""Monte les images fixes avec le numéro et la phrase du plan : python planche.py <dossier d'images> <sortie.jpg> <colonnes> <n° d'essai,…>"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ICI = Path(__file__).resolve().parent
d, sortie, cols, nums = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), [int(x) for x in sys.argv[4].split(",")]
plans = json.loads((ICI / "controle-passant.json").read_text())["plans"]
w, h, g, top = 480, 853, 14, 92
f = ImageFont.truetype(str(ICI.parent.parent.parent / "public/polices/Poppins-Bold.ttf"), 24)
R = -(-len(nums) // cols)
P = Image.new("RGB", (cols * (w + g) + g, R * (h + top + g) + g), "#10162a")
D = ImageDraw.Draw(P)
for k, n in enumerate(nums):
    x, y = g + (k % cols) * (w + g), g + (k // cols) * (h + top + g)
    P.paste(Image.open(sorted(d.glob(f"{n:02d}-*.jpg"))[0]).resize((w, h), Image.LANCZOS), (x, y + top))
    l = [""]
    for m in f"{plans[n - 1]['n']}. {plans[n - 1]['texte']}".split():
        t = (l[-1] + " " + m).strip()
        if D.textlength(t, font=f) > w - 6:
            l.append(m)
        else:
            l[-1] = t
    D.multiline_text((x + 2, y + 6), "\n".join(l[:2]), font=f, fill="white", spacing=4)
P.save(sortie, quality=88)
