# shorts-auto — consignes du projet

Pipeline automatique de shorts animés 3D (personnages en blocs façon Roblox), 1080×1920, 30 fps.
Propriétaire : Pierre. Claude code, teste et pilote ; Pierre crée les comptes, valide et publie.

## Objectif de la chaîne (Pierre, 05/12) — À GARDER EN TÊTE POUR TOUTE DÉCISION
La chaîne et toutes les créations ont un but **uniquement lucratif** : chaque choix (sujet, accroche, durée, rythme,
couverture, horaire, format) doit **maximiser les vues et les abonnements**. Juger chaque idée sur ce critère, avec les
statistiques TikTok comme référence, et le dire franchement quand une idée plaît mais risque de faire peu de vues.

## Chantier AUTOMATISATION (décidé le 21/12) — À FAIRE, dans cet ordre
Le projet vit sur GitHub (nevostorm/shorts-auto) et tourne sur GitHub Actions : AUCUN dossier local n'est nécessaire
sur le PC de Pierre. Budget 0 €. Clés et jetons : secrets GitHub uniquement, jamais dans la conversation.
Délégation (07/12) : Claude propose les sujets, fixe jours et heures de publication ; 5 vidéos/semaine visées ;
Pierre garde la double validation (script + vidéo finie) tant que les vues ne décollent pas.
1. **Stats TikTok** : Claude in Chrome sur le PC perso de Pierre (connecté à TikTok Studio). Créer une tâche
   programmée hebdomadaire qui relève par vidéo : vues, temps moyen, % vu en entier, rétention à 1-3 s, audience,
   sources de trafic → tableau comparatif + conclusions (accroche, durée, sujet). Le PC doit être allumé, Chrome ouvert.
   (L'API officielle TikTok ne donne ni rétention ni audience : non retenue.)
2. **Envoi YouTube en privé** : Pierre crée un projet Google Cloud + YouTube Data API v3 + identifiant OAuth (Claude le
   guide écran par écran), met client id / secret / jeton de rafraîchissement en secrets GitHub. Claude ajoute un
   workflow `publier-youtube.yml` : vidéo de `rendu/<histoire>` (version SANS musique Content ID) + titre + description
   → mise en ligne en privé (projet non audité = privé obligatoire) ; Pierre clique « Public ».
3. **Brouillon TikTok** (gain faible, en dernier) : compte TikTok for Developers + appli + Content Posting API
   (envoi en brouillon / « inbox »). Refus possible de TikTok. Pierre ajoute couverture + son tendance et publie.
Toujours manuel : clic final de publication, couverture, son tendance. Vidéo d'essai : la plus récente déjà validée.

## Leçons des stats TikTok (23/12) — À APPLIQUER À CHAQUE NOUVEAU SCRIPT
Relevé TikTok Studio du 23/12 vers 19 h (Chrome « Browser 2 », toujours lui). % = spectateurs encore présents.

| Vidéo | Vues | Durée moy. | 1 s | 3 s | 10 s | 30 s | Entier | Pour toi |
|---|---|---|---|---|---|---|---|---|
| Fil rouge (2:18) | 244 | 38,6 s | 80 | 56 | 40 | 28 | 13,7 | 98,8 |
| Mots payants (1:31) | 1 430 | 24,2 s | 79 | 57 | 40 | 26 | 18,6 | 98,8 |
| Super-pouvoir (1:51) | 694 | 18,2 s | 78 | 59 | 32 | 20 | 10,7 | 97,1 |
| Abonnés qui suivent (1:01) * | 219 | 15,9 s | 74 | 48 | 23 | 18 | 15,6 | 93,5 |
| Pigeon (1:24, version à 246 vues) * | 246 | 12,7 s | 65 | 40 | 20 | 14 | 2,9 | 96,7 |
| Taille selon la note (1:14) * | 206 | 8,2 s | 71 | 39 | 19 | 9 | 2,6 | 97,9 |

\* accroche « moment le plus fou » + bandeau : les trois moins bonnes à 3 s → ABANDONNÉE.
Fil rouge : meilleure durée moyenne, mais diffusion presque arrêtée après 1 h ; 0 commentaire, 0 partage, 0 abonné. Public : 68 % femmes, 78 % 18-34 ans.
Règles :
1. Ouvrir sur « Dans cette ville… » (plan large du monde), sans moment fou ni bandeau d'accroche.
2. La règle seule dans la 1re phrase, dite en 2 à 4 s (~40 caractères ; celle du fil rouge en faisait 71). Un danger n'est PAS obligatoire (corrigé le 23/12 au soir).
3. Ensuite, une conséquence concrète et drôle toutes les 2-3 s, chacune avec SON image et SON lieu ; le héros peut n'arriver que vers 16-30 s (corrigé le 23/12 au soir :
   « avant 8 s » était faux, 6 succès français sur 8 le présentent plus tard).
4. Durée 1 min 30 à 2 min, un peu plus n'est pas grave (Pierre, 27/12 ; avant : ~2 min) ; un nouvel événement toutes les 15-20 s.
5. PARI à tester : sujet d'amour ou de relation, avec un dilemme qui divise posé vers le milieu (à la fin, il reste ~14 % du public).
Objectif : 65 % à 3 s. Prudence : ~200 vues par vidéo et des sujets différents → tendances, pas des preuves.
**Relevé complet du 25/12 vers 18 h 45 (les 13 vidéos ; REMPLACE les conclusions tirées du tableau ci-dessus)** — % encore présents :

| Vidéo | Date | Vues | Durée moy. | 1 s | 3 s | 10 s | 30 s | Entier | Abonnés |
|---|---|---|---|---|---|---|---|---|---|
| Mariage (2:20) | 29/11 | 3 293 | 38,3 s | 81 | 66 | 43 | 31 | 19,2 | 5 |
| Menteurs (1:45) | 30/11 | 1 514 | 27,8 s | 80 | 61 | 43 | 28 | 13,4 | 1 |
| Diplôme sport (1:28) | 30/11 | 555 | 13,5 s | 74 | 50 | 25 | 12 | 6,4 | 1 |
| 100 mots (1:36) | 30/11 | 3 410 | 27,4 s | 77 | 57 | 38 | 30 | 17,3 | 12 |
| Fil rouge (2:18) | 22/12 | 246 | 39,2 s | 80 | 57 | 40 | 29 | 13,9 | 0 |
| Horloge (2:04) | 23/12 | 238 | 34,8 s | 74 | 50 | 39 | 28 | 20 | 0 |
| Hotte (2:08) | 24/12 | 237 | 22,1 s | 57 | 38 | 29 | 17 | 8,7 | 1 |

- **Rupture au 4/12** : 6 vidéos avant = 555 à 3 410 vues ; 7 vidéos depuis = 206 à 248, quelle que soit la rétention (2,6 à 20 % vues en entier). Fil rouge a la même courbe que
  « 100 mots » et 14 fois moins de vues → la rétention n'explique pas le plafond. Hypothèses NON prouvées : fin du coup de pouce aux nouveaux comptes, compte restreint, niche saturée.
  L'étiquette IA n'est pas en cause (fil rouge sans : 246 ; horloge et hotte avec : 238 et 237).
- Les meilleurs départs (3 s) : mariage 66, menteurs 61, super-pouvoir 59, puis 100 mots, mots payants et fil rouge 57 = surtout amour et parole. Les moins bons : hotte 38, taille 39, pigeon 40.
  La hotte perd 43 % en 1 s : image 1 rouge et chargée, monde illisible → image 1 = UNE chose claire.
- **Monétisation** : page officielle Creator Academy (mise à jour 11/09/2026) : original, plus de 1 min, 1 000 vues « Pour toi » par vidéo, 10 000 abonnés, 100 000 vues / 30 j. Aucune mention de l'IA ;
  des blogs affirment le contraire sans source. Contenu jugé « non original » = exclu.
- **Recherche TikTok du 25/12** (6 sujets) : DÉJÀ PRIS = nombre de fois où l'on se reverra, promesses non tenues, non-dits qui s'entassent, ombre chez celui qui manque, pluie et pardon. Des tutoriels vendent ces vidéos
  « en 30 secondes ». « Une porte ne s'ouvre que si quelqu'un t'attend » : ÉCARTÉE le 26/12, déjà prise en anglais (30 200 j'aime).
  Modèle à copier (353 000 j'aime) : règle + exception du héros dans la même phrase (« Tout le monde naît avec une porte. La mienne n'a pas de poignée »).
**SÉRIES (question de Pierre, relevé TikTok du 26/12 au soir)** — idée PROPOSÉE, à valider par Pierre :
- @zphyr259 : 7 vidéos visibles en 3 jours, toutes la même série (« Tout le monde est né avec un gardien… sauf moi », parties 1 à 7, 71-134 s) : 55 800, 28 600, 45 300, 26 600, 12 600, 9 300, 2 900 vues ; 2 895 abonnés.
- @zarbi.ville (37 500 abonnés) : 8 vidéos précédentes = 1 700 à 10 700 vues ; série « Tous des héros sauf moi » = 377 900, 150 400, 54 900 (partie 3 à 8 h de vie). Contre-exemple : « Ne monte jamais dedans, partie 1 » = 1 700, pas de suite vue.
- @narvovaska5 (93 200 abonnés) : surtout des histoires seules, 13 000 à 1,2 M → la série n'est pas obligatoire.
- Points communs des séries qui marchent : tout le monde a quelque chose SAUF le héros, moqué ; coupure sur la révélation ; suites 9 à 24 h après. « Gardien » et « héros » sont PRIS.
- Conseil donné : après « soleil », série test en 3 parties (3 scripts écrits d'avance, même décor), parties 1 et 2 produites avant publication, partie 3 seulement si la 1 dépasse nettement 240 vues.
- DÉCISION de Pierre (27/12) : on COMMENCE le nouveau compte par une série d'une dizaine de vidéos de 2 min ; « soleil » est finie mais mise en RÉSERVE. Proposition : `scripts/brouillons/serie-numero-2.md` (bible, script de l'épisode 1, étude des marchés), **VALIDÉE par Pierre le 27/12** : enquête à cinq suspects, Kevin est le frère, script de l'épisode 1 tel quel, 3 épisodes d'abord puis décision ; chaque épisode doit être intéressant MÊME REGARDÉ SEUL (format dans la bible). SUITE : casting de la mère (3 propositions), décor (place + Grand Mur des familles, numéros lumineux), images fixes à montrer AVANT tout rendu ; « le train de 20 h » en réserve.
- Leçon : le spectateur commente bien plus quand il SE RECONNAÎT (mois ou jour de naissance, signe astro : 1,7 à 10,6 commentaires pour 1 000 vues, contre 0,1 à 1 le plus souvent). PAS prouvé pour la fratrie : 0,5 et 0,9 sur les deux plus grosses vidéos ; elle est surtout partagée → poser la question « Toi, t'es lequel ? » dans la vidéo.
- Étude LARGE du 27/12 (tous thèmes, 37 comparés ; doc de Pierre « Étude TikTok : quels thèmes font réagir ») : on commente pour DONNER UNE RÉPONSE (« qui est le coupable ? » 6,5 à 11,7 pour 1 000 vues), on partage en pensant à quelqu'un (fratrie 21,3), on enregistre une fiction à suivre (36,9). → « Le numéro 2 » devient une enquête à cinq suspects.
PLAN VALIDÉ par Pierre le 23/12 (étape 1 FAITE le 25/12, voir relevé) :
1. Le 25/12 au soir : stats de l'horloge et de la hotte. Nettement plus de 300 vues = compte non bloqué ; ~250 malgré une bonne rétention = tester un compte neuf ;
   ~250 avec une mauvaise rétention = améliorer les vidéos. (Groupe test estimé à 200-300 vues, chiffre non officiel.)
2. 2 ou 3 vidéos avec les règles ci-dessus, SANS changer de style. Pistes : fin de `analyse-concurrents.md` (« en vu te gèle », « tes ex vivent avec toi »).
3. Si ça plafonne encore : refaire SEULEMENT les 10 premières secondes d'une histoire en style « pâte à modeler » (Blender, mêmes personnages et gestes, autres matières,
   animation saccadée ~15 images/s) ; Pierre juge avant toute vidéo entière. Autre style possible : papier découpé 2D (Remotion).

STRATÉGIE (Pierre, 24/12) : viser UN gros succès par des tentatives ORIGINALES. Il a REFUSÉ de passer aux seuls décors existants pour produire plus :
garder les mondes spectaculaires sur mesure. Repères : mer qui monte 3,8 M, crocodile 2,1 M.
Filtre PROPOSÉ par Claude avant tout script (à confirmer) : règle jamais vue sur TikTok, comprise en une image, situation que tout le monde connaît, envie d'en parler.
À VÉRIFIER : règles de monétisation TikTok sur l'originalité et les contenus faits avec l'IA.

## Format « monde visible » (validé par Pierre le 21/12) — FORMAT EN COURS
- Un décor UNIQUE et spectaculaire par vidéo, qui montre le monde absurde (au lieu de multiplier les décors).
- Sujet n° 1 : « le fil rouge », script VALIDÉ par Pierre le 21/12 → `scripts/brouillons/fil-rouge.md` (branche `mixamo`).
  Suite : décor des deux falaises + fil animé, images fixes à montrer à Pierre AVANT tout rendu complet, puis JSON.
- Analyse concurrence du 21/12 (vidéos qui marchent chez les concurrents) :
  - plan 1 = plan LARGE du monde + « Dans cette ville… » en GROS sous-titres (remplace, pour ce format, l'accroche
    « moment le plus fou » et l'interdiction d'ouvrir sur « Dans… » des décisions du 03-05/12) ;
  - durée : jusqu'à 2 min 20 (la cible ~75 s ne s'applique plus à ce format) ;
  - musique intégrée au rendu : OK (TikTok seulement ; YouTube abandonné, donc pas de contrainte Content ID).
  - Remarque de Pierre : les deux vidéos qui ont marché ont des histoires PLUS COMPLEXES que les nôtres, avec assez
    d'événements pour tenir deux minutes. → Écrire des scripts avec une vraie progression : plusieurs péripéties qui
    s'enchaînent et montent en intensité (chaque 15-20 s, un nouvel événement qui relance), retournement, chute
    qui découle de la règle. Une règle + une seule conséquence ne suffit plus.
- vidIQ est connecté (outil d'analyse de la concurrence et des tendances).
- vidIQ consomme des crédits à chaque recherche : demander l'accord de Pierre avant. TikTok via Chrome = gratuit (transcriptions
  dans `__UNIVERSAL_DATA_FOR_REHYDRATION__` → `video.subtitleInfos`).
- **Analyse détaillée** : `scripts/brouillons/analyse-concurrents.md` (À LIRE avant d'écrire un script : danger dans les 5 premières
  secondes, indice, compte à rebours, preuve visuelle, dernière phrase qui agrandit le monde).
  Brouillon en réserve : `vers-le-ciel.md`. Outils et décors à venir : `outils-et-decors.md`.
- **Décor « falaises » / « falaises-soir » / « falaises-nuit »** (VALIDÉ par Pierre le 21/12 ; la version soir est ajoutée après, à confirmer) : `blender/decors_falaises.py` (réglages dans l'en-tête :
  `reglagesDecor` du plan). Fils : `blender/fils.py`, champ `fils` du plan (chemin, tension, coups, tremble, porte ; voir l'en-tête).
  Caméra libre : champ `camera` {de, vers, fov} (deux positions = mouvement). Bracelet ajouté tout seul au poignet relié.
  Gestes calculés ajoutés : `tire`, `grimpe`, `grimpe-coucou`, `agrippe`, `main-poche`, `assis-bord`, `regarde-poignet`, `regarde-bas`.
  Fil qui pend : passer à BORD - 1,35 au moins, sinon il entre dans la roche (`descente()` dans l'exemple).
  Exemples : `python blender/controle/falaises/faire_controle.py` puis `plan.py` ; planche : `blender/controle/falaises/planche.jpg`.
  Ces champs n'existent PAS dans le moteur Remotion de secours : le fil rouge se rend uniquement en Blender.
- **Temps** : 74-110 s/image à 8 éch. (2 cœurs) → ~6 h estimées pour 2 min 19, trop près de la limite de 350 min par machine.
  Prévoir 4 éch. (41-45 s/image, identique à l'œil) → ~3 h estimées. Ajouter « falaises » à `couts.json` avant production.
- **Fil rouge** : `python blender/ecrire_fil_rouge.py` écrit `scripts/fil-rouge.json` (46 plans ; NE PAS modifier le JSON à la main).
  Phrases du brouillard ajoutées avec l'accord de Pierre (21/12). Production lancée le 21/12 depuis la branche `mixamo`
  (push de `scripts/a-rendre.txt` : le workflow accepte main, blender et mixamo) → `rendu/fil-rouge`.
  Champs de script ajoutés : `sousTitres: "groupes"` (2-4 mots au tiers bas), `echantillons`, `ambiances` (boucles vent/nuit),
  `texteChute` ; fils : `part`, `pousse`, `apparait` ; perso : `rotationFixe`. Sons fabriqués : `scripts/sons_synthese.py`.
  Vidéo SANS musique (aucune musique utilisable dans le dépôt).
- **Vidéos de plus de 100 Mo** (fil rouge = 131 Mo) : GitHub refuse le fichier, la branche `rendu/<histoire>` contient alors
  `<histoire>.mp4.part00`, `.part01`… → `cat <histoire>.mp4.part* > <histoire>.mp4`. Run fini sans branche : `scripts/a-recuperer.txt`
  (histoire, run) + push → `recuperer.yml`, sans recalcul.
- **Visages figés (corrigé le 21/12)** : avec les données persistantes, Cycles gardait le visage de la 1re image de chaque plan
  (ni clignement, ni bouche, ni `reaction`). Correction : `image_visage.update_tag()` dans `personnage.py`. Le même code servait aux
  vidéos Blender précédentes, sans doute touchées aussi. À CONTRÔLER sur chaque rendu : bouche ouverte quand on parle, réactions visibles.
- Refaire toute l'image en gardant la voix : `scripts/a-refaire.txt` (histoire, run) + push → `refaire-image.yml` (~3 h 20).
- **Musique (21/12)** : Pixabay (licence gratuite, usage commercial sur les réseaux OK ; NE PAS mettre les MP3 dans le dépôt public,
  la licence interdit de les redistribuer seuls). Récupération via Chrome → Téléchargements de Pierre → device_stage_files.
  Mixage après rendu, sans recalcul : ffmpeg, musique à 0,32, sidechaincompress sur la voix, fondu de 4 s à la fin.
  Fil rouge : « Mysterious Fairytale Journey » (Pixabay 563853). Jamais de convertisseur YouTube MP3 (droits + son coupé par TikTok).
- **Publier sur TikTok (rodé le 22/12)** : Chrome « Browser 2 » (ed596c50…) = compte @histoires__absurdes. `finaliser.py` → SendUserFile → `device_commit_files`
  vers Téléchargements → Pierre choisit la vidéo dans la page Importer (envoi par Claude limité à 3,8 Mo) → Claude met description, hashtags
  (Entrée après chacun), couverture (file_upload), heure, puis « Programmer ». La « vérification de contenu » peut planter : facultative.
  Fil rouge PROGRAMMÉ le 22/12 à 18 h 30 (son -14 LUFS). Option « Contenu généré par IA » laissée désactivée, à trancher par Pierre.
- **Prochaine vidéo : `horloge.md`** (script choisi et validé par Pierre le 21/12).
- **Décor « horloge »** (fait le 22/12, images montrées à Pierre, aucune correction demandée) : `blender/decors_horloge.py`, réglages dans l'en-tête. `repere` =
  aiguille qui reste immobile à y = 0, pointée vers -z (personnages et caméra se placent dessus, le reste tourne autour).
  Aiguilles empilées comme une vraie montre : petite en bas, trotteuse en haut → on saute vers le BAS, par des escaliers suspendus.
  Le moyeu doré est le bouton du réveil. Chaînes visibles seulement à partir du plan 18 (`chaines: false` avant).
  Accessoires ajoutés : `casque`, `cartable`, `echarpe-vent-#couleur` ; objets : `table-the`, `soupe`.
  Exemples : `blender/controle/horloge/faire_controle.py` puis `plan.py` ; planche : `blender/controle/horloge/planche.jpg`.
  Temps mesurés : 43-84 s/image à 8 éch. (2 cœurs). Ajouter « horloge » à `couts.json` avant production.
- **Horloge, réglé le 22/12** (Pierre laisse Claude trancher la cohérence) : petite aiguille = « un tour en cent ans », Mamie muette.
  Suite : écrire tous les plans (`blender/ecrire_horloge.py` → `scripts/horloge.json`, sur le modèle de `ecrire_fil_rouge.py`),
  contrôler des images fixes ET le mouvement des aiguilles (pas encore vu en vidéo), puis production.
- **Horloge : production lancée le 22/12** depuis `mixamo` (51 plans, `python blender/ecrire_horloge.py` ; NE PAS modifier le JSON à la main)
  → `rendu/horloge`. Images fixes de tous les plans et mouvement contrôlés (planche : `blender/controle/horloge/planche-plans.jpg`).
  Champs ajoutés : perso `sur` (porté par une aiguille) + `saut` (il saute sur une autre) ; objet `porteur` (se pose sur une tête) ; réglages
  animés {de, a, u, mode}, `croise`, `chaines: {lache}`, `goupille`, `bache: {tombe}`, `ombre`, `lampe`. Sons : tic-tac, sonnerie, grogne, bong.
- **Horloge rendue le 22/12** (2 min 09, `rendu/horloge`), retouche des plans 21, 33 et 51, puis `finaliser.py --couper` (fins de plans 21 et 33).
  Livrée à Pierre le 22/12 au matin (2 min 05, -14 LUFS), À VALIDER. Refaire la version finale : `finaliser.py <dossier de rendu/horloge> horloge <sortie>
  --couper 52.2:54.3,84.5:86.5 [--musique m.mp3]`. Musique à ajouter (Chrome de Pierre). Forcer la retouche d'un plan inchangé : ajouter `"refaire": 1` au plan.
- **Bouche ouverte (corrigé le 22/12)** : avec `terrifie`, `choque`, `rire`, `surpris`, la bouche restait grande ouverte sans suivre les mots
  (`visage.py`, `plan.py`). Silences et mots inventés de Chatterbox en fin de réplique : coupés dans `voix_qwen.py` (à confirmer au prochain rendu).
- **Outils ajoutés le 22/12** : `python blender/verifier_plans.py scripts/<h>.json` AVANT toute production (hors cadre, bouche, sons, voix) ;
  `scripts/finaliser.py` APRÈS tout rendu (son : nos vidéos sortaient à -21 LUFS, trop bas ; visé -14 ; musique, couverture, coupe) ;
  `retouche.yml` marche sans `gh` (`scripts/a-retoucher.txt`) et avec les vidéos de plus de 100 Mo (testé, ~50 min pour 3 plans) ; la voix coupe
  seule les mots inventés. Options À VALIDER par Pierre, inactives : `flou` d'un plan (0.12, arrière-plan flou, sans coût) et `motActif` du
  script (mot dit en jaune). Aperçus : `blender/controle/ameliorations/`.
- **Bibliothèque téléchargée le 22/12** (accord de Pierre) :
  - *Objets 3D Kenney (CC0, dans le dépôt)* : 822 objets, `{"type": "kit:food/burger", "taille": 3}` dans `objets` d'un plan ; packs food, train,
    furniture, nature, car ; liste : `python blender/kits.py [mot]` ; essai : `blender/controle/kits/planche.jpg`. Utiles pour les villes « frigo » et « train ».
  - *Bruitages Kenney (CC0, `public/sons`)* : pas-beton/bois/herbe/neige, porte-ouvre/ferme, choc-metal/bois/sourd, verre, cloche, pieces, page, tissu, coup, pierre, clic, bip, erreur, question.
  - *Bruitages Pixabay (PAS dans le dépôt : licence ; Téléchargements de Pierre, à reprendre par device_stage_files)* : foule (choquée, joie, panique, rire), chaînes,
    cœur, boum, tonnerre, porte, disque rayé, sifflet, trombone raté, étincelles, suspense, ville + oiseaux. Ajoutés APRÈS rendu :
    `finaliser.py --bruitages scripts/bruitages-reels/<h>.json --sons <dossier>` (secondes AVANT coupe ; début des plans = détection de coupes ffmpeg).
  - *Musiques Pixabay SANS dépôt Content ID (Téléchargements de Pierre)* : whimsical-cartoon-adventure 608929 (horloge), magic-forest 473582 (féerique),
    darkly-playful 475352 (étrange), cinematic-tension 620587, comedy 625697, sad-piano 575883, cinematic-epic 576562, crime-music-box 178199 (inquiétant).
    TOUJOURS vérifier sur la page l'absence de « Content ID Registered » (44 sur 49 l'avaient) : risque de réclamation. Celle du fil rouge est OK.
  - Chrome : seuls de vrais clics téléchargent (un clic par script est bloqué).
  - Écarté : ciels Poly Haven (photos, jurent avec les blocs), Sonniss (7 Go, trop lourd). Aucun plugin nécessaire.
  - *Gestes Mixamo ajoutés le 22/12* (planche : `blender/controle/mixamo/planche-gestes-22-12.jpg`) : `montre` (doigt tendu, tenu), `trebuche` (recule et tombe assis,
    recule d'environ 3,7 unités), `se-releve` (à enchaîner après), `regarde-derriere`, `pleure`, `pousse`, `tire-corde`, `suspendu`, `echelle` (ces deux-là en l'air :
    régler la hauteur du perso ; la scène gère la montée). Pas encore vus dans une vraie vidéo. Réglages de conversion : `raccord`, `lacet_fixe` (mixamo.py).
  - Horloge VALIDÉE par Pierre le 22/12. Version à publier : `horloge-TIKTOK-v2.mp4` + `horloge-couverture.jpg` (Téléchargements de Pierre), étalonnée, musique à 18 dB sous la voix.
    PROGRAMMÉE le 23/12 à 18 h 30, étiquette « Contenu généré par IA » activée (choix de Pierre). Vérification TikTok plantée au bout de ~15 min, comme le fil rouge :
    ne plus l'attendre ; tant qu'elle tourne, « Programmer » ouvre une fenêtre « Publier maintenant » (non testée : la désactiver plutôt).
    SUITE : comparer les stats des deux vidéos « monde visible » (fil rouge, horloge), puis script suivant.
- **VIDÉO DE NOËL « la hotte » (EN COURS, sortie le jeudi 24/12 vers midi, repli le 25 vers 11 h)** : script VALIDÉ par Pierre le 22/12 → `scripts/brouillons/hotte.md`
  (le sapin a été abandonné : déjà fait par 7 comptes ; TOUJOURS chercher le monde sur TikTok AVANT de proposer un script).
  Décors faits le 22/12, images envoyées à Pierre, À VALIDER : `blender/decors_hotte.py` (réglages dans l'en-tête) = `hotte` (sac, maisons-cadeaux, main gantée) et
  `salon-noel` (dehors). Essais : `blender/controle/hotte/faire_controle.py` puis `plan.py` ; planche : `blender/controle/hotte/planche.jpg`.
  Main REFAITE DEUX FOIS le 22/12 (Pierre : « pas belle », puis « main de monstre ») : vraie main humaine MakeHuman (CC0, `blender/modeles/main.npz`, extraite par
  `extraire_main.py`, poses par `poser_main.py`), gantée et lissée par `_forme_gant`, À VALIDER. Réglages : `ouverte` 0 (pince) à 1, `haut`, `tourne` (-50 en pince, -62 à -80 ouverte), `bras` (laisser droit).
  Leçon : ne jamais sculpter une main ou un corps réaliste à la formule → partir d'un modèle CC0. Héros accroché au doigt : [7.4, 4.3, 0.4] (voir faire_controle.py).
  Accroché au gant : `"sur": "main"` + anim `suspendu`. Nouvel accessoire : `bonnet-#couleur`. Personnage à créer : `lea` (dort, `assis` + `endormi`), voir faire_controle.py.
  Temps : 60-120 s/image à 8 éch. (2 cœurs) → produire à 4 éch.
  Décors et main v3 VALIDÉS par Pierre le 22/12. **Production lancée le 22/12 au soir** depuis `mixamo` (55 plans, `python blender/ecrire_hotte.py` ; NE PAS modifier
  le JSON à la main) → `rendu/hotte`. Images de tous les plans et mouvement de la main contrôlés (planche : `blender/controle/hotte/planche-plans.jpg`).
  Texte corrigé pour la règle « une maison par arrêt » : « Trois arrêts d'un coup » (au lieu de « Trois d'un coup »). Étiquette finale : « TOI », écrite au feutre.
  Réglages ajoutés : `etiquette`, `ecrit`, `stylo`, `perron`, `autres`, `guirlandes`, `lampe_bas` ; salon-noel : `bouge` ; objet `"sur": "main"`. Sons : grelots, stylo.
  **Rendue et finie le 23/12 à 4 h** (2 min 09, -14 LUFS, retouche des plans 18, 19, 21, 32, 35) : `hotte-TIKTOK.mp4` + `hotte-couverture.jpg`, envoyés à Pierre, À VALIDER.
  Refaire : `finaliser.py <dossier de rendu/hotte> hotte <sortie> --etalonner --musique <magic-forest> --bruitages scripts/bruitages-reels/hotte.json --sons <dossier>
  --titre "LA HOTTE DU\\nPÈRE NOËL" --fond <image 40 du plan 26> --y 470`. Temps : 4 h (un morceau du salon-noel a pris 4 h : passer salon-noel de 0,9 à 1,6 dans `couts.json`, fait).
  Leçon : pas de visage ni d'étiquette entre 64 et 74 % de la hauteur (sous-titres) ni entre 17 et 28 % (texteEcran).
  **VALIDÉE par Pierre le 23/12 (« vraiment très très bien »), PROGRAMMÉE le 24/12 à 12 h**, étiquette IA activée. Vérification de contenu en erreur au bout d'une minute : sans effet.
  Vues relevées le 23/12 à 14 h : fil rouge 243 en 19 h ; les vidéos précédentes visibles plafonnent aussi à 206-246 → comparer la rétention (fil rouge, horloge, hotte) AVANT d'écrire le script suivant.
- **« La maison de ta mère » (PUBLIÉE le 25/12 sur @histoires__absurdes)** : script VALIDÉ par Pierre le 24/12 → `scripts/brouillons/maison-de-ta-mere.md` (émouvant, sans gags).
  Décor VALIDÉ par Pierre le 24/12 : `blender/decors_ocean.py` (réglages dans l'en-tête) = `ocean-matin`, `ocean-soir`, `ocean-nuit`.
  Mer animée, nappe de brume (`nappe` dans `geo.regler_brouillard`), quai, maisons-îles qui flottent, maison du héros et maison de la mère CREUSES (on filme dedans).
  Mur : 1 055 traits exacts (211 paquets de 5), le dernier à hauteur de main. Barque et rames calculées sur les mains (geste `rame`, `"sur": "barque"`).
  Ajouts : gestes `rame`, `touche-mur`, `assis-blesse` ; accessoire `bandages` ; objets `longue-vue`, `telephone-fixe`. Personnage `mere` / `mere-blessee` : voir faire_controle.py.
  Essais : `blender/controle/ocean/faire_controle.py` puis `plan.py` ; planche : `blender/controle/ocean/planche.jpg` (14 plans).
  Leçons : la nuit, ne pas utiliser `peur` de face près d'une lampe (pupilles trop petites, yeux blancs) → `gene` ; aucune caméra dans les maisons du quai (z de 8,7 à 17,7).
  Temps mesurés : 67-208 s/image à 8 éch. (2 cœurs), moyenne ~110 (intérieurs les plus lents) → produire à 4 éch. ; coûts provisoires dans `couts.json`.
  **Plan 1 retravaillé le 24/12** (Pierre : « c'est important »), À VALIDER : enfant de dos au bord du quai (PAS le héros, il n'arrive qu'à la phrase 7), sa mère salue et s'éloigne,
  amarre, écume (`sillage`), maisons en file. Réglages exacts dans faire_controle.py : les reprendre TELS QUELS. Sous-titres sur l'eau (~67 % de la hauteur), aucun visage dessous.
  Mère du héros : garder son petit sourire (`neutre`) au plan 34 : Pierre veut montrer qu'elles ne nous en veulent pas → jamais d'air de reproche chez les mères.
  Penser au `sillage` pour toute maison qui s'éloigne ou revient (derrière elle quand elle recule). Plan 38 : éclaircir la chambre (« la lumière entre »), encore sombre.
  **Décor et plan 1 VALIDÉS par Pierre le 24/12. Production lancée le 24/12 après-midi** depuis `mixamo` (42 plans, `python blender/ecrire_maison_mere.py` ; NE PAS modifier
  le JSON à la main) → `rendu/maison-de-ta-mere`. Images de tous les plans contrôlées (planches : `blender/controle/ocean/planche-plans-*.jpg`), envoyées à Pierre avec le lancement.
  Ajouts : geste `au-telephone` (combiné à l'oreille), objets `combine` et `telephone-decroche` ; sons `vagues`, `rame`, `tonalite`, `craie`. Mères qui rament : `neutre`/`content`, plus `determine` (air fâché).
  Leçon : `arbres: False` dès que la caméra est sur le quai à z > 6 hors de la maison du héros.
  SUITE : contrôler `rapport-voix.json` (répliques < 0,85) et les planches du rendu, puis `finaliser.py --etalonner --musique <sad-piano 575883>`
  (`--garder-sombre` pour la fin du plan 11), couverture « 1 095 MÈTRES », validation de Pierre, publication.
  **Rendue le 24/12 (run 51590633631), contrôlée le 25/12** : voix toutes compréhensibles (« Elles ramaient toutes », score 0, était correcte). Pierre : « le reste est très bien » ;
  retouche des plans 19 (héros en `gene`, il souriait en coin) et 38 (seulement les lampes au loin, les mères gâchaient la révélation du plan 40) lancée le 25/12 à 1 h.
  Finition : `finaliser.py <dossier de rendu/maison-de-ta-mere> maison-de-ta-mere <sortie> --etalonner --garder-sombre 33.8 --musique <sad-piano 575883>`. Couverture envoyée à Pierre.
  Leçon : `determine` = petit sourire en coin, à éviter dans une scène grave. Retouche finie, vidéo VALIDÉE par Pierre le 25/12 (« elle est très bien ») ; `maison-de-ta-mere-TIKTOK.mp4` + couverture dans ses Téléchargements.
  **PROGRAMMÉE le 25/12 à 21 h** (étiquette IA activée, vérification de contenu réussie). Compte contrôlé le 25/12 : aucune infraction dans les notifications système ; l'outil « Vérification du compte » n'a pas été trouvé sur le site.
  **Stats relevées le 26/12, après 22 h en ligne** : 233 vues ; 35,9 s en moyenne ; encore présents : 78 % à 1 s, 59 % à 3 s, 41 % à 10 s, 32 % à 30 s, 2,6 % en entier ; 0 commentaire.
  → Meilleur score à 30 s de tous nos relevés, mais même plafond (~240 vues) sur @histoires__absurdes, et presque personne n'arrive à la fin.
- **NOUVEAU COMPTE TikTok @ville.impossible.fr (créé par Pierre le 26/12)** : Chrome « Browser 2 » (ed596c50…). Réservé aux vidéos INÉDITES : ne jamais y republier
  une vidéo de @histoires__absurdes. Bilan après 5-6 vidéos, pas avant. Browser 2 a aussi servi à l'ancien compte : vérifier le compte actif avant chaque publication.
  AVANT la 1re publication : vérifier le nom et la bio du compte, ajouter une photo de profil.
- **VIDÉO SUIVANTE « une dispute bloque le soleil » (EN COURS, 1re vidéo du nouveau compte)** : sujet VALIDÉ par Pierre le 26/12 : jour depuis onze jours, le maire réconcilie tout le monde
  de force, les derniers fâchés sont le héros et Sarah, dilemme du pardon au milieu. Script VALIDÉ par Pierre le 26/12, tel quel (47 phrases, ~2 min 15, sans coupe) → `scripts/brouillons/soleil-bloque.md`.
  Décor fait le 26/12, 16 images envoyées à Pierre, À VALIDER : `blender/decors_soleil.py` (réglages dans l'en-tête) = `soleil` (place, ville en pente, mer, soleil géant),
  `soleil-enface` (la ville de l'autre côté de la Terre, plans 46-47) et `cave`. Essais : `blender/controle/soleil/faire_controle.py` puis `plan.py` ; planche : `blender/controle/soleil/planche.jpg`.
  `haut` règle tout d'un coup : 1 = soleil bloqué, 0 = nuit étoilée (disque, ciel, ombres, lampes suivent) ; plan 43 : 1 → 0,9 (l'ombre de l'horloge dépasse la craie, calculé, pas truqué).
  `foules` : figurants en pyjama ou non, debout ou endormis. Ajouts : tenue `typeHaut: "pyjama"`, `bronzage: "#couleur"` (moitié du corps), accessoire `bonnet-nuit-#couleur` ;
  gestes `donne-main-D` / `donne-main-G` (deux personnages à ~4,2 l'un de l'autre), `ebloui`, `craie`, `grignote`, `transat` (pas encore vu en image) ;
  objets `biscotte`, `paquet-biscottes`, `liste`, `baton-craie`, `haie`, `transat`, `chat`, `lanterne`. Plans 6 et 16 : décors existants `classe` et `boulangerie`.
  Leçon : une caméra tournée vers la mairie (+z) inverse gauche et droite ; l'ombre de l'horloge traverse la place de (-5, -17) à (1, 7), ne pas y mettre un visage.
  Temps mesurés : 31-79 s/image à 8 éch. (2 cœurs), moyenne ~58 → produire à 4 éch. Mouvement (soleil, ombre, foule) PAS encore vu en vidéo : à contrôler avant production.
  SUITE : validation du décor par Pierre, puis `blender/ecrire_soleil.py` → `scripts/soleil-bloque.json` (47 phrases), contrôle des images et du mouvement, production.
  **Décor et plan 1 VALIDÉS par Pierre le 26/12 au soir, cave gardée telle quelle.** Tous les plans écrits : `python blender/ecrire_soleil.py` → `scripts/soleil-bloque.json` (47 plans, textes
  identiques au script validé ; NE PAS modifier le JSON à la main). Plans 5, 11, 21 et 47 recadrés (11 = recul de caméra, les couples entrent deux par deux ; 21 = par-dessus l'épaule du héros,
  foule de face). Images des 47 plans et mouvement (soleil, ombre, foule, marche) contrôlés en petite taille ; planches `blender/controle/soleil/planche-plans-1.jpg` et `-2.jpg`, À VALIDER par Pierre.
  Ajouts : gestes `marche-main-D/G` (marcher main dans la main), `frissonne` (trembler debout ; `tremble` Mixamo se plie et sort du cadre) ; décor `classe` : `eleves: False`, `batons: 11` ;
  décor `soleil` : `sans_arbre` ; `verifier_plans.py` reconnaît les gestes écrits `anim in (…)`.
  Leçon : deux personnages côte à côte face à la mairie = caméra à 15-17 m (fov 48-52), sinon les épaules sont coupées.
  SUITE : validation de la planche, puis production = mettre `histoire=soleil-bloque` dans `scripts/a-rendre.txt` + push sur `mixamo` (4 éch.).
  **Planche VALIDÉE par Pierre le 26/12, production lancée le 26/12 vers 22 h** → `voix/soleil-bloque` puis `rendu/soleil-bloque`.
  Voix contrôlées AVANT l'image : « Deux cents disputes » s'entendait « deux cent dix putes » → « Deux cents réconciliations » (choix de Pierre) ; plan 23, mot inventé en fin de réplique.
  1er rendu arrêté, relancé le 26/12 vers minuit avec `relire=12,23` dans `a-rendre.txt` (NOUVEAU : relit seulement ces plans, reprend les autres voix de `voix/<histoire>`).
  Leçon : lancer d'abord `etape=voix`, lire `rapport-voix.json`, puis `etape=complet` + `relire=…`.
  **RENDUE ET FINIE le 27/12 à 4 h** (run 52020597171, 2 min 12, -14 LUFS), VALIDÉE par Pierre le 27/12 ; EN RÉSERVE, ne pas publier sans son accord. Retouche des plans 28 (l'ombre d'un figurant dépassait
  la craie alors que « rien n'a bougé ») et 36 (`reflechit` fait basculer le personnage en arrière → `idle`). Finition : `finaliser.py <dossier> soleil-bloque <sortie> --etalonner
  --garder-sombre 79.5,81.5,83,86,88.5,120,123 --musique <mix>` ; mix = comédie 625697 jusqu'à 80,3 s (porte de la cave), puis sad-piano 575883 à partir de 81,2 s. Couverture « 11 JOURS / SANS NUIT » (plan 2, image 40, --y 430).
  Leçon : quand une ombre sert de preuve, vérifier qu'aucune AUTRE ombre ne passe dessus.
  Piste « une porte ne s'ouvre que si quelqu'un t'attend » ÉCARTÉE le 26/12 : déjà prise en anglais (30 200 j'aime).
- **SÉRIE « Le numéro 2 », ÉPISODE 1 (EN COURS)** : bible et script VALIDÉS par Pierre le 27/12 → `scripts/brouillons/serie-numero-2.md`.
  Voix de la mère : 3 propositions faites le 27/12 (branche `voix-casting-mere` ; 1 = chaude et fatiguée 186 Hz, 2 = réservée 203 Hz, 3 = douce et fragile 223 Hz), envoyées à Pierre → **voix 2 FIXÉE** (`voix/personnages/mere.wav`). Plan 36 : essayer `emotion` (Chatterbox).
  Casting : le workflow se lance par push sur `mixamo` ; régler `CIBLES` et `SORTIE` (une branche par casting, la publication écrase la branche).
  Décor fait le 27/12, 10 images envoyées à Pierre, GARDÉ TEL QUEL : `blender/decors_mur.py` (réglages dans l'en-tête) = `mur` (jour) et `mur-soir` (heure bleue) ; **plan 1 AU SOIR**.
  Pierre, 27/12, en réponse aux trois choix (voix, soir ou jour, décor) : « fais toujours ce que tu considères être les meilleurs choix » → trancher soi-même les choix artistiques et le dire en une ligne ;
  lui montrer quand même la planche des plans avant le rendu et la vidéo finie, et ne JAMAIS publier sans son accord.
  Essais : `blender/controle/numero2/faire_controle.py` puis `plan.py` ; planche : `blender/controle/numero2/planche.jpg`. Personnages (factrice, prof, fleuriste, mère) : même fichier.
  Numéros : `blender/numeros.py`, tenue `"numero": 2` ; `"allume": 0 à 1` ou {de, a, u} sur le personnage du plan = il s'embrase (étreinte). Gestes `calin-D` / `calin-G` (côte à côte, ~2,4, tournés de 20°).
  Ajouts : accessoires `tablier-#couleur`, `casquette-#couleur` ; objet `affiche-cherche` (geste `tend`) ; réglages `affiches`, `foules` (`numeros` = du 1er rang au fond).
  Choix : la mère porte un 3 (un 1 à côté du trou ferait croire que c'est elle) ; jamais de haut blanc ou jaune (chiffre illisible) ; `bras-croises` cache le numéro.
  Leçon : poitrines au-dessus de 63 % de la hauteur, sinon les sous-titres couvrent les numéros.
  Temps mesurés : 133-168 s/image à 8 éch. (2 cœurs), 2 à 3 fois « soleil » → produire à 4 éch. et ALLÉGER avant production (225 cadres, chiffres transparents). Mouvement et embrasement PAS encore vus en vidéo.
  **Tous les plans écrits le 27/12 au soir** : `python blender/ecrire_numero2_ep1.py` → `scripts/numero2-ep1.json` (47 plans, textes identiques au script validé ; NE PAS modifier le JSON à la main).
  Planches `blender/controle/numero2/planche-plans-1.jpg` et `-2.jpg` envoyées à Pierre, À VALIDER avant toute production.
  Lumière : monde au soir (1, 2, 7-9), histoire de jour (10-34), soir (35-38), nuit (39-47).
  Décor allégé, même image : `use_light_tree` coupé pour « mur » (`arbre_lumieres = False`, 2 fois plus rapide à petite taille ET plus proche de la référence à 64 éch.) + cadres à arrondis simples (`Briques.seg = 1`).
  Mesuré à 1080p, 4 éch., 2 cœurs : 72 → 46-53 s/image (dont ~15 s de débruitage). `couts.json` : mur 3,2 → 1,35 (estimé).
  `blender/decors_numero2.py` (réglages dans l'en-tête) : décors `bureau-maire`, `porte-ville` (`grille`), `portes` (`claque`), `enquete` (`epingles`) ;
  objets `veste`, `veste-mot`, `paquet`, `mot`, `plateau-frites`, `plateau-haricots`, `album-1/2/3`, `valise(-main)`, `calendrier`, `affiche-dechiree`, `affiche-morceaux`, `cornet`, `seuil`, `grande-table`.
  Réglages de tout décor : `numeros: True` (figurants numérotés), `humeur_foule`, `appoint` (lampes) ; mur : `affiches: "arrachees"`, foule `tourne` ; cantine `service` ; chambre `affiches`, `veilleuse`.
  Champs de plan : `halo` (0,12 la nuit, sinon les numéros brûlent), `noir` (fondu au noir), `texteEcranA` (moment du texteEcran). Tenue `typeHaut: "vieux-pull"`. Police manuscrite : Patrick Hand (OFL).
  Mouvement contrôlé en petite taille : numéros qui s'allument (8), foule qui se tourne (7), Kevin qui recule (17), herse (23), Sarah qui sort (26), portes (31), photos (32). La fin du plan 47 (noir + « J-9 ») n'a PAS été vue avec Remotion.
  Écriture du mot = Patrick Hand : la garder pour l'épisode 2 (comparaison des écritures).
  À RÉGLER avant l'épisode 9 : la règle dit que le numéro brille À TRAVERS les habits, donc le manteau du maire ne peut pas cacher son 2. En attendant, ne jamais montrer le maire (plan 6 : fauteuil vide).
  SUITE : validation de la planche, puis `histoire=numero2-ep1`, `etape=voix` dans `scripts/a-rendre.txt` (push sur `mixamo`), lire `rapport-voix.json` (plan 32 : caler `epingles` sur les noms ; plan 36 : émotion), puis `etape=complet`.
  **Planches VALIDÉES par Pierre le 27/12 au soir.** Voix faites et contrôlées AVANT l'image : plans 5, 9, 26, 47 relus (26 : « Sarah » s'entendait « Ça va ? » ; 9 : 99 Hz au lieu de 180, on aurait dit un autre
  personnage). Plan 32 calé sur les noms (`NOMS` dans `ecrire_numero2_ep1.py`). NOUVEAU : `voix_qwen.py` choisit la prise selon le texte ET la hauteur ; avec `relire=`, 6 prises et plus exigeant ;
  `relire=0` dans `a-rendre.txt` = garder toutes les voix telles quelles et ne faire que l'image.
  **RENDUE ET FINIE le 27/12 à 23 h 40** (run 52154608722 = 3 h 14 ; retouche 33 min ; 2 min 09, -14 LUFS), envoyée à Pierre, **À VALIDER ; NE PAS publier sans son accord**.
  Retouche des plans 37, 38, 45, 46 : le guillemet fermant s'affichait tout seul (« pas. » puis « » ») → corrigé dans `Overlays.tsx` (collé au mot d'avant), valable pour toutes les vidéos. Fin du plan 47 (noir + « J-9 ») vue : OK.
  Finition : `finaliser.py <dossier de rendu/numero2-ep1> numero2-ep1 <sortie> --etalonner --garder-sombre 128.5 --musique <mix>` ; mix = darkly-playful 475352 jusqu'à 94,6 s (fondu 1,4 s ; la mère arrache
  les affiches), puis crime-music-box 178199 (+1,5 dB). Couverture « FILS UNIQUE ? / PARTIE 1 » (image à 29,1 s, --y 1455 ; pas de « É » en 2e ligne, l'accent mord sur la 1re).
  **VALIDÉE par Pierre le 28/12, PROGRAMMÉE sur @ville.impossible.fr le vendredi 01/01/2027 à 18 h 30** (couverture, étiquette IA activée ; vérification de contenu TikTok en erreur, comme d'habitude).
  Description : « Je suis fils unique… et j'ai le numéro 2. C'est qui, à ton avis ? 👇 PARTIE 1 » + #histoire #fratrie #filsunique #storytime #villeimpossible (ce dernier non proposé par TikTok, resté en texte simple).
  Compte : nom et bio gardés, photo de profil = visage du héros devant le mur (image à 29,1 s, carré de 690 px à x 165, y 190).
  À FAIRE à la sortie : épingler « Kevin, la factrice, le prof, la fleuriste ou Hugo ? Et toi, t'es quel numéro ? ».
  **PUBLIÉE le 01/01 à 18 h 30, toujours 0 VUE à 22 h 30.** Contrôlé : publique, compte public, lisible sans compte, ni « en cours d'examen » ni retrait dans les données de la page, aucune infraction dans les notifications du site.
  Cause inconnue (probable : examen ou compte neuf). Commentaire PAS encore épinglé. À revérifier le 02/01 vers 17 h ; si encore 0, PROPOSER à Pierre de repousser les épisodes 2 et 3 (ne rien déplacer sans son accord).
- **« Le numéro 2 », ÉPISODES 2 ET 3** : scripts VALIDÉS par Pierre le 29/12 → `scripts/brouillons/serie-numero-2.md`. Sorties visées : samedi 02/01 puis dimanche 03/01, 18 h 30.
  Aucune voix nouvelle (le prof est cité par le narrateur). « maire » et « mère » se prononcent pareil : ne jamais mélanger les deux dans une phrase.
  Méthode : épisode 2 d'abord = `blender/ecrire_numero2_ep2.py` (modèle : `ecrire_numero2_ep1.py`), objets à fabriquer (liste sous le script), planche des plans à montrer à Pierre AVANT le rendu,
  puis `etape=voix`, contrôle, `etape=complet`. Ensuite l'épisode 3, même méthode.
  **Épisode 2 : objets et 44 plans faits le 29/12** : `python blender/ecrire_numero2_ep2.py` → `scripts/numero2-ep2.json` (NE PAS modifier le JSON à la main ; le script refuse tout texte différent du script validé).
  Planches `blender/controle/numero2/planche-ep2-1.jpg` et `-2.jpg` envoyées à Pierre, À VALIDER avant toute production.
  `blender/decors_numero2_ep2.py` (liste dans l'en-tête) : décor `supermarche`, mots du concours (une écriture par rang), `mot-penche`/`mot-prof` (`-m` = « m » entourés), `affiche-concours`, `table-concours`, `tas-mots`,
  `loupe`, `ballon-foot`, `papillon`, `caddie-plein`, `col-brode` ; tenue `typeHaut: "veste-tricot"` (veste portée, haut #c98a2c) ; numéros à deux chiffres (10 à 15) ; `enquete` : `barres`, `vedettes`, `vide`, `jour`.
  Réglage de tout décor : `passants` (figurants numérotés placés à la main, file, marche). Objets : `deplacement.droit`, `deplacement.puis` (rebond), `roule`, `bat`.
  Choix : le mot du prof dit « Maman, c'était pas moi. » (c'est un 1, et c'est la réponse de l'épisode) ; l'écriture du mot est un peu plus penchée qu'à l'épisode 1 (le texte dit « penchée ») ; Kevin gêné avec sa feuille blanche.
  Leçons : stade = lampe claire près de la caméra (`stade()`), sinon la pelouse verdit les visages ; `choque` = yeux blancs sans pupilles, préférer `surpris` ; feuille tenue au-dessus de la tête (`bras-leves`) = visage, numéro et texte lisibles.
  **NOUVEAU workflow « Images fixes »** (`images-fixes.yml`) : `scripts/a-planche.txt` (histoire, plans=1,5,12@0.3) + push sur `mixamo` ou `numero2-*` → branche `planche/<histoire>` en ~5 min ; montage : `scripts/planche_fixes.py`.
  Indispensable quand la session tourne sur une machine ARM (`bpy` n'y existe pas). Mouvement vérifié à plusieurs instants par plan, PAS en continu.
  SUITE : validation des planches, puis `histoire=numero2-ep2`, `etape=voix` dans `scripts/a-rendre.txt` (push sur `mixamo`), lire `rapport-voix.json`, caler `vedettes` du plan 37 sur les noms et les plans 24, 27, 32 sur la voix, puis `etape=complet`.
  **Planches VALIDÉES par Pierre le 29/12, production lancée le 29/12 vers 3 h.** Voix contrôlées AVANT l'image : plans 12 (« neufs » avalé), 15, 29, 35 (« les câlins » déformé), 38 (trop aigu), 43 relus ;
  bruit parasite à la fin du plan 29 coupé à la main dans `voix/numero2-ep2` (→ ne pas relire ce plan). Plans 23, 24, 27, 32 et 37 calés sur la voix, vérifiés en images fixes aux instants clés.
  Vérifier un calage AVANT rendu : pousser les props AVEC les mots (`voix_qwen.py assembler`) comme `scripts/<nom>.json` sur une branche `numero2-…` temporaire + `a-planche.txt` → les images fixes ont alors les vraies durées.
  **RENDUE le 29/12 à 5 h 30** (run 52426790443 = 2 h 50 ; 2 min 10), contrôlée plan par plan : aucune retouche. Envoyée à Pierre SANS MUSIQUE (son PC était éteint), **À VALIDER ; NE PAS publier sans son accord**.
  Finition : `finaliser.py <dossier de rendu/numero2-ep2> numero2-ep2 <sortie> --etalonner --musique <mix> --titre "MON FRÈRE ?\\nPARTIE 2" --image 93.9 --y 1455` (sans `--garder-sombre` : la chambre du soir gagne à être éclaircie, le noir final reste noir).
  MUSIQUE À AJOUTER (Téléchargements de Pierre) : darkly-playful 475352 jusqu'à 108,7 s (plan 38, il enfile la veste), puis crime-music-box 178199 (+1,5 dB), comme à l'épisode 1. Vérifier l'équilibre avec les silences des plans 33-34 (91,6 à 96,5 s).
  **Musique ajoutée le 29/12 (18 dB sous la voix, -14 LUFS), VALIDÉE par Pierre le 29/12** : `numero2-ep2-TIKTOK.mp4` + `numero2-ep2-couverture.jpg` dans ses Téléchargements. **PROGRAMMÉE le 29/12 sur @ville.impossible.fr : samedi 02/01/2027 à 18 h 30** (couverture, étiquette IA activée, vérification de contenu TikTok réussie).
  Description : « Il m'a laissé un mot… mais qui l'a écrit ? 👇 PARTIE 2 » + #histoire #fratrie #filsunique #storytime #villeimpossible.
  À FAIRE à la sortie : épingler « T'es un 1, un 2, un 3 ou le petit dernier ? Écris ton mot à ta maman 👇 ».
  **Épisode 3 « L'échelle » : objets et 45 plans faits le 29/12** : `python blender/ecrire_numero2_ep3.py` → `scripts/numero2-ep3.json` (NE PAS modifier le JSON à la main ; textes identiques au script validé).
  Planches `blender/controle/numero2/planche-ep3-1.jpg` et `-2.jpg` envoyées à Pierre, À VALIDER avant toute voix ou tout rendu.
  `blender/decors_numero2_ep3.py` (liste dans l'en-tête) : décor `piece-vide-nuit` (la mère, il y a seize ans) ; `acte-pouce`/`acte-main` (pouce sur « Mère »), `demi-photo`/`demi-verso`, `couffin`, `papier-secret`, `metre`, `lit-haut`,
  `polaroid-kevin`, `entree` (couloir derrière la porte `seuil`). Photo entière avec le visage du bébé, pour la suite : `blender/images/photo-bebe.png` (`photo_bebe.py`) ; NE PAS la montrer avant la révélation.
  Ajouts : mur `echelle: {"penche"}` + personnage `"sur": "echelle"` (penche avec elle) ; cantine `attables` ; enquete `decroche` ; geste `s-etale` (s'étale vers l'avant) ; expression `crispe` (yeux fermés, dents serrées).
  Choix : bébé jamais vu de face, inconnu du plan 7 en silhouette ; signature de l'engagement ≠ signature de l'acte ; plans 6 à 8 avec la mère jeune (cheveux longs), voix off de la mère au 6 (`voixDe`).
  Leçon : caméra sous le plafond (y < 8,5) dans les pièces. Mouvement vérifié à plusieurs instants, PAS en continu.
  **Planches VALIDÉES par Pierre le 29/12, voix contrôlées AVANT l'image, production lancée le 29/12 vers 14 h.** Plans 23, 38, 45 relus ; bruits parasites coupés à la main dans `voix/numero2-ep3`
  (plans 5 et 31, fin de réplique Chatterbox : texte parfait selon Whisper, mais bruit 0,5 à 1,5 s après) ; pause du 45 raccourcie → ne PAS relire ces plans.
  Leçon : Whisper ne signale pas ces bruits → regarder les silences et l'énergie en fin de réplique, surtout sur les plans `emotion`.
  Plans 15, 21, 23, 25, 26, 34, 35, 38, 42 et 45 calés sur la voix, vérifiés en images fixes aux instants clés.
  **RENDUE ET FINIE le 29/12 vers 17 h 15** (run 52523811366 = 3 h ; 2 min 15, -14 LUFS, musique 18 dB sous la voix), envoyée à Pierre.
  Retouche du plan 39 (20 min) : le sous-titre couvrait le visage de Sarah, caméra visée plus bas. Leçon : contrôler les planches AVEC la bande des sous-titres (64 à 74 % de la hauteur).
  Finition : `finaliser.py <dossier de rendu/numero2-ep3> numero2-ep3 <sortie> --etalonner --musique <mix> --titre "C'EST KEVIN ?\\nPARTIE 3" --image 80.25 --y 1455` ;
  mix = darkly-playful 475352 jusqu'à 113,9 s (plan 41, on sonne à la porte ; fondu 1,4 s), puis crime-music-box 178199 (+1,5 dB).
  **VALIDÉE par Pierre le 29/12, PROGRAMMÉE sur @ville.impossible.fr le dimanche 03/01/2027 à 18 h 30** (étiquette IA activée, vérification de contenu TikTok réussie).
  Description : « Et si mon numéro 1, c'était celui qui se moque de moi ? 👇 PARTIE 3 » + #histoire #fratrie #filsunique #storytime #villeimpossible.
  À FAIRE à la sortie : épingler « Regardez bien le papier de Kevin. 👀 ».
  SUITE : stats des trois épisodes, puis décision de continuer ou non la série.
- **SÉRIE MMORPG « Ma vie dans un jeu » (idée de Pierre du 28/12, plan validé le 29/12)** : « envoyé dans son MMORPG favori, sans pouvoir et sans argent », le public vote pour le faire évoluer très lentement.
  Recherche TikTok du 28/12 (3 recherches, chiffres = j'aime) : Roblox + magie/RPG en anglais 110 000 à 670 000 (« Everyone has to be a hero. Except me » 672 700) ; en français, réincarnation dans un MMO 14 400 au mieux ;
  histoires à choix en commentaires presque toutes très faibles (16 à 117), sauf « L'Alerte » de « Le Choix » (8 686).
  Précision de Pierre (28/12 au soir) : le héros n'est pas FAIBLE, il est INSIGNIFIANT ; il peut commencer comme PNJ.
  Concurrence PNJ (TikTok, 28/12) : @serie.animation.fr « Niveau 1, épisode 1 : Le PNJ » (2D, Léon, PNJ à l'entrée de la ville, répète une phrase, niveaux, chat niveau 87 ; 627 vues en 9 h, 17 abonnés) → NE PAS reprendre
  niveaux, points bloqués, maire qui cache, chat. En anglais, « trapped / born as an NPC » Roblox : 1 à 49 j'aime. Aucun gros succès PNJ trouvé.
  **Angle voulu par Pierre (28/12 au soir)** : un DÉVELOPPEMENT ; il essaie de se faire une place avec des métiers et des aventures, d'abord très nuls (humour), puis de plus en plus sérieux. (Angle « il gagne des mots » de Claude : écarté.)
  **Précision de Pierre (29/12)** : PAS un nouveau métier par vidéo, plutôt une nouvelle APPROCHE dans la même activité. Son exemple : il vend des composants, ça marche moyennement ; à la fin il croise une sorcière
  qui a besoin d'herbes et un forgeron qui a besoin de minerai → le CHOIX du public naît de l'histoire. Changer complètement de métier n'arrive que plus tard.
  **Règle « un PNJ inutile s'efface » VALIDÉE par Pierre le 29/12.** Personnages : PAS les mêmes à chaque épisode, ils vont et viennent comme dans une série ; seul le héros est toujours là.
  PROPOSÉ par Claude : un absent est peut-être parti… ou effacé (mystère de fond) ; au plus un nouveau personnage PARLANT par épisode (voix à créer), les autres sont cités par le narrateur.
  **Lieux (Pierre, 29/12)** : ils changent aussi et doivent être SOIGNÉS ; monde MÉDIÉVAL (ses exemples : mine, forêt, champ de bataille, château). Proposé : un grand lieu nouveau par épisode, le village comme point de retour.
  **Savoir du héros (Pierre, 29/12)** : il a joué à ce jeu, il s'y connaît donc un peu d'avance, et cela aiguille ses choix. Proposé : il connaît le jeu côté JOUEUR, pas côté PNJ → son savoir donne un indice avant
  chaque choix, juste mais incomplet, jamais la réponse ; jeu inventé, aucun nom ni élément d'un vrai MMORPG.
  **PLAN VALIDÉ par Pierre le 29/12 (« on part là-dessus »)**, propositions ci-dessous comprises : « numéro 2 » épisodes 1 à 3 du 1er au 3 janvier, production MMORPG à partir du 4, lancement vers le 11 (estimation) ;
  si le « numéro 2 » prend bien, on le continue et le MMORPG est décalé. Prochaine étape MMORPG : bible courte + scripts des épisodes 1 à 3, à montrer avant toute construction.
  **Rythme (Pierre, 29/12)** : UN ÉPISODE PAR JOUR visé à la diffusion, avec plus de temps de production avant.
  Proposé : 5 épisodes finis AVANT la 1re publication ; le vote décide de l'ORDRE (REMPLACE « seul le gagnant est produit ») : gagnant le lendemain, l'autre le surlendemain, les deux déjà rendus, avec 2-3 plans du second
  retouchés selon le vote (« tu arrives après l'autre ») ; donc un choix tous les 2 épisodes environ ; scripts et planches validés par lots.
  Détail de la règle et du vote (proposé) : règle « un PNJ inutile s'efface » (presque transparent au début, un peu plus visible quand il sert à quelqu'un) ; deux scripts courts de la suite écrits d'avance, seul le gagnant est produit
  (vote clos à 24 h, sans vote Claude choisit), le perdant garde une conséquence plus tard ; chaque épisode a sa petite réussite ou son échec avant le choix. Appui : « travail » = thème le plus partagé de l'étude du 27/12 (26,7 pour 1 000 vues).
  Lancement conseillé après l'épisode 3 du numéro 2.
  **Bible courte + scripts des épisodes 1 à 3 écrits le 29/12** → `scripts/brouillons/serie-mmorpg.md`, bible VALIDÉE par Pierre le 30/12, scripts version 2 VALIDÉS le 30/12.
  **Corrections de Pierre (30/12)** : (1) épisode 1 : on VOIT le héros jouer dans sa chambre, scène très soignée et compréhensible sans le son, puis il clique par ennui sur une option jamais vue et se retrouve dans le jeu ;
  (2) les règles des joueurs valent AUSSI pour lui : monstres hostiles, pièges dangereux, jamais de passe-droit ; son seul avantage est de les connaître (un temps d'avance).
  **Titre de la série : « Ma vie dans un jeu »** (Pierre, 31/12 ; avant : « Passant »). « Passant » reste le MOT au-dessus de la tête du héros et son métier dans les scripts : ne pas le remplacer.
  Les noms techniques gardent `passant` (`passant-ep1`, `controle/passant`, branches `voix/` et `rendu/`) : les renommer casserait les liens. Règle : servir ou perdre de la couleur chaque soir, effacé = oublié de tous sauf du héros. Épisode 1 = village, puis mine (2) et forêt (3) dans l'ordre du vote (plans [A/B] en deux versions).
  **Scripts 1 à 3 version 2 VALIDÉS par Pierre le 30/12.** Scripts 4 « Quarante épées » (champ de bataille) et 5 « Le roi » (château) écrits et VALIDÉS par Pierre le 30/12 (même fichier) ; monde PAS vérifié sur TikTok (à faire via Chrome).
  Ils se regardent dans les deux ordres, comme 2 et 3 ; métier « Livreur » ; choix final PROPOSÉ : charrette ou étal. Voix à créer plus tard : le capitaine (4), le roi (5).
  **Casting fait le 30/12** (branche `voix-casting-passant`, 3 propositions chacun) : forgeron 1 = 82 Hz, 2 = 78 Hz, 3 = 115 Hz ; sorcière 1 = 210 Hz, 2 = 183 Hz, 3 = 213 Hz. Choix de Pierre : forgeron 1, sorcière 2
  (conseil : forgeron 1, sorcière 2 ; seule la 2 est bien comprise par Whisper sur « À me souvenir »). Une fois choisies : copier dans `voix/personnages/forgeron.wav` et `sorciere.wav` + `.json`.
  **Chambre et village faits le 30/12, 23 images VALIDÉES par Pierre** : `blender/decors_village.py` = `village`, `village-champ` ; `blender/decors_joueur.py` = `chambre-joueur` (réglages dans les en-têtes).
  Plans d'essai : `blender/controle/passant/faire_controle.py` (numéros = plans du script, à reprendre tels quels), puis `images_fixes.py` ; planches : `planche-chambre.jpg`, `planche-village-1.jpg`, `-2.jpg` (montage : `planche.py`).
  Écran de la chambre = vraies images du village, même caméra que le plan 1 (raccord des plans 9 et 16) : après tout changement du village, relancer `controle/passant/images_ecran.py`.
  Ajouts : champ de personnage `couleur` (1 à 0, ou {de, a, u}) = effacement (transparent + pâle, une seule couche visible) ; `blender/mots.py` = mots au-dessus des têtes (tenue `mot`, `motJoueur` doré, `motHaut` ; plan `mot`, `motOpacite`, `tailleMots`) ;
  tenues `typeHaut: "tunique"` / `"armure"` ; accessoires `chapeau-paille`, `coiffe-#`, `capuche-#`, `casque-fer`, `heaume-#` ; gestes `clavier`, `menton`, `clic`, `aspire`, `assis-sol`, `balaie`, `forge`, `coup-de-pied` ;
  objets `balai(-sol)`, `poule`, `corbeau`, `epouvantail`, `plume`, `pomme`, `piece`, `marteau`, `hallebarde`, `epee-main`, `panneau-chemins`, `casque-pendu`, `crayon`…
  Choix : le chevalier du héros s'appelle « SirPoulet » ; au plan 9 (et non au 10) on le voit à l'écran donner un coup de pied dans le balai ; au plan 14 il est aspiré les pieds les premiers, visage vers nous.
  Le héros a le pull bleu des deux côtés de l'écran. Mots des habitants : 3 au plus par plan, sinon illisible.
  Leçon : deux blocs de même taille tournés de 90° au même endroit = taches noires (`coeur=False`). Coiffe = coiffure « aucune », sinon les cheveux traversent.
  Temps mesuré : 57-60 s/image à 1080p, 4 éch. (2 cœurs) ; coûts provisoires dans `couts.json`. Mouvement PAS encore vu (cloche, moulin, effacement, chaise, recul et plongée dans l'écran).
  `bpy` 5.3.1 s'installe désormais aussi sur machine ARM : `uv pip install --find-links /usr/local/share/bpy-wheel bpy==5.3.1` (si ce dossier existe) → images fixes en local, ~10 s en petite taille.
  **Chambre, village et scripts 4 et 5 VALIDÉS par Pierre le 30/12. Voix FIXÉES : forgeron 1, sorcière 2** (`voix/personnages/forgeron.wav`, `sorciere.wav`).
  **Épisode 1 : 44 plans écrits le 30/12** : `python blender/ecrire_passant_ep1.py` → `scripts/passant-ep1.json` (NE PAS modifier le JSON à la main ; textes identiques au script validé, ~2 min 37 estimées sans la voix).
  Planches `blender/controle/passant/planche-plans-1.jpg` et `-2.jpg` envoyées à Pierre, À VALIDER avant toute voix ou tout rendu.
  Nouveautés du moteur : champ `coupes` d'un plan = une 2e image sur la même réplique (`timeline.vues` ; plans 3, 12, 14, 16, 26, 27, 32, 42) ; personnage `bonds` [hauteur, durée, décalage] (les joueurs sautent, raides),
  `opaciteMin` (héros pâle mais lisible) ; objets `tourne`, `chute`, `visible`, `bat: 0.3`, `sautille: 0.45` ; `texteEcranTaille` (105 = une ligne) ; objets `recette`, `avis-pierre`, `avis-herbe`, `caisse-pommes` ; accessoire `chapeau-sorciere-#`.
  Choix : plan 6 = un potier perd un peu de couleur (l'ancien Passant était trop pâle pour qu'on voie la perte) ; plan 26 = SirPoulet saute devant l'ancien Passant sans répondre (indice du mystère) ; couleur du héros 0,6 → 0,45 → 0,3 → 0,5.
  Mouvement contrôlé à 12 instants sur les plans 6, 7, 8, 14, 16, 20, 25, 26, 31, 32, 36, 41 ; 2 à 3 instants sur 3, 4, 9, 12, 21, 23, 27, 37, 39, 42 ; PAS en continu.
  **Planches VALIDÉES par Pierre le 30/12, sauf plans 6, 20, 32, corrigés le 30/12** : potier pâli mais solide (`opaciteMin` 0,93) ; mot de MaxiBoum plus haut (`motHaut` sur un personnage du plan) ; héros du 32 à 0,85 et poules en V, caméra plus haute.
  Voix contrôlées AVANT l'image : aucune réplique à relire ; silences du plan 25 (« Passer. ») resserrés à la main dans `voix/passant-ep1` → ne PAS relire ce plan. Plans calés sur la voix, 32 instants clés vérifiés en images. Durée 2 min 14.
  **RENDUE ET FINIE le 31/12 à 0 h 15** (run 52829578188 = 2 h 30 ; 2 min 14, -14 LUFS, musique 18 dB sous la voix), contrôlée plan par plan : aucune retouche. **VIDÉO ET COUVERTURE VALIDÉES par Pierre le 31/12, EN RÉSERVE : ne pas publier sans son accord**.
  Finition : `finaliser.py <dossier de rendu/passant-ep1> passant-ep1 <sortie> --etalonner --musique <mix>` (besoin de `opencv-python-headless`) ; mix = magic-forest 473582 de 0 à 37,6 s (le clic), whimsical 608929 de 42,5 à 72,1 s,
  RIEN pendant les deux soirs (cloche et vent), whimsical (suite, à partir de 29,6 s du morceau) de 77,3 à 104,9 s, darkly-playful 475352 à partir de 104,6 s (la marchande oubliée).
  Couverture « MA VIE DANS UN JEU / PARTIE 1 » (31/12, demandée par Pierre) : `python scripts/couverture_serie.py <fond> <numéro> <sortie>`, MÊME modèle pour tous les épisodes ; fond de l'épisode 1 = `blender/controle/passant/fond-couverture-ep1.jpg`
  (image 26 du plan 19, `plan.py`, sans sous-titre). Ne pas utiliser `finaliser.py --titre` pour cette série (les lignes se chevauchent).
  SUITE : validation de Pierre, date de sortie à fixer (plan : 5 épisodes finis avant la 1re publication, après les stats du « Numéro 2 »), puis épisode 2 (la mine) : décor et images fixes à montrer avant tout rendu.
- **« Ma vie dans un jeu », ÉPISODE 2 « La mine » (EN COURS)** : décor et objets faits le 31/12, 20 images VALIDÉES par Pierre le 31/12.
  `blender/decors_mine.py` (réglages dans l'en-tête) : décors `mine-entree`, `mine-gouffre`, `mine-couloir` (`genre` "bois" ou "dalles"), `mine-salle`, `forge-mur` ;
  le Géant = réglage `geant` de `mine-salle` : poses `debout`, `menace`, `frappe`, `court`, `terre`, `oeil`, et `{"de": "terre", "a": "debout", "u"}` = il se remonte morceau par morceau (vu, réussi) ;
  `yeux`, `humeur` (0 doux à 1 fâché), `regard`, `epee`, `mot` ; couché, son dos est à y = 8,6 (danseurs et héros à y = 8,7).
  Objets : `lanterne-mine`, `lanterne-eteinte`, `fromage`, `fromage-fleche`, `pierre-bleue`, `epee-geant`, `epee-sol`, `tablier-grand`, `tablier-petit`, `tablier-petit-tenu`, `fleche`, `chauve-souris`, `casque-bleu`, `rocher`, `eboulis`, `wagonnet`, `pioche`, `bourse`.
  Plans d'essai à reprendre tels quels : `blender/controle/mine/faire_controle.py` (numéros = plans du script) ; planches `planche-mine-1.jpg`, `-2.jpg`.
  Choix : douze casques cabossés de SirPoulet à l'entrée = « j'y suis mort douze fois » ; anneau orange = dalle piégée ; le Géant endormi a les sourcils doux ; héros `opaciteMin` 0,86 (sinon illisible dans la mine).
  Leçons : un couloir fermé ne reçoit pas le ciel → lampes d'appoint ; jamais deux plaques au même niveau (taches noires) ; caméra de `mine-salle` à moins de 34 du centre ; chauves-souris : `chauves` ≤ 0,36 quand le héros est de face.
  Mouvement vérifié à plusieurs instants (le Géant se remonte, court ; nuée), PAS en continu. Coûts provisoires dans `couts.json`.
  **Décor de la mine VALIDÉ par Pierre le 31/12 (son message laissait « [sauf plans …] » vide : aucun plan exclu). Tous les plans écrits le 31/12** : `python blender/ecrire_passant_ep2.py` → `scripts/passant-ep2.json`
  (39 plans, version A) et `scripts/passant-ep2-b.json` (SEULEMENT les plans 4 et 39 de la version B, à rendre à part puis à monter à leur place). NE PAS modifier les JSON à la main ; textes identiques au script validé.
  Planches avec le ton de chaque réplique : `blender/controle/mine/planche-plans-1.jpg`, `-2`, `-3`, `-B`, envoyées à Pierre, **À VALIDER avant toute voix et tout rendu**.
  Tons (dictionnaire `TONS`) : tendu 10, 14, 19, 25, 26, 28 ; joie 20, 30 ; ému 23, 24, 27, 35, 36 (héros), 38 ; surexcité 16 (Kevin) ; troublé 37 (forgeron) ; voix habituelle ailleurs (dont 29, exprès : chute à froid).
  Ajouts : Géant `pos` animé et pose `souple` (lève le poing, frappe sans se démonter) ; couloir `fleches: {"devant": z}` (visage dégagé) ; objets `potion`, `panneau-guerre` ; personnage `apprenti` ;
  `scripts/planche_tons.py` (instants, puis montage avec tons). Images fixes en local sur machine x86 : 60 images en ~12 min (2 cœurs, --res 0.45 --ech 6).
  Gags et indices ajoutés à l'image : SirPoulet meurt et réapparaît (7), quatre casques sur la dalle de gauche (11), SirPoulet écrasé (14) puis dansant sur le Géant (24), l'apprenti qui chante (35).
  À CALER sur la voix (coupes provisoires) : 7, 10, 11, 14, 17, 25, 26 (coupe juste après « Un », la chute dure ~1,3 s), 29, 30, 35, 39B. Mouvement vérifié à 2-4 instants par plan animé, PAS en continu.
  **Planches VALIDÉES par Pierre le 31/12 (« [sauf plans …] » laissé vide : aucun plan exclu). Voix A et B contrôlées AVANT l'image** : tout est compris (score ≥ 0,88) ; plan 31 relu (`prononciation` « ?! » : la question sonnait
  comme une affirmation). Coupes et sons calés sur la voix, 51 images vérifiées aux instants clés. Durée : A 2 min 15, B 2 min 20.
  **Rendus lancés le 31/12 vers 17 h 40** : A = run 53001258480 → `rendu/passant-ep2` ; B (plans 4 et 39) = run 53001368910 → `rendu/passant-ep2-b`.
  Finition : `scripts/montage_passant_ep2.py` (musiques des deux versions + montage de la version B ; répartition des morceaux dans `PISTES`), puis `finaliser.py … --etalonner --musique mix-A.wav` (ou B).
  Couverture : `python scripts/couverture_serie.py blender/controle/mine/fond-couverture-ep2.jpg 2 <sortie>` (image 52 du plan 29, héros poursuivi par le Géant).
  Outil : `planche_tons.py` + `images_fixes.py <props assemblés>` = images aux vraies durées, en local.
  **RENDUES ET FINIES le 31/12 vers 21 h 45** (A 2 min 15, B 2 min 20, -14 LUFS, musique 18 dB sous la voix), envoyées à Pierre avec la couverture, **À VALIDER ; NE PAS publier sans son accord**.
  Retouche (run 53027340745, 30 min avec `morceaux=18`) des plans 2 (sous-titre sur le visage), 11 (« : » seul à la ligne, corrigé dans `Overlays.tsx` pour toutes les vidéos), 14 et 28 (mot « Passant » masqué ou coupé),
  17 (0,6 s de noir : la caméra partait derrière le mur de `mine-salle`). Leçon : après tout rendu, `blackdetect` sur la moitié haute, et vérifier la PREMIÈRE image de chaque coupe.
  Son `grogne` : fichier très fort (-6 dB en moyenne), il couvrait la voix à 0,5 → 0,13 à 0,16 au plus. Corrigé après rendu par `scripts/baisser_son.py` (soustrait un bruitage déjà mélangé, sans recalcul).
  Refaire : `baisser_son.py <video de rendu/passant-ep2> <v.mp4> grogne 0.27 46.04 100.34 104.42`, puis `montage_passant_ep2.py`, puis `finaliser.py … --etalonner --garder-sombre 33.9,34.2,34.6,34.9,35.2 --musique mix-A.wav`
  (B : `--garder-sombre 36.2,36.5,36.9,37.2,37.5 --musique mix-B.wav`).
  SUITE : validation de Pierre, puis épisode 3 (la forêt) : décor et images fixes à montrer avant tout rendu.
- **TONS DES VOIX (demande de Pierre, 31/12 : voix trop plates)** : cause = le clonage copie le ton de l'unique extrait. `scripts/tons_voix.py` + `tons-voix.yml` (push sur `mixamo`) fabriquent des extraits par ton
  (narrateur : chuchote, peur, emu, joie ; héros : emu ; kevin : surexcite ; forgeron : trouble) : Qwen VoiceDesign joue l'émotion, Chatterbox remet le timbre de la voix fixée → branche `voix-tons` (extraits, essais, répliques avant/après).
  **Retour de Pierre (31/12) : la peur est RATÉE (ne pas l'utiliser), les autres sont mieux → fixés** dans `voix/personnages/` : `narrateur-joie`, `narrateur-emu`, `narrateur-tendu`, `heros-emu`, `kevin-surexcite`, `forgeron-trouble`.
  Dans un plan : `"ton": "joie"` (`voix_qwen.py`, voix habituelle si le ton n'existe pas).
  **Chuchotement : ABANDONNÉ (Pierre, 31/12 : « font voix de monstres »)**, code retiré. Deux méthodes ratées : joué par l'IA (timbre perdu, mots déformés), puis souffle calculé (vocodeur WORLD). Ne pas réessayer ainsi.
  Épisode 2 : `"ton": "tendu"` aux plans 10 et 14, voix habituelle au 29 (choix de Claude).
  Choix des extraits strict (texte ≥ 0,98, timbre ≥ 0,85) : fonction `garder` de `tons_voix.py`. Pistes : écho de la mine au mixage, volume par ton (`charger` met tout au même niveau). Jamais de clonage d'un vrai comédien sans son accord.
- **Image et son soignés (consigne permanente de Pierre, 22/12)** : luminosité, contraste et équilibre musique/paroles à contrôler sur CHAQUE vidéo avant livraison.
  Commande : `finaliser.py <dossier> <h> <sortie> --etalonner --musique m.mp3 [--ecart 18] [--garder-sombre secondes] [--couper …] [--bruitages … --sons …]`.
  `--etalonner` (`etalonner.py`) éclaircit les plans sombres et renforce les plans pâles, plan par plan (~5 min) ; `--garder-sombre` protège une nuit voulue.
  La musique se règle seule à 18 dB sous la voix (avant : 13,5, trop forte). `--reprendre` : ne refait que le son (30 s). Regarder ensuite une planche avant/après.
- **Ne rien faire pour rien (Pierre, 22/12)** : viser la cohérence et la qualité, et éviter tout travail inutile (ex. : pas de casting
  de voix pour un personnage que le narrateur peut citer). Trancher seul ces détails et le dire en une ligne.

## Décisions éditoriales (validées par Pierre le 28/11/2026)
- **Ligne** : mondes absurdes variés — « Dans ce monde / cette école / cette famille… » + une règle bizarre et ses conséquences, narration à la 1re personne.
- **Public** : ados 13-17 ans. Humour collège/lycée, rien de choquant, pas de contenu « conçu pour enfants ».
- **Rythme** : 3 vidéos par semaine.
- **Validation** : Pierre valide le **script avant rendu** ET la **vidéo finie avant publication**. Ne jamais publier sans son accord.
- **Voix** : ElevenLabs par défaut, la voix de Pierre pour certaines vidéos (champ `audio` + horodatage via Whisper dans ce cas).
- **Durée** : REMPLACÉE le 23/12 par ~2 min (voir « Leçons des stats TikTok »). Ancienne cible : ~75 s (Pierre, 03/12) : au-dessus de 1 min pour la monétisation TikTok (programme Créateurs),
  sans traîner. Jusqu'à 90 s seulement si l'histoire le justifie (Pierre, 03/12).
- **Ouverture (03/12) — PÉRIMÉE sur « Dans… » (voir « Leçons des stats TikTok ») ; reste valable : une image propre à chaque vidéo** : sur le profil, les 6 vidéos commençaient presque toutes
  par la MÊME image (place, héros au milieu de la foule, mot « Dans »). Chaque vidéo doit s'ouvrir sur une image qui
  lui est propre et intrigue (gros plan, texte fort, moment clé), sans « Dans mon monde… » en ouverture : entrer
  directement dans l'action, poser la règle en une phrase juste après. Conseiller à Pierre une couverture avec un
  gros titre à la publication.
- **Accroche « moment le plus fou » — ABANDONNÉE le 23/12, NE PLUS APPLIQUER (voir « Leçons des stats TikTok »)** (stats du 05/12 : ~50 % des spectateurs partent à 0:01 ; 98 % des vues viennent de
  « Pour toi », chaque vidéo repart de zéro) : plan 1 = 1,5-2 s tirées du MOMENT LE PLUS FOU de l'histoire (gros
  plan, mouvement « choc », phrase choc), puis plan 2 « Comment j'en suis arrivé là ? » et l'histoire depuis le début.
  Champ `accroche` du script (« ligne 1\nLIGNE 2 ») = bandeau lisible dès l'image 0 pendant 2,5 s ; le texteEcran du
  plan 1 est affiché dès l'image 0 (pas de ressort) ; whoosh à l'image 0.
- **Public réel (stats TikTok du 05/12)** : 82 % femmes, 18-24 ans 42 %, 25-34 ans 29 % (les < 18 ans n'apparaissent
  pas dans les stats). Décision de Pierre : on reste sur les ados pour l'instant (échantillon trop faible), on testera
  des histoires avec des héroïnes.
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

## Production d'une vidéo (voix Qwen + image Blender, en place depuis le 03/12) — procédure par défaut
`gh workflow run production.yml -f histoire=<histoire> [-f etape=voix|complet] [-f moteur=remotion] [-f morceaux=20]`
(moteur par défaut : blender, 20 machines ; remotion = secours, sortie sur `rendu/<histoire>-remotion`.
Dans `scripts/a-rendre.txt`, ne pas mettre `morceaux=10` : vide = 20 en Blender.)
(sans `gh` dans la session : modifier `scripts/a-rendre.txt` sur main et pousser → même workflow).
1. Vérification : chaque personnage qui parle doit avoir une voix fixée (`voix/personnages/<perso>.wav`), sinon arrêt
   avec la liste des manquants → casting d'abord (3 propositions, Pierre choisit).
2. Voix : `scripts/voix_qwen.py` (clonage Qwen3 Base sur 4 machines ; plans `"emotion"` par Chatterbox ; meilleure prise
   sur 3 selon Whisper ; `"parlant": "foule"` = plusieurs voix fixées mêlées). Résultat : branche `voix/<histoire>`
   (MP3 + `rapport-voix.json` : relire les répliques au score < 0,85).
3. Image + assemblage : `rendu.yml` appelé avec la voix préparée. Résultat : branche `rendu/<histoire>`
   (`git fetch --depth 1 origin rendu/<histoire>` puis `git checkout FETCH_HEAD -- .` dans un dossier à part).
   Vérifier les planches avant d'envoyer à Pierre. Musiques (hors dépôt) retirées : la vidéo sort sans musique.
- Durées (Blender, 03/12) : voix ~10 min, image ~2 h 30 pour 1 min 36 sur 20 machines → ~2 h 45 au total.
- Champs utiles du script : `prononciation` (texte lu, le sous-titre garde `texte`), `emotion` (0,3-1), `pauseApres`.
  Le champ `voix` (réglages Piper) ne sert plus qu'à l'ancienne chaîne.
- Ancienne chaîne Piper (secours) : `gh workflow run rendu.yml -f histoire=<histoire>` ou en local `scripts/voix.py`
  puis `planche.mjs`, `remotion render`, `rendu-morceaux.sh`, concat ffmpeg.
- Retouche (idée de Pierre, 03/12) : corriger l'IMAGE de quelques plans sans tout refaire. Modifier
  `scripts/<histoire>.json` (textes, prononciation, pauseApres, parlant, emotion INCHANGÉS, sinon rendu complet),
  pousser, puis `gh workflow run retouche.yml -f histoire=<h> -f run=<id du run de production, moins de 2 jours>`.
  Plans modifiés détectés seuls, rendus sur 6 machines, recollés image pour image dans `rendu/<histoire>`
  (son d'origine, vidéo réencodée CRF 16). ~30-40 min pour un plan.
- Aperçu d'un plan : `node scripts/planche.mjs out/<histoire>-props.json out/planche 0.3 [chrome]` (PLANS=1,5 pour un sous-ensemble).
- Ne jamais lancer une planche ou un autre rendu pendant un rendu de morceau en local.

## Feuille de route (décidée avec Pierre le 01/12) — À LIRE EN DÉBUT DE SESSION
Objectif : base solide pour le long terme (monétisation TikTok), sans arrêter la chaîne.
Organisation : production des vidéos sur `main` (outil actuel) ; migration Blender sur une branche `blender` ;
une conversation par chantier. Pierre répond dès qu'un travail est terminé.
Ordre : 1. voix Qwen (TERMINÉ le 02/12) → 2. rendu Blender (TERMINÉ le 03/12) → 3. squelette + animations Mixamo (fait le 21/12, à valider) → 4. bible de la série → 5. épisode 1 de la série.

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
- 02/12 : super-pouvoir refait avec les voix fixées, validé par Pierre (« c'est super ») → Piper remplacé (production.yml).
- Voix manquantes pour les anciens scripts : abonnes-ep1 (lina, mere, prof), cent-mots (cliente, pere, prof),
  diplome-sport (coach, directeur), mariage (lea, frere-lea, mere-lea, pere, tante), menteurs (directeur, ines, mere, prof).
  Casting : ajouter les personnages dans `CASTING` de `casting_voix.py`, remplir `CIBLES` de `casting-voix.yml`.

### 2. Rendu Blender + Cycles (essai du 01/12, branche `essai-blender`, `essais/blender/scene.py`)
- Pierre a vu 3 comparaisons (place, chambre, gros plan). Gain net sur la lumière, les matières, la profondeur.
- Défaut de l'essai : visages trop petits et trop fins → reprendre le style actuel (traits gros et marqués).
- Temps mesurés (2 cœurs) : pleine qualité 128 éch. 1080p = 6-11 min/image (inutilisable) ; réglage rapide 720p 24 éch.
  + débruitage + agrandissement = 53 s/image, quasi identique → ~1 h-1 h 30 par vidéo sur 20 machines.
- EEVEE impossible sans GPU (images noires) : Cycles uniquement. Optimiser le ratio qualité/temps par une grille de tests
  AU MOMENT de la migration, sur les vrais décors (échantillons, résolution, instanciation de la foule, données persistantes).
- Mixamo (gratuit, usage commercial) pour les animations, compatible avec nos personnages humanoïdes.
- **Migration (branche `blender`, dossier `blender/`) — décidé le 02/12** : 4 étapes validées une à une par Pierre :
  1. personnage + visages + gestes → 2. caméra + 1er plan animé + grille qualité/temps → 3. les 22 décors + objets
  → 4. chaîne GitHub Actions (20 machines, option `moteur=blender` de production.yml) ; bascule après validation de
  super-pouvoir refait en Blender. Textes (sous-titres, texteEcran, flash, logo) : restent dans Remotion, par-dessus les images.
- Choix de Pierre : visages en **décalque** (dessin 2D plaqué sur la tête, comme Roblox), squelette Mixamo dès maintenant
  avec les 26 gestes actuels recopiés, les 22 décors.
- Étape 1 faite et VALIDÉE par Pierre (02/12, « bien mieux, surtout les yeux ») : `visage.py` (portage exact de Visage.tsx, skia, cache d'images), `geo.py` (formes à normales
  exactes, lots), `personnage.py` (un maillage par perso, os `mixamorig:*`, bras/jambes coupés au coude/genou),
  `poses.py`, `objets.py` (sauf table/arbre), `planches.py` (`python blender/planches.py expressions|poses sortie.png`).
  Environnement : `uv venv -p 3.13` + `pip install bpy==5.3.0 skia-python pillow numpy`. Comparaisons : `blender/controle/`.
  Côtés : brasG (x<0) = mixamorig:Right*, brasD = Left*. Vue couleur « Khronos PBR Neutral » (AgX grisait les visages).
  Reste pour le chantier 3 (Mixamo) : pose de repos en T.
- Étape 2 faite et VALIDÉE par Pierre le 02/12 (« images toutes de bonne qualité ») ; seul défaut signalé, corrigé :
  deux têtes de la foule fusionnaient → `ecarter()` (1,7 m mini entre figurants) dans Ville.tsx ET decors.py.
  `plan.py` = portage de Scene.tsx + timeline.ts (caméra : 12 cadrages et 8 mouvements, déplacements, regardeVers,
  fondu de geste, rotation lissée, reaction, parole, opacite/fondu par propriété d'objet « transparence »,
  vignette). `python blender/plan.py out/<histoire>-props.json <n° plan> <dossier> [--images 0:123] [--res 1 --ech 8]`
  → PNG 1080×1920 SANS textes (sous-titres/texteEcran/flash restent dans Remotion, étape 4).
  `decors.py` : décor `place` porté à l'identique (maisons, fontaine, fanions, lampadaires, pavés, 16 figurants) ;
  `hasard.py` = random() de Remotion à l'identique (vérifié) → mêmes figurants, mêmes façades.
  Cadrage du plan 1 de super-pouvoir identique à la version Remotion (vérifié image par image).
- Grille qualité/temps (`python blender/grille.py <props> <dossier> 1 60`, plan 1 de super-pouvoir, 2 cœurs) :
  référence 1080p 128 éch. = 440 s/image. Le temps est ~proportionnel aux échantillons ; c'est la RÉSOLUTION qui
  fait la netteté : 720p agrandi = flou même à 64 éch. (SSIM 0,982, 100 s) ; 1080p natif 4 éch. = 0,993 (17 s),
  8 éch. = 0,995 (29 s), 16 éch. = 0,996 (55 s). Sans effet sur le temps : foule figée, données persistantes,
  rebonds 3 (la mise en place est négligeable, tout est dans le lancer de rayons). Préfiltre FAST : −10 % temps, −0,001.
  **Réglage retenu : 1080p natif, 8 échantillons, débruitage OIDN (ACCURATE)** ≈ 29 s/image sur 2 cœurs
  → vidéo de 95 s (2 850 images) ≈ 23 h-machine ≈ 1 h 10 sur 20 machines. Repli possible : 4 éch. (≈ 40 min).
  Plan 1 complet (123 images) rendu avec ce réglage : 27-30 s/image, ≈ 1 h sur 2 cœurs ; côte à côte avec
  Remotion = même cadrage, même foule, même mouvement « monte ». À vérifier par Pierre : scintillement du débruitage.
  Brouillard de distance : fait à l'étape 3 (voir ci-dessous).
- Étape 3 faite le 02/12 (À VALIDER par Pierre) : les 22 décors + tous les objets en Blender.
  `briques.py` = commun.tsx + mobilier.tsx + textures.ts (textures dessinées en numpy, mêmes random() que Remotion ;
  panneaux de texte en Poppins via skia) + lumières ; `decors.py` = cœur, rue, place(-nuit), mairie(-nuit),
  boulangerie, salle-mariage, registre `DECORS` + `construire()` ; `decors_salles.py` = école, sport, intérieurs.
  `objets.py` : table et arbre ajoutés ; `plan.py` rend maintenant `plan.objets` et `texteDecor`.
  Conversions retenues : pointLight three (cd) → lampe Cycles 4π·cd W (decay ≠ 2 compensé) ; murs et plafond des
  pièces sans ombre portée (comme Remotion, sinon le soleil ne rentre pas) ; meshBasicMaterial = émission vue par la
  caméra seulement ; brouillard THREE.Fog (smoothstep sur la profondeur vue) dans chaque matière (groupe « brouillard ») ;
  décors de nuit : vignette 0,45 + halo (bloom) en post-traitement ; fond des pièces vu au-dessus des murs : blanc dans
  les pièces à plafonniers, noir sinon (constaté dans Remotion). Écart connu : Blender (Khronos Neutral) un peu plus saturé que Remotion (ACES),
  surtout la nuit (cinéma nettement plus magenta).
  Contrôle : `python blender/controle.py props|blender|planches` (voir l'en-tête du fichier) ; planches dans
  `blender/controle/decors/<décor>.jpg` (Remotion à gauche, Blender à droite ; vue « decor » + plan « moyen ») et
  `objets.jpg` ; script de contrôle : `blender/controle/decors/controle-decors.json`. Temps mesurés (2 cœurs, 1080p
  8 éch.) : 38-90 s/image, moyenne 56 s (classe et foules les plus lents) — plus que les 29 s de la place seule.
  VALIDÉE par Pierre le 02/12 (« c'est mieux avec Blender », couleurs de nuit OK telles quelles).
- Étape 4 faite le 02/12 (À LANCER puis À VALIDER par Pierre) : chaîne GitHub Actions `moteur=blender`.
  `production.yml -f moteur=blender` (ou `moteur=blender` dans `scripts/a-rendre.txt`, push sur main OU blender) →
  `rendu.yml` : par machine, `blender/morceau.py rendre <props> <debut> <fin> public/blender-images` (1080p, 8 éch.,
  OIDN, images sautées si déjà là) puis Remotion rend le MÊME morceau avec la prop `fond: "blender-images"`
  (`Short.tsx` : `<FondImages>` remplace `<Scene>` ; textes, flashs, bruitages inchangés). Morceaux équilibrés en
  temps estimé (`morceau.py decouper`, coûts relatifs par décor dans `blender/couts.json`, mesurés le 02/12 :
  0,8 stade/rue-nuit → 1,5 salle-mariage/gymnase). Défaut 20 machines en Blender (10 en Remotion), délai 350 min.
  Sortie sur `rendu/<histoire>-blender` (la version Remotion reste sur `rendu/<histoire>`). Temps par morceau dans
  le résumé du run + artefacts `temps-<i>`. `blender/timeline.py` = timeline sans bpy (total vérifié = Remotion).
  Test local : 6 images à cheval sur les plans 1-2 de super-pouvoir (« 14 ANS », sous-titre, flash au bon index) OK ;
  ~50 s/image sur 2 cœurs pour la place avec foule (machines GitHub publiques : 4 cœurs).
  Lancement du test de bascule : `gh workflow run production.yml --ref blender -f histoire=super-pouvoir -f moteur=blender`
  (régénère la voix : voix/super-pouvoir réécrite). Bascule sur main après validation de la vidéo par Pierre.
  Run du 02/12 (46978835276) RÉUSSI : vidéo 96 s, 2 884 images, sur `rendu/super-pouvoir-blender` ; 2 h 44 au total
  (voix 9 min, image 2 h 30). Morceaux de 62 à 152 min : équilibrage à recalibrer (les coûts par décor ne suffisent
  pas, le cadrage compte : utiliser les artefacts `temps-<i>` du run).
  VALIDÉE par Pierre le 03/12 (« j'aime bien le style ainsi que les voix, c'est beaucoup mieux ») → BASCULE faite :
  blender fusionnée dans main, moteur par défaut = blender. Reste à faire : recalibrer l'équilibrage (viser ~1 h 45).
  Local sans accès à remotion.media : `--browser-executable=/opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell`.

### Animation procédurale améliorée (04/12, en attendant Mixamo)
- `poses.ts` ⇄ `blender/poses.py` (valeurs identiques, vérifié au 1e-9) : champ `roulis` (report du poids),
  marche/course refaites (contre-rotation du buste, rebond au passage du pied, tête qui compense, bras légèrement
  vers l'intérieur), idle vivant (poids qui bascule, regards occasionnels), `vie()` = micro-mouvements sur tous les
  gestes tenus, `gestesParole()` = mains qui accompagnent la parole (personnage qui parle en idle/marche, lissé sur
  ±9 images), transitions de geste avec léger dépassement (`rebondi`, au lieu de `lisse`).
- Mixamo : nécessite un compte Adobe → Pierre télécharge ~15 FBX (liste à lui fournir), Claude les intègre.

### 3. Animations Mixamo (21/12, branche `mixamo`, À VALIDER par Pierre avant fusion dans main)
- 21 FBX fournis par Pierre (zip). Les FBX ne vont PAS dans le dépôt public : seul `blender/mixamo/gestes.npz`
  (mouvements déjà transposés, ~1 Mo) y est. Régénérer : `python blender/mixamo.py convertir <dossier fbx>`.
- `mixamo.py` : transposition par directions (chaque os pointe comme l'os Mixamo, malgré notre repos bras le long du
  corps et nos proportions), dérive de l'orientation retirée (le perso garde sa rotationY), hanches sur place pour les
  boucles, calage au sol par geste (point le plus bas du perso = 0). `personnage.py` : geste Mixamo s'il existe, sinon
  procédural (`poses.py`) ; fondus os par os (`melanger_mats`, avec dépassement) ; geste lancé en cours de plan = départ
  au début de l'animation, sinon décalé par personnage (foule variée). `plan.py` passe `debut` et `fondu`.
  Désactiver : `MIXAMO=0`. Contrôle : `python blender/planche_mixamo.py <dossier> [gestes]` → `blender/controle/mixamo/`.
- Fichiers qui ne correspondaient pas à leur nom : « pointe » = accroupi qui se cache les yeux → geste `accroupi` ;
  « tombe » = chute dans le vide à plat ventre (en l'air) → geste `chute`. `pointe` et `tombe` restent procéduraux,
  comme `tend`, `bras-croises`, `bras-leves`, `mains-hanches`, `lit`, `ecoute` (pas de FBX).
- `essouffle` = fin de « court-fatigue » (arrêt + mains sur les genoux), joué une fois. `telephone` : 250 premières
  images (il tourne le dos ensuite), téléphone dans l'autre main. `parle` = personnage ASSIS qui parle : utilisé pour
  `assis` + parole ; debout qui parle = idle Mixamo + bras de parole procéduraux. Objets tenus : suivent la main, restent droits.
- Corrigé le 21/12 : tête et pieds piquaient vers l'avant de profil (seuls les membres sont alignés sur la direction de l'os Mixamo).
  Après tout changement de corps : `python blender/mixamo.py recaler`. Coudes et genoux : deux blocs qui se chevauchent.
- À faire : rendre une vraie vidéo avec Mixamo (super-pouvoir ou le fil rouge) avant la fusion dans main.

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
