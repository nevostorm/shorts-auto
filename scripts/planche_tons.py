"""Planche des plans avec le TON DE VOIX de chaque réplique, une image par vue (coupes comprises : 7a, 7b…).
  python scripts/planche_tons.py instants <histoire>                 liste « plan@instant,… » à donner à images_fixes.py --plans
  python scripts/planche_tons.py monter <histoire> <dossier d'images> <sortie.jpg> <colonnes> <1er plan> <dernier plan> [décalage=étiquette,…]"""
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R0 = Path(__file__).resolve().parent.parent
plans = json.loads((R0 / "scripts" / f"{sys.argv[2]}.json").read_text())["plans"]


def instants(q):
    b = [0] + [c["a"] for c in q.get("coupes", [])] + [1]
    r = [round(a + (z - a) * 0.6, 2) for a, z in zip(b, b[1:])]
    return [min(u, q["noir"][0] - 0.05) if q.get("noir") else u for u in r]


if sys.argv[1] == "instants":
    print(",".join(f"{i}@{u:.2f}" for i, q in enumerate(plans, 1) for u in instants(q)))
    sys.exit()
dossier, sortie, cols, n0, n1 = Path(sys.argv[3]), sys.argv[4], int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7])
noms = dict(x.split("=") for x in sys.argv[8].split(",")) if len(sys.argv) > 8 else {}
TON = {"tendu": "#8f5bd6", "joie": "#e39a12", "emu": "#2f86d8", "surexcite": "#e2483a", "trouble": "#2f9a72", None: "#56607c"}
MOT = {"tendu": "tendu", "joie": "joie", "emu": "ému", "surexcite": "surexcité", "trouble": "troublé", None: "voix habituelle"}
QUI = {"heros": "Héros", "kevin": "Kevin", "forgeron": "Forgeron", "sorciere": "Sorcière"}
w, h, g, top = 400, 711, 12, 132
F = lambda t: ImageFont.truetype(str(R0 / "public/polices/Poppins-Bold.ttf"), t)
cartes = [(i, k, u, q) for i, q in enumerate(plans, 1) if n0 <= i <= n1 for k, u in enumerate(instants(q))]
R = -(-len(cartes) // cols)
P = Image.new("RGB", (cols * (w + g) + g, R * (h + top + g) + g), "#10162a")
D = ImageDraw.Draw(P)
for c, (i, k, u, q) in enumerate(cartes):
    x, y = g + (c % cols) * (w + g), g + (c // cols) * (h + top + g)
    im = Image.open(dossier / f"{i:02d}-{int(u * 100):02d}.jpg").resize((w, h), Image.LANCZOS)
    if q.get("texteEcran") and (u >= q.get("texteEcranA", 0) or q.get("noir")):
        if q.get("noir"):                                       # le texte arrive après le fondu au noir : montré en bandeau
            ImageDraw.Draw(im).rectangle((0, 0, w, 150), fill="black")
        ImageDraw.Draw(im).text((w / 2, 75 if q.get("noir") else h * 0.2), q["texteEcran"], font=ImageFont.truetype(str(R0 / "public/polices/Poppins-Black.ttf"), int(q.get("texteEcranTaille", 170) / 2.7)), fill="#ff4a3d", stroke_width=6, stroke_fill="white", anchor="mm")
    P.paste(im, (x, y + top))
    ton = q.get("ton")
    n = noms.get(str(i), str(i)) + (chr(97 + k) if q.get("coupes") else "")
    D.text((x + 2, y), n, font=F(26), fill="#ffd24d")
    t = (QUI[q["parlant"]] + " · " if q.get("parlant") in QUI else "") + MOT[ton]
    l = D.textlength(t, font=F(19))
    D.rounded_rectangle((x + w - l - 22, y + 3, x + w, y + 33), 9, fill=TON[ton])
    D.text((x + w - l - 11, y + 5), t, font=F(19), fill="white")
    if k:
        D.text((x + 2, y + 44), "(suite de la phrase)", font=F(19), fill="#8b95b5")
        continue
    li = [""]
    for m in q["texte"].split():
        s = (li[-1] + " " + m).strip()
        li = li + [m] if D.textlength(s, font=F(19)) > w - 4 else li[:-1] + [s]
    D.multiline_text((x + 2, y + 40), "\n".join(li[:4]), font=F(19), fill="white", spacing=1)
P.save(sortie, quality=86)
