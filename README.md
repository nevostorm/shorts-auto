# shorts-auto

Pipeline de production automatique de shorts animés 3D (personnages en blocs), format 9:16.

## Principe
1. **Script** (`scripts/*.json`) : la narration découpée plan par plan (décor, cadrage, personnages, expressions, effets).
2. **Rendu** : Remotion + React Three Fiber transforment le script en MP4 1080×1920.
3. *(à venir)* Voix ElevenLabs + horodatage mot par mot, génération des scripts par l'API Claude, publication YouTube/TikTok.

## Commandes
```bash
npm install
npm run studio   # aperçu interactif dans le navigateur
npm run render   # rendu de scripts/demo.json -> out/short.mp4
```

## Format d'un script
Voir `scripts/demo.json` et `src/types.ts`.

| Champ du plan | Valeurs |
|---|---|
| `decor` | `rue-jour`, `rue-nuit`, `classe`, `cour`, `cantine`, `mairie`, `mairie-nuit`, `boulangerie`, `place`, `place-nuit`, `chambre`, `chambre-nuit`, `salon`, `salon-nuit`, `cinema` (public face caméra), `cinema-ecran` |
| `texteDecor` | texte peint : tableau de classe, enseigne, menu, écran de cinéma |
| `cadrage` | `large`, `moyen`, `gros-plan` |
| `expression` | `neutre`, `content`, `peur`, `colere`, `surpris`, `triste`, `rire` |
| `anim` | `idle`, `tremble`, `bras-leves`, `saute`, `marche` |
| `opacite` / `fondu` | invisibilité fixe (0 à 1) ou animée (`{ "de": 1, "a": 0 }`) |
| `texteEcran` | gros texte d'effet (« BOUH », « MINUIT »…) |

Sans voix, la durée des plans est simulée (0,36 s par mot). Avec `audio` + `mots` (horodatage), tout se cale sur la voix.
