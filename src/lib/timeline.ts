import type { MotCalcule, PlanCalcule, Script, Timeline } from "../types";

export const FPS = 30;
const SEC_PAR_MOT = 0.36; // débit de narration simulé quand il n'y a pas encore de voix
const DUREE_MIN = 1.8;

const decouper = (texte: string) => texte.split(/\s+/).filter(Boolean);

/**
 * Calcule la timeline.
 * - Avec `script.mots` (horodatage de la voix) : chaque plan dure exactement le temps
 *   de lecture de ses mots, et chaque sous-titre colle à la voix.
 * - Sans : débit simulé, pour prévisualiser avant d'avoir la voix.
 */
export const calculerTimeline = (script: Script): Timeline => {
  const plans: PlanCalcule[] = [];
  const mots: MotCalcule[] = [];

  if (script.mots && script.mots.length > 0) {
    let i = 0;
    let curseur = 0;
    script.plans.forEach((plan, p) => {
      const n = decouper(plan.texte).length;
      const tranche = script.mots!.slice(i, i + n);
      i += n;
      const derniere = p === script.plans.length - 1;
      const finSec = derniere
        ? Math.max((tranche.at(-1)?.fin ?? 0) + 0.6, script.dureeAudio ?? 0)
        : script.mots![i]?.debut ?? (tranche.at(-1)?.fin ?? 0);
      const fin = Math.round(finSec * FPS);
      plans.push({ ...plan, debut: curseur, duree: Math.max(1, fin - curseur) });
      tranche.forEach((m) =>
        mots.push({
          mot: m.mot,
          debut: Math.round(m.debut * FPS),
          duree: Math.max(1, Math.round((m.fin - m.debut) * FPS)),
        })
      );
      curseur = fin;
    });
    return { plans, mots, total: curseur };
  }

  let curseur = 0;
  for (const plan of script.plans) {
    const liste = decouper(plan.texte);
    const parMot = Math.round(SEC_PAR_MOT * FPS);
    const duree = Math.max(Math.round(DUREE_MIN * FPS), liste.length * parMot + 9);
    liste.forEach((mot, k) => mots.push({ mot, debut: curseur + 4 + k * parMot, duree: parMot }));
    plans.push({ ...plan, debut: curseur, duree });
    curseur += duree;
  }
  return { plans, mots, total: curseur };
};
