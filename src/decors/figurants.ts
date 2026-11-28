import { random } from "remotion";
import type { Coiffure, Haut, Tenue } from "../types";

// Génère des tenues de figurants variées et reproductibles (même graine = même figurant).

const PEAUX = ["#f6d2b8", "#eab892", "#d9a27c", "#b97a56", "#8d5a3b", "#6b4430"];
const HAUTS = ["#e74c3c", "#3498db", "#2ecc71", "#f1c40f", "#9b59b6", "#e67e22", "#1abc9c", "#ecf0f1", "#34495e", "#ff7fa8"];
const BAS = ["#23283c", "#2c3e50", "#5d6d7e", "#7b5e3b", "#1f4f7a", "#3b3b3b"];
const CHEVEUX = ["#2a1c14", "#4a2f1d", "#7a4a26", "#c9a15a", "#e2c27a", "#1a1a1a", "#a0442b"];
const COIFFURES: Coiffure[] = ["courte", "courte", "boucles", "longue", "longue", "chignon"];
const TYPES: Haut[] = ["sweat", "tshirt", "tshirt", "chemise"];

const pioche = <T,>(l: T[], cle: string) => l[Math.floor(random(cle) * l.length)];

export const figurant = (seed: number): Tenue => ({
  peau: pioche(PEAUX, `fp${seed}`),
  haut: pioche(HAUTS, `fh${seed}`),
  typeHaut: pioche(TYPES, `ft${seed}`),
  bas: pioche(BAS, `fb${seed}`),
  cheveux: pioche(CHEVEUX, `fc${seed}`),
  coiffure: pioche(COIFFURES, `fco${seed}`),
  accessoires: random(`fa${seed}`) > 0.85 ? ["lunettes"] : random(`fa2${seed}`) > 0.9 ? ["casquette"] : [],
});
