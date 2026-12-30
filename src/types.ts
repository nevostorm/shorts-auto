// Format du script lu par le pipeline (généré par l'IA puis relu par Pierre).

export type Expression =
  | "neutre" | "content" | "rire" | "peur" | "terrifie" | "surpris" | "choque"
  | "colere" | "furieux" | "triste" | "pleure" | "degout" | "malicieux" | "gene"
  | "amoureux" | "confus" | "fier" | "endormi" | "etourdi" | "determine" | "ko";
export type DecorId =
  | "rue-jour" | "rue-nuit"
  | "classe" | "cour" | "cour-foule" | "cantine"
  | "mairie" | "mairie-nuit" | "salle-mariage" | "boulangerie" | "place" | "place-nuit"
  | "chambre" | "chambre-nuit" | "salon" | "salon-nuit"
  | "cinema" | "cinema-ecran" | "maternite" | "gymnase" | "stade" | "bibliotheque";
export type Anim =
  | "idle" | "marche" | "court" | "pointe" | "tend" | "bras-croises" | "bras-leves" | "victoire"
  | "salut" | "applaudit" | "haussement" | "mains-hanches" | "reflechit" | "telephone" | "moque"
  | "agenouille" | "assis" | "allonge" | "tombe" | "essouffle" | "lance" | "danse" | "lit"
  | "tremble" | "saute" | "ecoute";

export type ObjetType =
  | "cadeau" | "livre" | "ballon" | "basket" | "telephone" | "ecrin" | "diplome"
  | "bouquet" | "pancarte" | "trophee" | "grille-pain" | "miroir" | "chaussette" | "bonbons" | "porte" | "baguette" | "arbre" | "echiquier" | "reglement" | "table" | "pigeon";

export type Cadrage =
  | "large" | "moyen" | "gros-plan" | "tres-gros-plan"
  | "plongee" | "contre-plongee" | "profil" | "trois-quarts" | "dos"
  | "epaule" | "decor" | "objet";

export type Mouvement = "avant" | "arriere" | "fixe" | "orbite" | "panoramique" | "choc" | "secousse" | "monte";

export type Coiffure = "courte" | "boucles" | "chignon" | "longue" | "bol" | "aucune";
export type Accessoire = "lunettes" | "moustache" | "casquette" | "kepi" | "echarpe-maire" | "coiffe-infirmiere" | "sifflet";
export type Haut = "sweat" | "tshirt" | "chemise" | "costume";

export type Tenue = {
  peau?: string;
  haut?: string; // couleur du haut
  typeHaut?: Haut;
  bas?: string;
  chaussures?: string;
  cheveux?: string; // couleur
  coiffure?: Coiffure;
  accessoires?: Accessoire[];
  taille?: number; // 1 = adulte ; ~0.75 enfant ; ~0.35 bébé
};

export type PersonnageDansPlan = {
  id: string; // clé dans script.personnages
  expression?: Expression;
  position?: [number, number, number];
  rotationY?: number; // en degrés
  anim?: Anim;
  opacite?: number; // 1 = visible, 0 = invisible
  fondu?: { de: number; a: number }; // opacité animée sur la durée du plan
  parle?: boolean; // bouche animée au rythme de la narration
  reaction?: { a: number; expression?: Expression; anim?: Anim }; // change d'expression et/ou de geste à `a` (0..1 du plan)
  regard?: number; // direction des yeux : -1 gauche … 1 droite
  regardeVers?: string; // se tourne vers un autre personnage (id)
  deplacement?: { vers: [number, number, number]; debut?: number; fin?: number; anim?: Anim }; // marche/court d'un point à un autre
  tient?: ObjetType; // objet en main
  couleurObjet?: string;
  taille?: number; // taille dans CE plan (remplace celle du personnage) : 0,15 = minuscule, 2 = géant
};

export type ObjetDansPlan = {
  type: ObjetType;
  position: [number, number, number];
  rotationY?: number; // degrés
  taille?: number;
  couleur?: string;
  // déplacement pendant le plan (début/fin en fraction du plan, défaut 0 → 0,85) ; sautille = petits bonds (pigeon qui marche)
  deplacement?: { vers: [number, number, number]; debut?: number; fin?: number; sautille?: boolean };
};

export type Plan = {
  texte: string; // narration lue pendant ce plan
  decor: DecorId;
  cadrage: Cadrage;
  cible?: string; // id du personnage visé par la caméra (défaut : centre du groupe)
  mouvement?: Mouvement; // mouvement de caméra (défaut : léger travelling avant)
  zoom?: number; // multiplie la distance caméra (> 1 = plus large)
  epauleDe?: string; // cadrage "epaule" : personnage derrière lequel se place la caméra
  objets?: ObjetDansPlan[]; // objets posés dans le décor
  cibleObjet?: number; // cadrage "objet" : index de l'objet filmé en gros plan
  personnages: PersonnageDansPlan[];
  texteEcran?: string; // gros texte d'effet : "BOUH", "MINUIT"...
  texteEcranTaille?: number; // taille du texteEcran en pixels (défaut 170) ; 105 = une quinzaine de lettres sur une ligne
  texteEcranA?: number; // moment où le texteEcran apparaît (0..1 du plan, défaut 0)
  noir?: [number, number]; // fondu au noir de l'image (part du plan), Blender seulement ; les textes restent visibles
  texteChute?: boolean; // le texteEcran, déjà affiché au plan d'avant, se décroche et tombe
  texteDecor?: string; // texte peint dans le décor : tableau, enseigne, écran de cinéma, menu…
  flash?: boolean; // flash blanc au début du plan (défaut : true sauf 1er plan)
  sons?: { son: string; a?: number; volume?: number }[]; // bruitages (public/sons/<son>.wav) à `a` (0..1 du plan)
  prononciation?: string; // texte réellement lu par la synthèse vocale si l'orthographe pose problème
  pauseApres?: number; // secondes de silence après la réplique (temps de réaction)
  parlant?: string; // qui lit ce texte (id de personnage) ; défaut : le narrateur. Sa bouche bouge.
  voixDe?: string; // voix qui lit ce plan si ≠ du corps qui parle (échange de corps)
};

export type Script = {
  titre: string;
  // bandeau d'accroche affiché DÈS l'image 0 pendant ~2,5 s (en haut, au-dessus du texteEcran) ; « \n » = retour à la ligne
  accroche?: string;
  voixNarrateur?: string; // voix de la narration (défaut « narrateur ») : ex. « sarah » pour une héroïne narratrice
  personnages: Record<string, Tenue>;
  plans: Plan[];
  audio?: string; // chemin dans public/ (voix off), optionnel
  musiques?: { fichier: string; dePlan: number; aPlan?: number; volume?: number; depuis?: number; boucle?: boolean }[];
  ambiances?: { fichier: string; dePlan: number; aPlan?: number; volume?: number; depuis?: number; boucle?: boolean }[]; // fonds sonores du dépôt (vent, nuit)
  motActif?: boolean; // sous-titres « groupes » : le mot en train d'être dit passe en jaune
  sousTitres?: "groupes"; // 2-4 mots au tiers bas ; défaut : mot par mot au centre
  echantillons?: number; // qualité Blender (défaut 8) // plans numérotés à partir de 1
  voix?: Record<string, { modele: string; locuteur?: number; vitesse?: number }>; // voix Piper par personnage (+ "narrateur")
  dureeAudio?: number; // durée totale de la voix off (s), pauses comprises
  mots?: MotHorodate[]; // horodatage mot par mot (fourni par ElevenLabs), optionnel
};

export type MotHorodate = { mot: string; debut: number; fin: number }; // secondes

// Résultat calculé : où tombe chaque plan et chaque mot, en images.
export type PlanCalcule = Plan & { debut: number; duree: number };
export type MotCalcule = { mot: string; debut: number; duree: number };
export type Timeline = { plans: PlanCalcule[]; mots: MotCalcule[]; total: number };
