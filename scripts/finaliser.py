"""Finition d'une vidéo rendue : recolle les morceaux, ajoute la musique, met le son au niveau de TikTok, fabrique la couverture.
  git fetch --depth 1 origin rendu/<histoire>   puis extraire la branche dans un dossier à part
  python scripts/finaliser.py <dossier> <histoire> <sortie> [--musique m.mp3] [--ecart 18] [--etalonner] [--titre "LIGNE 1\\nLIGNE 2"] [--image 12.5]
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
ap.add_argument("--bruitages", type=Path, help="JSON [{son, t, volume, de, duree}] : vrais bruitages ajoutés (t en secondes AVANT coupe ; son = bout du nom de fichier)")
ap.add_argument("--sons", type=Path, help="dossier des bruitages (hors dépôt : licence Pixabay)")
ap.add_argument("--volume", type=float, help="volume de la musique ; absent = réglé tout seul pour respecter --ecart")
ap.add_argument("--ecart", type=float, default=18, help="la musique reste à tant de dB sous la voix pendant les répliques (15 = présente, 20 = discrète)")
ap.add_argument("--etalonner", action="store_true", help="luminosité et contraste corrigés plan par plan (voir etalonner.py ; vidéo réencodée CRF 16)")
ap.add_argument("--reprendre", action="store_true", help="garde l'image déjà coupée et étalonnée dans <sortie> : ne refait que le son (1 min)")
ap.add_argument("--garder-sombre", default="", help="instants (s, avant coupe) des plans sombres voulus, à ne pas éclaircir")
ap.add_argument("--couper", help="passages à retirer, en secondes : debut:fin,debut:fin (raccord image et son, vidéo réencodée CRF 16)")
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
etal = ""
neuf = a.sortie / f"{a.histoire}-coupee.mp4"
a.reprendre = a.reprendre and neuf.exists()
if a.etalonner and not a.reprendre:
    import etalonner
    regs = etalonner.reglages(src, [float(x) for x in a.garder_sombre.split(",") if x])
    etal = etalonner.filtre(regs)
    print("étalonnage :", ", ".join(f"{d / 30:.1f}s {q}" for d, _, q, _, _ in regs) or "rien à corriger")
if etal and not a.couper:
    a.couper = "0:0"  # un seul passage d'encodage, sans rien retirer
if a.couper:
    coupes = [tuple(map(float, c.split(":"))) for c in a.couper.split(",")]
    coupes = [c for c in coupes if c[1] > c[0]]
    bornes = [0.0, *(t for c in coupes for t in c), 1e6]
    gardes = list(zip(bornes[::2], bornes[1::2]))
    n = len(gardes)
    f = f"[0:v]{etal + ',' if etal else ''}split={n}" + "".join(f"[x{k}]" for k in range(n)) + f";[0:a]asplit={n}" + "".join(f"[y{k}]" for k in range(n)) + ";"
    for k, (d0, d1) in enumerate(gardes):
        fondu = f",afade=t=out:st={d1 - d0 - 0.03:.3f}:d=0.03" if k < n - 1 else ""
        f += (f"[x{k}]trim={d0}:{d1},setpts=PTS-STARTPTS[v{k}];"
              f"[y{k}]atrim={d0}:{d1},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.03{fondu}[a{k}];")
    f += "".join(f"[v{k}][a{k}]" for k in range(n)) + f"concat=n={n}:v=1:a=1[v][a]"
    if not a.reprendre:
        ff("-i", src, "-filter_complex", f, "-map", "[v]", "-map", "[a]", "-r", "30", "-c:v", "libx264", "-crf", "16", "-preset", "medium",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", neuf)
    src = neuf
duree = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)]))


def ecart_voix(entrees, mel):
    """Écart médian voix - musique (dB) pendant les répliques, par tranches de 0,1 s."""
    import numpy as np
    def db(etiquette, graphe):
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", *map(str, entrees), "-filter_complex", graphe, "-map", etiquette, "-t", str(duree),
                                          "-f", "f32le", "-ac", "1", "-ar", "48000", "-"], capture_output=True, check=True).stdout, np.float32)
        k = len(x) // 4800
        return 20 * np.log10(np.sqrt((x[: k * 4800].reshape(k, 4800) ** 2).mean(1)) + 1e-7)
    v, m = db("[o]", "[0:a]aresample=48000[o]"), db("[md]", mel)
    k = min(len(v), len(m))
    v, m = v[:k], m[:k]
    p = v > np.percentile(v, 95) - 12  # tranches où l'on parle
    return float(np.median((v - m)[p])), float(np.percentile((v - m)[p], 10))


if a.musique:  # niveau de la musique régularisé, creux dans les fréquences de la voix ; la musique s'efface sous la voix, fondu de 4 s à la fin
    entrees = ["-i", src, "-stream_loop", "-1", "-i", a.musique]
    def graphe(vol):
        return (f"[1:a]aresample=48000,dynaudnorm=f=500:g=21:m=6:p=0.5,equalizer=f=2200:t=q:w=0.8:g=-4,volume={vol:.4f},afade=t=out:st={duree - 4}:d=4[m];"
                "[m][cle]sidechaincompress=threshold=0.03:ratio=5:attack=40:release=600[md]")
    vol = a.volume
    if vol is None:
        vol = 0.3
        for _ in range(3):
            e, _bas = ecart_voix(entrees, "[0:a]aresample=48000[cle];" + graphe(vol))
            vol *= 10 ** ((e - a.ecart) / 20)
    e, bas = ecart_voix(entrees, "[0:a]aresample=48000[cle];" + graphe(vol))
    print(f"musique : volume {vol:.3f}, {e:.1f} dB sous la voix (au pire {bas:.1f})")
    mel = "[0:a]aresample=48000,asplit=2[v][cle];" + graphe(vol) + ";[v][md]amix=inputs=2:duration=first:normalize=0"
else:
    entrees, mel = ["-i", src], "[0:a]aresample=48000"
if a.bruitages:
    coupes = [c for c in (tuple(map(float, c.split(":"))) for c in a.couper.split(",")) if c[1] > c[0]] if a.couper else []
    n0, noms = entrees.count("-i"), ["[base]"]
    mel += "[base]"
    for k, b in enumerate(json.loads(a.bruitages.read_text())):
        fichier = next(p for p in sorted(a.sons.iterdir()) if b["son"] in p.name)
        t = b["t"] - sum(min(b["t"], f) - d for d, f in coupes if b["t"] > d)
        entrees += ["-ss", b.get("de", 0), "-t", b["duree"], "-i", fichier]
        fin = min(0.6, b["duree"] / 3)
        mel += (f";[{n0 + k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={b['volume']},afade=t=in:d=0.02,"
                f"afade=t=out:st={b['duree'] - fin}:d={fin},adelay={round(t * 1000)}:all=1[b{k}]")
        noms.append(f"[b{k}]")
    mel += ";" + "".join(noms) + f"amix=inputs={len(noms)}:duration=first:normalize=0"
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
