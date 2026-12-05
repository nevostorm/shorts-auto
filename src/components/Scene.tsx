import React, { useLayoutEffect } from "react";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { Bloom, EffectComposer, N8AO, SMAA, Vignette } from "@react-three/postprocessing";
import { Easing, interpolate, random, useCurrentFrame, useVideoConfig } from "remotion";
import type { Anim, Cadrage, MotCalcule, Mouvement, ObjetDansPlan, PersonnageDansPlan, PlanCalcule, Script } from "../types";
import { Personnage, HAUTEUR_TETE } from "./Personnage";
import { Objet } from "./Objets";
import { melange, poseDe, rebondi } from "./poses";
import { DECORS } from "../decors";

type V3 = [number, number, number];

/* ====================== Personnages : état à chaque image ====================== */

const lisse = (k: number) => k * k * (3 - 2 * k);
const borne = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));

type Etat = { pos: V3; rotY: number; anim: Anim; enMouvement: boolean };

/** Position d'un objet à l'image f du plan (objets qui se déplacent : pigeon…). Même calcul dans blender/plan.py. */
export const positionObjet = (o: ObjetDansPlan, f: number, duree: number): [number, number, number] => {
  const p = o.position;
  const d = o.deplacement;
  if (!d) return p;
  const d0 = (d.debut ?? 0) * duree;
  const d1 = (d.fin ?? 0.85) * duree;
  const k = lisse(borne((f - d0) / Math.max(1, d1 - d0)));
  const bond = d.sautille && f >= d0 && f < d1 ? 0.15 * Math.abs(Math.sin(f * 0.55)) : 0;
  return [p[0] + (d.vers[0] - p[0]) * k, p[1] + (d.vers[1] - p[1]) * k + bond, p[2] + (d.vers[2] - p[2]) * k];
};

/** Position, orientation et geste d'un personnage à l'image f du plan. */
const etatA = (p: PersonnageDansPlan, f: number, duree: number, tous: PersonnageDansPlan[], profondeur = 0): Etat => {
  const depart = (p.position ?? [0, 0, 0]) as V3;
  let pos = depart;
  let enMouvement = false;
  let rotMouvement: number | null = null;
  let animMouvement: Anim | null = null;
  if (p.deplacement) {
    const d0 = (p.deplacement.debut ?? 0) * duree;
    const d1 = (p.deplacement.fin ?? 0.85) * duree;
    const k = lisse(borne((f - d0) / Math.max(1, d1 - d0)));
    const v = p.deplacement.vers;
    pos = [depart[0] + (v[0] - depart[0]) * k, depart[1] + (v[1] - depart[1]) * k, depart[2] + (v[2] - depart[2]) * k];
    enMouvement = f >= d0 && f < d1;
    if (enMouvement) {
      rotMouvement = Math.atan2(v[0] - depart[0], v[2] - depart[2]);
      animMouvement = p.deplacement.anim ?? "marche";
    }
  }
  const reacA = p.reaction ? p.reaction.a * duree : Infinity;
  const animBase: Anim = f >= reacA && p.reaction?.anim ? p.reaction.anim : p.anim ?? "idle";
  let rotY = ((p.rotationY ?? 0) * Math.PI) / 180;
  if (p.regardeVers && profondeur === 0) {
    const autre = tous.find((x) => x.id === p.regardeVers);
    if (autre) {
      const pa = etatA(autre, f, duree, tous, 1).pos;
      rotY = Math.atan2(pa[0] - pos[0], pa[2] - pos[2]);
    }
  }
  return { pos, rotY: rotMouvement ?? rotY, anim: animMouvement ?? animBase, enMouvement };
};

/** Angle moyen (pour lisser les demi-tours). */
const angleLisse = (angles: number[]) => Math.atan2(
  angles.reduce((s, a) => s + Math.sin(a), 0),
  angles.reduce((s, a) => s + Math.cos(a), 0)
);

/* ====================== Caméra ====================== */

type Preset = { dist: number; h: number; vise: number; az: number; fov: number };

const CADRAGES: Record<Exclude<Cadrage, "epaule">, Preset> = {
  large: { dist: 13, h: 3.6, vise: 3.2, az: 0, fov: 55 },
  moyen: { dist: 7.5, h: 4.3, vise: 3.9, az: 0, fov: 50 },
  "gros-plan": { dist: 4.3, h: 4.8, vise: 4.62, az: 0, fov: 45 },
  "tres-gros-plan": { dist: 3.2, h: 4.75, vise: 4.7, az: 0, fov: 38 },
  plongee: { dist: 7.5, h: 12, vise: 2.4, az: 0, fov: 50 },
  "contre-plongee": { dist: 5.2, h: 0.8, vise: 4.3, az: 0, fov: 60 },
  profil: { dist: 7.5, h: 4.3, vise: 3.9, az: 90, fov: 50 },
  "trois-quarts": { dist: 8, h: 4.7, vise: 3.8, az: 35, fov: 50 },
  dos: { dist: 9.5, h: 5.8, vise: 3.8, az: 180, fov: 50 },
  decor: { dist: 22, h: 8.5, vise: 4, az: 0, fov: 55 },
  objet: { dist: 3.4, h: 1.6, vise: 0, az: 0, fov: 40 },
};

const Camera: React.FC<{ position: V3; cible: V3; fov: number }> = ({ position, cible, fov }) => {
  const { camera } = useThree();
  useLayoutEffect(() => {
    camera.position.set(...position);
    camera.lookAt(...cible);
    // @ts-expect-error fov existe sur PerspectiveCamera
    camera.fov = fov;
    camera.updateProjectionMatrix();
  }, [camera, position, cible, fov]);
  return null;
};

const calculerCamera = (
  plan: PlanCalcule,
  f: number,
  etats: Map<string, Etat>,
  tailles: Map<string, number>
): { position: V3; cible: V3; fov: number } => {
  const k = borne(f / Math.max(1, plan.duree));
  const mvt: Mouvement = plan.mouvement ?? "avant";
  const positions = [...etats.values()].map((e) => e.pos);
  const centre: V3 = positions.length
    ? ([0, 1, 2].map((i) => positions.reduce((s, p) => s + p[i], 0) / positions.length) as V3)
    : [0, 0, 0];

  // secousse (mouvement "secousse", ou impact au début d'un "choc")
  const amp = mvt === "secousse" ? 0.1 : mvt === "choc" ? 0.25 * Math.max(0, 1 - f / 14) : 0;
  const tremble: V3 = [
    (random(`sx${f}`) - 0.5) * amp,
    (random(`sy${f}`) - 0.5) * amp,
    0,
  ];

  /* Par-dessus l'épaule : derrière `epauleDe`, cadré sur `cible`. */
  if (plan.cadrage === "epaule") {
    const de = etats.get(plan.epauleDe ?? "")?.pos ?? centre;
    const vers = etats.get(plan.cible ?? "")?.pos ?? [...etats.entries()].find(([id]) => id !== plan.epauleDe)?.[1].pos ?? centre;
    let dx = de[0] - vers[0];
    let dz = de[2] - vers[2];
    const n = Math.hypot(dx, dz) || 1;
    dx /= n;
    dz /= n;
    // loin derrière l'épaule, décalé sur le côté, focale serrée :
    // l'épaule du premier personnage reste au bord de l'image, l'interlocuteur au centre
    const recul = 5.2 * (1 - 0.06 * lisse(k));
    const cote = 2.3;
    const position: V3 = [de[0] + dx * recul + dz * cote + tremble[0], 5.5 + tremble[1], de[2] + dz * recul - dx * cote];
    const tCible = tailles.get(plan.cible ?? "") ?? 1;
    return { position, cible: [vers[0], vers[1] + 4.2 * tCible, vers[2]], fov: 36 };
  }

  const pr = CADRAGES[plan.cadrage];
  let cible: V3 = centre;
  let azBase = 0;
  const visee = plan.cible ? etats.get(plan.cible) : etats.size === 1 ? [...etats.values()][0] : undefined;
  if (visee) {
    cible = visee.pos;
    azBase = visee.rotY;
  }
  if (plan.cadrage === "objet" && plan.objets?.length) {
    // sans cibleObjet : on vise le centre de tous les objets (ex. une paire côte à côte)
    const os = plan.cibleObjet !== undefined ? [plan.objets[plan.cibleObjet]] : plan.objets;
    cible = [0, 1, 2].map((i) => os.reduce((t, o) => t + o.position[i], 0) / os.length) as V3;
    azBase = 0;
  }

  let dist = pr.dist;
  // personnage visé plus petit (enfant) : la caméra s'abaisse et se rapproche d'autant
  const echelle = visee ? tailles.get(plan.cible ?? [...etats.keys()][0]) ?? 1 : 1;
  // plusieurs personnages sans cible : on recule assez pour que tout le groupe tienne
  // dans la largeur (étroite) du format vertical
  if (!visee && etats.size > 1 && plan.cadrage !== "objet") {
    const demiLarg = Math.max(...positions.map((p) => Math.hypot(p[0] - centre[0], p[2] - centre[2]))) + 1.9;
    const demiFovH = Math.atan(Math.tan(((pr.fov / 2) * Math.PI) / 180) * (9 / 16));
    dist = Math.max(dist, demiLarg / Math.tan(demiFovH));
  }
  let az = pr.az;
  let h = plan.cadrage === "objet" ? pr.h : pr.h * echelle;
  let vise = plan.cadrage === "objet" ? pr.vise : pr.vise * echelle;
  if (echelle < 1 && plan.cadrage !== "decor") dist *= Math.max(0.55, echelle);
  dist *= plan.zoom ?? 1;
  let decalage = 0;
  switch (mvt) {
    case "avant":
      dist *= 1 - 0.12 * Easing.out(Easing.quad)(k);
      break;
    case "arriere":
      dist *= 0.82 + 0.22 * Easing.out(Easing.quad)(k);
      break;
    case "orbite":
      az += -18 + 36 * lisse(k);
      break;
    case "panoramique":
      decalage = -2.5 + 5 * lisse(k);
      break;
    case "choc":
      dist *= 1 + 1.4 * Math.pow(1 - borne(f / 7), 3);
      break;
    case "monte":
      h += 3 * lisse(k);
      vise += 0.8 * lisse(k);
      break;
    default:
      break;
  }
  const a = azBase + (az * Math.PI) / 180;
  const sx = Math.sin(a);
  const sz = Math.cos(a);
  const objet = plan.cadrage === "objet";
  const position: V3 = [
    cible[0] + sx * dist + tremble[0],
    (objet ? cible[1] : 0) + h + tremble[1],
    cible[2] + sz * dist + tremble[2],
  ];
  // le panoramique décale le point visé perpendiculairement à l'axe caméra
  const vue: V3 = [cible[0] + sz * decalage, (objet ? cible[1] : 0) + vise, cible[2] - sx * decalage];
  return { position, cible: vue, fov: pr.fov };
};

/* ====================== Scène ====================== */

const FONDU = 8; // images de transition entre deux gestes

export const Scene: React.FC<{ plan: PlanCalcule; script: Script; mots: MotCalcule[] }> = ({ plan, script, mots }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const nuit = !!DECORS[plan.decor]?.nuit;

  // ouverture de bouche : suit les mots prononcés pendant ce plan
  const abs = plan.debut + frame;
  const motActif = mots.find((m) => abs >= m.debut && abs < m.debut + m.duree);
  const parole = motActif ? 0.35 + 0.65 * Math.abs(Math.sin(((abs - motActif.debut) / Math.max(4, motActif.duree)) * Math.PI)) : 0;
  // 0 → 1 : part des images voisines (±9) où un mot est prononcé (gestes des mains pendant la parole) ; = parle_lisse de plan.py
  let nParle = 0;
  for (let d = -9; d <= 9; d++) {
    const a = abs + d;
    if (mots.some((m) => a >= m.debut && a < m.debut + m.duree)) nParle++;
  }
  const parleLisse = lisse(nParle / 19);

  const etats = new Map<string, Etat>();
  plan.personnages.forEach((p) => etats.set(p.id, etatA(p, frame, plan.duree, plan.personnages)));
  const tailles = new Map(plan.personnages.map((p) => [p.id, p.taille ?? script.personnages[p.id]?.taille ?? 1] as [string, number]));
  const cam = calculerCamera(plan, frame, etats, tailles);

  return (
    <ThreeCanvas
      width={width}
      height={height}
      shadows
      gl={{ antialias: true, powerPreference: "high-performance" }}
      camera={{ fov: 50, near: 0.1, far: 300 }}
    >
      <Camera {...cam} />
      {DECORS[plan.decor]?.rendu(plan.texteDecor)}
      {plan.objets?.map((o, i) => (
        <group key={i} position={positionObjet(o, frame, plan.duree)} rotation={[0, ((o.rotationY ?? 0) * Math.PI) / 180, 0]} scale={o.taille ?? 1}>
          <Objet type={o.type} couleur={o.couleur} />
        </group>
      ))}
      {plan.personnages.map((p) => {
        const e = etats.get(p.id)!;
        // fondu de pose quand le geste change (début/fin de marche, réaction…)
        let pose = poseDe(e.anim, frame, p.id.length);
        for (let d = 1; d <= FONDU; d++) {
          const avant = etatA(p, frame - d, plan.duree, plan.personnages).anim;
          if (frame - d >= 0 && avant !== e.anim) {
            pose = melange(poseDe(avant, frame, p.id.length), pose, rebondi((d - 0.5) / FONDU));
            break;
          }
        }
        // orientation lissée (demi-tours progressifs)
        const rotY = angleLisse(
          [0, 2, 4, 6].map((d) => etatA(p, Math.max(0, frame - d), plan.duree, plan.personnages).rotY)
        );
        const opacite = p.fondu
          ? interpolate(frame, [plan.duree * 0.15, plan.duree * 0.75], [p.fondu.de, p.fondu.a], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            })
          : p.opacite ?? 1;
        const bascule = p.reaction?.expression ? Math.round(p.reaction.a * plan.duree) : null;
        const expression = bascule !== null && frame >= bascule ? p.reaction!.expression! : p.expression ?? "neutre";
        const pop = bascule !== null && frame >= bascule ? frame - bascule : frame;
        const graine = [...p.id].reduce((s, c) => s + c.charCodeAt(0), 0);
        return (
          <Personnage
            key={p.id}
            graine={graine}
            parole={p.parle || plan.parlant === p.id ? parole : 0}
            gesteParole={p.parle || plan.parlant === p.id ? parleLisse : 0}
            pop={pop}
            regard={p.regard}
            tenue={p.taille ? { ...(script.personnages[p.id] ?? {}), taille: p.taille } : script.personnages[p.id] ?? {}}
            expression={expression}
            position={e.pos}
            rotationY={rotY}
            anim={e.anim}
            pose={pose}
            tient={p.tient}
            couleurObjet={p.couleurObjet}
            opacite={opacite}
          />
        );
      })}
      {/* Post-traitement : occlusion ambiante (profondeur), halo des lumières, vignette */}
      <EffectComposer multisampling={0}>
        <N8AO aoRadius={1.5} intensity={nuit ? 2.2 : 1.6} distanceFalloff={1} quality="high" halfRes={false} />
        <Bloom intensity={nuit ? 0.9 : 0.2} luminanceThreshold={0.8} mipmapBlur />
        <Vignette offset={0.35} darkness={nuit ? 0.45 : 0.22} />
        <SMAA />
      </EffectComposer>
    </ThreeCanvas>
  );
};

export { HAUTEUR_TETE };
