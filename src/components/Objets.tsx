import React from "react";
import { RoundedBox } from "@react-three/drei";
import type { ObjetType } from "../types";
import { Matiere } from "./Personnage";
import { Arbre } from "../decors/commun";
import { Table } from "../decors/mobilier";

// Objets tenus en main ou posés dans le décor (gros plans d'objets).
// Origine = point de prise (centre de l'objet).

const B: React.FC<{ t: [number, number, number]; p?: [number, number, number]; c: string; r?: number; rot?: [number, number, number]; rug?: number }> = ({
  t,
  p = [0, 0, 0],
  c,
  r = 0.04,
  rot,
  rug = 0.6,
}) => (
  <RoundedBox args={t} radius={Math.min(r, Math.min(...t) / 2 - 0.001)} smoothness={3} position={p} rotation={rot} castShadow receiveShadow>
    <Matiere c={c} rugosite={rug} />
  </RoundedBox>
);

const Cadeau: React.FC<{ couleur: string; ruban: string }> = ({ couleur, ruban }) => (
  <group>
    <B t={[0.9, 0.75, 0.9]} c={couleur} r={0.06} />
    <B t={[0.98, 0.18, 0.98]} p={[0, 0.3, 0]} c={couleur} r={0.05} />
    <B t={[0.18, 0.8, 0.94]} c={ruban} r={0.03} />
    <B t={[0.94, 0.8, 0.18]} c={ruban} r={0.03} />
    {/* nœud */}
    <B t={[0.34, 0.22, 0.14]} p={[-0.16, 0.48, 0]} rot={[0, 0, 0.5]} c={ruban} r={0.08} />
    <B t={[0.34, 0.22, 0.14]} p={[0.16, 0.48, 0]} rot={[0, 0, -0.5]} c={ruban} r={0.08} />
  </group>
);

export const Objet: React.FC<{ type: ObjetType; couleur?: string }> = ({ type, couleur }) => {
  switch (type) {
    case "cadeau":
      return <Cadeau couleur={couleur ?? "#e74c3c"} ruban="#f6d04d" />;
    case "livre":
      return (
        <group>
          <B t={[0.9, 1.2, 0.22]} c={couleur ?? "#2f6fb5"} r={0.03} />
          <B t={[0.82, 1.14, 0.18]} p={[0.04, 0, 0]} c="#fbf6e9" r={0.02} />
        </group>
      );
    case "ballon":
      return (
        <mesh castShadow>
          <sphereGeometry args={[0.45, 24, 16]} />
          <Matiere c={couleur ?? "#fafafa"} rugosite={0.5} />
        </mesh>
      );
    case "basket":
      return (
        <mesh castShadow>
          <sphereGeometry args={[0.5, 24, 16]} />
          <Matiere c="#e8742a" rugosite={0.6} />
        </mesh>
      );
    case "telephone":
      return (
        <group>
          <B t={[0.42, 0.8, 0.07]} c="#1d1d22" r={0.06} rug={0.3} />
          <B t={[0.36, 0.68, 0.01]} p={[0, 0, 0.04]} c="#4aa3ff" r={0.02} rug={0.2} />
        </group>
      );
    case "ecrin": // boîte à bague ouverte
      return (
        <group>
          <B t={[0.5, 0.25, 0.45]} c="#8e1b3c" r={0.05} />
          <B t={[0.5, 0.06, 0.45]} p={[0, 0.3, -0.2]} rot={[-1.1, 0, 0]} c="#8e1b3c" r={0.03} />
          <mesh position={[0, 0.2, 0.02]} rotation={[0, 0, 0]}>
            <torusGeometry args={[0.1, 0.025, 8, 24]} />
            <meshStandardMaterial color="#f4c542" metalness={0.9} roughness={0.2} />
          </mesh>
          <mesh position={[0, 0.32, 0.02]}>
            <octahedronGeometry args={[0.06]} />
            <meshStandardMaterial color="#e8f8ff" metalness={0.3} roughness={0.05} />
          </mesh>
        </group>
      );
    case "diplome":
      return (
        <group rotation={[0, 0, Math.PI / 2]}>
          <mesh castShadow>
            <cylinderGeometry args={[0.13, 0.13, 1.1, 16]} />
            <Matiere c="#fbf3dc" />
          </mesh>
          <B t={[0.3, 0.12, 0.3]} c="#c62d2d" r={0.04} />
        </group>
      );
    case "bouquet":
      return (
        <group>
          <mesh position={[0, -0.35, 0]} castShadow>
            <coneGeometry args={[0.3, 0.9, 12]} />
            <Matiere c="#f3e7d3" />
          </mesh>
          {[
            [0, 0.2, 0, "#e74c3c"],
            [-0.2, 0.12, 0.05, "#f1c40f"],
            [0.2, 0.12, 0.05, "#e84393"],
            [0, 0.12, -0.18, "#ffffff"],
            [0, 0.08, 0.2, "#9b59b6"],
          ].map(([x, y, z, c]) => (
            <mesh key={`${x}${z}`} position={[x as number, y as number, z as number]} castShadow>
              <sphereGeometry args={[0.15, 12, 10]} />
              <Matiere c={c as string} />
            </mesh>
          ))}
        </group>
      );
    case "pancarte":
      return (
        <group>
          <B t={[0.08, 1.6, 0.08]} p={[0, -0.6, 0]} c="#8b5a33" />
          <B t={[1.4, 0.9, 0.06]} p={[0, 0.4, 0]} c={couleur ?? "#ffffff"} r={0.02} />
        </group>
      );
    case "grille-pain":
      return (
        <group>
          <B t={[1.1, 0.75, 0.7]} c={couleur ?? "#d8dde3"} r={0.18} rug={0.25} />
          <B t={[0.5, 0.05, 0.12]} p={[0, 0.38, -0.14]} c="#2b2b30" r={0.02} />
          <B t={[0.5, 0.05, 0.12]} p={[0, 0.38, 0.14]} c="#2b2b30" r={0.02} />
          <B t={[0.45, 0.4, 0.08]} p={[0, 0.5, -0.14]} c="#d99a4e" r={0.05} />
          <B t={[0.45, 0.4, 0.08]} p={[0, 0.5, 0.14]} c="#c98a3e" r={0.05} />
          <B t={[0.08, 0.2, 0.08]} p={[0.57, 0.05, 0]} c="#2b2b30" r={0.03} />
        </group>
      );
    case "miroir":
      return (
        <group>
          <mesh rotation={[Math.PI / 2, 0, 0]} castShadow>
            <cylinderGeometry args={[0.42, 0.42, 0.08, 40]} />
            <meshStandardMaterial color={couleur ?? "#e84393"} roughness={0.4} />
          </mesh>
          <mesh position={[0, 0, 0.045]}>
            <circleGeometry args={[0.35, 40]} />
            <meshStandardMaterial color="#dff3ff" metalness={0.6} roughness={0.08} emissive="#bfe6ff" emissiveIntensity={0.6} />
          </mesh>
          {/* reflet */}
          <mesh position={[-0.1, 0.12, 0.05]} rotation={[0, 0, 0.6]}>
            <planeGeometry args={[0.07, 0.3]} />
            <meshBasicMaterial color="#ffffff" transparent opacity={0.85} toneMapped={false} />
          </mesh>
          <B t={[0.12, 0.6, 0.08]} p={[0, -0.7, 0]} c={couleur ?? "#e84393"} r={0.04} />
        </group>
      );
    case "pigeon": {
      // pigeon de profil (bec vers +x), ~0,9 de haut ; origine au centre (posé au sol : y = 0,45 × taille)
      const gris = couleur ?? "#8e96a3";
      return (
        <group position={[0, -0.45, 0]}>
          <B t={[0.62, 0.42, 0.38]} p={[0, 0.42, 0]} c={gris} r={0.16} />
          <B t={[0.3, 0.32, 0.36]} p={[0.2, 0.48, 0]} c="#6f8f86" r={0.12} />
          <B t={[0.2, 0.2, 0.3]} p={[0.27, 0.62, 0]} c="#5f9c8a" r={0.08} />
          <B t={[0.28, 0.28, 0.26]} p={[0.33, 0.78, 0]} c="#7d8592" r={0.11} />
          <B t={[0.14, 0.06, 0.07]} p={[0.52, 0.76, 0]} c="#e8a33a" r={0.02} />
          {[-1, 1].map((s) => (
            <group key={s}>
              <mesh position={[0.42, 0.83, s * 0.12]}>
                <sphereGeometry args={[0.045, 12, 10]} />
                <meshStandardMaterial color="#f39c12" roughness={0.3} />
              </mesh>
              <mesh position={[0.445, 0.835, s * 0.15]}>
                <sphereGeometry args={[0.022, 10, 8]} />
                <meshStandardMaterial color="#111111" roughness={0.2} />
              </mesh>
              <B t={[0.46, 0.24, 0.06]} p={[-0.04, 0.46, s * 0.2]} c="#6e7682" r={0.05} />
              <B t={[0.2, 0.04, 0.065]} p={[-0.05, 0.42, s * 0.2]} c="#2d3038" r={0.015} />
              <B t={[0.2, 0.04, 0.065]} p={[-0.05, 0.5, s * 0.2]} c="#2d3038" r={0.015} />
              <B t={[0.04, 0.2, 0.04]} p={[0.02, 0.1, s * 0.08]} c="#d86b6b" r={0.015} />
              <B t={[0.14, 0.03, 0.08]} p={[0.06, 0.015, s * 0.08]} c="#d86b6b" r={0.012} />
            </group>
          ))}
          <B t={[0.3, 0.08, 0.22]} p={[-0.42, 0.38, 0]} rot={[0, 0, 0.25]} c="#5c6470" r={0.03} />
        </group>
      );
    }
    case "chaussette":
      return (
        <group rotation={[0, 0, 0.15]}>
          <B t={[0.42, 0.85, 0.3]} p={[0, 0.2, 0]} c={couleur ?? "#e74c3c"} r={0.12} />
          <B t={[0.65, 0.34, 0.3]} p={[0.13, -0.3, 0]} c={couleur ?? "#e74c3c"} r={0.14} />
          <B t={[0.46, 0.12, 0.33]} p={[0, 0.55, 0]} c="#ffffff" r={0.04} />
          <B t={[0.44, 0.1, 0.32]} p={[0, 0.25, 0]} c="#ffffff" r={0.04} />
          <B t={[0.25, 0.3, 0.31]} p={[0.36, -0.32, 0]} c="#ffffff" r={0.1} />
        </group>
      );
    case "bonbons":
      return (
        <group>
          {[
            [-0.25, 0, 0, "#e74c3c"],
            [0.22, 0.04, 0.05, "#3498db"],
            [0, 0.22, -0.05, "#f1c40f"],
            [0.05, -0.18, 0.1, "#2ecc71"],
          ].map(([x, y, z, c], i) => (
            <group key={i} position={[x as number, y as number, z as number]} rotation={[0, 0, i * 0.7]}>
              <mesh castShadow>
                <sphereGeometry args={[0.13, 16, 12]} />
                <meshStandardMaterial color={c as string} roughness={0.2} />
              </mesh>
              {[-1, 1].map((sens) => (
                <mesh key={sens} position={[sens * 0.18, 0, 0]} rotation={[0, 0, (sens * Math.PI) / 2]}>
                  <coneGeometry args={[0.09, 0.14, 8]} />
                  <meshStandardMaterial color={c as string} roughness={0.3} />
                </mesh>
              ))}
            </group>
          ))}
        </group>
      );
    case "porte":
      return (
        <group>
          <B t={[2.6, 5.4, 0.3]} p={[0, 2.7, 0]} c="#fafafa" r={0.04} />
          <B t={[2.2, 5.1, 0.2]} p={[0, 2.55, 0.08]} c={couleur ?? "#a0693d"} r={0.04} />
          <B t={[1.7, 1.8, 0.05]} p={[0, 3.6, 0.2]} c="#8e5a33" r={0.03} />
          <B t={[1.7, 1.8, 0.05]} p={[0, 1.4, 0.2]} c="#8e5a33" r={0.03} />
          <mesh position={[0.8, 2.5, 0.25]}>
            <sphereGeometry args={[0.1, 12, 8]} />
            <meshStandardMaterial color="#e8b923" metalness={0.7} roughness={0.3} />
          </mesh>
        </group>
      );
    case "baguette":
      return (
        <group rotation={[0, 0, Math.PI / 2]}>
          <mesh castShadow>
            <capsuleGeometry args={[0.16, 1.8, 6, 14]} />
            <meshStandardMaterial color={couleur ?? "#b9773a"} roughness={0.8} />
          </mesh>
          {[-0.5, 0, 0.5].map((y) => (
            <mesh key={y} position={[0.13, y, 0]} rotation={[0, 0, 0.5]}>
              <boxGeometry args={[0.05, 0.25, 0.12]} />
              <meshStandardMaterial color="#e3b27a" roughness={0.9} />
            </mesh>
          ))}
        </group>
      );
    case "table":
      return <Table p={[0, 0, 0]} t={[2.6, 2]} h={1.9} c={couleur ?? "#b98552"} />;
    case "arbre":
      return <Arbre p={[0, 0, 0]} seed={9} />;
    case "echiquier":
      return (
        <group>
          <B t={[2.0, 0.12, 2.0]} c="#5e3820" r={0.03} />
          {Array.from({ length: 64 }).map((_, i) => (
            <mesh key={i} position={[-0.875 + (i % 8) * 0.25, 0.065, -0.875 + Math.floor(i / 8) * 0.25]} rotation={[-Math.PI / 2, 0, 0]}>
              <planeGeometry args={[0.25, 0.25]} />
              <meshStandardMaterial color={(i + Math.floor(i / 8)) % 2 ? "#6b4428" : "#f0dcb4"} />
            </mesh>
          ))}
          {/* quelques pièces (position du mat du berger) */}
          {[
            [0.125, -0.875, "#fafafa", 0.5], [-0.375, 0.875, "#1b1b1b", 0.55], [0.375, 0.875, "#1b1b1b", 0.45],
            [0.625, -0.125, "#1b1b1b", 0.35], [-0.125, 0.375, "#fafafa", 0.35], [0.375, -0.375, "#fafafa", 0.4],
            [-0.625, 0.625, "#1b1b1b", 0.3], [0.875, 0.625, "#1b1b1b", 0.3],
          ].map(([x, z, c, h], i) => (
            <group key={i} position={[x as number, 0.07, z as number]}>
              <mesh position={[0, (h as number) / 2, 0]} castShadow>
                <cylinderGeometry args={[0.06, 0.1, h as number, 16]} />
                <meshStandardMaterial color={c as string} roughness={0.3} />
              </mesh>
              <mesh position={[0, (h as number) + 0.05, 0]} castShadow>
                <sphereGeometry args={[0.07, 12, 10]} />
                <meshStandardMaterial color={c as string} roughness={0.3} />
              </mesh>
            </group>
          ))}
        </group>
      );
    case "reglement":
      return (
        <group>
          <B t={[1.4, 0.45, 1.9]} c={couleur ?? "#1b3b6f"} r={0.05} />
          <B t={[1.3, 0.4, 1.8]} p={[0.06, 0, 0]} c="#fbf6e9" r={0.03} />
          <B t={[1.42, 0.06, 1.92]} p={[0, 0.24, 0]} c={couleur ?? "#1b3b6f"} r={0.02} />
        </group>
      );
    case "trophee":
      return (
        <group>
          <B t={[0.5, 0.2, 0.5]} p={[0, -0.4, 0]} c="#3a2a1d" />
          <mesh position={[0, -0.15, 0]}>
            <cylinderGeometry args={[0.06, 0.1, 0.3, 12]} />
            <meshStandardMaterial color="#f4c542" metalness={0.9} roughness={0.25} />
          </mesh>
          <mesh position={[0, 0.2, 0]}>
            <cylinderGeometry args={[0.3, 0.12, 0.45, 20]} />
            <meshStandardMaterial color="#f4c542" metalness={0.9} roughness={0.25} />
          </mesh>
        </group>
      );
  }
};
