import React from "react";
import { random } from "remotion";
import { Arbre, Banc, Bloc, Ciel, LumiereJour, type V3 } from "./commun";
import {
  Affiche,
  Chaise,
  Etagere,
  FenetreMur,
  Horloge,
  LumiereInterieur,
  Panneau,
  Piece,
  Plafonnier,
  Plante,
  Sol,
  Table,
} from "./mobilier";
import { bitume, carrelage, parquet } from "./textures";
import { Personnage } from "../components/Personnage";
import { figurant } from "./figurants";

/* ==================== Salle de classe ==================== */

const Pupitre: React.FC<{ p: V3; seed: number; eleve: boolean }> = ({ p, seed, eleve }) => (
  <group position={p}>
    <Table p={[0, 0, 0]} t={[2.2, 1.4]} h={1.85} c="#d9b07a" pieds="#3a3d45" />
    <Chaise p={[0, 0, 1.2]} rotY={Math.PI} c={["#2f6fb5", "#e0533d", "#3f9a5a"][seed % 3]} />
    {/* cahier et trousse */}
    <Bloc t={[0.8, 0.04, 0.6]} p={[-0.3, 1.95, 0]} c="#fafafa" r={0.01} ombre={false} />
    <Bloc t={[0.6, 0.18, 0.22]} p={[0.55, 2.0, -0.2]} c={["#e74c3c", "#9b59b6", "#f1c40f"][seed % 3]} r={0.06} />
    {eleve && (
      <group position={[0, -0.9, 1.2]}>
        <Personnage
          tenue={figurant(seed)}
          expression={random(`ex${seed}`) > 0.5 ? "neutre" : "content"}
          position={[0, 0, 0]}
          rotationY={Math.PI}
          anim="idle"
          opacite={1}
        />
      </group>
    )}
  </group>
);

export const Classe: React.FC<{ texte?: string }> = ({ texte = "Leçon du jour" }) => (
  <>
    <Piece murBas="#7fb59a" murHaut="#f3ecd9" sol={parquet([5, 7])} />
    <LumiereInterieur soleil={[-16, 13, 6]} />
    {/* tableau */}
    <group position={[0, 4.6, -6.9]}>
      <Bloc t={[9.4, 3.9, 0.2]} c="#8a5a33" r={0.06} />
      <Panneau texte={texte} t={[9, 3.5]} p={[0, 0, 0.12]} fond="#2f5b46" couleur="#f4f4ea" craie epaisseur={0.04} />
      <Bloc t={[9, 0.18, 0.4]} p={[0, -2.0, 0.25]} c="#8a5a33" r={0.04} />
    </group>
    <Horloge p={[7.2, 6.6, -6.85]} />
    <Affiche p={[-7.2, 5.6, -6.9]} seed={1} />
    <Affiche p={[-9.9, 5.4, -2]} rot={[0, Math.PI / 2, 0]} seed={2} />
    {/* fenêtres côté gauche */}
    {[0, 6].map((z) => (
      <FenetreMur key={z} p={[-9.9, 4.8, z]} rot={[0, Math.PI / 2, 0]} />
    ))}
    <Etagere p={[9.4, 0, -1]} rot={[0, -Math.PI / 2, 0]} seed={3} l={4} />
    {/* bureau du professeur */}
    <Table p={[-5.4, 0, -4.2]} t={[3.4, 1.7]} h={2.1} c="#a0693d" />
    <Bloc t={[0.9, 0.5, 0.7]} p={[-6.2, 2.45, -4.2]} c="#e74c3c" r={0.05} />
    <Plante p={[8.6, 0, -6]} />
    {/* rangées de pupitres de part et d'autre de l'allée centrale */}
    {[-6.5, -3.6, 3.6, 6.5].flatMap((x, i) =>
      [-1.2, 2.6, 6.4].map((z, j) => <Pupitre key={`${i}${j}`} p={[x, 0, z]} seed={i * 3 + j} eleve={random(`el${i}${j}`) > 0.35} />)
    )}
    {[-4, 0, 4].map((x) => [0, 7].map((z) => <Plafonnier key={`${x}${z}`} p={[x, 8.4, z]} />))}
  </>
);

/* ==================== Cour de récréation ==================== */

const Panier: React.FC<{ p: V3; rotY?: number }> = ({ p, rotY = 0 }) => (
  <group position={p} rotation={[0, rotY, 0]}>
    <Bloc t={[0.3, 7, 0.3]} p={[0, 3.5, 0]} c="#30343c" r={0.08} metal={0.4} rugosite={0.4} />
    <Bloc t={[2.6, 1.7, 0.12]} p={[0, 7.2, 0.4]} c="#fafafa" r={0.04} />
    <Bloc t={[1.0, 0.7, 0.05]} p={[0, 6.9, 0.48]} c="#e74c3c" r={0.02} ombre={false} />
    <mesh position={[0, 6.55, 0.95]} rotation={[Math.PI / 2, 0, 0]}>
      <torusGeometry args={[0.42, 0.04, 8, 32]} />
      <meshStandardMaterial color="#ff6a2b" />
    </mesh>
  </group>
);

const Grillage: React.FC<{ x: number }> = ({ x }) => (
  <group position={[x, 0, 0]}>
    {Array.from({ length: 9 }).map((_, i) => (
      <Bloc key={i} t={[0.14, 2.6, 0.14]} p={[0, 1.3, 14 - i * 4.5]} c="#2e7d4f" r={0.04} />
    ))}
    <Bloc t={[0.06, 2.3, 36]} p={[0, 1.3, -4]} c="#3f9a5a" r={0.02} />
    <Bloc t={[0.12, 0.12, 36]} p={[0, 2.6, -4]} c="#2e7d4f" r={0.04} />
  </group>
);

export const Cour: React.FC<{ texte?: string; foule?: number }> = ({ texte = "ÉCOLE", foule = 0 }) => (
  <>
    <Ciel haut="#4d9fea" horizon="#d4ebfa" brouillard={[50, 140]} />
    <LumiereJour />
    <Sol t={[80, 80]} p={[0, 0, -10]} texture={bitume([20, 20])} rugosite={0.95} />
    {/* marquages au sol */}
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.01, -2]}>
      <ringGeometry args={[3.2, 3.45, 64]} />
      <meshStandardMaterial color="#f5f5f0" />
    </mesh>
    {[0, 1, 2, 3, 4].map((i) => (
      <Bloc key={i} t={[1.3, 0.02, 1.3]} p={[-7, 0.01, 4 - i * 1.45]} c={["#f1c40f", "#e74c3c", "#3498db", "#2ecc71", "#9b59b6"][i]} r={0.01} ombre={false} />
    ))}
    {/* bâtiment de l'école */}
    <group position={[0, 0, -16]}>
      <Bloc t={[34, 9, 6]} p={[0, 4.5, 0]} c="#f1e3c6" r={0.08} />
      <Bloc t={[34.4, 0.5, 6.4]} p={[0, 9.1, 0]} c="#a24b3a" r={0.06} />
      <Bloc t={[34.1, 0.8, 6.1]} p={[0, 0.4, 0]} c="#c2b49a" r={0.05} />
      {[-13, -8, -3, 3, 8, 13].flatMap((x) =>
        [2.7, 6.6].map((y) => (
          <group key={`${x}${y}`} position={[x, y, 3.05]}>
            <Bloc t={[2.8, 2.4, 0.14]} c="#fafafa" r={0.04} />
            <Bloc t={[2.5, 2.1, 0.06]} p={[0, 0, 0.06]} c="#5e88b3" r={0.02} rugosite={0.15} metal={0.2} ombre={false} />
            <Bloc t={[0.08, 2.1, 0.04]} p={[0, 0, 0.1]} c="#fafafa" r={0.01} ombre={false} />
          </group>
        ))
      )}
      {/* porte et fronton */}
      <Bloc t={[3.2, 4.2, 0.3]} p={[0, 2.1, 3.0]} c="#2f6fb5" r={0.05} />
      <Panneau texte={texte} t={[6, 1.3]} p={[0, 5.0, 3.2]} fond="#2f6fb5" couleur="#ffffff" />
      <Bloc t={[5, 0.25, 2]} p={[0, 0.12, 4]} c="#c9c4bc" r={0.04} />
    </group>
    <Grillage x={-15} />
    <Grillage x={15} />
    <Panier p={[11, 0, -6]} rotY={-0.5} />
    <Arbre p={[-11, 0, -8]} seed={5} />
    <Arbre p={[12, 0, 6]} seed={6} />
    <Banc p={[-12.5, 0, 2]} rotY={Math.PI / 2} />
    <Banc p={[12.5, 0, -1]} rotY={-Math.PI / 2} />
    {/* foule d'élèves en arc (scènes « devant toute l'école ») */}
    {Array.from({ length: foule }).map((_, i) => {
      const a = -1.15 + (2.3 * i) / Math.max(1, foule - 1) + (random(`ca${i}`) - 0.5) * 0.1;
      const r = 7.5 + random(`cr${i}`) * 4;
      return (
        <Personnage
          key={`f${i}`}
          tenue={figurant(400 + i)}
          expression={(["surpris", "choque", "surpris", "content"] as const)[Math.floor(random(`ce${i}`) * 4)]}
          position={[Math.sin(a) * r, 0, -Math.cos(a) * r + 1]}
          rotationY={-a}
          anim="idle"
          opacite={1}
          graine={i}
        />
      );
    })}
    {/* quelques élèves au loin */}
    {[
      [-6, -9],
      [-4.6, -9.6],
      [6, -10],
      [7.5, -8.5],
      [9, 2],
    ].map(([x, z], i) => (
      <Personnage
        key={i}
        tenue={figurant(20 + i)}
        expression={i % 2 ? "rire" : "content"}
        position={[x, 0, z]}
        rotationY={(random(`rc${i}`) - 0.5) * 2.4}
        anim={i === 4 ? "saute" : "idle"}
        opacite={1}
      />
    ))}
  </>
);

/* ==================== Cantine ==================== */

const Plateau: React.FC<{ p: V3; seed: number }> = ({ p, seed }) => (
  <group position={p}>
    <Bloc t={[1.3, 0.06, 0.9]} c="#e0d6c4" r={0.02} ombre={false} />
    <mesh position={[-0.25, 0.08, 0]}>
      <cylinderGeometry args={[0.3, 0.26, 0.1, 24]} />
      <meshStandardMaterial color="#ffffff" />
    </mesh>
    <Bloc t={[0.35, 0.12, 0.3]} p={[-0.25, 0.16, 0]} c={["#e67e22", "#c0392b", "#27ae60"][seed % 3]} r={0.05} ombre={false} />
    <Bloc t={[0.25, 0.3, 0.25]} p={[0.4, 0.18, 0.15]} c="#d8f0ff" r={0.05} rugosite={0.1} />
    <Bloc t={[0.3, 0.1, 0.3]} p={[0.35, 0.08, -0.22]} c="#f1c40f" r={0.04} ombre={false} />
  </group>
);

export const Cantine: React.FC<{ texte?: string }> = ({ texte = "MENU\nFrites - Poisson" }) => (
  <>
    <Piece murBas="#f2d5a3" murHaut="#fbf6ec" sol={carrelage([8, 10], "#e3ddd2")} plinthe="#d99a4e" />
    <LumiereInterieur soleil={[16, 13, 8]} />
    {/* comptoir de service */}
    <group position={[0, 0, -5.6]}>
      <Bloc t={[14, 2.2, 1.6]} p={[0, 1.1, 0]} c="#c0c7cf" r={0.06} metal={0.5} rugosite={0.3} />
      <Bloc t={[14.2, 0.12, 1.8]} p={[0, 2.25, 0]} c="#9aa3ad" r={0.03} metal={0.6} rugosite={0.25} />
      {[-5, -2.5, 0, 2.5, 5].map((x, i) => (
        <Bloc key={x} t={[1.9, 0.35, 1.0]} p={[x, 2.4, 0]} c={["#e67e22", "#27ae60", "#c0392b", "#f1c40f", "#8e5a33"][i]} r={0.08} />
      ))}
      <Bloc t={[14, 0.1, 1.2]} p={[0, 3.8, 0.1]} c="#d6eaf8" r={0.02} rugosite={0.05} metal={0.1} />
    </group>
    <Panneau texte={texte} t={[5, 2.4]} p={[0, 6.4, -6.9]} fond="#2d3436" couleur="#ffeaa7" craie />
    <Horloge p={[-6.5, 6.4, -6.85]} />
    {[0, 7].map((z) => (
      <FenetreMur key={z} p={[9.9, 4.8, z]} rot={[0, -Math.PI / 2, 0]} />
    ))}
    {/* longues tables avec bancs */}
    {[-6.2, 6.2].map((x, i) => (
      <group key={x}>
        <Table p={[x, 0, 2]} t={[2.6, 9]} h={1.8} c="#e9e3d6" pieds="#7f8c8d" />
        <Bloc t={[0.9, 0.15, 9]} p={[x - 1.9, 1.1, 2]} c="#e67e22" r={0.04} />
        <Bloc t={[0.9, 0.15, 9]} p={[x + 1.9, 1.1, 2]} c="#e67e22" r={0.04} />
        {[-1, 1.2, 3.4, 5.6].map((z, j) => (
          <Plateau key={z} p={[x + (j % 2 ? 0.6 : -0.6), 1.92, z]} seed={i * 4 + j} />
        ))}
      </group>
    ))}
    {[-4, 0, 4].map((x) => [-1, 6].map((z) => <Plafonnier key={`${x}${z}`} p={[x, 8.4, z]} />))}
  </>
);
