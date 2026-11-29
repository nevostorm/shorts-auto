"""
Génère la voix off d'un script avec Piper (gratuit) : une voix par personnage.

  python3 scripts/voix.py scripts/mariage-demo.json out/mariage-voix.json

- Chaque plan est lu par la voix de `parlant` (défaut : "narrateur"), définie dans `script.voix`.
- Produit public/audio/<nom>.wav et un script enrichi de `audio` + `mots` (horodatage mot à mot),
  que Remotion utilise pour caler plans, sous-titres et bouches sur la voix.
"""
import json, re, subprocess, sys, tempfile, wave
from pathlib import Path
import numpy as np

RACINE = Path(__file__).resolve().parent.parent
MODELES = RACINE / "voix-modeles"
SR_SORTIE = 22050
PAUSE = 0.28          # silence entre deux plans (s)
DUREE_MIN = 1.6       # durée minimale d'un plan (s), pour laisser l'image respirer

def synthese(texte: str, modele: str, locuteur: int | None, vitesse: float) -> np.ndarray:
    with tempfile.NamedTemporaryFile(suffix=".wav") as f:
        cmd = [sys.executable, "-m", "piper", "-m", str(MODELES / f"{modele}.onnx"), "-f", f.name, "--length-scale", str(vitesse)]
        if locuteur is not None:
            cmd += ["-s", str(locuteur)]
        subprocess.run(cmd, input=texte.encode(), check=True, capture_output=True)
        with wave.open(f.name) as w:
            sr = w.getframerate()
            x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)
    if sr != SR_SORTIE:  # les voix n'ont pas toutes la même fréquence d'échantillonnage
        from math import gcd
        from scipy.signal import resample_poly
        g = gcd(sr, SR_SORTIE)
        x = resample_poly(x, SR_SORTIE // g, sr // g).astype(np.float32)
    # rognage des silences en début et fin
    seuil = 0.02 * np.abs(x).max()
    actifs = np.where(np.abs(x) > seuil)[0]
    if len(actifs):
        x = x[max(0, actifs[0] - 400) : actifs[-1] + 800]
    return x

def transposer(x: np.ndarray, demi_tons: float) -> np.ndarray:
    """Voix plus aiguë (et un peu plus rapide) : utile pour les enfants."""
    if not demi_tons:
        return x
    from scipy.signal import resample
    r = 2 ** (demi_tons / 12)
    return resample(x, int(len(x) / r)).astype(np.float32)

def voix_de(texte: str, v: dict) -> np.ndarray:
    """Une voix simple, ou un mélange de plusieurs (foule)."""
    if "melange" in v:
        pistes = []
        for k, sous in enumerate(v["melange"]):
            a = transposer(synthese(texte, sous["modele"], sous.get("locuteur"), sous.get("vitesse", 1.0)), sous.get("hauteur", 0))
            decal = np.zeros(int(0.06 * k * SR_SORTIE), dtype=np.float32)  # léger décalage : effet de groupe
            pistes.append(np.concatenate([decal, a]))
        n = max(len(a) for a in pistes)
        return sum(np.pad(a, (0, n - len(a))) for a in pistes) / len(pistes) * 1.6
    return transposer(synthese(texte, v["modele"], v.get("locuteur"), v.get("vitesse", 1.0)), v.get("hauteur", 0))

def poids(mot: str) -> float:
    lettres = len(re.sub(r"[^\wÀ-ÿ]", "", mot))
    p = 0.6 + lettres
    if re.search(r"[.!?…]$", mot):
        p += 3.0   # pause de fin de phrase
    elif re.search(r"[,:;]$", mot):
        p += 1.8
    return p

def main(entree: str, sortie: str) -> None:
    script = json.loads(Path(entree).read_text())
    voix = script.get("voix", {})
    morceaux, mots, t = [], [], 0.0
    for plan in script["plans"]:
        qui = plan.get("parlant", "narrateur")
        v = voix.get(qui) or voix["narrateur"]
        # « prononciation » : texte lu par la synthèse (orthographe adaptée), le sous-titre garde « texte »
        audio = voix_de(plan.get("prononciation", plan["texte"]), v)
        duree = len(audio) / SR_SORTIE
        liste = plan["texte"].split()
        w = np.array([poids(m) for m in liste])
        bornes = np.concatenate([[0], np.cumsum(w)]) / w.sum() * duree
        for i, m in enumerate(liste):
            mots.append({"mot": m, "debut": round(t + bornes[i], 3), "fin": round(t + bornes[i + 1], 3)})
        # « pauseApres » : temps de réaction après un moment fort (rythme comique)
        total = max(duree + PAUSE, DUREE_MIN) + plan.get("pauseApres", 0)
        morceaux += [audio, np.zeros(int((total - duree) * SR_SORTIE), dtype=np.float32)]
        t += total
    signal = np.concatenate(morceaux)
    signal = (signal / max(1.0, np.abs(signal).max()) * 0.9 * 32767).astype(np.int16)
    nom = Path(entree).stem
    (RACINE / "public" / "audio").mkdir(parents=True, exist_ok=True)
    with wave.open(str(RACINE / "public" / "audio" / f"{nom}.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR_SORTIE); w.writeframes(signal.tobytes())
    script["audio"] = f"audio/{nom}.wav"
    script["mots"] = mots
    script["dureeAudio"] = round(t, 3)  # la dernière pause compte aussi
    Path(sortie).write_text(json.dumps({"script": script}, ensure_ascii=False, indent=1))
    print(f"{len(mots)} mots, {t:.1f} s -> public/audio/{nom}.wav, {sortie}")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
