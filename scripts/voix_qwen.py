"""
Voix off avec les voix FIXÉES des personnages (voix/personnages/<perso>.wav), à la place de Piper (voix.py).

  python scripts/voix_qwen.py lignes  <script.json> qwen|chatterbox <dossier> [tranche/nb_tranches]
  python scripts/voix_qwen.py assembler <script.json> <dossier> <props.json>
  python scripts/voix_qwen.py verifier  <script.json>        (liste les personnages sans voix fixée)

- « lignes » : lit chaque réplique en clonant la voix fixée du personnage qui parle (`parlant`, défaut narrateur).
  * qwen : répliques normales (clonage Qwen3 Base) ;
  * chatterbox : répliques marquées `"emotion": 0.3-1.0` dans le script (clonage Chatterbox + réglage d'émotion).
  `"ton": "peur"` dans un plan = extrait de ce ton (voix/personnages/<perso>-<ton>.wav, fabriqué par tons_voix.py).
  `"chuchote": 0` (pur) à 0.6 (murmure) = réplique chuchotée, sans IA (chuchoter.py) ; se combine avec `"ton": "tendu"`.
  Chaque réplique est lue jusqu'à PRISES_MAX fois ; on garde la première prise bien comprise par Whisper
  (sinon la meilleure). Résultat : <dossier>/<n°plan>.wav + <n°plan>.json (transcription, score).
- « assembler » : même mise en place que voix.py (pauses, durée minimale, `pauseApres`, horodatage des mots)
  → public/audio/<histoire>.wav et props pour Remotion.
"""
import difflib, json, os, re, sys, unicodedata
from pathlib import Path
import numpy as np

RACINE = Path(__file__).resolve().parent.parent
VOIX = RACINE / "voix" / "personnages"
SR = 24000
PRISES_MAX = 3
SCORE_OK = 0.85
FOULE = ["hugo", "kevin", "sarah", "boulangere", "maire"]  # voix mêlées pour `"parlant": "foule"` (modifiable par script : "foule": [...])


INTERJECTIONS = {"eh": "he", "hey": "he", "he": "he"}


def normaliser(t: str) -> list[str]:
    # Whisper écrit les nombres en chiffres (« 14 ans ») : on les remet en lettres pour comparer au script
    try:
        from num2words import num2words
        t = re.sub(r"\d+", lambda m: " " + num2words(int(m.group()), lang="fr") + " ", t)
    except ImportError:
        pass
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    mots = re.sub(r"[^a-z0-9 ]", " ", re.sub(r"[-']", " ", t)).split()
    mots = ["man" if m in ("mane", "manne") else m for m in mots]  # orthographes de prononciation
    return [INTERJECTIONS.get(m, m) for m in mots]


def score(attendu: str, entendu: str) -> float:
    return difflib.SequenceMatcher(None, normaliser(attendu), normaliser(entendu)).ratio()


def couper_silence(a, sr):
    """Retire le quasi-silence laissé par Chatterbox après la réplique (jusqu'à 2 s constatées), garde 0,18 s."""
    n = int(0.02 * sr)
    forts = [i for i in range(len(a) // n) if float((a[i * n:(i + 1) * n] ** 2).mean()) ** 0.5 > 0.014]
    return a[: min(len(a), (forts[-1] + 1) * n + int(0.18 * sr))] if forts else a


def couper_ajout(a, sr, mots, attendu):
    """Chatterbox ajoute parfois du charabia après la réplique : si Whisper entend toute la réplique puis d'autres mots,
    on coupe avant le premier mot en trop. mots = [(mot, début, fin)]. Renvoie (audio, texte entendu, coupé ?)."""
    n, vus = len(normaliser(attendu)), 0
    tout = score(attendu, " ".join(x[0] for x in mots))
    for k, (m, debut, _) in enumerate(mots):
        if k and (vus >= n or score(attendu, " ".join(x[0] for x in mots[:k])) > tout) and debut - mots[k - 1][2] > 0.15 and score(attendu, " ".join(x[0] for x in mots[:k])) >= 0.9:
            return a[: int((mots[k - 1][2] + min(0.15, (debut - mots[k - 1][2]) / 2)) * sr)], " ".join(x[0].strip() for x in mots[:k]), True
        vus += len(normaliser(m))
    return a, " ".join(x[0].strip() for x in mots), False


def extrait(qui: str, plan: dict) -> str:
    """Nom de l'extrait à cloner : « narrateur-peur » si le plan demande `"ton": "peur"` et que ce ton existe, sinon la voix fixée (« narrateur »)."""
    ton = plan.get("ton")
    if ton and not (VOIX / f"{qui}-{ton}.wav").exists():
        print(f"ATTENTION : pas de ton « {ton} » pour {qui}, voix habituelle", flush=True)
        ton = None
    return f"{qui}-{ton}" if ton else qui


def ecart_hauteur(a, sr, qui) -> float:
    """Écart de hauteur (en octaves, au-delà d'un quart d'octave) entre une prise et la voix fixée : une prise trop grave ou trop
    aiguë s'entend comme un autre personnage (numéro 2, plan 9 : 99 Hz au lieu de 180, texte pourtant parfait)."""
    import soundfile as sf
    def mediane(x, sr):
        x = np.asarray(x, dtype=np.float32); n, v = int(0.04 * sr), []
        for i in range(0, len(x) - n, n // 2):
            t = x[i:i + n]
            if np.sqrt((t ** 2).mean()) < 0.02:
                continue
            c = np.correlate(t - t.mean(), t - t.mean(), "full")[n - 1:]
            lo, hi = int(sr / 450), int(sr / 70)
            k = lo + int(np.argmax(c[lo:hi]))
            if c[k] > 0.5 * c[0]:
                v.append(sr / k)
        return float(np.median(v)) if v else 0.0
    r, sr_r = sf.read(str(VOIX / f"{qui}.wav"), dtype="float32")
    f, g = mediane(a, sr), mediane(r if r.ndim == 1 else r.mean(axis=1), sr_r)
    return max(0.0, abs(float(np.log2(f / g))) - 0.25) if f and g else 0.0


def plans_a_lire(script: dict, moteur: str, tranche: str | None):
    plans = list(enumerate(script["plans"]))
    plans = [(i, p) for i, p in plans if ("emotion" in p) == (moteur == "chatterbox")]
    relire = {int(x) - 1 for x in os.environ.get("RELIRE", "").replace(",", " ").split()}  # numéros de plans : ne relit que ceux-là
    if relire:
        plans = [(i, p) for i, p in plans if i in relire]
    if tranche:
        k, n = map(int, tranche.split("/"))
        plans = plans[k::n]
    return plans


def lignes(script_path: str, moteur: str, dossier: str, tranche: str | None = None):
    import torch, soundfile as sf
    from faster_whisper import WhisperModel
    torch.set_num_threads(4)
    script = json.loads(Path(script_path).read_text())
    sortie = Path(dossier); sortie.mkdir(parents=True, exist_ok=True)
    plans = plans_a_lire(script, moteur, tranche)
    if not plans:
        print("rien à lire"); return
    whisper = WhisperModel("small", device="cpu", compute_type="int8")

    if moteur == "qwen":
        from qwen_tts import Qwen3TTSModel
        m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.float32)
        invites = {}
        def lire(qui, texte, plan):
            qui = extrait(qui, plan)
            if qui not in invites:
                ref = json.loads((VOIX / f"{qui}.json").read_text())
                invites[qui] = m.create_voice_clone_prompt(ref_audio=str(VOIX / f"{qui}.wav"), ref_text=ref["texte_ref"])
            w, sr = m.generate_voice_clone(text=texte, language="French", voice_clone_prompt=invites[qui])
            return w[0], sr
    else:
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
        def lire(qui, texte, plan):
            w = m.generate(texte, language_id="fr", audio_prompt_path=str(VOIX / f"{extrait(qui, plan)}.wav"),
                           exaggeration=float(plan["emotion"]), cfg_weight=0.4)
            return w.squeeze(0).numpy(), m.sr

    for i, plan in plans:
        qui = voix_de(plan, script)
        if qui == "foule":  # plusieurs voix fixées qui lisent ensemble, légèrement décalées
            pistes = []
            for k, membre in enumerate(script.get("foule", FOULE)):
                a, sr = lire(membre, plan.get("prononciation", plan["texte"]), plan)
                pistes.append(np.concatenate([np.zeros(int(0.06 * k * sr), dtype=np.float32), np.asarray(a, dtype=np.float32)]))
            n = max(len(a) for a in pistes)
            mix = sum(np.pad(a, (0, n - len(a))) for a in pistes) / len(pistes) * 1.6
            sf.write(str(sortie / f"{i}.wav"), mix, sr)
            json.dump({"plan": i, "parlant": "foule", "moteur": moteur, "attendu": plan["texte"], "entendu": "(foule, non contrôlé)",
                       "score": 1.0, "prise": 1}, open(sortie / f"{i}.json", "w"), ensure_ascii=False)
            continue
        if not (VOIX / f"{qui}.wav").exists():
            raise SystemExit(f"Pas de voix fixée pour « {qui} » (voix/personnages/{qui}.wav)")
        texte = plan.get("prononciation", plan["texte"])
        meilleure = None
        relecture = bool(os.environ.get("RELIRE"))  # réplique jugée mauvaise au contrôle : plus exigeant, plus de prises
        for prise in range(1, (6 if relecture else PRISES_MAX) + 1):
            a, sr = lire(qui, texte, plan)
            sf.write("/tmp/prise.wav", a, sr)
            ouis = [(w.word, w.start, w.end) for s in whisper.transcribe("/tmp/prise.wav", language="fr", word_timestamps=True)[0] for w in s.words]
            a, entendu, coupe = couper_ajout(a, sr, ouis, plan["texte"])
            a = couper_silence(a, sr)
            if coupe:
                print(f"plan {i} : mots ajoutés par la voix, coupés", flush=True)
            s = score(plan["texte"], entendu)
            ecart = ecart_hauteur(a, sr, extrait(qui, plan))
            note = s - ecart
            print(f"plan {i} ({qui}) prise {prise} : {s:.2f} (hauteur : -{ecart:.2f}) « {entendu} »", flush=True)
            if meilleure is None or note > meilleure[0]:
                meilleure = (note, s, a, sr, entendu, prise)
            if note >= (0.95 if relecture else SCORE_OK):
                break
        _, s, a, sr, entendu, prise = meilleure
        if "chuchote" in plan:                              # 0 = chuchoté pur, 0.6 = murmure (chuchoter.py) ; après le choix de la prise
            from chuchoter import chuchoter
            a = chuchoter(a, sr, float(plan["chuchote"]))
        sf.write(str(sortie / f"{i}.wav"), a, sr)
        json.dump({"plan": i, "parlant": qui, "moteur": moteur, "attendu": plan["texte"], "entendu": entendu,
                   "score": round(s, 2), "prise": prise}, open(sortie / f"{i}.json", "w"), ensure_ascii=False)


def voix_de(plan: dict, script: dict) -> str:
    """Voix qui lit le plan : `voixDe` (échange de corps : le corps de Kevin avec la voix de Sarah), sinon le personnage
    qui parle, sinon la voix du narrateur du script (`voixNarrateur`, défaut « narrateur »)."""
    return plan.get("voixDe") or plan.get("parlant") or script.get("voixNarrateur", "narrateur")


def voix_manquantes(script: dict) -> list[str]:
    qui = {voix_de(p, script) for p in script["plans"]}
    if "foule" in qui:
        qui = (qui - {"foule"}) | set(script.get("foule", FOULE))
    return sorted(q for q in qui if not (VOIX / f"{q}.wav").exists())


def charger(chemin: Path) -> np.ndarray:
    import soundfile as sf
    from math import gcd
    from scipy.signal import resample_poly
    x, sr = sf.read(str(chemin), dtype="float32")
    if x.ndim > 1:
        x = x.mean(axis=1)
    if sr != SR:
        g = gcd(sr, SR)
        x = resample_poly(x, SR // g, sr // g).astype(np.float32)
    seuil = 0.02 * np.abs(x).max()
    actifs = np.where(np.abs(x) > seuil)[0]
    if len(actifs):
        x = x[max(0, actifs[0] - int(0.02 * SR)): actifs[-1] + int(0.04 * SR)]
    return x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * 0.08  # même niveau sonore pour toutes les voix


def assembler(script_path: str, dossier: str, sortie: str):
    import wave
    sys.path.insert(0, str(Path(__file__).parent))
    from voix import poids, PAUSE, DUREE_MIN  # même rythme que la chaîne Piper
    script = json.loads(Path(script_path).read_text())
    morceaux, mots, t, rapport = [], [], 0.0, []
    for i, plan in enumerate(script["plans"]):
        audio = charger(Path(dossier) / f"{i}.wav")
        duree = len(audio) / SR
        liste = plan["texte"].split()
        w = np.array([poids(m) for m in liste])
        bornes = np.concatenate([[0], np.cumsum(w)]) / w.sum() * duree
        for k, m in enumerate(liste):
            mots.append({"mot": m, "debut": round(t + bornes[k], 3), "fin": round(t + bornes[k + 1], 3)})
        total = max(duree + PAUSE, DUREE_MIN) + plan.get("pauseApres", 0)
        morceaux += [audio, np.zeros(int((total - duree) * SR), dtype=np.float32)]
        t += total
        info = Path(dossier) / f"{i}.json"
        if info.exists():
            rapport.append(json.loads(info.read_text()))
    signal = np.concatenate(morceaux)
    signal = (signal / max(1.0, np.abs(signal).max() / 0.9) * 32767).astype(np.int16)
    nom = Path(script_path).stem
    (RACINE / "public" / "audio").mkdir(parents=True, exist_ok=True)
    with wave.open(str(RACINE / "public" / "audio" / f"{nom}.wav"), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(signal.tobytes())
    script.pop("voix", None)  # les voix Piper ne servent plus
    script["audio"] = f"audio/{nom}.wav"
    script["mots"] = mots
    script["dureeAudio"] = round(t, 3)
    Path(sortie).parent.mkdir(parents=True, exist_ok=True)
    Path(sortie).write_text(json.dumps({"script": script}, ensure_ascii=False, indent=1))
    Path(sortie).with_name("rapport-voix.json").write_text(json.dumps(rapport, ensure_ascii=False, indent=1))
    faibles = [r for r in rapport if r["score"] < SCORE_OK]
    print(f"{len(mots)} mots, {t:.1f} s -> public/audio/{nom}.wav ; répliques douteuses : {len(faibles)}")
    for r in faibles:
        print(f"  plan {r['plan']} ({r['parlant']}) {r['score']} : « {r['entendu']} » au lieu de « {r['attendu']} »")


if __name__ == "__main__":
    if sys.argv[1] == "verifier":  # code de sortie 1 + liste si des personnages n'ont pas de voix fixée
        manque = voix_manquantes(json.loads(Path(sys.argv[2]).read_text()))
        print(" ".join(manque)); sys.exit(1 if manque else 0)
    elif sys.argv[1] == "lignes":
        lignes(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5] if len(sys.argv) > 5 else None)
    else:
        assembler(sys.argv[2], sys.argv[3], sys.argv[4])
