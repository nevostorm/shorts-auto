"""Génère les bruitages par synthèse (aucun fichier externe) dans public/sons/."""
import wave
from pathlib import Path
import numpy as np
from scipy.signal import butter, lfilter

SR = 44100
SORTIE = Path(__file__).resolve().parent.parent / "public" / "sons"
rng = np.random.default_rng(7)

def t(d): return np.linspace(0, d, int(SR * d), endpoint=False)

def env(n, a=0.005, r=0.2):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, na)
    e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e

def passe_bande(x, lo, hi):
    b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], btype="band")
    return lfilter(b, a, x)

def ecrire(nom, x):
    x = x / (np.abs(x).max() + 1e-9) * 0.9
    SORTIE.mkdir(parents=True, exist_ok=True)
    with wave.open(str(SORTIE / f"{nom}.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())

# Whoosh : bruit filtré dont la fréquence balaie vers le haut puis retombe
d = 0.45; n = int(SR * d)
bruit = rng.standard_normal(n)
x = np.zeros(n)
for i, (lo, hi) in enumerate(zip(np.linspace(300, 2500, 12), np.linspace(900, 6000, 12))):
    seg = slice(i * n // 12, (i + 1) * n // 12)
    x[seg] = passe_bande(bruit, lo, hi)[seg]
ecrire("whoosh", x * np.sin(np.linspace(0, np.pi, n)) ** 1.5)

# Pop : petite note qui descend très vite (apparition d'un texte)
tt = t(0.12)
ecrire("pop", np.sin(2 * np.pi * (900 - 4000 * tt) * tt) * env(len(tt), 0.002, 0.08))

# Gong / buzzer de « FAUX ! » : accord grave dissonant + battements
tt = t(1.1)
g = sum(np.sin(2 * np.pi * f * tt) * a for f, a in [(110, 1), (116.5, 0.8), (220, 0.5), (233, 0.4), (330, 0.2)])
ecrire("faux", g * env(len(tt), 0.004, 0.9) * (1 + 0.3 * np.sin(2 * np.pi * 7 * tt)))

# Ding de « VRAI ! » : deux notes claires (do – sol aigus) avec harmoniques
def cloche(f, d):
    tt = t(d)
    return sum(np.sin(2 * np.pi * f * k * tt) * np.exp(-tt * (3 + k)) / k for k in (1, 2, 3, 4.2))
a, b = cloche(1046.5, 0.9), cloche(1568, 1.2)
x = np.zeros(int(SR * 1.4)); x[: len(a)] += a; x[int(0.16 * SR): int(0.16 * SR) + len(b)] += b
ecrire("vrai", x)

# Applaudissements : centaines de claquements courts aléatoires
d = 3.0; x = np.zeros(int(SR * d))
for _ in range(1400):
    p = int(rng.uniform(0, d - 0.05) * SR)
    clap = passe_bande(rng.standard_normal(int(0.012 * SR)), 900, 5000) * np.exp(-np.linspace(0, 6, int(0.012 * SR)))
    x[p: p + len(clap)] += clap * rng.uniform(0.3, 1)
x *= np.concatenate([np.linspace(0, 1, int(0.25 * SR)), np.ones(len(x) - int(0.25 * SR) - int(0.9 * SR)), np.linspace(1, 0, int(0.9 * SR))])
ecrire("applaudissements", x)

# Roulement de tambour (suspense) qui monte
d = 1.8; tt = t(d); x = np.zeros(len(tt))
frappes = np.cumsum(np.full(int(d * 22), SR // 22))
for i, p in enumerate(frappes[frappes < len(x) - 2000]):
    coup = passe_bande(rng.standard_normal(1800), 150, 1200) * np.exp(-np.linspace(0, 8, 1800))
    x[p: p + 1800] += coup * (0.3 + 0.7 * i / len(frappes))
ecrire("roulement", x)

# Boing comique (déception)
tt = t(0.6)
ecrire("boing", np.sin(2 * np.pi * (220 + 120 * np.sin(2 * np.pi * 9 * tt) * np.exp(-tt * 4)) * tt) * env(len(tt), 0.003, 0.4))
print("bruitages :", ", ".join(sorted(p.stem for p in SORTIE.glob("*.wav"))))
