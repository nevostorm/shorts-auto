"""Bruitages et ambiances fabriqués (aucune licence) : public/sons/{corde,casse,grince,vent,nuit}.wav — numpy + scipy."""
import wave
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt
SR = 44100
D = Path(__file__).resolve().parent.parent / "public" / "sons"
g = np.random.default_rng(7)


def ecrire(nom, x, crete=0.8):
    x = x / np.abs(x).max() * crete
    with wave.open(str(D / f"{nom}.wav"), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32767).astype(np.int16).tobytes())


def filtre(x, bas, haut):
    return sosfilt(butter(2, [bas, haut], "band", fs=SR, output="sos"), x)


def boucle(x, fondu):
    """Raccorde la fin sur le début : la boucle ne claque pas."""
    n = int(fondu * SR); r = np.sqrt(np.linspace(0, 1, n))
    y = x[n:].copy(); y[-n:] = y[-n:] * r[::-1] + x[:n] * r
    return y


t = np.arange(int(0.5 * SR)) / SR
# coup sur le fil : corde pincée grave + petit choc
ecrire("corde", sum(np.sin(2 * np.pi * 146 * k * t * (1 + 0.012 * np.exp(-t * 30))) * np.exp(-t * (7 + 4 * k)) / k for k in range(1, 7))
       + 0.5 * filtre(g.normal(size=t.size), 300, 2500) * np.exp(-t * 120))
# outil qui casse : métal bref et éclats
ecrire("casse", sum(np.sin(2 * np.pi * f * t) * np.exp(-t * a) for f, a in ((1870, 16), (2930, 22), (4210, 30), (640, 25)))
       + 2 * filtre(g.normal(size=t.size), 1500, 9000) * np.exp(-t * 35))
# fil trop tendu : grincement
t2 = np.arange(int(1.4 * SR)) / SR
ph = 2 * np.pi * np.cumsum(95 + 60 * t2 + 10 * np.sin(2 * np.pi * 5 * t2)) / SR
ecrire("grince", filtre(np.sign(np.sin(ph)) * (0.6 + 0.4 * g.random(t2.size)), 350, 2200) * np.sin(np.pi * t2 / 1.4) ** 0.6, 0.6)
# vent du Vide (boucle 16 s)
n = 18 * SR; T = np.arange(n) / SR
b = g.normal(size=n)
ecrire("vent", boucle(filtre(b, 120, 500) * (0.7 + 0.3 * np.sin(2 * np.pi * T / 8)) + 0.35 * filtre(b, 500, 1100) * (0.5 + 0.5 * np.sin(2 * np.pi * T / 5.3 + 1)), 2), 0.6)
# nuit : grillons + vent léger (boucle 16 s)
cri = np.zeros(n)
for f, per, dec in ((4300, 0.62, 0), (4750, 0.81, 0.3), (3900, 1.07, 0.5)):
    c = ((T + dec) % per) < 0.2
    cri += np.sin(2 * np.pi * f * T) * c * (0.5 + 0.5 * np.sin(2 * np.pi * 38 * T)) * np.sin(np.pi * np.clip(((T + dec) % per) / 0.2, 0, 1))
ecrire("nuit", boucle(0.25 * cri / 3 + 1.2 * filtre(g.normal(size=n), 100, 380), 2), 0.6)
# ---- horloge géante (22/12) : tic, tic-tac (boucles), sonnerie de réveil, grognement du géant, BONG du bouton
def tic(f, d=0.12):
    u = np.arange(int(d * SR)) / SR
    return np.sin(2 * np.pi * f * u) * np.exp(-u * 70) + 0.6 * filtre(g.normal(size=u.size), 1800, 6000) * np.exp(-u * 160)


def battement(per):
    x = np.zeros(int(2 * per * SR))
    for k, f in enumerate((1250, 940)):
        c = tic(f); a = int(k * per * SR); x[a:a + c.size] += c
    return np.tile(x, 4)


ecrire("tic", tic(1250), 0.7)
ecrire("tictac", battement(0.5), 0.6)
ecrire("tictac-lent", battement(0.85), 0.6)


def sonnerie(duree):
    u = np.arange(int(duree * SR)) / SR
    x = np.zeros(u.size)
    for k in range(int(duree * 18)):  # marteau entre deux timbres
        a = int(k / 18 * SR); v = u[: u.size - a]
        f = 2050 if k % 2 else 1720
        x[a:] += sum(np.sin(2 * np.pi * f * m * v) * np.exp(-v * (14 + 6 * m)) / m for m in (1, 2.41, 3.9))
    return x * np.minimum(1, (duree - u) / 0.15)


ecrire("sonnerie", sonnerie(3.2), 0.8)
ecrire("sonnerie-courte", sonnerie(1.0), 0.8)
u = np.arange(int(2.6 * SR)) / SR
ph = 2 * np.pi * np.cumsum(62 - 9 * u + 5 * np.sin(2 * np.pi * 2.3 * u)) / SR
ecrire("grogne", np.tanh(3 * filtre(np.sign(np.sin(ph)) * (0.7 + 0.5 * np.sin(2 * np.pi * 23 * u)) + 0.5 * g.normal(size=u.size), 50, 420)) * np.sin(np.pi * u / 2.6) ** 0.7, 0.9)
u = np.arange(int(3.0 * SR)) / SR
ecrire("bong", sum(np.sin(2 * np.pi * f * u) * np.exp(-u * a) * v for f, a, v in ((58, 2.2, 1), (87, 2.6, 0.7), (139, 3.5, 0.5), (233, 5, 0.3)))
       + filtre(g.normal(size=u.size), 60, 900) * np.exp(-u * 28), 0.95)
# ---- la hotte (22/12) : grelots du traîneau, stylo sur le carton
def grelots(duree, coups):
    x = np.zeros(int(duree * SR))
    for a in coups:
        for f in (3150, 3720, 4480, 5230):
            i = int((a + 0.02 * g.random()) * SR); v = np.arange(min(int(0.5 * SR), x.size - i)) / SR
            x[i:i + v.size] += np.sin(2 * np.pi * f * (1 + 0.01 * g.normal()) * v) * np.exp(-v * 16) * (0.6 + 0.4 * g.random())
    return x


ecrire("grelots", grelots(2.2, [0, 0.18, 0.36, 0.54, 0.72, 0.9, 1.08, 1.35]), 0.7)
u = np.arange(int(2.0 * SR)) / SR
ecrire("stylo", filtre(g.normal(size=u.size), 1200, 5200) * np.abs(np.sin(2 * np.pi * 1.9 * u)) ** 0.7 * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * u)) * np.minimum(1, (2.0 - u) / 0.1), 0.5)
# ---- la maison de ta mère (24/12) : vagues (boucle 16 s), coup de rame, tonalité d'appel, trait de craie
n = 18 * SR; T = np.arange(n) / SR
ecrire("vagues", boucle(filtre(g.normal(size=n), 90, 700) * (0.45 + 0.35 * np.sin(2 * np.pi * T / 5.33) + 0.2 * np.sin(2 * np.pi * T / 8 + 1))
                        + 0.25 * filtre(g.normal(size=n), 900, 3200) * np.clip(np.sin(2 * np.pi * T / 5.33 - 0.6), 0, 1) ** 2, 2), 0.6)
u = np.arange(int(1.5 * SR)) / SR
ecrire("rame", filtre(g.normal(size=u.size), 250, 1800) * np.exp(-((u - 0.45) / 0.22) ** 2) + 0.35 * filtre(g.normal(size=u.size), 1500, 5000) * np.exp(-((u - 0.75) / 0.3) ** 2), 0.7)
u = np.arange(int(1.5 * SR)) / SR
ecrire("tonalite", np.sin(2 * np.pi * 440 * u) * np.minimum(1, np.minimum(u, 1.5 - u) / 0.02), 0.5)
u = np.arange(int(0.45 * SR)) / SR
ecrire("craie", filtre(g.normal(size=u.size), 1800, 6500) * np.sin(np.pi * u / 0.45) ** 0.5 * (0.6 + 0.4 * np.sin(2 * np.pi * 47 * u)), 0.6)
