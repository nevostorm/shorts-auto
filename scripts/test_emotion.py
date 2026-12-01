"""
Test d'émotion sur une voix fixée : mêmes répliques, plusieurs méthodes.

  python scripts/test_emotion.py <moteur> <dossier_sortie>

Voix testées : voix/candidats/sarah-1.wav et sarah-3.wav (choix final de Pierre entre les deux).
Méthodes (numéro = nombre de bips dans la piste d'écoute) :
  1. Qwen Base, clonage normal (température 0.9, réglage par défaut)
  2. Qwen Base, clonage plus expressif (température 1.2 : intonation plus variée, plus de risque d'accroc)
  3. Chatterbox, émotion modérée (exaggeration 0.6)
  4. Chatterbox, émotion forte (exaggeration 0.9)
"""
import json, sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
VOIX = ["sarah-1", "sarah-3"]
REPLIQUES = ["Elles vont ensemble !", "Une chaussette… c'est nul."]   # la chute (joie) et la déception
PRISES = 2  # chaque réplique lue 2 fois : le résultat varie d'une lecture à l'autre


def qwen(sortie: Path):
    import torch, soundfile as sf
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(4)
    ref_texte = json.load(open(RACINE / "voix/candidats/sarah.json"))["ref"]
    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.float32)
    for v in VOIX:
        invite = m.create_voice_clone_prompt(ref_audio=str(RACINE / f"voix/candidats/{v}.wav"), ref_text=ref_texte)
        for methode, temp in ((1, 0.9), (2, 1.2)):
            for k, texte in enumerate(REPLIQUES, 1):
                for p in range(1, PRISES + 1):
                    w, sr = m.generate_voice_clone(text=texte, language="French", voice_clone_prompt=invite, temperature=temp)
                    sf.write(str(sortie / f"{v}_m{methode}_r{k}_{p}.wav"), w[0], sr)
                    print(v, methode, k, p, flush=True)


def chatterbox(sortie: Path):
    import torch, soundfile as sf
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    torch.set_num_threads(4)
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    for v in VOIX:
        for methode, expr in ((3, 0.6), (4, 0.9)):
            for k, texte in enumerate(REPLIQUES, 1):
                for p in range(1, PRISES + 1):
                    w = m.generate(texte, language_id="fr", audio_prompt_path=str(RACINE / f"voix/candidats/{v}.wav"),
                                   exaggeration=expr, cfg_weight=0.4)
                    sf.write(str(sortie / f"{v}_m{methode}_r{k}_{p}.wav"), w.squeeze(0).numpy(), m.sr)
                    print(v, methode, k, p, flush=True)


if __name__ == "__main__":
    sortie = Path(sys.argv[2]); sortie.mkdir(parents=True, exist_ok=True)
    {"qwen": qwen, "chatterbox": chatterbox}[sys.argv[1]](sortie)
