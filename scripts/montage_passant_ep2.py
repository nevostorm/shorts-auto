"""Montage de l'épisode 2 de « Ma vie dans un jeu » : bande musicale des versions A et B, et version B (= version A avec les plans 4 et 39 de passant-ep2-b).
  python scripts/montage_passant_ep2.py <props A> <props B> <dossier musiques> <sortie> [<video A> <video B>]
props = « voix_qwen.py assembler » sur les branches voix/passant-ep2 et voix/passant-ep2-b. Sortie : mix-A.wav, mix-B.wav, et avec les vidéos passant-ep2-versionB.mp4.
Ensuite : finaliser.py --etalonner --musique mix-A.wav (ou mix-B.wav)."""
import json
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "blender"))
from timeline import timeline  # noqa: E402

pa, pb, sons, sortie = sys.argv[1], sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
sortie.mkdir(parents=True, exist_ok=True)
A, B = (timeline(json.loads(Path(x).read_text())["script"])[0] for x in (pa, pb))
da = [q["duree"] / 30 for q in A]
db = da[:3] + [B[0]["duree"] / 30] + da[4:38] + [B[1]["duree"] / 30]
# (morceau, plan de départ, décalage dans le plan, plan de fin, décalage, départ dans le morceau, dB, fondu d'entrée, fondu de sortie) ; décalages en part du plan
PISTES = [
    ("magic-forest", 1, 0, 9, 0.0, 0, 0, 0.3, 1.5),               # l'arrivée à la mine
    ("darkly-playful", 9, 0, 12, 0.4, 0, 0, 0.4, 0.12),           # les couloirs ; coupé net au « clic » de la dalle
    ("cinematic-tension", 13, 0, 16, 0.0, 0, -3, 0.05, 0.6),      # les flèches, le Géant
    ("whimsical", 16, 0, 21, 0.1, 30, 0, 0.1, 1.2),               # Kevin et son équipe, la pierre
    ("sad-piano", 21, 0.35, 25, 0.0, 0, 0, 1.0, 0.8),             # l'épée, « c'est son métier »
    ("cinematic-tension", 25, 0, 26, 0.5, 60, -2, 0.1, 0.1),      # vingt secondes ; coupé net sur « Un »
    ("sad-piano", 27, 0, 28, 0.85, 40, -2, 1.0, 0.8),             # « même un monstre, c'est quelqu'un »
    ("whimsical", 29, 0, 33, 0.33, 55, 0, 0.05, 1.0),             # la poursuite, le retour
    ("crime-music-box", 33, 0.35, 40, 0.0, 0, 1.5, 0.8, 0.1),     # les deux tabliers, jusqu'à la fin
]


def bande(durees, nom):
    t = [0.0]
    for d in durees:
        t.append(t[-1] + d)
    t.append(t[-1])
    durees = durees + [0]
    ent, g = [], []
    for k, (m, p0, u0, p1, u1, de, db_, fi, fo) in enumerate(PISTES):
        a, z = t[p0 - 1] + u0 * durees[p0 - 1], t[p1 - 1] + u1 * durees[p1 - 1]
        ent += ["-ss", str(de), "-t", f"{z - a:.3f}", "-i", str(next(f for f in sorted(sons.iterdir()) if m in f.name))]
        g.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-20:TP=-3:LRA=11,aresample=48000,volume={db_}dB,afade=t=in:d={fi},afade=t=out:st={z - a - fo:.3f}:d={fo},adelay={round(a * 1000)}:all=1[p{k}]")
        print(f"{nom} {m:18s} {a:6.1f} -> {z:6.1f} s")
    n = len(PISTES)
    f = ";".join(g) + ";" + "".join(f"[p{k}]" for k in range(n)) + f"amix=inputs={n}:duration=longest:normalize=0,apad[o]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ent, "-filter_complex", f, "-map", "[o]", "-t", f"{t[-1]:.3f}", str(sortie / f"mix-{nom}.wav")], check=True)


bande(da, "A")
bande(db, "B")
if len(sys.argv) > 6:
    va, vb = sys.argv[5:7]
    d = lambda q: (q["debut"], q["debut"] + q["duree"])          # images exactes
    parts = [(0, 0, A[3]["debut"]), (1, *d(B[0])), (0, A[4]["debut"], A[38]["debut"]), (1, *d(B[1]))]
    f = "[0:v]split=2[v0][v2];[1:v]split=2[v1][v3];[0:a]asplit=2[a0][a2];[1:a]asplit=2[a1][a3];"
    for k, (_, x, y) in enumerate(parts):
        f += f"[v{k}]trim=start_frame={x}:end_frame={y},setpts=PTS-STARTPTS[w{k}];[a{k}]atrim={x / 30:.5f}:{y / 30:.5f},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={(y - x) / 30 - 0.02:.3f}:d=0.02[b{k}];"
    f += "".join(f"[w{k}][b{k}]" for k in range(4)) + "concat=n=4:v=1:a=1[v][a]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", va, "-i", vb, "-filter_complex", f, "-map", "[v]", "-map", "[a]", "-r", "30", "-c:v", "libx264", "-crf", "14", "-preset", "medium",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", str(sortie / "passant-ep2-versionB.mp4")], check=True)
