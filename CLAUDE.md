# shorts-auto — consignes du projet

Pipeline automatique de shorts animés 3D (personnages en blocs façon Roblox), 1080×1920, 30 fps.
Propriétaire : Pierre. Claude code, teste et pilote ; Pierre crée les comptes, valide et publie.

## Décisions éditoriales (validées par Pierre le 28/11/2026)
- **Ligne** : mondes absurdes variés — « Dans ce monde / cette école / cette famille… » + une règle bizarre et ses conséquences, narration à la 1re personne.
- **Public** : ados 13-17 ans. Humour collège/lycée, rien de choquant, pas de contenu « conçu pour enfants ».
- **Rythme** : 3 vidéos par semaine.
- **Validation** : Pierre valide le **script avant rendu** ET la **vidéo finie avant publication**. Ne jamais publier sans son accord.
- **Voix** : ElevenLabs par défaut, la voix de Pierre pour certaines vidéos (champ `audio` + horodatage via Whisper dans ce cas).
- **Qualité avant vitesse** (confirmé le 29/11) : environ 3 h de rendu par vidéo acceptées, 3 vidéos par semaine. Ne pas sacrifier la qualité pour accélérer.

## Cohérence (règle de Pierre, 30/11) — PRIORITAIRE
- La règle du monde est posée au début et s'applique telle quelle jusqu'à la fin : jamais d'exception, jamais de changement en cours de vidéo.
- Avant d'envoyer un script : (1) la règle est-elle énoncée clairement ? (2) chaque scène et chaque réplique la respectent-elles (y compris ce que disent les personnages secondaires et la foule) ? (3) la chute découle-t-elle de la règle sans la contourner ?
- Erreurs déjà corrigées par Pierre : un menteur qui dit la vérité (le directeur), un frère qui sait ce que personne ne peut savoir, des mots « gardés pour demain » alors qu'ils ne se reportent pas.

## Musique (leçon du 29/11)
- YouTube bloque tout Short de plus d'1 min avec une revendication Content ID : les musiques PLUME (et autres « libres de droit » enregistrées dans Content ID) sont interdites pour YouTube.
- N'utiliser que des musiques de la Bibliothèque audio YouTube (sans Content ID). En cas de doute : version YouTube sans musique (audio seul à refaire, ~10 min).

## Style visuel visé
Proche des shorts « Roblox » de référence : blocs arrondis, visages dessinés expressifs, couleurs douces,
lumière soignée (ombres douces, occlusion ambiante), décors détaillés et vivants.

## Outils de contrôle
- `bash scripts/galerie.sh [chemin-chrome]` : une image par décor dans `out/g*.png` (props : `out/galerie-props.json`).
- Compositions `PlancheExpressions` et `PlanchePoses` : toutes les expressions / tous les gestes sur une image.

## Production d'une vidéo (procédure validée le 29/11)
1. `python3 scripts/voix.py scripts/<histoire>.json out/<histoire>-props.json` (voix Piper, modèles dans voix-modeles/)
2. `node scripts/planche.mjs out/<histoire>-props.json out/planche 0.3 [chrome]` puis vérifier chaque plan (PLANS=1,5 pour un sous-ensemble)
3. Audio : `npx remotion render Short out/audio.wav --codec=wav --props=...`
4. Image en morceaux < 2 h : `bash scripts/rendu-morceaux.sh props debut fin out/mN.mp4 [chrome]` (~45 min pour 35 s)
5. Assemblage : concat ffmpeg des morceaux + piste audio

### Rendu sur GitHub Actions (mis en place le 30/11) — procédure par défaut
`gh workflow run rendu.yml -f histoire=<histoire> [-f morceaux=10]` : voix Piper, piste audio, image répartie sur N machines
en parallèle, assemblage, contrôle du nombre d'images. Résultat : artefact `video-<histoire>` (MP4 + planches de contrôle
une image / 2 s) + copie sur la branche `rendu/<histoire>` (écrasée à chaque rendu). Depuis une session Claude, les
artefacts ne sont pas téléchargeables : `git fetch --depth 1 origin rendu/<histoire>` puis `git checkout FETCH_HEAD -- .` dans un dossier à part. Vérifier les planches avant d'envoyer à Pierre.
Les musiques (hors dépôt) sont retirées automatiquement : la vidéo sort sans musique.

## Feuille de route (décidée avec Pierre le 01/12) — À LIRE EN DÉBUT DE SESSION
Objectif : base solide pour le long terme (monétisation TikTok), sans arrêter la chaîne.
Organisation : production des vidéos sur `main` (outil actuel) ; migration Blender sur une branche `blender` ;
une conversation par chantier. Pierre répond dès qu'un travail est terminé.
Ordre : 1. voix Qwen → 2. rendu Blender → 3. squelette + animations Mixamo → 4. bible de la série → 5. épisode 1 de la série.

### 1. Voix : Qwen3-TTS (décidé le 01/12)
- Essai comparatif à l'aveugle (branche `essais-voix`, script `scripts/essai_voix.py` sur la branche `essai-voix`) :
  classement de Pierre : 1. Qwen3-TTS VoiceDesign, 2. Chatterbox, 3. Kyutai Pocket, 4. Piper (actuel). Licence Apache 2.0.
- Retours de Pierre sur Qwen : maire trop lent (ma description disait « slow » : la retirer) ; « Man » prononcé à l'anglaise
  (écrire « Chaussette-Mane » dans le champ `prononciation`).
- **Voix unique par personnage OBLIGATOIRE** : en mode VoiceDesign, la voix change d'une réplique à l'autre (Pierre l'a
  entendu sur le narrateur). Procédure retenue : créer 3 propositions par personnage (VoiceDesign) → Pierre choisit →
  la voix est fixée dans le dépôt (extrait ~10 s) → toutes les répliques sont lues en clonant cette voix (modèle Qwen3 Base).
- Qwen seul d'abord ; Chatterbox (clone + réglage d'émotion) gardé en réserve si les émotions manquent.
- Tourne sur GitHub Actions sans GPU : ~12 min pour 5 voix + 6 répliques (torch CPU, `qwen-tts`, sox).
- Question ouverte à poser à Pierre : héros-narrateur avec UNE voix d'ado (~14 ans) pour toute la série, ou voix selon l'âge ?
- Casting du 01/12 (branche `voix-qwen`, `scripts/casting_voix.py`, workflow `casting-voix.yml`, écoute sur `voix-casting`) :
  narrateur et héros ont des voix DIFFÉRENTES ; voix liées au personnage pour toute la chaîne ; série : narration ado,
  répliques « en direct » avec la voix de l'âge du moment (voix d'enfant à créer pour l'épisode 1).
  Voix fixées (`voix/personnages/<perso>.wav` + `.json`) : narrateur 2, héros 2, Kevin 2, Hugo 1, maire 3, boulangère 2,
  Sarah 3 (2e série ; Pierre : 1 et 3 bien, m'a laissé choisir). Pierre trouve les voix de garçons mieux réussies que celles des filles.
- Émotion : le clone Qwen reprend le ton de l'extrait (Sarah 3, calme = chute plate, écart de hauteur ~50 Hz quel que soit
  le réglage). Répliques émotives : champ `"emotion": 0.3-1.0` dans le plan → lues par Chatterbox (0.9 = joie nette).
- Chaîne de voix Qwen : `scripts/voix_qwen.py` + workflow `voix-qwen.yml` (lignes Qwen sur 4 machines + Chatterbox,
  meilleure prise sur 3 selon Whisper, assemblage comme voix.py, puis appel de `rendu.yml` avec `voix_artefact`).
  Voix seule + rapport sur la branche `voix-qwen-audio`, vidéo sur `rendu/<histoire>`.
- Leçon : jamais « aigu / pas encore mué » pour un garçon (le héros sortait en voix de femme, 430-456 Hz). Contrôle
  automatique de hauteur dans `casting_voix.py` (garçons 85-220 Hz, filles 160-260 Hz, régénération sinon).
  Références sans exclamations en rafale (elles rendent la voix criarde).
- « Chaussette-Man » : écrire « Chaussette-Mane » ou « Chaussette-Manne » (testé avec Kevin, validé par Pierre).
- Ensuite : refaire la voix d'une vidéo complète (super-pouvoir) pour validation sur une vraie vidéo, puis remplacer Piper.

### 2. Rendu Blender + Cycles (essai du 01/12, branche `essai-blender`, `essais/blender/scene.py`)
- Pierre a vu 3 comparaisons (place, chambre, gros plan). Gain net sur la lumière, les matières, la profondeur.
- Défaut de l'essai : visages trop petits et trop fins → reprendre le style actuel (traits gros et marqués).
- Temps mesurés (2 cœurs) : pleine qualité 128 éch. 1080p = 6-11 min/image (inutilisable) ; réglage rapide 720p 24 éch.
  + débruitage + agrandissement = 53 s/image, quasi identique → ~1 h-1 h 30 par vidéo sur 20 machines.
- EEVEE impossible sans GPU (images noires) : Cycles uniquement. Optimiser le ratio qualité/temps par une grille de tests
  AU MOMENT de la migration, sur les vrais décors (échantillons, résolution, instanciation de la foule, données persistantes).
- Mixamo (gratuit, usage commercial) pour les animations, compatible avec nos personnages humanoïdes.

### Autres décisions en attente
- Aperçus rapides : pour une correction, montrer seulement les plans modifiés (`PLANS=` de planche.mjs, ~1-3 min) avant le
  rendu final. Plus tard : voix figée + re-rendu des seuls plans modifiés.
- Série « vie depuis la naissance » (idée de Pierre, 01/12) : épisode 1 avec sa propre chute PUIS la question ;
  narration par le héros ado ; sauts dans le temps rapides jusqu'au collège ; votes à 2 choix max ; règle prévue en cas
  d'égalité / sans vote ; bible du personnage dans le dépôt. Lancement visé : début-mi janvier, dans la qualité définitive.

## Histoires prévues (Pierre, 29/11)
1. Pour se marier, il faut deviner le cadeau attribué à l'autre à sa naissance (démo : `scripts/mariage-demo.json`).
2. Un monde où tout le monde ment sauf le héros ; personne ne le croit, sauf une fille.
3. Pour obtenir son diplôme, chacun doit choisir un sport ; le héros est intellectuel, pas sportif.

## Règles de travail
- Toujours demander à Pierre plutôt que supposer quand une décision lui revient.
- Ne jamais écrire de clé API dans le code ni la demander dans la conversation : secrets GitHub uniquement.
- Vérifier visuellement chaque changement de rendu (images extraites) avant de livrer.
- Textes et commentaires en français.

## Défauts visuels à éviter (Pierre, 30/11)
- Deux personnages assis côte à côte (pose `assis`, ex. le banc de la vidéo 4) : leurs jambes fusionnent. Écarter les personnages ou corriger la pose avant de réutiliser cette scène.
- Pas de `texteEcran` sur un gros plan ou un très gros plan : le texte tombe sur le visage.
- Ne jamais lancer une planche ou un autre rendu pendant un rendu de morceau (le morceau plante par manque de temps).
