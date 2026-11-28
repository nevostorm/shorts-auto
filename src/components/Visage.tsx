import React from "react";
import { RoundedBox } from "@react-three/drei";
import type { Expression } from "../types";
import { PasseCtx } from "./Personnage";

// Visage « dessiné » à plat sur l'avant de la tête, façon Roblox.
// Géométrie simple uniquement : aucune image externe, donc 100 % automatisable.

type Props = { expression: Expression; z: number; opacite: number; regard?: number };

const NOIR = "#161616";

const Mat: React.FC<{ color: string; opacite: number }> = ({ color, opacite }) => {
  const { prepass } = React.useContext(PasseCtx);
  // le visage n'écrit pas dans la profondeur : il reste visible sur la tête translucide
  if (prepass) return <meshBasicMaterial colorWrite={false} depthWrite={false} />;
  return <meshBasicMaterial color={color} transparent opacity={opacite} depthWrite={false} toneMapped={false} polygonOffset polygonOffsetFactor={-2} />;
};

const Oeil: React.FC<{ x: number; taille: number; pupille: number; opacite: number; regard: number; plisse?: boolean }> = ({
  x,
  taille,
  pupille,
  opacite,
  regard,
  plisse,
}) =>
  plisse ? (
    // œil fermé en arc (rire)
    <mesh position={[x, 0.08, 0]}>
      <torusGeometry args={[0.1, 0.028, 8, 24, Math.PI]} />
      <Mat color={NOIR} opacite={opacite} />
    </mesh>
  ) : (
    <group position={[x, 0.08, 0]}>
      <mesh>
        <circleGeometry args={[taille + 0.028, 40]} />
        <Mat color={NOIR} opacite={opacite} />
      </mesh>
      <mesh position={[0, 0, 0.001]}>
        <circleGeometry args={[taille, 40]} />
        <Mat color="#ffffff" opacite={opacite} />
      </mesh>
      <mesh position={[regard * taille * 0.35, -0.01, 0.002]}>
        <circleGeometry args={[pupille, 32]} />
        <Mat color={NOIR} opacite={opacite} />
      </mesh>
      {/* reflet : donne vie au regard */}
      <mesh position={[regard * taille * 0.35 + pupille * 0.45, pupille * 0.45, 0.003]}>
        <circleGeometry args={[Math.max(0.012, pupille * 0.32), 16]} />
        <Mat color="#ffffff" opacite={opacite} />
      </mesh>
    </group>
  );

const Sourcil: React.FC<{ x: number; angle: number; y: number; opacite: number }> = ({ x, angle, y, opacite }) => (
  <group position={[x, y, 0.004]} rotation={[0, 0, angle]}>
    <RoundedBox args={[0.24, 0.055, 0.005]} radius={0.0025} smoothness={2}>
      <Mat color={NOIR} opacite={opacite} />
    </RoundedBox>
  </group>
);

// Bouche ouverte en demi-disque (sourire ou cri), intérieur rouge.
const BoucheOuverte: React.FC<{ largeur: number; y: number; vers: "bas" | "haut"; opacite: number }> = ({
  largeur,
  y,
  vers,
  opacite,
}) => (
  <group position={[0, y, 0]} rotation={[0, 0, vers === "bas" ? 0 : Math.PI]}>
    <mesh>
      <circleGeometry args={[largeur + 0.025, 40, Math.PI, Math.PI]} />
      <Mat color={NOIR} opacite={opacite} />
    </mesh>
    <mesh position={[0, -0.012, 0.001]}>
      <circleGeometry args={[largeur * 0.92, 40, Math.PI, Math.PI]} />
      <Mat color="#7a1d22" opacite={opacite} />
    </mesh>
    <mesh position={[0, -largeur * 0.55, 0.002]}>
      <circleGeometry args={[largeur * 0.45, 32, 0, Math.PI]} />
      <Mat color="#e0525b" opacite={opacite} />
    </mesh>
  </group>
);

const Arc: React.FC<{ rayon: number; y: number; sourire: boolean; opacite: number }> = ({ rayon, y, sourire, opacite }) => (
  <mesh position={[0, y, 0]} rotation={[0, 0, sourire ? Math.PI : 0]}>
    <torusGeometry args={[rayon, 0.03, 8, 32, Math.PI]} />
    <Mat color={NOIR} opacite={opacite} />
  </mesh>
);

const Joues: React.FC<{ opacite: number }> = ({ opacite }) => (
  <>
    {[-0.36, 0.36].map((x) => (
      <mesh key={x} position={[x, -0.12, 0]}>
        <circleGeometry args={[0.08, 24]} />
        <Mat color="#ff8a8a" opacite={0.35 * opacite} />
      </mesh>
    ))}
  </>
);

export const Visage: React.FC<Props> = ({ expression, z, opacite: o, regard = 0 }) => (
  <group position={[0, 0, z]}>
    {expression === "neutre" && (
      <>
        <Oeil x={-0.23} taille={0.12} pupille={0.065} opacite={o} regard={regard} />
        <Oeil x={0.23} taille={0.12} pupille={0.065} opacite={o} regard={regard} />
        <Sourcil x={-0.23} angle={0.05} y={0.31} opacite={o} />
        <Sourcil x={0.23} angle={-0.05} y={0.31} opacite={o} />
        <Arc rayon={0.1} y={-0.15} sourire opacite={o} />
      </>
    )}
    {expression === "content" && (
      <>
        <Oeil x={-0.23} taille={0.12} pupille={0.065} opacite={o} regard={regard} />
        <Oeil x={0.23} taille={0.12} pupille={0.065} opacite={o} regard={regard} />
        <Sourcil x={-0.23} angle={0.12} y={0.34} opacite={o} />
        <Sourcil x={0.23} angle={-0.12} y={0.34} opacite={o} />
        <BoucheOuverte largeur={0.15} y={-0.13} vers="bas" opacite={o} />
        <Joues opacite={o} />
      </>
    )}
    {expression === "peur" && (
      <>
        <Oeil x={-0.23} taille={0.15} pupille={0.035} opacite={o} regard={regard} />
        <Oeil x={0.23} taille={0.15} pupille={0.035} opacite={o} regard={regard} />
        {/* sourcils relevés vers le centre = inquiétude */}
        <Sourcil x={-0.23} angle={0.35} y={0.37} opacite={o} />
        <Sourcil x={0.23} angle={-0.35} y={0.37} opacite={o} />
        <BoucheOuverte largeur={0.1} y={-0.28} vers="haut" opacite={o} />
      </>
    )}
    {expression === "surpris" && (
      <>
        <Oeil x={-0.23} taille={0.15} pupille={0.055} opacite={o} regard={regard} />
        <Oeil x={0.23} taille={0.15} pupille={0.055} opacite={o} regard={regard} />
        <Sourcil x={-0.23} angle={0.1} y={0.4} opacite={o} />
        <Sourcil x={0.23} angle={-0.1} y={0.4} opacite={o} />
        <mesh position={[0, -0.25, 0]}>
          <circleGeometry args={[0.085, 32]} />
          <Mat color={NOIR} opacite={o} />
        </mesh>
        <mesh position={[0, -0.25, 0.001]}>
          <circleGeometry args={[0.06, 32]} />
          <Mat color="#7a1d22" opacite={o} />
        </mesh>
      </>
    )}
    {expression === "colere" && (
      <>
        <Oeil x={-0.23} taille={0.11} pupille={0.07} opacite={o} regard={regard} />
        <Oeil x={0.23} taille={0.11} pupille={0.07} opacite={o} regard={regard} />
        {/* sourcils abaissés vers le centre = colère */}
        <Sourcil x={-0.22} angle={-0.45} y={0.25} opacite={o} />
        <Sourcil x={0.22} angle={0.45} y={0.25} opacite={o} />
        <Arc rayon={0.11} y={-0.3} sourire={false} opacite={o} />
      </>
    )}
    {expression === "triste" && (
      <>
        <Oeil x={-0.23} taille={0.12} pupille={0.07} opacite={o} regard={regard} />
        <Oeil x={0.23} taille={0.12} pupille={0.07} opacite={o} regard={regard} />
        <Sourcil x={-0.23} angle={0.28} y={0.33} opacite={o} />
        <Sourcil x={0.23} angle={-0.28} y={0.33} opacite={o} />
        <Arc rayon={0.1} y={-0.3} sourire={false} opacite={o} />
        {/* larme */}
        <mesh position={[0.3, -0.06, 0.003]}>
          <circleGeometry args={[0.035, 16]} />
          <Mat color="#6cc4ff" opacite={o} />
        </mesh>
      </>
    )}
    {expression === "rire" && (
      <>
        <Oeil x={-0.23} taille={0.12} pupille={0.06} opacite={o} regard={0} plisse />
        <Oeil x={0.23} taille={0.12} pupille={0.06} opacite={o} regard={0} plisse />
        <Sourcil x={-0.23} angle={0.15} y={0.33} opacite={o} />
        <Sourcil x={0.23} angle={-0.15} y={0.33} opacite={o} />
        <BoucheOuverte largeur={0.19} y={-0.1} vers="bas" opacite={o} />
        <Joues opacite={o} />
      </>
    )}
  </group>
);
