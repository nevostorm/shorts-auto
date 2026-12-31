"""Baisse un bruitage déjà mélangé dans une vidéo rendue, sans rien recalculer : le fichier d'origine est retrouvé au millième, soustrait, puis remis moins fort.
  python scripts/baisser_son.py <video> <sortie.mp4> <son> <facteur> <instant approché (s)> [<instant> …]     (facteur 0.28 = -11 dB)"""
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

video, sortie, nom, facteur, *instants = sys.argv[1:]
SR = 48000


def lire(f):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()


x, s = lire(video), lire(Path(__file__).resolve().parent.parent / "public" / "sons" / f"{nom}.wav")
for t in map(float, instants):
    d = max(0, int((t - 0.3) * SR))
    z = x[d:d + len(s) + int(0.6 * SR)].mean(1)
    m = s.mean(1)
    c = np.correlate(z, m, "valid")
    k = d + int(np.argmax(c))
    n = min(len(s), len(x) - k)
    g = float((x[k:k + n] * s[:n]).sum() / (s[:n] ** 2).sum())
    avant = float(np.sqrt((x[k:k + n] ** 2).mean()))
    x[k:k + n] -= g * (1 - float(facteur)) * s[:n]
    print(f"{nom} à {k / SR:.3f} s, volume trouvé {g:.3f}, niveau {20 * np.log10(avant):.1f} -> {20 * np.log10(np.sqrt((x[k:k + n] ** 2).mean())):.1f} dB")
tmp = Path(sortie).with_suffix(".wav")
sf.write(tmp, x, SR, subtype="FLOAT")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", str(tmp), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", sortie], check=True)
tmp.unlink()
