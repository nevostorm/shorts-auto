import React, { useLayoutEffect } from "react";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { Bloom, EffectComposer, N8AO, SMAA, Vignette } from "@react-three/postprocessing";
import { interpolate, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import type { Cadrage, MotCalcule, PlanCalcule, Script } from "../types";
import { Personnage, HAUTEUR_TETE } from "./Personnage";
import { DECORS } from "../decors";

// Position de la caméra par rapport au personnage visé : [hauteur, recul], et hauteur visée.
const CADRAGES: Record<Cadrage, { y: number; recul: number; vise: number; fov: number }> = {
  large: { y: 3.6, recul: 13, vise: 3.2, fov: 55 },
  moyen: { y: 4.3, recul: 7.5, vise: 3.9, fov: 50 },
  "gros-plan": { y: HAUTEUR_TETE + 0.1, recul: 4.3, vise: HAUTEUR_TETE - 0.1, fov: 45 },
};

const Camera: React.FC<{ cadrage: Cadrage; cible: [number, number, number]; duree: number }> = ({
  cadrage,
  cible,
  duree,
}) => {
  const frame = useCurrentFrame();
  const { camera } = useThree();
  const c = CADRAGES[cadrage];
  // léger travelling avant sur toute la durée du plan (garde l'œil accroché)
  const avance = interpolate(frame, [0, duree], [0, c.recul * 0.12], {
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.quad),
  });
  useLayoutEffect(() => {
    camera.position.set(cible[0], c.y, cible[2] + c.recul - avance);
    camera.lookAt(cible[0], c.vise, cible[2]);
    // @ts-expect-error fov existe sur PerspectiveCamera
    camera.fov = c.fov;
    camera.updateProjectionMatrix();
  }, [camera, c, cible, avance]);
  return null;
};

export const Scene: React.FC<{ plan: PlanCalcule; script: Script; mots: MotCalcule[] }> = ({ plan, script, mots }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const nuit = !!DECORS[plan.decor]?.nuit;
  // ouverture de bouche : suit les mots prononcés pendant ce plan (frame relative au plan)
  const abs = plan.debut + frame;
  const motActif = mots.find((m) => abs >= m.debut && abs < m.debut + m.duree);
  const parole = motActif ? 0.35 + 0.65 * Math.abs(Math.sin(((abs - motActif.debut) / Math.max(4, motActif.duree)) * Math.PI)) : 0;
  // Cible de la caméra : le personnage demandé, sinon le centre du groupe.
  const vise = plan.personnages.find((p) => p.id === plan.cible);
  const pos = (p?: { position?: number[] }) => (p?.position ?? [0, 0, 0]) as [number, number, number];
  const ciblePos: [number, number, number] = vise
    ? pos(vise)
    : (pos().map((_, k) =>
        plan.personnages.reduce((s, p) => s + pos(p)[k], 0) / Math.max(1, plan.personnages.length)
      ) as [number, number, number]);

  return (
    <ThreeCanvas
      width={width}
      height={height}
      shadows
      gl={{ antialias: true, powerPreference: "high-performance" }}
      camera={{ fov: 50, near: 0.1, far: 300 }}
    >
      <Camera cadrage={plan.cadrage} cible={ciblePos} duree={plan.duree} />
      {DECORS[plan.decor]?.rendu(plan.texteDecor)}
      {plan.personnages.map((p) => {
        const opacite = p.fondu
          ? interpolate(frame, [plan.duree * 0.15, plan.duree * 0.75], [p.fondu.de, p.fondu.a], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            })
          : p.opacite ?? 1;
        const bascule = p.reaction ? Math.round(p.reaction.a * plan.duree) : null;
        const expression = bascule !== null && frame >= bascule ? p.reaction!.expression : p.expression ?? "neutre";
        const pop = bascule !== null && frame >= bascule ? frame - bascule : frame;
        const graine = [...p.id].reduce((s, c) => s + c.charCodeAt(0), 0);
        return (
          <Personnage
            key={p.id}
            graine={graine}
            parole={p.parle ? parole : 0}
            pop={pop}
            regard={p.regard}
            tenue={script.personnages[p.id] ?? {}}
            expression={expression}
            position={(p.position ?? [0, 0, 0]) as [number, number, number]}
            rotationY={((p.rotationY ?? 0) * Math.PI) / 180}
            anim={p.anim ?? "idle"}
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
