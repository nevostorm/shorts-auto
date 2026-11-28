import React from "react";
import { useCurrentFrame } from "remotion";
import type { Anim, Expression, Tenue } from "../types";
import { Visage } from "./Visage";

// Personnage en blocs (proportions type Roblox R6).
// Pieds en y = 0 ; centre de la tête en y = HAUTEUR_TETE.
export const HAUTEUR_TETE = 4.6;

type Props = {
  tenue: Tenue;
  expression: Expression;
  position: [number, number, number];
  rotationY: number; // radians
  anim: Anim;
  opacite: number;
};

const Bloc: React.FC<{
  taille: [number, number, number];
  position: [number, number, number];
  couleur: string;
  opacite: number;
  rotation?: [number, number, number];
}> = ({ taille, position, couleur, opacite, rotation }) => (
  <mesh position={position} rotation={rotation} castShadow={opacite > 0.99}>
    <boxGeometry args={taille} />
    <meshStandardMaterial
      color={couleur}
      roughness={0.85}
      transparent={opacite < 1}
      opacity={opacite}
      depthWrite={opacite > 0.99}
    />
  </mesh>
);

export const Personnage: React.FC<Props> = ({ tenue, expression, position, rotationY, anim, opacite }) => {
  const frame = useCurrentFrame();
  if (opacite <= 0.001) return null;

  const peau = tenue.peau ?? "#eab892";
  const haut = tenue.haut ?? "#348ed7";
  const bas = tenue.bas ?? "#23283c";

  // Petites animations procédurales
  const respire = Math.sin(frame / 12) * 0.03;
  const tremble = anim === "tremble" ? Math.sin(frame * 2.1) * 0.06 : 0;
  const saut = anim === "saute" ? Math.abs(Math.sin(frame / 6)) * 0.6 : 0;
  const bras = anim === "bras-leves" ? -2.6 : anim === "tremble" ? -0.5 + Math.sin(frame * 1.7) * 0.1 : Math.sin(frame / 15) * 0.05;

  return (
    <group position={[position[0] + tremble, position[1] + saut, position[2]]} rotation={[0, rotationY, 0]}>
      {/* Jambes */}
      <Bloc taille={[0.95, 2, 1]} position={[-0.5, 1, 0]} couleur={bas} opacite={opacite} />
      <Bloc taille={[0.95, 2, 1]} position={[0.5, 1, 0]} couleur={bas} opacite={opacite} />
      {/* Torse */}
      <Bloc taille={[2, 2, 1]} position={[0, 3 + respire, 0]} couleur={haut} opacite={opacite} />
      {/* Bras (pivot à l'épaule) */}
      {[-1.53, 1.53].map((x) => (
        <group key={x} position={[x, 3.9 + respire, 0]} rotation={[0, 0, x < 0 ? -bras * 0.25 : bras * 0.25]}>
          <group rotation={[bras, 0, 0]}>
            <Bloc taille={[0.95, 2, 1]} position={[0, -0.9, 0]} couleur={haut} opacite={opacite} />
            <Bloc taille={[0.9, 0.35, 0.95]} position={[0, -1.75, 0]} couleur={peau} opacite={opacite} />
          </group>
        </group>
      ))}
      {/* Tête */}
      <group position={[0, HAUTEUR_TETE + respire, 0]}>
        <Bloc taille={[1.2, 1.2, 1.2]} position={[0, 0, 0]} couleur={peau} opacite={opacite} />
        {tenue.cheveux !== null && (
          <>
            <Bloc taille={[1.3, 0.35, 1.3]} position={[0, 0.62, -0.02]} couleur={tenue.cheveux ?? "#4a2f1d"} opacite={opacite} />
            <Bloc taille={[1.3, 0.8, 0.3]} position={[0, 0.25, -0.52]} couleur={tenue.cheveux ?? "#4a2f1d"} opacite={opacite} />
          </>
        )}
        <Visage expression={expression} z={0.601} opacite={opacite} />
      </group>
    </group>
  );
};
