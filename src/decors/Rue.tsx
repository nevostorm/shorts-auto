import React, { useMemo } from "react";
import { random } from "remotion";

// Rue qui file vers l'horizon, maisons des deux côtés. Version jour ou nuit.

const COULEURS_FACADES = ["#f2efe9", "#e9dfd0", "#d9e4ec", "#efe2c8", "#e8d6d6", "#dfe8d8"];
const COULEURS_VOLETS = ["#d9483b", "#2f6fb5", "#3f8f5a", "#e08a2e"];

const Maison: React.FC<{ x: number; z: number; seed: number; nuit: boolean; cote: 1 | -1 }> = ({
  x,
  z,
  seed,
  nuit,
  cote,
}) => {
  const h = 6 + Math.floor(random(`h${seed}`) * 3) * 2;
  const facade = COULEURS_FACADES[Math.floor(random(`f${seed}`) * COULEURS_FACADES.length)];
  const volet = COULEURS_VOLETS[Math.floor(random(`v${seed}`) * COULEURS_VOLETS.length)];
  const etages = Math.floor(h / 3);
  const faceX = x - cote * 3.01; // façade tournée vers la rue
  return (
    <group>
      <mesh position={[x, h / 2, z]} castShadow receiveShadow>
        <boxGeometry args={[6, h, 7.6]} />
        <meshStandardMaterial color={facade} roughness={0.9} />
      </mesh>
      {/* toit */}
      <mesh position={[x, h + 0.25, z]}>
        <boxGeometry args={[6.4, 0.5, 8]} />
        <meshStandardMaterial color="#7a5a4a" roughness={0.9} />
      </mesh>
      {/* fenêtres */}
      {Array.from({ length: etages }).flatMap((_, e) =>
        [-2, 2].map((dz) => {
          const allumee = nuit && random(`w${seed}-${e}-${dz}`) > 0.45;
          return (
            <group key={`${e}-${dz}`} position={[faceX, 1.8 + e * 3, z + dz]} rotation={[0, -cote * Math.PI / 2, 0]}>
              <mesh>
                <planeGeometry args={[1.4, 1.7]} />
                {allumee ? (
                  <meshBasicMaterial color="#ffd77a" />
                ) : (
                  <meshStandardMaterial color={nuit ? "#1c2333" : "#2b3a55"} roughness={0.4} />
                )}
              </mesh>
              <mesh position={[-1, 0, 0.01]}>
                <planeGeometry args={[0.5, 1.8]} />
                <meshStandardMaterial color={volet} />
              </mesh>
              <mesh position={[1, 0, 0.01]}>
                <planeGeometry args={[0.5, 1.8]} />
                <meshStandardMaterial color={volet} />
              </mesh>
            </group>
          );
        })
      )}
    </group>
  );
};

const Lampadaire: React.FC<{ x: number; z: number; nuit: boolean }> = ({ x, z, nuit }) => (
  <group position={[x, 0, z]}>
    <mesh position={[0, 3, 0]}>
      <boxGeometry args={[0.2, 6, 0.2]} />
      <meshStandardMaterial color="#2a2d33" />
    </mesh>
    <mesh position={[0, 6.1, 0]}>
      <boxGeometry args={[0.6, 0.3, 0.6]} />
      {nuit ? <meshBasicMaterial color="#fff1b8" /> : <meshStandardMaterial color="#555" />}
    </mesh>
    {nuit && <pointLight position={[0, 5.6, 0]} intensity={18} distance={14} color="#ffd9a0" />}
  </group>
);

const Arbre: React.FC<{ x: number; z: number }> = ({ x, z }) => (
  <group position={[x, 0, z]}>
    <mesh position={[0, 1.2, 0]} castShadow>
      <boxGeometry args={[0.5, 2.4, 0.5]} />
      <meshStandardMaterial color="#6b4a2f" />
    </mesh>
    <mesh position={[0, 3.2, 0]} castShadow>
      <boxGeometry args={[2.4, 2.2, 2.4]} />
      <meshStandardMaterial color="#3f9a3c" roughness={1} />
    </mesh>
  </group>
);

export const Rue: React.FC<{ nuit: boolean }> = ({ nuit }) => {
  const maisons = useMemo(
    () =>
      Array.from({ length: 9 }).flatMap((_, i) => [
        { x: -11, z: 6 - i * 8, seed: i * 2, cote: -1 as const },
        { x: 11, z: 6 - i * 8, seed: i * 2 + 1, cote: 1 as const },
      ]),
    []
  );
  const ciel = nuit ? "#0b1020" : "#8cc6f2";
  return (
    <>
      <color attach="background" args={[ciel]} />
      <fog attach="fog" args={[ciel, 25, nuit ? 70 : 110]} />
      <hemisphereLight args={[nuit ? "#4a5a8a" : "#ffffff", nuit ? "#101018" : "#8a8a8a", nuit ? 1.3 : 1.4]} />
      <directionalLight
        position={nuit ? [-10, 20, 10] : [12, 22, 14]}
        intensity={nuit ? 1.1 : 2.2}
        color={nuit ? "#9fb4ff" : "#fff6e5"}
        castShadow
        shadow-mapSize={[2048, 2048]}
        shadow-camera-left={-20}
        shadow-camera-right={20}
        shadow-camera-top={20}
        shadow-camera-bottom={-20}
      />
      {/* lumière d'appoint sur les personnages (sinon illisibles la nuit) */}
      {nuit && <pointLight position={[0, 7, 6]} intensity={60} distance={22} color="#c9d6ff" />}
      {/* sol */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -30]} receiveShadow>
        <planeGeometry args={[200, 200]} />
        <meshStandardMaterial color={nuit ? "#3a3f4a" : "#c9cdd3"} roughness={1} />
      </mesh>
      {/* chaussée */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.01, -30]} receiveShadow>
        <planeGeometry args={[11, 200]} />
        <meshStandardMaterial color={nuit ? "#1d2027" : "#4a4e57"} roughness={1} />
      </mesh>
      {/* ligne centrale */}
      {Array.from({ length: 16 }).map((_, i) => (
        <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.02, 4 - i * 6]}>
          <planeGeometry args={[0.25, 2.5]} />
          <meshBasicMaterial color={nuit ? "#b8b8a0" : "#f4f4f4"} />
        </mesh>
      ))}
      {maisons.map((m) => (
        <Maison key={m.seed} {...m} nuit={nuit} />
      ))}
      {Array.from({ length: 5 }).map((_, i) => (
        <React.Fragment key={i}>
          <Lampadaire x={-6.3} z={2 - i * 14} nuit={nuit} />
          <Lampadaire x={6.3} z={-5 - i * 14} nuit={nuit} />
        </React.Fragment>
      ))}
      {!nuit && (
        <>
          <Arbre x={-7.2} z={-6} />
          <Arbre x={7.2} z={-14} />
          <Arbre x={-7.2} z={-28} />
        </>
      )}
    </>
  );
};
