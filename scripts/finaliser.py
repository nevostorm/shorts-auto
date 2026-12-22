"""Finition d'une vidéo rendue : recolle les morceaux, ajoute la musique, met le son au niveau de TikTok, fabrique la couverture.
  git fetch --depth 1 origin rendu/<histoire>   puis extraire la branche dans un dossier à part
  python scripts/finaliser.py <dossier> <histoire> <sortie> [--musique m.mp3] [--volume 0.32] [--titre "LIGNE 1\\nLIGNE 2"] [--image 12.5]
Sortie : <histoire>-finale.mp4 (image copiée sans perte, son à -14 LUFS, crêtes sous -1,5 dB) et <histoire>-couverture.jpg (1080×1920).
Besoin de ffmpeg et skia-python. Les musiques ne vont jamais dans le dépôt (licence)."""
import argparse
import json
import re
import subprocess
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
NIVEAU = "I=-14:TP=-1.5:LRA=11"


def ff(*a):
    return subprocess.run(["ffmpeg", "-hide_banner", "-y", *map(str, a)], check=True, capture_output=True, text=True).stderr


def couverture(image, titre, sortie, y=560):
    import skia
    im = skia.Image.open(str(image))
    s = skia.Surface(1080, 1920)
    c = s.getCanvas()
    c.drawImageRect(im, skia.Rect.MakeWH(1080, 1920), skia.SamplingOptions(skia.FilterMode.kLinear))
    police = skia.Typeface.MakeFromFile(str(RACINE / "public" / "polices" / "Poppins-Black.ttf"))
    # la grille du profil TikTok coupe le haut et le bas : le titre reste entre 420 et 1300
    lignes = titre.split("\n")
    for k, l in enumerate(lignes):
        t = 210
        while skia.Font(police, t).measureText(l) > 940:
            t -= 4
        f = skia.Font(police, t)
        x = 540 - f.measureText(l) / 2
        y += t * 0.55 if k else 0
        for style, ep, coul in ((skia.Paint.kStroke_Style, t * 0.26, 0xFF111111), (skia.Paint.kFill_Style, 0, 0xFFFFFFFF if k % 2 == 0 else 0xFFFFD21F)):
            c.drawString(l, x, y, f, skia.Paint(AntiAlias=True, Style=style, StrokeWidth=ep, StrokeJoin=skia.Paint.kRound_Join, Color=coul))
        y += t * 0.55
    s.makeImageSnapshot().save(str(sortie), skia.kJPEG)


ap = argparse.ArgumentParser()
ap.add_argument("dossier", type=Path)
ap.add_argument("histoire")
ap.add_argument("sortie", type=Path)
ap.add_argument("--musique")
ap.add_argument("--volume", type=float, default=0.32)
ap.add_argument("--couper", help="passage à retirer, en secondes : debut:fin (raccord image et son, vidéo réencodée CRF 16)")
ap.add_argument("--titre")
ap.add_argument("--image", type=float, default=0.5, help="instant de la vidéo, en secondes (sous-titres compris)")
ap.add_argument("--fond", help="image Blender sans texte (blender/plan.py), préférable à --image")
ap.add_argument("--y", type=float, default=560, help="hauteur de la 1re ligne du titre")
a = ap.parse_args()
a.sortie.mkdir(parents=True, exist_ok=True)
src = a.dossier / f"{a.histoire}.mp4"
if not src.exists():
    src = a.sortie / f"{a.histoire}-brute.mp4"
    with open(src, "wb") as f:
        for q in sorted(a.dossier.glob(f"{a.histoire}.mp4.part*")):
            f.write(q.read_bytes())
if a.couper:
    d0, d1 = map(float, a.couper.split(":"))
    neuf = a.sortie / f"{a.histoire}-coupee.mp4"
    ff("-i", src, "-filter_complex", f"[0:v]split=2[x][y];[x]trim=end={d0},setpts=PTS-STARTPTS[v0];[y]trim=start={d1},setpts=PTS-STARTPTS[v1];"
       f"[0:a]asplit=2[p][q];[p]atrim=end={d0},afade=t=out:st={d0 - 0.03}:d=0.03,asetpts=PTS-STARTPTS[a0];[q]atrim=start={d1},afade=t=in:st={d1}:d=0.03,asetpts=PTS-STARTPTS[a1];"
       "[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]", "-r", "30", "-c:v", "libx264", "-crf", "16", "-preset", "medium",
       "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", neuf)
    src = neuf
duree = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)]))
if a.musique:  # la musique s'efface sous la voix, fondu de 4 s à la fin
    entrees = ["-i", src, "-stream_loop", "-1", "-i", a.musique]
    mel = (f"[0:a]aresample=48000,asplit=2[v][cle];[1:a]aresample=48000,volume={a.volume},afade=t=out:st={duree - 4}:d=4[m];"
           "[m][cle]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=450[md];[v][md]amix=inputs=2:duration=first:normalize=0")
else:
    entrees, mel = ["-i", src], "[0:a]aresample=48000"
mesure = json.loads(re.search(r"\{[^{}]*\}\s*$", ff(*entrees, "-filter_complex", f"{mel},loudnorm={NIVEAU}:print_format=json[a]", "-map", "[a]", "-t", duree, "-f", "null", "-").strip()).group())
print(f"niveau d'origine : {mesure['input_i']} LUFS, crête {mesure['input_tp']} dB")
reg = ":".join(f"measured_{k}={mesure['input_' + v]}" for k, v in (("I", "i"), ("TP", "tp"), ("LRA", "lra"), ("thresh", "thresh")))
final = a.sortie / f"{a.histoire}-finale.mp4"
ff(*entrees, "-filter_complex", f"{mel},loudnorm={NIVEAU}:{reg}:offset={mesure['target_offset']}[a]", "-map", "0:v", "-map", "[a]", "-t", duree,
   "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", final)
print(final)
if a.titre:
    tmp = Path(a.fond) if a.fond else a.sortie / "couverture.png"
    if not a.fond:
        ff("-ss", a.image, "-i", src, "-frames:v", "1", tmp)
    couverture(tmp, a.titre.replace("\\n", "\n"), a.sortie / f"{a.histoire}-couverture.jpg", a.y)
    if not a.fond:
        tmp.unlink()
