import React, { useLayoutEffect, useMemo } from "react";
import { RoundedBox } from "@react-three/drei";
import { useThree } from "@react-three/fiber";
import { random } from "remotion";
import * as THREE from "three";

// Briques communes à tous les décors : ciel, lumière, mobilier urbain.

export type V3 = [number, number, number];

export const Bloc: React.FC<{
  t: V3;
  p?: V3;
  c: string;
  r?: number;
  rot?: V3;
  rugosite?: number;
  metal?: number;
  emissif?: string;
  ombre?: boolean;
}> = ({ t, p = [0, 0, 0], c, r = 0.06, rot, rugosite = 0.85, metal = 0, emissif, ombre = true }) => (
  <RoundedBox
    args={t}
    radius={Math.min(r, Math.min(...t) / 2 - 0.001)}
    smoothness={3}
    position={p}
    rotation={rot}
    castShadow={ombre}
    receiveShadow
  >
    <meshStandardMaterial
      color={c}
      roughness={rugosite}
      metalness={metal}
      emissive={emissif ?? "#000000"}
      emissiveIntensity={emissif ? 1.4 : 0}
    />
  </RoundedBox>
);

/** Ciel en dégradé vertical + brouillard assorti à l'horizon. */
export const Ciel: React.FC<{ haut: string; horizon: string; brouillard: [number, number] }> = ({
  haut,
  horizon,
  brouillard,
}) => {
  const { scene } = useThree();
  const texture = useMemo(() => {
    const c = document.createElement("canvas");
    c.width = 4;
    c.height = 512;
    const g = c.getContext("2d")!;
    const d = g.createLinearGradient(0, 0, 0, 512);
    d.addColorStop(0, haut);
    d.addColorStop(0.75, horizon);
    d.addColorStop(1, horizon);
    g.fillStyle = d;
    g.fillRect(0, 0, 4, 512);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  }, [haut, horizon]);
  useLayoutEffect(() => {
    scene.background = texture;
    scene.fog = new THREE.Fog(horizon, brouillard[0], brouillard[1]);
  }, [scene, texture, horizon, brouillard]);
  return null;
};

/** Éclairage de jour : soleil chaud + ciel bleuté, ombres douces. */
export const LumiereJour: React.FC = () => (
  <>
    <hemisphereLight args={["#dfefff", "#9a8f80", 1.25]} />
    <directionalLight
      position={[14, 24, 18]}
      intensity={2.6}
      color="#fff3df"
      castShadow
      shadow-mapSize={[2048, 2048]}
      shadow-bias={-0.0004}
      shadow-normalBias={0.03}
      shadow-radius={6}
      shadow-camera-left={-22}
      shadow-camera-right={22}
      shadow-camera-top={22}
      shadow-camera-bottom={-22}
      shadow-camera-far={80}
    />
  </>
);

/** Éclairage de nuit : lune froide + lumière d'appoint sur les personnages. */
export const LumiereNuit: React.FC = () => (
  <>
    <hemisphereLight args={["#5b6ea8", "#15161f", 0.9]} />
    <directionalLight
      position={[-12, 22, 14]}
      intensity={0.9}
      color="#a9bcff"
      castShadow
      shadow-mapSize={[2048, 2048]}
      shadow-bias={-0.0004}
      shadow-normalBias={0.03}
      shadow-radius={8}
      shadow-camera-left={-22}
      shadow-camera-right={22}
      shadow-camera-top={22}
      shadow-camera-bottom={-22}
    />
    <pointLight position={[0, 7.5, 7]} intensity={55} distance={24} color="#cfd9ff" />
  </>
);

/* ---------- Mobilier urbain ---------- */

export const Lampadaire: React.FC<{ p: V3; nuit: boolean; cote?: 1 | -1 }> = ({ p, nuit, cote = 1 }) => (
  <group position={p}>
    <Bloc t={[0.5, 0.4, 0.5]} p={[0, 0.2, 0]} c="#2c3038" r={0.08} rugosite={0.4} metal={0.4} />
    <Bloc t={[0.22, 6.4, 0.22]} p={[0, 3.3, 0]} c="#2c3038" r={0.08} rugosite={0.4} metal={0.4} />
    <Bloc t={[1.4, 0.16, 0.16]} p={[cote * 0.6, 6.45, 0]} c="#2c3038" r={0.06} rugosite={0.4} metal={0.4} />
    <Bloc
      t={[0.7, 0.32, 0.55]}
      p={[cote * 1.15, 6.3, 0]}
      c={nuit ? "#fff0c2" : "#dcdcdc"}
      emissif={nuit ? "#ffd98a" : undefined}
      r={0.1}
      ombre={false}
    />
    {nuit && <pointLight position={[cote * 1.15, 5.8, 0]} intensity={30} distance={16} decay={1.6} color="#ffcf8a" />}
  </group>
);

export const Arbre: React.FC<{ p: V3; seed: number }> = ({ p, seed }) => {
  const vert = ["#4caf50", "#5bb84a", "#3f9e47"][Math.floor(random(`a${seed}`) * 3)];
  const h = 1 + random(`ah${seed}`) * 0.6;
  return (
    <group position={p} scale={h}>
      <Bloc t={[0.45, 2.6, 0.45]} p={[0, 1.3, 0]} c="#7a5536" r={0.1} />
      <Bloc t={[2.6, 1.8, 2.6]} p={[0, 3.2, 0]} c={vert} r={0.45} />
      <Bloc t={[1.9, 1.3, 1.9]} p={[0.15, 4.4, -0.1]} c={vert} r={0.4} />
      {/* bac au pied */}
      <Bloc t={[1.3, 0.25, 1.3]} p={[0, 0.12, 0]} c="#6d6a66" r={0.06} />
    </group>
  );
};

export const Buisson: React.FC<{ p: V3 }> = ({ p }) => (
  <group position={p}>
    <Bloc t={[1.6, 0.9, 1.0]} p={[0, 0.45, 0]} c="#4a9e45" r={0.35} />
    <Bloc t={[1.0, 0.7, 0.9]} p={[0.5, 0.75, 0.05]} c="#56ad4e" r={0.3} />
  </group>
);

export const Banc: React.FC<{ p: V3; rotY?: number }> = ({ p, rotY = 0 }) => (
  <group position={p} rotation={[0, rotY, 0]}>
    <Bloc t={[2.4, 0.12, 0.7]} p={[0, 0.85, 0]} c="#9b6a3f" r={0.04} />
    <Bloc t={[2.4, 0.6, 0.12]} p={[0, 1.25, -0.32]} c="#9b6a3f" r={0.04} />
    {[-1, 1].map((x) => (
      <Bloc key={x} t={[0.12, 0.85, 0.6]} p={[x, 0.42, 0]} c="#2c3038" r={0.03} metal={0.4} rugosite={0.4} />
    ))}
  </group>
);

export const Poubelle: React.FC<{ p: V3 }> = ({ p }) => (
  <group position={p}>
    <Bloc t={[0.7, 1.0, 0.7]} p={[0, 0.5, 0]} c="#2e7d4f" r={0.12} />
    <Bloc t={[0.78, 0.12, 0.78]} p={[0, 1.04, 0]} c="#24613d" r={0.05} />
  </group>
);

export const Voiture: React.FC<{ p: V3; seed: number; rotY?: number }> = ({ p, seed, rotY = 0 }) => {
  const couleurs = ["#e5483b", "#2f7fd8", "#f2c230", "#f4f4f4", "#3a3f4a", "#47b36b"];
  const c = couleurs[Math.floor(random(`car${seed}`) * couleurs.length)];
  return (
    <group position={p} rotation={[0, rotY, 0]}>
      <Bloc t={[2.3, 1.0, 4.4]} p={[0, 0.9, 0]} c={c} r={0.3} rugosite={0.35} metal={0.15} />
      <Bloc t={[2.0, 0.85, 2.3]} p={[0, 1.75, -0.2]} c={c} r={0.28} rugosite={0.35} metal={0.15} />
      {/* vitres */}
      <Bloc t={[2.04, 0.55, 2.0]} p={[0, 1.8, -0.2]} c="#1f2a3a" r={0.12} rugosite={0.1} metal={0.3} />
      {/* phares */}
      {[-0.75, 0.75].map((x) => (
        <Bloc key={x} t={[0.45, 0.22, 0.06]} p={[x, 1.05, 2.2]} c="#fff6d8" r={0.04} />
      ))}
      {/* roues */}
      {[-1.1, 1.1].flatMap((x) =>
        [-1.35, 1.35].map((z) => (
          <mesh key={`${x}${z}`} position={[x, 0.45, z]} rotation={[0, 0, Math.PI / 2]} castShadow>
            <cylinderGeometry args={[0.45, 0.45, 0.35, 24]} />
            <meshStandardMaterial color="#1b1b1b" roughness={0.9} />
          </mesh>
        ))
      )}
    </group>
  );
};
