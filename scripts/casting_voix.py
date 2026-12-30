"""
Casting des voix fixes (Qwen3-TTS) : 3 propositions par personnage.

  python scripts/casting_voix.py <personnage> <dossier_sortie>

Pour chaque proposition :
  1. VoiceDesign crée la voix en lisant TEXTE_REF (~10 s) → <perso>-<n>.wav : c'est l'extrait qui sera
     fixé dans le dépôt si Pierre choisit cette proposition ;
  2. le modèle Base clone cet extrait pour lire les vraies répliques → <perso>-<n>-r<k>.wav :
     c'est exactement ce que donnera la chaîne de production (une voix constante d'une réplique à l'autre).
"""
import gc, json, sys
from pathlib import Path

ESSAIS_MAX = 4  # régénérations si la hauteur de voix sort des bornes du personnage


def hauteur(audio, sr) -> float:
    """Hauteur médiane de la voix (Hz). Garçon de 14 ans : ~150-220 Hz ; au-delà de ~300 Hz, on entend une femme/enfant."""
    import librosa, numpy as np
    y = librosa.resample(np.asarray(audio, dtype=np.float32), orig_sr=sr, target_sr=16000)
    f0, _, _ = librosa.pyin(y, fmin=60, fmax=500, sr=16000)
    return float(np.nanmedian(f0))

CASTING = {
    "narrateur": {
        "ref": "Bon, je vous explique. Dans mon monde, les règles sont un peu bizarres. Et croyez-moi, la suite est encore plus étrange que le début.",
        "descriptions": [
            "Male teenager about 16 years old, confident storyteller, medium pitch, lively and expressive, slightly sarcastic humor, natural conversational tone, clear diction, normal pace.",
            "Male teenager about 16 years old, deadpan dry humor, calm medium-low pitch, laid-back but articulate, conversational, normal pace.",
            "Male teenager about 15 years old, bright energetic voice, slightly raspy, enthusiastic and playful storyteller, fairly quick pace.",
        ],
        "hauteur": (85, 220),
        "repliques": [
            "Dans mon monde, le jour de nos quatorze ans, on reçoit un super-pouvoir.",
            "Une chaussette. Une seule. Toujours la même : rayée rouge. Et toujours pour le pied droit.",
        ],
    },
    "heros": {
        "ref": "Franchement, j'y croyais pas. J'ai attendu ce jour toute ma vie, et maintenant… je sais même pas quoi dire. C'est pas possible.",
        # 1re version (« voix pas encore muée, aiguë ») = voix de femme (430-456 Hz) : jamais d'aigu pour un garçon
        "descriptions": [
            "Male teenage boy, 14 years old, male voice that has already broken, medium pitch, sincere and emotional, spontaneous, normal pace.",
            "Male teenage boy, 14 years old, male voice, medium-low pitch, slightly husky, a bit shy and awkward, honest and natural, normal pace.",
            "Male teenage boy, 14 years old, clear male voice, medium pitch, eager and expressive, reacts quickly, normal pace.",
        ],
        "hauteur": (85, 220),
        "repliques": ["Sarah, attends !", "Attends… c'est vraiment ça, mon pouvoir ?"],
    },
    "sarah": {
        # 1re version jugée criarde par Pierre (370-413 Hz, référence pleine d'exclamations) : voix posée, médium-grave
        "ref": "Tu sais, moi, je trouve ça plutôt génial. Personne n'a jamais eu un pouvoir pareil. Allez, arrête de faire cette tête et viens avec moi.",
        "descriptions": [
            "Teenage girl, 15 years old, natural speaking voice, medium-low pitch, soft and warm, relaxed, never shrill, normal pace.",
            "Teenage girl, 15 years old, calm confident voice, medium pitch, slightly husky, friendly and a bit playful, never shrill, normal pace.",
            "Teenage girl, 15 years old, gentle low-pitched voice, quiet and sincere, natural conversational tone, normal pace.",
        ],
        "hauteur": (160, 260),
        "repliques": ["Une chaussette… c'est nul.", "Elles vont ensemble !"],
    },
    "hugo": {
        "ref": "Regardez-moi ça ! Je vole au-dessus de toute la ville. Le collège, la boulangerie, la mairie… Franchement, c'est le meilleur pouvoir du monde.",
        "descriptions": [
            "Teenage boy, 14 years old, confident and sporty, slightly deeper voice for his age, cool and a bit of a show-off, normal pace.",
            "Teenage boy, 14 years old, loud and cheerful, friendly, energetic, normal pace.",
            "Teenage boy, 14 years old, relaxed and laid-back, slightly nasal, easygoing and good-natured, normal pace.",
        ],
        "hauteur": (85, 220),
        "repliques": ["Deux paires, s'il te plaît. Il fait froid, là-haut."],
    },
    "kevin": {
        "ref": "Eh, les gars, venez voir ! Vous avez vu sa tête ? Trop drôle. Moi, au moins, mon pouvoir, il sert à quelque chose, hein.",
        "descriptions": [
            "Teenage boy, 14 years old, cheeky schoolyard joker, nasal mocking voice, teasing tone, normal pace.",
            "Teenage boy, 14 years old, sly and smug, slightly raspy voice, sarcastic sneering tone, normal pace.",
            "Male teenage boy, 14 years old, male voice, medium pitch, hyperactive, loud and goofy, laughing tone, quick pace.",
        ],
        # « Man » à la française sinon : prononciation adaptée (retour de Pierre)
        "hauteur": (85, 220),
        "repliques": ["Hé ! Chaussette-Mane !"],
    },
    "maire": {
        "ref": "Mesdames et messieurs, chers habitants, en ce jour solennel, j'ai l'immense honneur de vous annoncer le pouvoir de notre jeune concitoyen.",
        # pas de « slow » : Pierre a trouvé le maire de l'essai trop lent
        "descriptions": [
            "French man in his late fifties, pompous mayor, deep resonant voice, solemn and theatrical, normal speaking pace.",
            "French man around sixty, self-important official, slightly nasal, pompous and overly formal, normal speaking pace.",
            "French man in his fifties, booming jovial voice, grandiloquent politician, energetic, normal speaking pace.",
        ],
        "repliques": ["Ton pouvoir… faire apparaître une chaussette."],
    },
    "boulangere": {
        "ref": "Bonjour, qu'est-ce que je vous sers ? La baguette est à un euro dix. Et je vous préviens, je ne fais pas crédit, hein.",
        "descriptions": [
            "French woman in her fifties, baker, brisk and matter-of-fact, slightly annoyed, normal pace.",
            "French woman in her forties, lively shopkeeper, loud, warm but firm, normal pace.",
            "French woman in her sixties, dry stern voice, slightly raspy, unimpressed and blunt, normal pace.",
        ],
        "repliques": ["Une seule ? Ça ne vaut rien. Il en faut deux."],
    },
    "mere": {  # mère du héros (série « Le numéro 2 ») : elle aime son fils et lui cache quelque chose, jamais méchante
        "ref": "Écoute, mon grand, on en a déjà parlé. Mange pendant que c'est chaud, et après, tu iras faire tes devoirs. Le reste, ce n'est pas important.",
        "descriptions": [
            "French woman, 42 years old, mother, warm low-pitched voice, tender but tired, soft-spoken, natural conversational tone, normal pace.",
            "French woman, 45 years old, mother, medium-low pitch, slightly husky voice, guarded and reserved, short dry sentences hiding emotion, normal pace.",
            "French woman, 40 years old, mother, clear medium pitch, gentle and a little fragile, worried undertone, sincere, never shrill, normal pace.",
        ],
        "hauteur": (150, 240),
        "repliques": ["C'est une erreur. Ça arrive.", "Arrête de chercher. S'il te plaît.", "Où tu as trouvé ça ?"],
    },
    "forgeron": {  # série « Passant » : bourru, peu de mots, tendre sans le montrer (il a oublié son apprenti)
        "ref": "Bon, écoute-moi bien, petit. Le fer, ça ne ment pas. Tu tapes juste, ça tient. Tu tapes de travers, ça casse. Maintenant, pousse-toi, j'ai du travail.",
        "descriptions": [
            "French man in his fifties, blacksmith, deep gravelly voice, gruff and blunt, few words, dry humor, normal speaking pace.",
            "French man in his early fifties, blacksmith, very deep resonant chest voice, calm and heavy, kind underneath a grumpy tone, normal speaking pace.",
            "French man in his forties, blacksmith, low husky voice, weary and deadpan, warm rough edge, natural conversational tone, normal speaking pace.",
        ],
        "hauteur": (70, 145),
        "repliques": ["Une pierre bleue. Une seule. Et ne meurs pas, ça fait désordre.", "Tu as battu le Géant ?", "Quel petit ?"],
    },
    "sorciere": {  # série « Passant » : vieille dame pince-sans-rire, jamais méchante ni criarde ; elle a oublié des gens
        "ref": "Entre, entre, et ne touche à rien. La marmite, c'est pour ce soir. Le bocal, c'est mon cousin. Non, je plaisante. Enfin, je crois.",
        "descriptions": [
            "French woman in her seventies, eccentric old witch, slightly raspy low voice, mischievous dry humor, warm, never shrill, normal pace.",
            "French woman in her sixties, wise herbalist, low velvety voice, mysterious and calm, subtle irony, never shrill, normal pace.",
            "French elderly woman, soft slightly trembling voice, absent-minded and tender, deadpan humor, never shrill, normal pace.",
        ],
        "hauteur": (130, 235),
        "repliques": ["C'est simple. Tu tournes à gauche après le grand arbre.", "Pas d'herbe. Mais je te vois beaucoup mieux qu'à l'aller.", "À me souvenir."],
    },
}


def main(perso: str, sortie: Path, numeros: list[int] | None = None):
    import torch, soundfile as sf
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(4)
    torch.manual_seed(1234)
    c = CASTING[perso]
    sortie.mkdir(parents=True, exist_ok=True)

    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.float32)
    numeros = numeros or list(range(1, len(c["descriptions"]) + 1))
    bas, haut = c.get("hauteur", (60, 500))
    mesures = {}
    for n in numeros:
        meilleur = None
        for essai in range(1, ESSAIS_MAX + 1):
            w, sr = m.generate_voice_design(text=c["ref"], language="French", instruct=c["descriptions"][n - 1])
            h = hauteur(w[0], sr)
            ecart = max(0, bas - h, h - haut)
            print(f"proposition {n} essai {essai} : {h:.0f} Hz", flush=True)
            if meilleur is None or ecart < meilleur[0]:
                meilleur = (ecart, w[0], sr, h)
            if ecart == 0:
                break
        sf.write(str(sortie / f"{perso}-{n}.wav"), meilleur[1], meilleur[2])
        mesures[n] = round(meilleur[3])
    del m; gc.collect()

    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.float32)
    for n in numeros:
        invite = m.create_voice_clone_prompt(ref_audio=str(sortie / f"{perso}-{n}.wav"), ref_text=c["ref"])
        for k, texte in enumerate(c["repliques"], 1):
            w, sr = m.generate_voice_clone(text=texte, language="French", voice_clone_prompt=invite)
            sf.write(str(sortie / f"{perso}-{n}-r{k}.wav"), w[0], sr)
            print("clone", n, k, flush=True)

    json.dump({"personnage": perso, "hauteur_hz": mesures, **c}, open(sortie / f"{perso}.json", "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "liste":
        print(json.dumps(list(CASTING)))
    else:
        # ex. : casting_voix.py heros sortie 1,3  → ne refait que les propositions 1 et 3
        main(sys.argv[1], Path(sys.argv[2]), [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None)
