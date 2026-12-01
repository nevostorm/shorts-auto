"""
Teste plusieurs orthographes d'une réplique avec la voix fixée d'un personnage (clonage Qwen3 Base).

  python scripts/test_prononciation.py <personnage> <dossier_sortie> "variante 1" "variante 2" ...

Chaque variante est lue 2 fois (le résultat varie d'une lecture à l'autre) : <n>-a.wav, <n>-b.wav.
"""
import json, sys
from pathlib import Path

perso, sortie, variantes = sys.argv[1], Path(sys.argv[2]), sys.argv[3:]
import torch, soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4)
sortie.mkdir(parents=True, exist_ok=True)
dossier = Path(__file__).resolve().parent.parent / "voix" / "personnages"
ref = json.load(open(dossier / f"{perso}.json"))
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.float32)
invite = m.create_voice_clone_prompt(ref_audio=str(dossier / f"{perso}.wav"), ref_text=ref["texte_ref"])
for n, texte in enumerate(variantes, 1):
    for lettre in "ab":
        w, sr = m.generate_voice_clone(text=texte, language="French", voice_clone_prompt=invite)
        sf.write(str(sortie / f"{n}-{lettre}.wav"), w[0], sr)
        print(n, lettre, texte, flush=True)
json.dump(variantes, open(sortie / "variantes.json", "w"), ensure_ascii=False, indent=1)
