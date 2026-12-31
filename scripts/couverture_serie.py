"""Couverture de la série « Ma vie dans un jeu » : même titre à chaque épisode, seul le numéro change.
python scripts/couverture_serie.py <image de fond 1080x1920 sans sous-titre> <numéro> <sortie.jpg>
Le visage doit finir au-dessus de y = 1290. Tout reste entre 240 et 1680 (la grille du profil TikTok coupe le reste)."""
import sys
from pathlib import Path
import skia

fond, numero, sortie = sys.argv[1:4]
police = skia.Typeface.MakeFromFile(str(Path(__file__).resolve().parent.parent / "public" / "polices" / "Poppins-Black.ttf"))
s = skia.Surface(1080, 1920)
c = s.getCanvas()
c.drawImageRect(skia.Image.open(fond), skia.Rect.MakeWH(1080, 1920), skia.SamplingOptions(skia.FilterMode.kLinear))
BLANC, JAUNE = 0xFFFFFFFF, 0xFFFFD21F
lignes = [("MA VIE", 150, 1418, JAUNE), ("DANS UN JEU", 150, 1555, JAUNE), (f"PARTIE {numero}", 92, 1660, BLANC)]
# tous les contours d'abord, puis tous les remplissages : aucune ligne ne mord sur une autre
for contour in (True, False):
    for texte, t, y, couleur in lignes:
        f = skia.Font(police, t)
        p = skia.Paint(AntiAlias=True, Color=0xFF111111 if contour else couleur, StrokeWidth=t * 0.26 if contour else 0,
                       Style=skia.Paint.kStroke_Style if contour else skia.Paint.kFill_Style, StrokeJoin=skia.Paint.kRound_Join)
        c.drawString(texte, 540 - f.measureText(texte) / 2, y, f, p)
s.makeImageSnapshot().save(sortie, skia.kJPEG)
