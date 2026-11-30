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

## Rendu sur GitHub Actions
```bash
gh workflow run rendu.yml -f histoire=super-pouvoir   # ou onglet Actions > « Rendu d'une vidéo »
```
Voix Piper → image découpée en morceaux rendus en parallèle (10 machines par défaut) → MP4 assemblé.
Le résultat est l'artefact `video-<histoire>` du run (MP4 + planches de contrôle).

## Format d'un script
Voir `scripts/demo.json` et `src/types.ts`.

| Champ du plan | Valeurs |
|---|---|
| `decor` | `rue-jour`, `rue-nuit`, `classe`, `cour`, `cantine`, `mairie`, `mairie-nuit`, `boulangerie`, `place`, `place-nuit`, `chambre`, `chambre-nuit`, `salon`, `salon-nuit`, `cinema` (public face caméra), `cinema-ecran` |
| `texteDecor` | texte peint : tableau de classe, enseigne, menu, écran de cinéma |
| `cadrage` | `large`, `moyen`, `gros-plan`, `tres-gros-plan`, `plongee`, `contre-plongee`, `profil`, `trois-quarts`, `dos`, `epaule` (+ `epauleDe`, `cible`), `decor` (plan d'ensemble), `objet` (+ `cibleObjet`) |
| `mouvement` | `avant` (défaut), `arriere`, `fixe`, `orbite`, `panoramique`, `choc`, `secousse`, `monte` |
| `expression` | `neutre`, `content`, `peur`, `colere`, `surpris`, `triste`, `rire` |
| `anim` | `idle`, `marche`, `court`, `pointe`, `tend`, `bras-croises`, `bras-leves`, `victoire`, `salut`, `applaudit`, `haussement`, `mains-hanches`, `reflechit`, `telephone`, `moque`, `agenouille`, `assis`, `allonge`, `tombe`, `essouffle`, `lance`, `danse`, `lit`, `tremble`, `saute` |
| `deplacement` | `{ "vers": [x,y,z], "debut": 0, "fin": 0.85, "anim": "court" }` : marche d'un point à un autre |
| `regardeVers` | id d'un autre personnage : se tourne vers lui |
| `tient` / `objets` | objet en main ou posé : `cadeau`, `livre`, `ballon`, `basket`, `telephone`, `ecrin`, `diplome`, `bouquet`, `pancarte`, `trophee` |
| `parle` / `reaction` | bouche synchronisée ; changement d'expression et/ou de geste en cours de plan |
| `opacite` / `fondu` | invisibilité fixe (0 à 1) ou animée (`{ "de": 1, "a": 0 }`) |
| `texteEcran` | gros texte d'effet (« BOUH », « MINUIT »…) |

Sans voix, la durée des plans est simulée (0,36 s par mot). Avec `audio` + `mots` (horodatage), tout se cale sur la voix.
