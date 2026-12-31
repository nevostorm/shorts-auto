"""
Vrai chuchotement à partir d'une réplique normale, sans IA (demande de Pierre, 31/12) : on garde la forme de la bouche (l'enveloppe du son, donc le timbre
et les mots) et on remplace la vibration des cordes vocales par du souffle, comme quand on chuchote pour de vrai.
Les chuchotements joués par l'IA perdaient le timbre du personnage ou déformaient les mots.

  python scripts/chuchoter.py <entree.wav> <sortie.wav> [voix]      voix = part de voix qui reste : 0 (chuchoté pur) à 0.3 (murmure) ; défaut 0
"""
import sys

import numpy as np


def chuchoter(x, sr, voix=0.0, lent=1.06):
    """x : mono float ; rend le même texte chuchoté, un peu plus lent (`lent`)."""
    import pyworld as pw
    from scipy.signal import firwin2, fftconvolve
    x = np.asarray(x, dtype=np.float64)
    f0, t = pw.harvest(x, sr, f0_floor=60, f0_ceil=450)
    env = pw.cheaptrick(x, f0, t, sr)
    ap = pw.d4c(x, f0, t, sr)
    pas = 5.0 * lent
    souffle = pw.synthesize(np.zeros_like(f0), env, np.ones_like(ap), sr, pas)
    # un chuchotement a peu de graves et plus d'air
    nyq = sr / 2
    filtre = firwin2(513, [0, 150 / nyq, 500 / nyq, 1200 / nyq, 3000 / nyq, 6500 / nyq, 1], [0.05, 0.12, 0.45, 1.0, 1.5, 1.5, 0.8])
    y = fftconvolve(souffle, filtre, mode="same")
    rms = lambda a: float(np.sqrt(np.mean(a ** 2)) + 1e-9)
    y /= rms(y)
    if voix > 0:                                            # murmure : un reste de voix, plus grave et presque plat
        m = np.median(f0[f0 > 0]) if (f0 > 0).any() else 0
        doux = np.where(f0 > 0, 0.88 * m * (np.maximum(f0, 1) / max(m, 1)) ** 0.5, 0)
        v = pw.synthesize(doux, env, np.clip(ap + 0.35, 0, 1), sr, pas)
        n = min(len(v), len(y))
        y = y[:n] * (1 - voix) + v[:n] / rms(v) * voix
    # niveau des syllabes un peu resserré : les fins de mots restent audibles
    k = int(0.03 * sr)
    e = np.sqrt(fftconvolve(y ** 2, np.ones(k) / k, mode="same").clip(1e-10))
    y = y * (e / np.percentile(e, 90) + 0.03) ** -0.25 * np.clip(e / (0.05 * np.percentile(e, 90)), 0, 1)   # silences propres, sans coupure sèche
    return (0.08 * y / rms(y)).clip(-0.98, 0.98).astype(np.float32)


if __name__ == "__main__":
    import soundfile as sf
    a, sr = sf.read(sys.argv[1])
    sf.write(sys.argv[2], chuchoter(a if a.ndim == 1 else a.mean(axis=1), sr, float(sys.argv[3]) if len(sys.argv) > 3 else 0.0), sr)
