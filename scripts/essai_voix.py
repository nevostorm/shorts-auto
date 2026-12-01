"""
Essai comparatif de voix (Piper, Qwen3-TTS, Chatterbox, Kyutai Pocket TTS) sur les mêmes répliques.

  python scripts/essai_voix.py <moteur> <dossier_sortie> [dossier_references]

- qwen : crée une voix par personnage à partir d'une description (voice design) + une référence de 8-10 s
- chatterbox / pocket : clonent les références créées par qwen (même voix, moteur différent)
- piper : voix actuelles du projet (pour comparer)
"""
import sys, subprocess, json
from pathlib import Path

# (personnage, texte) : répliques de la vidéo « super-pouvoir »
REPLIQUES = [
    ("narrateur", "Dans mon monde, le jour de nos quatorze ans, on reçoit un super-pouvoir."),
    ("narrateur", "Une chaussette. Une seule. Toujours la même : rayée rouge. Et toujours pour le pied droit."),
    ("maire", "Ton pouvoir… faire apparaître une chaussette."),
    ("kevin", "Hé ! Chaussette-Man !"),
    ("sarah", "Elles vont ensemble !"),
    ("boulangere", "Une seule ? Ça ne vaut rien. Il en faut deux."),
]

# descriptions pour la création de voix (Qwen3 VoiceDesign)
DESCRIPTIONS = {
    "narrateur": "A 14-year-old French teenage boy telling a funny story, lively, expressive, a bit sarcastic, natural youthful voice, clear diction.",
    "maire": "A pompous French man in his fifties, solemn official voice, deep and slow, as if making a formal announcement.",
    "kevin": "A 14-year-old French teenage boy shouting a mocking nickname in a schoolyard, loud, cheeky, teasing.",
    "sarah": "A 14-year-old French teenage girl, gentle and warm voice, surprised and delighted.",
    "boulangere": "A French woman in her fifties, a baker, brisk and matter-of-fact, slightly annoyed.",
}
# phrase lue pour créer la référence de chaque personnage (texte différent des répliques testées)
TEXTE_REF = "Bonjour à tous ! Aujourd'hui, je vais vous raconter une histoire complètement folle, mais je vous jure qu'elle est vraie."


def ecrire(chemin, audio, sr):
    import soundfile as sf
    sf.write(str(chemin), audio, sr)


def qwen(sortie: Path):
    import torch
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(4)
    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.float32)
    refs = sortie / "refs"
    refs.mkdir(parents=True, exist_ok=True)
    for perso, desc in DESCRIPTIONS.items():
        w, sr = m.generate_voice_design(text=TEXTE_REF, language="French", instruct=desc)
        ecrire(refs / f"{perso}.wav", w[0], sr)
        print("référence", perso, flush=True)
    for i, (perso, texte) in enumerate(REPLIQUES):
        w, sr = m.generate_voice_design(text=texte, language="French", instruct=DESCRIPTIONS[perso])
        ecrire(sortie / f"{i}.wav", w[0], sr)
        print("réplique", i, flush=True)


def chatterbox(sortie: Path, refs: Path):
    import torch
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    torch.set_num_threads(4)
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    for i, (perso, texte) in enumerate(REPLIQUES):
        expr = 0.75 if perso in ("kevin", "sarah") else 0.55
        w = m.generate(texte, language_id="fr", audio_prompt_path=str(refs / f"{perso}.wav"), exaggeration=expr, cfg_weight=0.4)
        ecrire(sortie / f"{i}.wav", w.squeeze(0).numpy(), m.sr)
        print("réplique", i, flush=True)


def pocket(sortie: Path, refs: Path):
    for i, (perso, texte) in enumerate(REPLIQUES):
        base = ["pocket-tts", "generate", "--language", "french_24l", "--text", texte, "--output-path", str(sortie / f"{i}.wav"), "-q"]
        r = subprocess.run(base + ["--voice", str(refs / f"{perso}.wav")])
        if r.returncode != 0:  # clonage indisponible : voix française par défaut
            print("clonage impossible, voix par défaut", flush=True)
            subprocess.run(base, check=True)
        print("réplique", i, flush=True)


def piper(sortie: Path):
    sys.path.insert(0, str(Path(__file__).parent))
    import numpy as np
    import voix as V
    conf = json.load(open(Path(__file__).parent / "super-pouvoir.json"))["voix"]
    for i, (perso, texte) in enumerate(REPLIQUES):
        a = V.voix_de(texte, conf.get(perso) or conf["narrateur"])
        a = (a / max(1.0, np.abs(a).max()) * 0.9 * 32767).astype(np.int16)
        ecrire(sortie / f"{i}.wav", a, V.SR_SORTIE)
        print("réplique", i, flush=True)


if __name__ == "__main__":
    moteur, sortie = sys.argv[1], Path(sys.argv[2])
    sortie.mkdir(parents=True, exist_ok=True)
    if moteur == "qwen":
        qwen(sortie)
    elif moteur == "piper":
        piper(sortie)
    else:
        {"chatterbox": chatterbox, "pocket": pocket}[moteur](sortie, Path(sys.argv[3]))
