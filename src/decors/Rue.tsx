import React, { useMemo } from "react";
import { random } from "remotion";
import {
  Arbre,
  Banc,
  Bloc,
  Buisson,
  Ciel,
  Lampadaire,
  LumiereJour,
  LumiereNuit,
  Poubelle,
  Voiture,
  type V3,
} from "./commun";

// Rue de petite ville qui file vers l'horizon. Version jour ou nuit.
// Repères : chaussée x ∈ [-5.5 ; 5.5], trottoirs jusqu'à ±9, façades à ±9.

const FACADES = ["#f3eee6", "#ecdcc6", "#dbe6ee", "#f1e2c2", "#ead3d0", "#dfe9d5", "#f6e7a8"];
const VOLETS = ["#d9483b", "#2f6fb5", "#3f8f5a", "#e08a2e", "#6b4fa0"];
const TOITS = ["#a24b3a", "#7a5a4a", "#5b6470", "#8c3f35"];
const STORES = ["#d9483b", "#2f7fd8", "#3f8f5a", "#e8a530"];

const choisir = <T,>(liste: T[], cle: string) => liste[Math.floor(random(cle) * liste.length)];

const Fenetre: React.FC<{ p: V3; volet: string; allumee: boolean; nuit: boolean }> = ({ p, volet, allumee, nuit }) => (
  <group position={p}>
    <Bloc t={[1.5, 1.9, 0.14]} c="#fafafa" r={0.05} />
    <Bloc
      t={[1.22, 1.6, 0.06]}
      p={[0, 0, 0.06]}
      c={allumee ? "#ffd98a" : nuit ? "#1a2233" : "#3d5a80"}
      emissif={allumee ? "#ffc46b" : undefined}
      rugosite={0.15}
      metal={0.2}
      r={0.03}
      ombre={false}
    />
    <Bloc t={[0.08, 1.6, 0.04]} p={[0, 0, 0.1]} c="#fafafa" r={0.02} ombre={false} />
    <Bloc t={[1.22, 0.08, 0.04]} p={[0, 0.15, 0.1]} c="#fafafa" r={0.02} ombre={false} />
    <Bloc t={[1.8, 0.14, 0.35]} p={[0, -1.0, 0.12]} c="#e4e4e4" r={0.04} />
    <Bloc t={[0.55, 1.95, 0.1]} p={[-1.05, 0, 0.04]} c={volet} r={0.04} />
    <Bloc t={[0.55, 1.95, 0.1]} p={[1.05, 0, 0.04]} c={volet} r={0.04} />
  </group>
);

export const Maison: React.FC<{ x: number; z: number; seed: number; nuit: boolean; cote: 1 | -1; rotY?: number }> = ({
  x,
  z,
  seed,
  nuit,
  cote,
  rotY,
}) => {
  const W = 7.4;
  const D = 6;
  const etages = 2 + Math.floor(random(`e${seed}`) * 2);
  const H = etages * 3 + 0.6;
  const facade = choisir(FACADES, `f${seed}`);
  const volet = choisir(VOLETS, `v${seed}`);
  const toit = choisir(TOITS, `t${seed}`);
  const boutique = random(`b${seed}`) > 0.55;
  const store = choisir(STORES, `s${seed}`);
  const pente = 0.5;
  const pan = (D / 2 + 0.5) / Math.cos(pente);
  const fz = D / 2 + 0.05; // plan de la façade

  return (
    // la façade (axe +z local) est tournée vers la rue
    <group position={[x, 0, z]} rotation={[0, rotY ?? (cote === -1 ? Math.PI / 2 : -Math.PI / 2), 0]}>
      <Bloc t={[W, H, D]} p={[0, H / 2, 0]} c={facade} r={0.08} />
      <Bloc t={[W + 0.1, 0.7, D + 0.1]} p={[0, 0.35, 0]} c="#b9b2a8" r={0.05} />
      <Bloc t={[W + 0.35, 0.35, D + 0.35]} p={[0, H, 0]} c="#e9e5df" r={0.06} />
      {/* toit à deux pans */}
      <Bloc t={[W + 0.5, 0.28, pan]} p={[0, H + Math.sin(pente) * pan * 0.5, D / 4 + 0.1]} rot={[pente, 0, 0]} c={toit} r={0.06} />
      <Bloc t={[W + 0.5, 0.28, pan]} p={[0, H + Math.sin(pente) * pan * 0.5, -D / 4 - 0.1]} rot={[-pente, 0, 0]} c={toit} r={0.06} />
      <Bloc t={[0.7, 1.6, 0.7]} p={[W / 4, H + 2.2, -0.8]} c="#9a6b55" r={0.06} />

      {/* rez-de-chaussée */}
      {boutique ? (
        <group position={[0, 0, fz]}>
          <Bloc t={[4.6, 2.2, 0.14]} p={[0.9, 1.7, 0]} c="#fafafa" r={0.05} />
          <Bloc
            t={[4.2, 1.9, 0.06]}
            p={[0.9, 1.7, 0.07]}
            c={nuit ? "#ffd98a" : "#5e7fa6"}
            emissif={nuit ? "#ffb85a" : undefined}
            rugosite={0.1}
            metal={0.2}
            r={0.03}
            ombre={false}
          />
          {/* store rayé */}
          {Array.from({ length: 7 }).map((_, i) => (
            <Bloc
              key={i}
              t={[0.7, 0.12, 1.3]}
              p={[-1.2 + i * 0.7, 3.15, 0.55]}
              rot={[0.35, 0, 0]}
              c={i % 2 ? "#fafafa" : store}
              r={0.03}
            />
          ))}
          <Bloc t={[4.8, 0.55, 0.12]} p={[0.9, 3.65, 0.02]} c={store} r={0.05} />
          <Bloc t={[1.2, 2.3, 0.14]} p={[-2.6, 1.15 + 0.1, 0]} c="#6b4a35" r={0.05} />
        </group>
      ) : (
        <group position={[0, 0, fz]}>
          <Bloc t={[1.5, 2.6, 0.16]} p={[-W / 4, 1.3 + 0.2, 0]} c="#fafafa" r={0.05} />
          <Bloc t={[1.2, 2.4, 0.1]} p={[-W / 4, 1.3 + 0.1, 0.06]} c={volet} r={0.04} />
          <mesh position={[-W / 4 + 0.4, 1.4, 0.14]}>
            <sphereGeometry args={[0.07, 12, 8]} />
            <meshStandardMaterial color="#e8b923" metalness={0.6} roughness={0.3} />
          </mesh>
          <Bloc t={[1.9, 0.2, 0.7]} p={[-W / 4, 0.1, 0.3]} c="#c9c4bc" r={0.04} />
          <Fenetre p={[W / 4, 1.8, 0]} volet={volet} nuit={nuit} allumee={nuit && random(`w0${seed}`) > 0.4} />
        </group>
      )}

      {/* étages */}
      {Array.from({ length: etages - 1 }).flatMap((_, e) =>
        [-W / 4, W / 4].map((dx) => (
          <Fenetre
            key={`${e}${dx}`}
            p={[dx, 4.9 + e * 3, fz]}
            volet={volet}
            nuit={nuit}
            allumee={nuit && random(`w${seed}-${e}-${dx}`) > 0.45}
          />
        ))
      )}
    </group>
  );
};

export const Rue: React.FC<{ nuit: boolean }> = ({ nuit }) => {
  const maisons = useMemo(
    () =>
      Array.from({ length: 10 }).flatMap((_, i) => [
        { x: -12, z: 8 - i * 7.7, seed: i * 2, cote: -1 as const },
        { x: 12, z: 4 - i * 7.7, seed: i * 2 + 1, cote: 1 as const },
      ]),
    []
  );

  return (
    <>
      {nuit ? (
        <>
          <Ciel haut="#050814" horizon="#1b2240" brouillard={[30, 85]} />
          <LumiereNuit />
        </>
      ) : (
        <>
          <Ciel haut="#5ea8ee" horizon="#cfe6f7" brouillard={[45, 130]} />
          <LumiereJour />
        </>
      )}

      {/* sol général */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.01, -30]} receiveShadow>
        <planeGeometry args={[240, 240]} />
        <meshStandardMaterial color={nuit ? "#2d313b" : "#b9bcc2"} roughness={1} />
      </mesh>
      {/* chaussée */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.0, -30]} receiveShadow>
        <planeGeometry args={[11, 240]} />
        <meshStandardMaterial color={nuit ? "#1a1d24" : "#4b4f58"} roughness={0.95} />
      </mesh>
      {/* marquage central */}
      {Array.from({ length: 20 }).map((_, i) => (
        <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.012, 6 - i * 6]} receiveShadow>
          <planeGeometry args={[0.22, 2.6]} />
          <meshStandardMaterial color="#f2f2ea" roughness={0.8} />
        </mesh>
      ))}
      {/* passage piéton */}
      {Array.from({ length: 6 }).map((_, i) => (
        <mesh key={`pp${i}`} rotation={[-Math.PI / 2, 0, 0]} position={[-4.2 + i * 1.7, 0.013, -14]} receiveShadow>
          <planeGeometry args={[0.9, 3.2]} />
          <meshStandardMaterial color="#f2f2ea" roughness={0.8} />
        </mesh>
      ))}
      {/* trottoirs + bordures */}
      {[-1, 1].map((s) => (
        <group key={s}>
          <Bloc t={[3.5, 0.24, 240]} p={[s * 7.25, 0.12, -30]} c={nuit ? "#4a4f5c" : "#d6d6d2"} r={0.02} rugosite={1} />
          <Bloc t={[0.25, 0.3, 240]} p={[s * 5.55, 0.15, -30]} c={nuit ? "#5c6170" : "#e9e9e6"} r={0.04} />
        </group>
      ))}

      {maisons.map((m) => (
        <Maison key={m.seed} {...m} nuit={nuit} />
      ))}

      {/* mobilier urbain */}
      {Array.from({ length: 6 }).map((_, i) => (
        <React.Fragment key={i}>
          <Lampadaire p={[-6.1, 0.24, 2 - i * 13]} nuit={nuit} cote={1} />
          <Lampadaire p={[6.1, 0.24, -4.5 - i * 13]} nuit={nuit} cote={-1} />
        </React.Fragment>
      ))}
      <Arbre p={[-7.9, 0.24, -5]} seed={1} />
      <Arbre p={[7.9, 0.24, -11]} seed={2} />
      <Arbre p={[-7.9, 0.24, -24]} seed={3} />
      <Arbre p={[7.9, 0.24, -31]} seed={4} />
      <Buisson p={[8.1, 0.24, 3]} />
      <Buisson p={[-8.1, 0.24, -16]} />
      <Banc p={[-7.6, 0.24, 1]} rotY={Math.PI / 2} />
      <Poubelle p={[7.6, 0.24, -1.5]} />
      <Voiture p={[4.0, 0, -9]} seed={1} />
      <Voiture p={[-4.0, 0, -22]} seed={2} rotY={Math.PI} />
      <Voiture p={[4.0, 0, -36]} seed={3} />
    </>
  );
};
