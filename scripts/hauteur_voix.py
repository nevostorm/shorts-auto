"""Estime la hauteur moyenne (F0, en Hz) d'un fichier WAV : < 150 Hz ≈ voix d'homme, > 165 Hz ≈ voix de femme."""
import sys, wave
import numpy as np

def f0(chemin: str) -> float:
    with wave.open(chemin) as w:
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)
    trame, pas = int(0.04 * sr), int(0.01 * sr)
    valeurs = []
    for i in range(0, len(x) - trame, pas):
        t = x[i : i + trame]
        if np.sqrt(np.mean(t**2)) < 500:  # silence
            continue
        t = t - t.mean()
        ac = np.correlate(t, t, "full")[trame - 1 :]
        lo, hi = int(sr / 350), int(sr / 70)
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] > 0.35 * ac[0]:
            valeurs.append(sr / k)
    return float(np.median(valeurs)) if valeurs else 0.0

if __name__ == "__main__":
    for c in sys.argv[1:]:
        print(f"{c}\t{f0(c):.0f}")
