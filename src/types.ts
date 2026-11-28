// Format du script lu par le pipeline (généré par l'IA puis relu par Pierre).

export type Expression = "neutre" | "content" | "peur" | "colere" | "surpris" | "triste";
export type Cadrage = "large" | "moyen" | "gros-plan";
export type DecorId = "rue-jour" | "rue-nuit";
export type Anim = "idle" | "tremble" | "bras-leves" | "saute";

export type Tenue = {
  peau?: string;
  haut?: string;
  bas?: string;
  cheveux?: string | null; // null = pas de cheveux
};

export type PersonnageDansPlan = {
  id: string; // clé dans script.personnages
  expression?: Expression;
  position?: [number, number, number];
  rotationY?: number; // en degrés
  anim?: Anim;
  opacite?: number; // 1 = visible, 0 = invisible
  fondu?: { de: number; a: number }; // opacité animée sur la durée du plan
};

export type Plan = {
  texte: string; // narration lue pendant ce plan
  decor: DecorId;
  cadrage: Cadrage;
  cible?: string; // id du personnage visé par la caméra (défaut : le 1er)
  personnages: PersonnageDansPlan[];
  texteEcran?: string; // gros texte d'effet : "BOUH", "MINUIT"...
  flash?: boolean; // flash blanc au début du plan (défaut : true sauf 1er plan)
};

export type Script = {
  titre: string;
  personnages: Record<string, Tenue>;
  plans: Plan[];
  audio?: string; // chemin dans public/ (voix off), optionnel
  mots?: MotHorodate[]; // horodatage mot par mot (fourni par ElevenLabs), optionnel
};

export type MotHorodate = { mot: string; debut: number; fin: number }; // secondes

// Résultat calculé : où tombe chaque plan et chaque mot, en images.
export type PlanCalcule = Plan & { debut: number; duree: number };
export type MotCalcule = { mot: string; debut: number; duree: number };
export type Timeline = { plans: PlanCalcule[]; mots: MotCalcule[]; total: number };
