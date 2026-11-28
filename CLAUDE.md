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

## Style visuel visé
Proche des shorts « Roblox » de référence : blocs arrondis, visages dessinés expressifs, couleurs douces,
lumière soignée (ombres douces, occlusion ambiante), décors détaillés et vivants.

## Outils de contrôle
- `bash scripts/galerie.sh [chemin-chrome]` : une image par décor dans `out/g*.png` (props : `out/galerie-props.json`).

## Règles de travail
- Toujours demander à Pierre plutôt que supposer quand une décision lui revient.
- Ne jamais écrire de clé API dans le code ni la demander dans la conversation : secrets GitHub uniquement.
- Vérifier visuellement chaque changement de rendu (images extraites) avant de livrer.
- Textes et commentaires en français.
