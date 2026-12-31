"""
Tons d'une voix fixée : le MÊME personnage qui chuchote, qui a peur, qui est ému… (demande de Pierre, 31/12).

Pourquoi : le clonage Qwen copie le ton de l'extrait de référence. Avec un seul extrait (le narrateur est « calme, pince-sans-rire »),
toutes les répliques sortent sur le même ton. Ici, un extrait par ton ; dans un plan, `"ton": "peur"` choisit l'extrait.
Aucune voix de comédien réel n'est copiée : tout part de nos voix fixées, créées de toutes pièces.

  python scripts/tons_voix.py jouer     <perso> <dossier>   1. Qwen VoiceDesign JOUE le ton (bonne émotion, timbre approximatif), 3 prises
  python scripts/tons_voix.py convertir <perso> <dossier>   2. Chatterbox remet chaque prise dans le timbre de la voix fixée ; il en propose aussi
                                                               une lue par lui (émotion poussée) ; la meilleure est gardée (timbre + texte compris)
  python scripts/tons_voix.py lire      <perso> <dossier>   3. Qwen Base lit de vraies répliques AVANT (voix fixée) et APRÈS (ton)
  python scripts/tons_voix.py choisir   <perso> <dossier>   refait le choix à partir des essais déjà faits
  python scripts/tons_voix.py liste
"""
import json, sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
VOIX = RACINE / "voix" / "personnages"
SCORE_MIN, PRISES = 0.8, 3

G = "Male teenager about 16 years old, medium-low pitch, natural French boy, "
TONS = {
    "narrateur": {
        "chuchote": {"instruct": G + "whispering very quietly, tense, holding his breath, afraid of being heard, slow and careful.", "exageration": 0.4,
                     "ref": "Chut. Ne fais pas de bruit. Il est juste là, derrière. S'il se retourne maintenant, on est fichus.",
                     "repliques": ["Trois. Deux. Un. J'ai soufflé ma lanterne."]},
        "peur": {"instruct": G + "terrified and out of breath, panicking, speaking fast, voice trembling and rising.", "exageration": 0.9,
                 "ref": "Il arrive ! Il est juste derrière moi, il court ! Mais qu'est-ce que je fais là, moi ? Vite, la porte, la porte !",
                 "repliques": ["Et il m'a couru après. C'est son métier.", "Tout au fond, il y a le Géant de pierre. Un coup de poing, et c'est fini."]},
        "emu": {"instruct": G + "deeply moved, soft and fragile, on the verge of tears, slow, with quiet pauses, sincere.", "exageration": 0.6,
                "ref": "Je m'en souviens, moi. Il chantait faux, tous les matins. Et aujourd'hui, plus personne ne sait qu'il a existé.",
                "repliques": ["Moi aussi, je l'avais battu. Moi aussi, j'avais dansé.", "Je m'en souvenais, moi. Il avait un apprenti."]},
        "joie": {"instruct": G + "excited and proud, bright smile in the voice, playful, energetic, lively intonation.", "exageration": 0.8,
                 "ref": "J'ai réussi ! Tu te rends compte ? Tout le monde disait que c'était impossible, et moi, je l'ai fait. Du premier coup !",
                 "repliques": ["À trente, je l'avais."]},
    },
    "heros": {
        "emu": {"instruct": "Male teenage boy, 14 years old, medium-low pitch, slightly husky, very gentle, worried and sad, speaking softly, hesitant.", "exageration": 0.6,
                "ref": "Attends… tu ne te souviens vraiment pas de lui ? Il était là tous les jours. Il t'aimait beaucoup, tu sais.",
                "repliques": ["Il est à qui, le petit ?"]},
    },
    "kevin": {
        "surexcite": {"instruct": "Teenage boy, 14 years old, sly slightly raspy voice, shouting with excitement, hyped up, laughing, very fast, video game rage and joy.", "exageration": 1.0,
                      "ref": "Allez, allez, on y va ! Je prends le gros, tu prends les petits ! Trop facile ! On est les meilleurs, les gars !",
                      "repliques": ["On le tape, on prend l'or, on danse !"]},
    },
    "forgeron": {
        "trouble": {"instruct": "French man in his fifties, blacksmith, deep gravelly voice, suddenly quiet and confused, searching his memory, troubled, soft, long hesitations.", "exageration": 0.5,
                    "ref": "Je ne sais pas… C'est bizarre. J'ai l'impression d'avoir oublié quelque chose. Quelque chose d'important.",
                    "repliques": ["Quel petit ?"]},
    },
}


def garder(essais):
    """Meilleur extrait : tous les mots d'abord (Qwen reçoit le texte exact : un mot déformé abîme toutes les répliques), même timbre ensuite,
    puis l'émotion JOUÉE plutôt que lue. 1re règle (31/12) trop souple : elle gardait un chuchoté au timbre étranger (0,70)."""
    for texte, timbre in ((0.98, 0.85), (0.93, 0.85), (0.93, 0.8), (0, 0)):
        bons = [e for e in essais if e["texte"] >= texte and e["timbre"] >= timbre]
        if bons:
            return max(bons, key=lambda e: (e["nom"].startswith("joue"), e["timbre"]))


def choisir(perso, d):
    """Refait le choix à partir des essais déjà faits (branche voix-tons), sans rien recalculer."""
    import shutil
    rapport = json.loads((d / f"rapport-{perso}.json").read_text())
    for ton, t in rapport["tons"].items():
        n = garder(t["essais"])
        print(ton, ":", t["garde"], "->", n["nom"], n["timbre"], n["texte"], flush=True)
        t["garde"] = n["nom"]
        shutil.copy(d / f"essai-{perso}-{ton}-{n['nom']}.wav", d / f"{perso}-{ton}.wav")
        (d / f"{perso}-{ton}.json").write_text(json.dumps({"personnage": perso, "ton": ton, "texte_ref": TONS[perso][ton]["ref"], "source": n["nom"], "timbre": n["timbre"]}, ensure_ascii=False, indent=1))
    (d / f"rapport-{perso}.json").write_text(json.dumps(rapport, ensure_ascii=False, indent=1))


def jouer(perso, d):
    import torch, soundfile as sf
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(4)
    torch.manual_seed(31)
    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.float32)
    for ton, t in TONS[perso].items():
        for k in range(1, PRISES + 1):
            w, sr = m.generate_voice_design(text=t["ref"], language="French", instruct=t["instruct"])
            sf.write(str(d / f"joue-{perso}-{ton}-{k}.wav"), w[0], sr)
            print(ton, k, f"{len(w[0]) / sr:.1f} s", flush=True)


def convertir(perso, d):
    import librosa, numpy as np, torch, soundfile as sf
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    from chatterbox.vc import ChatterboxVC
    from faster_whisper import WhisperModel
    from voix_qwen import couper_silence, score
    torch.set_num_threads(4)
    torch.manual_seed(31)
    fixe = str(VOIX / f"{perso}.wav")
    whisper = WhisperModel("small", device="cpu", compute_type="int8")
    tts = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    vc = ChatterboxVC.from_pretrained(device="cpu")
    empreinte = lambda a, sr: np.asarray(tts.ve.embeds_from_wavs([librosa.resample(np.asarray(a, dtype=np.float32), orig_sr=sr, target_sr=16000)], sample_rate=16000)).mean(axis=0)
    ref = empreinte(*librosa.load(fixe, sr=None))
    proche = lambda e: float(e @ ref / (np.linalg.norm(e) * np.linalg.norm(ref)))

    def hauteur(a, sr):
        f0 = librosa.pyin(librosa.resample(np.asarray(a, dtype=np.float32), orig_sr=sr, target_sr=16000), fmin=60, fmax=500, sr=16000)[0]
        f0 = f0[~np.isnan(f0)]
        return (float(np.median(f0)), float(np.percentile(f0, 90) - np.percentile(f0, 10))) if len(f0) else (0.0, 0.0)
    rapport = {"personnage": perso, "fixe": dict(zip(("hz", "amplitude_hz"), hauteur(*librosa.load(fixe, sr=None)))), "tons": {}}
    for ton, t in TONS[perso].items():
        essais = []
        for k in range(1, PRISES + 1):
            a = vc.generate(str(d / f"joue-{perso}-{ton}-{k}.wav"), target_voice_path=fixe).squeeze(0).numpy()
            essais.append((f"joue-{k}", a, vc.sr))
        for k in range(1, 3):
            a = tts.generate(t["ref"], language_id="fr", audio_prompt_path=fixe, exaggeration=t["exageration"], cfg_weight=0.35).squeeze(0).numpy()
            essais.append((f"chatterbox-{k}", a, tts.sr))
        notes = []
        for nom, a, sr in essais:
            a = couper_silence(a, sr)
            sf.write("/tmp/e.wav", a, sr)
            entendu = " ".join(s.text.strip() for s in whisper.transcribe("/tmp/e.wav", language="fr")[0])
            hz, amp = hauteur(a, sr)
            n = {"nom": nom, "timbre": round(proche(empreinte(a, sr)), 3), "texte": round(score(t["ref"], entendu), 2), "hz": round(hz), "amplitude_hz": round(amp), "duree": round(len(a) / sr, 1), "entendu": entendu}
            sf.write(str(d / f"essai-{perso}-{ton}-{nom}.wav"), a, sr)
            notes.append((n, a, sr))
            print(ton, n, flush=True)
        n = garder([x[0] for x in notes])
        a, sr = next((x[1], x[2]) for x in notes if x[0]["nom"] == n["nom"])
        sf.write(str(d / f"{perso}-{ton}.wav"), a, sr)
        (d / f"{perso}-{ton}.json").write_text(json.dumps({"personnage": perso, "ton": ton, "texte_ref": t["ref"], "source": n["nom"], "timbre": n["timbre"]}, ensure_ascii=False, indent=1))
        rapport["tons"][ton] = {"garde": n["nom"], "essais": [x[0] for x in notes]}
    (d / f"rapport-{perso}.json").write_text(json.dumps(rapport, ensure_ascii=False, indent=1))


def lire(perso, d):
    import torch, soundfile as sf
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(4)
    torch.manual_seed(31)
    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.float32)
    base = m.create_voice_clone_prompt(ref_audio=str(VOIX / f"{perso}.wav"), ref_text=json.loads((VOIX / f"{perso}.json").read_text())["texte_ref"])
    for ton, t in TONS[perso].items():
        apres = m.create_voice_clone_prompt(ref_audio=str(d / f"{perso}-{ton}.wav"), ref_text=t["ref"])
        for k, texte in enumerate(t["repliques"], 1):
            for nom, invite in (("avant", base), ("apres", apres)):
                for prise in ((1,) if nom == "avant" else (1, 2)):
                    w, sr = m.generate_voice_clone(text=texte, language="French", voice_clone_prompt=invite)
                    sf.write(str(d / f"replique-{perso}-{ton}-{k}-{nom}{prise}.wav"), w[0], sr)
                    print(ton, k, nom, prise, flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "liste":
        print(json.dumps(list(TONS)))
    else:
        sys.path.insert(0, str(Path(__file__).parent))
        d = Path(sys.argv[3])
        d.mkdir(parents=True, exist_ok=True)
        {"choisir": choisir, "jouer": jouer, "convertir": convertir, "lire": lire}[sys.argv[1]](sys.argv[2], d)
