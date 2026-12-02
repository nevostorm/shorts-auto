import React from "react";
import { random } from "remotion";
import { Arbre, Bloc, Ciel, Lampadaire, LumiereJour, LumiereNuit, type V3 } from "./commun";
import { Fanions, Horloge, LumiereInterieur, Panneau, Piece, Plafonnier, Plante, Sol } from "./mobilier";
import { damier, paves } from "./textures";
import { Maison } from "./Rue";
import { Personnage } from "../components/Personnage";
import { figurant } from "./figurants";
import type { Expression } from "../types";

/* ==================== Mairie (extérieur) ==================== */

const Drapeau: React.FC<{ p: V3 }> = ({ p }) => (
  <group position={p}>
    <Bloc t={[0.14, 4.2, 0.14]} p={[0, 0, 0]} c="#d0d0d0" r={0.05} metal={0.6} rugosite={0.3} rot={[0.5, 0, 0]} />
    <group position={[0, 1.1, 1.0]} rotation={[0.5, 0, 0]}>
      {["#1f4fb5", "#f6f6f6", "#d32a2a"].map((c, i) => (
        <Bloc key={c} t={[0.04, 1.2, 0.6]} p={[0, 0.9, 0.3 + i * 0.6]} c={c} r={0.01} />
      ))}
    </group>
  </group>
);

export const Mairie: React.FC<{ texte?: string; nuit?: boolean }> = ({ texte = "MAIRIE", nuit }) => (
  <>
    {nuit ? <Ciel haut="#050814" horizon="#1b2240" brouillard={[30, 90]} /> : <Ciel haut="#4d9fea" horizon="#d4ebfa" brouillard={[50, 140]} />}
    {nuit ? <LumiereNuit /> : <LumiereJour />}
    <Sol t={[90, 90]} p={[0, 0, -10]} texture={paves([18, 18])} />
    <group position={[0, 0, -14]}>
      {/* corps du bâtiment */}
      <Bloc t={[26, 12, 7]} p={[0, 6, 0]} c="#efe6d4" r={0.08} />
      <Bloc t={[26.6, 0.7, 7.6]} p={[0, 12.2, 0]} c="#d8cdb8" r={0.06} />
      <Bloc t={[22, 3, 6]} p={[0, 14, -0.5]} c="#5b6470" r={0.1} />
      {/* fronton triangulaire */}
      <mesh position={[0, 13.9, 3.2]} rotation={[-Math.PI / 2, 0, 0]} scale={[1, 1, 0.4]} castShadow>
        <cylinderGeometry args={[7, 7, 0.6, 3]} />
        <meshStandardMaterial color="#e7dcc6" roughness={0.9} />
      </mesh>
      <Horloge p={[0, 14.3, 3.6]} r={0.9} heure={12} minute={0} />
      {/* colonnes */}
      {[-6, -3, 0, 3, 6].map((x) => (
        <mesh key={x} position={[x, 5.3, 4.2]} castShadow receiveShadow>
          <cylinderGeometry args={[0.55, 0.62, 10.6, 24]} />
          <meshStandardMaterial color="#f6f1e6" roughness={0.8} />
        </mesh>
      ))}
      <Bloc t={[15, 1.7, 2.4]} p={[0, 11.3, 4.2]} c="#e7dcc6" r={0.05} />
      <Panneau texte={texte} t={[8, 1.3]} p={[0, 11.3, 5.46]} fond="#e7dcc6" couleur="#2a3550" police="800" />
      {/* porte */}
      <Bloc t={[3.4, 5.2, 0.3]} p={[0, 3.2, 3.55]} c="#6b3f26" r={0.08} />
      {/* fenêtres */}
      {[-10.5, -8, 8, 10.5].flatMap((x) =>
        [3.4, 8].map((y) => (
          <group key={`${x}${y}`} position={[x, y, 3.55]}>
            <Bloc t={[1.8, 2.8, 0.14]} c="#fafafa" r={0.04} />
            <Bloc
              t={[1.5, 2.5, 0.06]}
              p={[0, 0, 0.06]}
              c={nuit ? "#ffd98a" : "#5e7fa6"}
              emissif={nuit ? "#ffc46b" : undefined}
              r={0.02}
              rugosite={0.15}
              ombre={false}
            />
          </group>
        ))
      )}
      {/* marches */}
      {[0, 1, 2].map((i) => (
        <Bloc key={i} t={[16 - i * 1.2, 0.35, 1.2]} p={[0, 0.17 + i * 0.35, 6.4 - i * 0.9]} c="#d6d0c4" r={0.04} />
      ))}
      <Drapeau p={[-2.2, 11.6, 3.9]} />
      <Drapeau p={[2.2, 11.6, 3.9]} />
    </group>
    {/* parvis */}
    <Lampadaire p={[-9, 0, -3]} nuit={!!nuit} cote={1} />
    <Lampadaire p={[9, 0, -3]} nuit={!!nuit} cote={-1} />
    <Plante p={[-6, 0, -4.6]} taille={1.2} />
    <Plante p={[6, 0, -4.6]} taille={1.2} />
    <Arbre p={[-14, 0, 2]} seed={7} />
    <Arbre p={[14, 0, -1]} seed={8} />
  </>
);

/* ==================== Boulangerie (intérieur) ==================== */

const Baguette: React.FC<{ p: V3; rot?: V3 }> = ({ p, rot = [0, 0, 0] }) => (
  <mesh position={p} rotation={rot} castShadow>
    <capsuleGeometry args={[0.13, 1.5, 6, 12]} />
    <meshStandardMaterial color="#d99a4e" roughness={0.75} />
  </mesh>
);

const Viennoiserie: React.FC<{ p: V3; seed: number }> = ({ p, seed }) => {
  const type = Math.floor(random(`vi${seed}`) * 3);
  if (type === 0)
    return (
      <mesh position={p} rotation={[Math.PI / 2, 0, random(`vr${seed}`) * 3]} castShadow>
        <torusGeometry args={[0.2, 0.12, 10, 16, Math.PI * 1.2]} />
        <meshStandardMaterial color="#d6913f" roughness={0.7} />
      </mesh>
    );
  if (type === 1)
    return (
      <mesh position={p} castShadow>
        <sphereGeometry args={[0.25, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2]} />
        <meshStandardMaterial color="#8b4a2b" roughness={0.6} />
      </mesh>
    );
  return <Bloc t={[0.5, 0.18, 0.35]} p={p} c="#e8b86b" r={0.08} ombre={false} />;
};

export const Boulangerie: React.FC<{ texte?: string }> = ({ texte = "BOULANGERIE" }) => (
  <>
    <Piece murBas="#c98f5a" murHaut="#f7ead4" sol={damier([7, 9], "#f1ece2", "#8a4b32")} plinthe="#7a4a2a" />
    <LumiereInterieur soleil={[14, 14, 12]} />
    {/* enseigne */}
    <Panneau texte={texte} t={[9, 1.5]} p={[0, 7.2, -6.85]} fond="#7a1f2b" couleur="#ffffff" police="800" />
    {/* étagères à pains sur le mur du fond */}
    {[2.6, 4.2, 5.8].map((y, r) => (
      <group key={y}>
        <Bloc t={[14, 0.16, 1.0]} p={[0, y, -6.4]} c="#8b5a33" r={0.03} />
        {Array.from({ length: 16 }).map((_, i) => (
          <Baguette key={i} p={[-6.6 + i * 0.88, y + 0.35, -6.4]} rot={[0.35, 0, 0.12 * (r % 2 ? 1 : -1)]} />
        ))}
      </group>
    ))}
    {/* vitrine-comptoir */}
    <group position={[0, 0, -3.2]}>
      <Bloc t={[13, 2.2, 1.8]} p={[0, 1.1, 0]} c="#7a4a2a" r={0.06} />
      <Bloc t={[13.2, 0.12, 2.0]} p={[0, 2.25, 0]} c="#e8dcc8" r={0.03} />
      <mesh position={[0, 2.9, 0.1]}>
        <boxGeometry args={[12.6, 1.2, 1.6]} />
        <meshPhysicalMaterial color="#e8f6ff" transmission={0.0} transparent opacity={0.22} roughness={0.05} />
      </mesh>
      {Array.from({ length: 18 }).map((_, i) => (
        <Viennoiserie key={i} p={[-5.8 + (i % 9) * 1.45, 2.45, i < 9 ? -0.35 : 0.4]} seed={i} />
      ))}
      {/* caisse */}
      <Bloc t={[1.3, 0.9, 1.0]} p={[5.4, 3.75, 0]} c="#3a3d45" r={0.08} />
      <Bloc t={[0.9, 0.5, 0.1]} p={[5.4, 4.2, -0.3]} c="#5ad1ff" emissif="#2a9fd0" r={0.03} ombre={false} />
    </group>
    <Horloge p={[-8, 6.8, -6.85]} r={0.6} heure={7} minute={30} />
    <Plante p={[8.4, 0, 3]} />
    {[-4, 0, 4].map((x) => (
      <Plafonnier key={x} p={[x, 8.4, 1]} />
    ))}
  </>
);

/* ==================== Place du village avec foule ==================== */

const Fontaine: React.FC<{ p: V3 }> = ({ p }) => (
  <group position={p}>
    <mesh position={[0, 0.5, 0]} castShadow receiveShadow>
      <cylinderGeometry args={[3.2, 3.4, 1, 40]} />
      <meshStandardMaterial color="#d8d2c6" roughness={0.8} />
    </mesh>
    <mesh position={[0, 0.95, 0]}>
      <cylinderGeometry args={[2.9, 2.9, 0.1, 40]} />
      <meshStandardMaterial color="#5fb3e0" roughness={0.1} metalness={0.1} />
    </mesh>
    <mesh position={[0, 2, 0]} castShadow>
      <cylinderGeometry args={[0.35, 0.5, 2.2, 20]} />
      <meshStandardMaterial color="#d8d2c6" />
    </mesh>
    <mesh position={[0, 3.1, 0]} castShadow>
      <cylinderGeometry args={[1.3, 0.6, 0.5, 24]} />
      <meshStandardMaterial color="#d8d2c6" />
    </mesh>
  </group>
);

// écarte les figurants trop proches (sinon deux têtes fusionnent) ; même calcul dans blender/decors.py
const ecarter = (gens: { x: number; z: number }[], min: number) => {
  for (let passe = 0; passe < 10; passe++) {
    for (let i = 0; i < gens.length; i++) {
      for (let j = i + 1; j < gens.length; j++) {
        const dx = gens[j].x - gens[i].x;
        const dz = gens[j].z - gens[i].z;
        const d = Math.hypot(dx, dz) || 1e-6;
        if (d < min) {
          const k = (min - d) / 2 / d;
          gens[i].x -= dx * k;
          gens[i].z -= dz * k;
          gens[j].x += dx * k;
          gens[j].z += dz * k;
        }
      }
    }
  }
};

const EXPRESSIONS_FOULE: Expression[] = ["content", "rire", "surpris", "neutre", "content"];

export const Place: React.FC<{ nuit?: boolean; foule?: number; humeurFoule?: Expression }> = ({ nuit, foule = 16, humeurFoule }) => {
  // figurants disposés en arc derrière la zone de jeu (origine dégagée)
  const gens = Array.from({ length: foule }).map((_, i) => {
    const a = -1.1 + (2.2 * i) / Math.max(1, foule - 1) + (random(`pa${i}`) - 0.5) * 0.12;
    const rayon = 7 + random(`pr${i}`) * 5;
    return {
      x: Math.sin(a) * rayon,
      z: -Math.cos(a) * rayon + 1,
      rot: -a + (random(`po${i}`) - 0.5) * 0.6,
      expr: humeurFoule ?? EXPRESSIONS_FOULE[Math.floor(random(`pe${i}`) * EXPRESSIONS_FOULE.length)],
      anim: random(`pn${i}`) > 0.8 ? ("bras-leves" as const) : ("idle" as const),
    };
  });
  ecarter(gens, 1.7);
  return (
    <>
      {nuit ? <Ciel haut="#050814" horizon="#1b2240" brouillard={[30, 90]} /> : <Ciel haut="#4d9fea" horizon="#d4ebfa" brouillard={[50, 140]} />}
      {nuit ? <LumiereNuit /> : <LumiereJour />}
      <Sol t={[100, 100]} p={[0, 0, -10]} texture={paves([22, 22])} />
      {/* façades autour de la place */}
      {[-15, -7.5, 0, 7.5, 15].map((x, i) => (
        <Maison key={x} x={x} z={-22} seed={40 + i} nuit={!!nuit} cote={1} rotY={0} />
      ))}
      <Maison x={-21} z={-12} seed={50} nuit={!!nuit} cote={-1} />
      <Maison x={21} z={-12} seed={51} nuit={!!nuit} cote={1} />
      <Fontaine p={[0, 0, -14]} />
      <Fanions de={[-14, 9, -8]} a={[14, 9, -8]} />
      <Fanions de={[-14, 8.5, -16]} a={[14, 8.5, -16]} />
      <Lampadaire p={[-11, 0, -4]} nuit={!!nuit} cote={1} />
      <Lampadaire p={[11, 0, -4]} nuit={!!nuit} cote={-1} />
      {gens.map((g, i) => (
        <Personnage
          key={i}
          tenue={figurant(100 + i)}
          expression={g.expr}
          position={[g.x, 0, g.z]}
          rotationY={g.rot}
          anim={g.anim}
          opacite={1}
        />
      ))}
    </>
  );
};

/* ==================== Salle des mariages (mairie, intérieur) ==================== */

export const SalleMariage: React.FC<{ texte?: string }> = ({ texte = "SALLE DES MARIAGES" }) => (
  <>
    <Piece murBas="#e8dcc6" murHaut="#f7f1e6" sol={paves([6, 8], "#d8cbb4")} plinthe="#a88a5a" plafond="#ddd3c2" />
    <LumiereInterieur soleil={[-14, 14, 10]} />
    <Panneau texte={texte} t={[8, 1.2]} p={[0, 7.3, -6.85]} fond="#f7f1e6" couleur="#2a3550" police="800" />
    {/* drapeaux tricolores encadrant le bureau */}
    {[-4.5, 4.5].map((x) => (
      <group key={x} position={[x, 3.6, -6.8]}>
        {["#1f4fb5", "#f6f6f6", "#d32a2a"].map((c, i) => (
          <Bloc key={c} t={[0.7, 4.6, 0.06]} p={[-0.7 + i * 0.7, 0, 0]} c={c} r={0.02} />
        ))}
      </group>
    ))}
    {/* bureau du maire */}
    <Bloc t={[6, 2.1, 1.8]} p={[0, 1.05, -4.2]} c="#7a4a2a" r={0.06} />
    <Bloc t={[6.2, 0.12, 2.0]} p={[0, 2.16, -4.2]} c="#5e3820" r={0.03} />
    <Bloc t={[1.6, 0.06, 1.1]} p={[-1.2, 2.25, -4.1]} c="#fbf6e9" r={0.01} ombre={false} />
    <group position={[2.2, 2.6, -4.2]}>
      <mesh position={[0, -0.2, 0]}>
        <cylinderGeometry args={[0.25, 0.2, 0.5, 16]} />
        <meshStandardMaterial color="#e8f6ff" transparent opacity={0.5} roughness={0.05} />
      </mesh>
      {["#e74c3c", "#ffffff", "#e84393", "#f1c40f"].map((c, i) => (
        <mesh key={c} position={[Math.sin(i * 1.6) * 0.18, 0.25 + (i % 2) * 0.1, Math.cos(i * 1.6) * 0.18]}>
          <sphereGeometry args={[0.16, 12, 10]} />
          <meshStandardMaterial color={c} />
        </mesh>
      ))}
    </group>
    {/* tapis rouge dans l'allée */}
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.015, 3.5]} receiveShadow>
      <planeGeometry args={[3, 15]} />
      <meshStandardMaterial color="#b3202e" roughness={1} />
    </mesh>
    {/* invités assis de part et d'autre, tournés vers le maire */}
    {[-7.4, -5.8, -4.2, 4.2, 5.8, 7.4].flatMap((x, i) =>
      [0.5, 3.2, 5.9].map((z, j) => (
        <group key={`${i}${j}`} position={[x, 0, z]}>
          <Bloc t={[1.2, 0.14, 1.1]} p={[0, 1.15, 0]} c="#c9a15a" r={0.04} />
          <Bloc t={[1.2, 1.4, 0.14]} p={[0, 1.9, 0.5]} c="#c9a15a" r={0.04} />
          {random(`inv${i}${j}`) > 0.25 && (
            <group position={[0, -0.9, 0.05]}>
              <Personnage
                tenue={figurant(300 + i * 3 + j)}
                expression={random(`ie${i}${j}`) > 0.5 ? "content" : "neutre"}
                position={[0, 0, 0]}
                rotationY={Math.PI}
                anim="idle"
                opacite={1}
                graine={i * 3 + j}
              />
            </group>
          )}
        </group>
      ))
    )}
    <Plante p={[-8.6, 0, -6]} taille={1.2} />
    <Plante p={[8.6, 0, -6]} taille={1.2} />
    {[-4, 4].map((x) => [-2, 6].map((z) => <Plafonnier key={`${x}${z}`} p={[x, 8.4, z]} />))}
  </>
);
