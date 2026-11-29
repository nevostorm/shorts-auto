import type { Anim } from "../types";

/*
 * Système de poses : chaque geste est un squelette simplifié (bras, jambes, buste, tête),
 * calculé image par image. Les changements de geste sont fondus en douceur.
 *
 * Conventions (radians) :
 *  - bras [avant, ecart, dedans] : avant > 0 lève le bras vers l'avant ; ecart > 0 l'écarte ;
 *    dedans > 0 le ramène devant le corps (croiser les bras, tenir un objet à deux mains)
 *  - jambe : > 0 vers l'avant
 *  - buste [penche, torsion] : penche > 0 vers l'avant
 *  - tete [hoche, tourne, incline]
 *  - y : décalage vertical du corps ; couche : bascule du corps entier (allongé)
 */
/** [avant, ecart, dedans] : dedans > 0 ramène le bras levé devant le corps (croiser, tenir). */
export type Bras = [number, number, number?];

export type Pose = {
  brasG: Bras;
  brasD: Bras;
  jambeG: number;
  jambeD: number;
  buste: [number, number];
  tete: [number, number, number];
  y: number;
  couche: number;
  avance: number; // décalage avant/arrière du corps (génuflexion)
};

const BASE: Pose = {
  brasG: [0.05, 0.06],
  brasD: [0.05, 0.06],
  jambeG: 0,
  jambeD: 0,
  buste: [0, 0],
  tete: [0, 0, 0],
  y: 0,
  couche: 0,
  avance: 0,
};

const p = (o: Partial<Pose>): Pose => ({ ...BASE, ...o });

/** Pose d'un geste à l'image `f` (relative au plan), `g` = graine du personnage. */
export const poseDe = (anim: Anim, f: number, g = 0): Pose => {
  const s = (v: number, k = 1, d = 0) => Math.sin((f + g * 13) * v + d) * k;
  switch (anim) {
    case "idle":
      return p({ brasG: [0.05 + s(0.07, 0.03), 0.06], brasD: [0.05 + s(0.07, 0.03, 1), 0.06], tete: [0, 0, s(0.04, 0.03)] });
    case "marche": {
      const c = s(0.22, 0.6);
      return p({ brasG: [-c, 0.05], brasD: [c, 0.05], jambeG: c, jambeD: -c, y: Math.abs(s(0.22, 0.12)), buste: [0.05, s(0.22, 0.05)] });
    }
    case "court": {
      const c = s(0.34, 1.0);
      return p({ brasG: [-c, 0.12], brasD: [c, 0.12], jambeG: c, jambeD: -c, y: Math.abs(s(0.34, 0.3)), buste: [0.28, 0], tete: [-0.15, 0, 0] });
    }
    case "pointe":
      return p({ brasD: [1.55, 0.05], brasG: [0.1, 0.08], buste: [0.04, -0.12], tete: [0, -0.1, 0] });
    case "tend":
      return p({ brasG: [1.3, 0, 0.3], brasD: [1.3, 0, 0.3], buste: [0.1, 0] });
    case "bras-croises":
      return p({ brasG: [1.45, 0, 1.0], brasD: [1.3, 0, 0.95], tete: [-0.05, 0, s(0.05, 0.03)] });
    case "bras-leves":
      return p({ brasG: [2.9, 0.25], brasD: [2.9, 0.25], tete: [-0.15, 0, 0] });
    case "victoire":
      return p({ brasG: [2.7, 0.5 + s(0.4, 0.1)], brasD: [2.7, 0.5 - s(0.4, 0.1)], y: Math.abs(s(0.3, 0.35)), tete: [-0.2, 0, 0] });
    case "salut":
      return p({ brasD: [2.6, 0.45 + s(0.5, 0.35)], tete: [0, 0, 0.08] });
    case "applaudit":
      return p({ brasG: [1.35, 0, 0.35 + s(0.9, 0.2)], brasD: [1.35, 0, 0.35 + s(0.9, 0.2)], tete: [s(0.9, 0.03), 0, 0] });
    case "haussement":
      return p({ brasG: [0.5, 0.95], brasD: [0.5, 0.95], buste: [0, 0], tete: [0, 0, 0.18], y: 0.1 });
    case "mains-hanches":
      return p({ brasG: [-0.15, 0.6], brasD: [-0.15, 0.6], buste: [-0.05, 0], tete: [-0.08, 0, 0] });
    case "reflechit":
      return p({ brasD: [2.35, 0, 0.75], brasG: [1.3, 0, 0.95], tete: [-0.1, 0, 0.12], buste: [0.04, 0] });
    case "telephone":
      return p({ brasD: [2.25, 0, 0.55], brasG: [0.1, 0.08], tete: [0, 0, -0.12] });
    case "moque": // rire en pointant quelqu'un
      return p({ brasD: [1.5, 0.05], brasG: [1.0, 0, 0.9], buste: [0.15 + s(0.6, 0.08), 0], tete: [-0.1 + s(0.6, 0.06), 0, 0], y: Math.abs(s(0.6, 0.05)) });
    case "agenouille":
      return p({ jambeG: 1.55, jambeD: -1.45, y: -0.95, avance: -0.15, brasD: [1.3, 0, 0.35], brasG: [0.6, 0.0], tete: [-0.1, 0, 0] });
    case "assis":
      return p({ jambeG: 1.5, jambeD: 1.5, y: -0.95, brasG: [0.6, 0.05], brasD: [0.6, 0.05] });
    case "allonge":
      return p({ couche: -Math.PI / 2, y: 0.5, brasG: [0.1, 0.4], brasD: [0.1, 0.4], jambeG: 0.08, jambeD: -0.08 });
    case "tombe": {
      // chute en arrière sur les 12 premières images, puis au sol
      const k = Math.min(1, f / 12);
      const e = k * k;
      return p({ couche: -e * (Math.PI / 2), y: e * 0.5, brasG: [1.8 * (1 - e) + 0.2, 0.6], brasD: [1.8 * (1 - e) + 0.2, 0.6], jambeG: 0.4 * (1 - e), jambeD: 0.1 });
    }
    case "essouffle":
      return p({ buste: [0.55 + s(0.5, 0.04), 0], brasG: [0.75, -0.05], brasD: [0.75, -0.05], tete: [0.1 + s(0.5, 0.05), 0, 0], y: -0.1 });
    case "lance": {
      // élan arrière puis lancer vers l'avant, en boucle de 30 images
      const k = (f % 30) / 30;
      const angle = k < 0.6 ? -0.9 * (k / 0.6) : -0.9 + 3.4 * ((k - 0.6) / 0.4);
      return p({ brasD: [angle, 0.15], brasG: [0.6, 0.2], buste: [k < 0.6 ? -0.1 : 0.25, k < 0.6 ? 0.3 : -0.2] });
    }
    case "danse": {
      const c = s(0.35, 1);
      return p({ brasG: [1.6 + c * 0.8, 0.5], brasD: [1.6 - c * 0.8, 0.5], buste: [0, c * 0.25], y: Math.abs(c) * 0.25, jambeG: c * 0.3, jambeD: -c * 0.3, tete: [0, 0, c * 0.15] });
    }
    case "lit": // lit un livre tenu à deux mains
      return p({ brasG: [1.1, 0, 0.45], brasD: [1.1, 0, 0.45], tete: [0.28, 0, 0], buste: [0.06, 0] });
    case "ecoute": // oreille collée à une porte
      return p({ buste: [0.25, 0], brasD: [2.2, 0, 0.55], brasG: [1.2, 0, 0.2], tete: [0.1, 0, 0.35] });
    case "tremble":
      return p({ brasG: [0.9 + s(1.7, 0.08), 0, 0.6], brasD: [0.9 + s(1.7, 0.08, 1), 0, 0.6], tete: [0, 0, s(1.3, 0.04)], buste: [0.05, 0] });
    case "saute":
      return p({ y: Math.abs(s(0.17, 0.75)), brasG: [0.4, 0.5 + s(0.17, 0.3)], brasD: [0.4, 0.5 + s(0.17, 0.3)], jambeG: s(0.17, 0.2), jambeD: -s(0.17, 0.2) });
    default:
      return BASE;
  }
};

const mix = (a: number, b: number, k: number) => a + (b - a) * k;
const mix2 = (a: [number, number], b: [number, number], k: number): [number, number] => [mix(a[0], b[0], k), mix(a[1], b[1], k)];
const mixB = (a: Bras, b: Bras, k: number): Bras => [mix(a[0], b[0], k), mix(a[1], b[1], k), mix(a[2] ?? 0, b[2] ?? 0, k)];

/** Fondu entre deux poses (k = 0 → a, k = 1 → b). */
export const melange = (a: Pose, b: Pose, k: number): Pose => ({
  brasG: mixB(a.brasG, b.brasG, k),
  brasD: mixB(a.brasD, b.brasD, k),
  jambeG: mix(a.jambeG, b.jambeG, k),
  jambeD: mix(a.jambeD, b.jambeD, k),
  buste: mix2(a.buste, b.buste, k),
  tete: [mix(a.tete[0], b.tete[0], k), mix(a.tete[1], b.tete[1], k), mix(a.tete[2], b.tete[2], k)],
  y: mix(a.y, b.y, k),
  couche: mix(a.couche, b.couche, k),
  avance: mix(a.avance, b.avance, k),
});
