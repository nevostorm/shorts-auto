import React from "react";
import { random } from "remotion";
import { Bloc, type V3 } from "./commun";
import { Affiche, Chaise, Etagere, FenetreMur, Horloge, LumiereInterieur, Panneau, Piece, Plafonnier, Plante, Table } from "./mobilier";

import { carrelage, moquette, parquet } from "./textures";
const carrelageMat = () => carrelage([8, 10], "#eef3f6");
import { Personnage } from "../components/Personnage";
import { figurant } from "./figurants";

/* ==================== Chambre d'ado ==================== */

const Lit: React.FC<{ p: V3; rotY?: number; couette?: string }> = ({ p, rotY = 0, couette = "#3d7cc9" }) => (
  <group position={p} rotation={[0, rotY, 0]}>
    <Bloc t={[3.4, 0.9, 6]} p={[0, 0.45, 0]} c="#9b6a3f" r={0.06} />
    <Bloc t={[3.2, 0.5, 5.8]} p={[0, 1.15, 0]} c="#f4f4f4" r={0.15} />
    <Bloc t={[3.3, 0.35, 4]} p={[0, 1.5, 0.85]} c={couette} r={0.15} />
    <Bloc t={[2.2, 0.45, 1.0]} p={[0, 1.6, -2.3]} c="#ffffff" r={0.2} />
    <Bloc t={[3.4, 2.4, 0.3]} p={[0, 1.2, -3]} c="#8a5a33" r={0.06} />
  </group>
);

const Bureau: React.FC<{ p: V3; rotY?: number; nuit?: boolean }> = ({ p, rotY = 0, nuit }) => (
  <group position={p} rotation={[0, rotY, 0]}>
    <Table p={[0, 0, 0]} t={[3.6, 1.6]} h={2.0} c="#ececec" pieds="#3a3d45" />
    {/* écran d'ordinateur */}
    <Bloc t={[1.9, 1.15, 0.12]} p={[0, 3.0, -0.4]} c="#1b1b1f" r={0.05} />
    <Bloc t={[1.75, 1.0, 0.02]} p={[0, 3.0, -0.33]} c="#3b82f6" emissif={nuit ? "#2f6fe0" : "#1e4fae"} r={0.01} ombre={false} />
    <Bloc t={[0.15, 0.5, 0.15]} p={[0, 2.3, -0.45]} c="#1b1b1f" r={0.03} />
    <Bloc t={[1.3, 0.06, 0.45]} p={[0, 2.1, 0.2]} c="#2b2b30" r={0.02} ombre={false} />
    <Bloc t={[0.25, 0.06, 0.35]} p={[1.0, 2.1, 0.25]} c="#2b2b30" r={0.05} ombre={false} />
    <Chaise p={[0, 0, 1.3]} rotY={Math.PI} c="#e0533d" />
  </group>
);

export const Chambre: React.FC<{ nuit?: boolean }> = ({ nuit }) => (
  <>
    <Piece murBas="#8fb8de" plafond="#c9d3de" sol={parquet([5, 7], "#b98a5e")} />
    <LumiereInterieur chaude={!!nuit} soleil={[8, 14, -4]} intensite={nuit ? 0.55 : 1} />
    {nuit && <pointLight position={[-6, 3.5, -3]} intensity={25} distance={12} color="#ffb86b" />}
    <FenetreMur p={[4, 4.8, -6.9]} nuit={nuit} t={[3.4, 3]} />
    {/* rideaux */}
    <Bloc t={[0.9, 4.4, 0.15]} p={[1.6, 4.6, -6.75]} c="#e0533d" r={0.08} />
    <Bloc t={[0.9, 4.4, 0.15]} p={[6.4, 4.6, -6.75]} c="#e0533d" r={0.08} />
    <Lit p={[-7, 0, -3.5]} rotY={Math.PI / 2} />
    <Bureau p={[7.6, 0, 0.5]} rotY={-Math.PI / 2} nuit={nuit} />
    <Affiche p={[-4, 5.6, -6.9]} seed={11} t={[2, 2.8]} />
    <Affiche p={[-1, 6, -6.9]} seed={12} />
    <Affiche p={[9.9, 5.6, -3]} rot={[0, -Math.PI / 2, 0]} seed={13} />
    <Etagere p={[-9.4, 0, 4]} rot={[0, Math.PI / 2, 0]} seed={14} l={3} />
    {/* tapis rond + lampe de chevet */}
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.02, 1]} receiveShadow>
      <circleGeometry args={[3, 48]} />
      <meshStandardMaterial color="#f2c14e" roughness={1} />
    </mesh>
    <Bloc t={[1, 1.4, 1]} p={[-8.6, 0.7, 0.2]} c="#9b6a3f" r={0.05} />
    <mesh position={[-8.6, 2.0, 0.2]}>
      <cylinderGeometry args={[0.3, 0.45, 0.6, 20]} />
      <meshStandardMaterial color="#fff1d0" emissive={nuit ? "#ffb35c" : "#000000"} emissiveIntensity={nuit ? 1.5 : 0} />
    </mesh>
    {/* ballon de foot */}
    <mesh position={[3.2, 0.5, 3]} castShadow>
      <sphereGeometry args={[0.5, 24, 16]} />
      <meshStandardMaterial color="#fafafa" roughness={0.6} />
    </mesh>
  </>
);

/* ==================== Salon ==================== */

const Canape: React.FC<{ p: V3; c?: string }> = ({ p, c = "#5b7fa6" }) => (
  <group position={p}>
    <Bloc t={[7, 1.1, 2.4]} p={[0, 0.8, 0]} c={c} r={0.2} />
    <Bloc t={[7, 2.0, 0.7]} p={[0, 2.0, -0.9]} c={c} r={0.25} />
    <Bloc t={[0.8, 1.7, 2.4]} p={[-3.4, 1.2, 0]} c={c} r={0.25} />
    <Bloc t={[0.8, 1.7, 2.4]} p={[3.4, 1.2, 0]} c={c} r={0.25} />
    <Bloc t={[1.2, 1.0, 0.4]} p={[-2, 1.85, -0.4]} c="#f2c14e" r={0.2} rot={[0, 0, 0.2]} />
    <Bloc t={[1.2, 1.0, 0.4]} p={[2, 1.85, -0.4]} c="#e0533d" r={0.2} rot={[0, 0, -0.2]} />
  </group>
);

export const Salon: React.FC<{ nuit?: boolean }> = ({ nuit }) => (
  <>
    <Piece murBas="#e9d9c4" murHaut="#f6efe4" sol={parquet([5, 7], "#a7744a")} plinthe="#ffffff" />
    <LumiereInterieur soleil={[14, 13, 8]} intensite={nuit ? 0.6 : 1} />
    {nuit && <pointLight position={[7, 4, -4]} intensity={30} distance={14} color="#ffb86b" />}
    <Canape p={[0, 0, -5.2]} />
    {/* tableaux au-dessus du canapé */}
    {[-2.4, 0, 2.4].map((x, i) => (
      <group key={x} position={[x, 5.8, -6.92]}>
        <Bloc t={[1.8, 1.4, 0.1]} c="#3a2a1d" r={0.02} />
        <Bloc t={[1.5, 1.1, 0.04]} p={[0, 0, 0.06]} c={["#7fb3d5", "#f5b041", "#82e0aa"][i]} r={0.01} ombre={false} />
      </group>
    ))}
    {/* table basse + tapis */}
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.02, -1]} receiveShadow>
      <planeGeometry args={[9, 5.5]} />
      <meshStandardMaterial color="#c0504d" roughness={1} />
    </mesh>
    <Table p={[0, 0, -1.6]} t={[3.4, 1.6]} h={0.9} c="#6b4a35" />
    <Bloc t={[0.5, 0.5, 0.5]} p={[0.8, 1.2, -1.6]} c="#ffffff" r={0.1} />
    {/* lampadaire et plante */}
    <group position={[7, 0, -4.5]}>
      <Bloc t={[0.8, 0.15, 0.8]} p={[0, 0.07, 0]} c="#2b2b30" r={0.05} />
      <Bloc t={[0.12, 5, 0.12]} p={[0, 2.5, 0]} c="#2b2b30" r={0.04} />
      <mesh position={[0, 5.3, 0]}>
        <cylinderGeometry args={[0.6, 0.9, 1, 24]} />
        <meshStandardMaterial color="#fff1d0" emissive={nuit ? "#ffb35c" : "#000000"} emissiveIntensity={nuit ? 1.5 : 0} />
      </mesh>
    </group>
    <Plante p={[-7.5, 0, -5]} taille={1.3} />
    <FenetreMur p={[-9.9, 4.8, 1]} rot={[0, Math.PI / 2, 0]} nuit={nuit} t={[3.6, 3.6]} />
    <Etagere p={[9.4, 0, 2]} rot={[0, -Math.PI / 2, 0]} seed={21} l={4} />
    <Horloge p={[-6, 6.5, -6.88]} r={0.55} />
  </>
);

/* ==================== Cinéma ==================== */

const Fauteuil: React.FC<{ p: V3; occupe?: number; rotY?: number; humeur?: "peur" | "content" | "surpris" }> = ({
  p,
  occupe,
  rotY = 0,
  humeur = "peur",
}) => (
  <group position={p} rotation={[0, rotY, 0]}>
    {/* repère local : le spectateur regarde vers +z */}
    <Bloc t={[1.3, 0.5, 1.2]} p={[0, 0.9, 0]} c="#b3202e" r={0.12} />
    <Bloc t={[1.3, 1.9, 0.35]} p={[0, 1.7, -0.6]} c="#b3202e" r={0.12} />
    <Bloc t={[0.15, 0.9, 1.1]} p={[-0.72, 1.0, 0]} c="#3a1b1f" r={0.04} />
    {occupe !== undefined && (
      <group position={[0, -0.95, -0.05]}>
        <Personnage tenue={figurant(occupe)} expression={humeur} position={[0, 0, 0]} rotationY={0} anim={humeur === "peur" ? "tremble" : "idle"} opacite={1} />
      </group>
    )}
  </group>
);

const SalleCinema: React.FC = () => (
  <Piece murBas="#2a1418" murHaut="#3a1d22" plafond="#1c0f12" sol={moquette([10, 12], "#5a1e25")} plinthe="#1a0c0e" />
);

/** Vue « salle » : la caméra est devant l'écran, le public nous fait face. */
export const Cinema: React.FC<{ humeur?: "peur" | "content" | "surpris" }> = ({ humeur = "peur" }) => (
  <>
    <SalleCinema />
    <hemisphereLight args={["#4a4a6a", "#100808", 0.6]} />
    {/* lueur bleutée de l'écran, derrière la caméra */}
    <pointLight position={[0, 6, 14]} intensity={320} distance={45} color="#bcd0ff" />
    <directionalLight position={[2, 9, 16]} intensity={2.0} color="#cfe0ff" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-15} shadow-camera-right={15} shadow-camera-top={15} shadow-camera-bottom={-15} />
    {/* gradins qui montent vers le fond */}
    {[0, 1, 2, 3].flatMap((r) =>
      [-7.4, -5.9, -4.4, -2.9, 2.9, 4.4, 5.9, 7.4].map((x, i) => (
        <group key={`${r}${i}`} position={[0, r * 0.6, 0]}>
          <Bloc t={[1.5, r * 0.6 + 0.01, 2.4]} p={[x, -r * 0.3, -1.5 - r * 2.4]} c="#3a1b1f" r={0.02} ombre={false} />
          <Fauteuil p={[x, 0, -1.5 - r * 2.4]} occupe={random(`ci${r}${i}`) > 0.3 ? 200 + r * 8 + i : undefined} humeur={humeur} />
        </group>
      ))
    )}
    {/* rideaux sur les côtés et veilleuses */}
    <Bloc t={[1.5, 8, 0.6]} p={[-9.3, 4, 6]} c="#8e1b28" r={0.2} />
    <Bloc t={[1.5, 8, 0.6]} p={[9.3, 4, 6]} c="#8e1b28" r={0.2} />
    {[-1.5, -3.9, -6.3].map((z) => (
      <Bloc key={z} t={[0.3, 0.15, 0.3]} p={[-2.1, 0.1, z]} c="#ffd27a" emissif="#ffb84d" r={0.04} ombre={false} />
    ))}
  </>
);

/** Vue « écran » : depuis le fond de la salle, l'écran et le dos des spectateurs. */
export const CinemaEcran: React.FC<{ texte?: string }> = ({ texte = "FILM D'HORREUR" }) => (
  <>
    <SalleCinema />
    <hemisphereLight args={["#4a3a5a", "#100808", 0.5]} />
    <pointLight position={[0, 5, -2]} intensity={60} distance={24} color="#bcd0ff" />
    <pointLight position={[0, 6, 10]} intensity={50} distance={26} color="#d8c8ff" />
    <Panneau texte={texte} t={[11, 5]} p={[0, 4.8, -6.85]} fond="#0d0d12" couleur="#e8e8f0" emissif police="900" />
    <Bloc t={[2, 8, 0.4]} p={[-6.8, 4, -6.6]} c="#8e1b28" r={0.2} />
    <Bloc t={[2, 8, 0.4]} p={[6.8, 4, -6.6]} c="#8e1b28" r={0.2} />
    {/* rangées dont on voit le dos (spectateurs tournés vers l'écran) */}
    {[0, 1].flatMap((r) =>
      [-7.4, -5.9, -4.4, -2.9, 2.9, 4.4, 5.9, 7.4].map((x, i) => (
        <group key={`${r}${i}`} position={[0, r * 0.45, 0]}>
          <Fauteuil p={[x, 0, -0.5 + r * 2.6]} rotY={Math.PI} occupe={random(`ce${r}${i}`) > 0.5 ? 240 + r * 8 + i : undefined} />
        </group>
      ))
    )}
  </>
);

/* ==================== Maternité ==================== */

const LitHopital: React.FC<{ p: V3; rotY?: number }> = ({ p, rotY = 0 }) => (
  <group position={p} rotation={[0, rotY, 0]}>
    <Bloc t={[3.2, 0.5, 6]} p={[0, 1.4, 0]} c="#dfe6ec" r={0.08} metal={0.3} rugosite={0.4} />
    <Bloc t={[3.0, 0.45, 5.8]} p={[0, 1.85, 0]} c="#ffffff" r={0.15} />
    <Bloc t={[3.1, 0.3, 3.6]} p={[0, 2.15, 1]} c="#9fd3e8" r={0.12} />
    <Bloc t={[2.0, 0.45, 1.0]} p={[0, 2.25, -2.3]} c="#ffffff" r={0.2} />
    <Bloc t={[3.2, 2.2, 0.2]} p={[0, 2.2, -3]} c="#c8d3dc" r={0.06} />
    {[-1, 1].flatMap((sx) => [-1, 1].map((sz) => (
      <Bloc key={`${sx}${sz}`} t={[0.15, 1.2, 0.15]} p={[sx * 1.4, 0.6, sz * 2.7]} c="#9aa3ad" r={0.04} metal={0.5} rugosite={0.3} />
    )))}
    <Bloc t={[0.1, 0.5, 3]} p={[1.6, 2.5, 0.6]} c="#b8c2cc" r={0.03} metal={0.5} rugosite={0.3} />
  </group>
);

/** Berceau transparent ; le bébé est un personnage du script (taille ~0.35, geste « allonge »). */
export const Berceau: React.FC<{ p: V3 }> = ({ p }) => (
  <group position={p}>
    {[-1, 1].flatMap((sx) => [-1, 1].map((sz) => (
      <Bloc key={`${sx}${sz}`} t={[0.12, 1.6, 0.12]} p={[sx * 0.8, 0.8, sz * 1.1]} c="#9aa3ad" r={0.04} metal={0.5} rugosite={0.3} />
    )))}
    <Bloc t={[1.8, 0.1, 2.4]} p={[0, 1.6, 0]} c="#9aa3ad" r={0.03} />
    <mesh position={[0, 2.1, 0]}>
      <boxGeometry args={[1.7, 1.0, 2.3]} />
      <meshPhysicalMaterial color="#e8f6ff" transparent opacity={0.25} roughness={0.05} />
    </mesh>
    <Bloc t={[1.6, 0.18, 2.2]} p={[0, 1.72, 0]} c="#ffd6e7" r={0.06} />
  </group>
);

export const Maternite: React.FC<{ texte?: string }> = ({ texte = "MATERNITÉ" }) => (
  <>
    <Piece murBas="#bfe0ef" murHaut="#f4f9fc" sol={carrelageMat()} plinthe="#8fbfd6" plafond="#dfe8ee" />
    <LumiereInterieur chaude={false} soleil={[-14, 14, 8]} />
    <Panneau texte={texte} t={[6, 1.1]} p={[0, 7.4, -6.85]} fond="#ffffff" couleur="#3a8fc2" police="800" />
    <LitHopital p={[-6, 0, -3.2]} />
    <Berceau p={[3.2, 0, -3.4]} />
    {/* moniteur sur pied */}
    <group position={[-8.6, 0, -5.6]}>
      <Bloc t={[0.15, 4.5, 0.15]} p={[0, 2.25, 0]} c="#9aa3ad" r={0.04} metal={0.4} />
      <Bloc t={[1.4, 1.0, 0.3]} p={[0, 4.6, 0]} c="#2b2f36" r={0.06} />
      <Bloc t={[1.2, 0.8, 0.02]} p={[0, 4.6, 0.16]} c="#0f2a1f" emissif="#0b3b26" r={0.02} ombre={false} />
    </group>
    {/* ballons et fleurs */}
    {[["#ff8fb3", -0.5], ["#8fd3ff", 0.4], ["#ffe08f", 0]].map(([c, x], i) => (
      <group key={i} position={[6.4 + (x as number), 5.6 + i * 0.5, -5.8]}>
        <mesh castShadow>
          <sphereGeometry args={[0.55, 20, 16]} />
          <meshStandardMaterial color={c as string} roughness={0.3} />
        </mesh>
        <Bloc t={[0.02, 2.4, 0.02]} p={[0, -1.7, 0]} c="#ffffff" r={0.005} ombre={false} />
      </group>
    ))}
    <Plante p={[8.6, 0, -6]} />
    <FenetreMur p={[-9.9, 4.8, 1.5]} rot={[0, Math.PI / 2, 0]} />
    <Horloge p={[1.2, 6.6, -6.88]} r={0.5} heure={3} minute={20} />
    {[-4, 4].map((x) => [-1, 6].map((z) => <Plafonnier key={`${x}${z}`} p={[x, 8.4, z]} />))}
  </>
);
