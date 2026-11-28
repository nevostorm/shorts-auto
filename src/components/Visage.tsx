import React from "react";
import type { Expression } from "../types";

// Visage "dessiné" à plat sur l'avant de la tête, façon Roblox.
// Tout est en géométrie simple : pas d'image externe, donc 100 % automatisable.

type Props = { expression: Expression; z: number; opacite: number };

const NOIR = "#1b1b1b";

const Mat: React.FC<{ color: string; opacite: number }> = ({ color, opacite }) => (
  <meshBasicMaterial color={color} transparent opacity={opacite} depthWrite={opacite > 0.99} />
);

const Oeil: React.FC<{ x: number; grand: boolean; opacite: number; pupille?: number }> = ({
  x,
  grand,
  opacite,
  pupille,
}) => (
  <group position={[x, 0.1, 0]}>
    <mesh>
      <circleGeometry args={[grand ? 0.17 : 0.13, 32]} />
      <Mat color={NOIR} opacite={opacite} />
    </mesh>
    <mesh position={[0, 0, 0.001]}>
      <circleGeometry args={[grand ? 0.14 : 0.1, 32]} />
      <Mat color="#ffffff" opacite={opacite} />
    </mesh>
    <mesh position={[0, 0, 0.002]}>
      <circleGeometry args={[pupille ?? (grand ? 0.045 : 0.06), 24]} />
      <Mat color={NOIR} opacite={opacite} />
    </mesh>
  </group>
);

const Sourcil: React.FC<{ x: number; angle: number; y?: number; opacite: number }> = ({
  x,
  angle,
  y = 0.33,
  opacite,
}) => (
  <mesh position={[x, y, 0]} rotation={[0, 0, angle]}>
    <planeGeometry args={[0.24, 0.045]} />
    <Mat color={NOIR} opacite={opacite} />
  </mesh>
);

// Arc de bouche : sourire (haut = false) ou grimace (haut = true)
const Arc: React.FC<{ rayon: number; renverse: boolean; y: number; opacite: number; rouge?: boolean }> = ({
  rayon,
  renverse,
  y,
  opacite,
}) => (
  <mesh position={[0, y, 0]} rotation={[0, 0, renverse ? 0 : Math.PI]}>
    <torusGeometry args={[rayon, 0.032, 8, 32, Math.PI]} />
    <Mat color={NOIR} opacite={opacite} />
  </mesh>
);

export const Visage: React.FC<Props> = ({ expression, z, opacite }) => {
  const o = opacite;
  return (
    <group position={[0, 0, z]}>
      {expression === "neutre" && (
        <>
          <Oeil x={-0.24} grand={false} opacite={o} />
          <Oeil x={0.24} grand={false} opacite={o} />
          <Sourcil x={-0.24} angle={0} opacite={o} />
          <Sourcil x={0.24} angle={0} opacite={o} />
          <mesh position={[0, -0.25, 0]}>
            <planeGeometry args={[0.26, 0.045]} />
            <Mat color={NOIR} opacite={o} />
          </mesh>
        </>
      )}
      {expression === "content" && (
        <>
          <Oeil x={-0.24} grand={false} opacite={o} />
          <Oeil x={0.24} grand={false} opacite={o} />
          <Sourcil x={-0.24} angle={0} y={0.36} opacite={o} />
          <Sourcil x={0.24} angle={0} y={0.36} opacite={o} />
          <Arc rayon={0.17} renverse={false} y={-0.13} opacite={o} />
        </>
      )}
      {expression === "peur" && (
        <>
          <Oeil x={-0.24} grand opacite={o} pupille={0.035} />
          <Oeil x={0.24} grand opacite={o} pupille={0.035} />
          {/* sourcils relevés vers le centre = inquiétude */}
          <Sourcil x={-0.24} angle={0.35} y={0.4} opacite={o} />
          <Sourcil x={0.24} angle={-0.35} y={0.4} opacite={o} />
          <mesh position={[0, -0.27, 0]}>
            <ringGeometry args={[0.05, 0.09, 24]} />
            <Mat color={NOIR} opacite={o} />
          </mesh>
        </>
      )}
      {expression === "surpris" && (
        <>
          <Oeil x={-0.24} grand opacite={o} />
          <Oeil x={0.24} grand opacite={o} />
          <Sourcil x={-0.24} angle={0} y={0.42} opacite={o} />
          <Sourcil x={0.24} angle={0} y={0.42} opacite={o} />
          <mesh position={[0, -0.27, 0]}>
            <circleGeometry args={[0.1, 24]} />
            <Mat color={NOIR} opacite={o} />
          </mesh>
        </>
      )}
      {expression === "colere" && (
        <>
          <Oeil x={-0.24} grand={false} opacite={o} />
          <Oeil x={0.24} grand={false} opacite={o} />
          {/* sourcils abaissés vers le centre = colère */}
          <Sourcil x={-0.24} angle={-0.4} y={0.3} opacite={o} />
          <Sourcil x={0.24} angle={0.4} y={0.3} opacite={o} />
          <Arc rayon={0.14} renverse y={-0.33} opacite={o} />
        </>
      )}
      {expression === "triste" && (
        <>
          <Oeil x={-0.24} grand={false} opacite={o} />
          <Oeil x={0.24} grand={false} opacite={o} />
          <Sourcil x={-0.24} angle={0.25} y={0.36} opacite={o} />
          <Sourcil x={0.24} angle={-0.25} y={0.36} opacite={o} />
          <Arc rayon={0.13} renverse y={-0.32} opacite={o} />
        </>
      )}
    </group>
  );
};
