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
