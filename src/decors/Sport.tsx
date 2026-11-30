import React from "react";
import { random } from "remotion";
import * as THREE from "three";
import { Bloc, Ciel, Lampadaire, LumiereJour, type V3 } from "./commun";
import { Affiche, Etagere, FenetreMur, Horloge, LumiereInterieur, Panneau, Piece, Plafonnier, Plante, Sol, Table } from "./mobilier";
import { parquet } from "./textures";
import { Personnage } from "../components/Personnage";
import { figurant } from "./figurants";

/* ---------- textures propres au sport ---------- */
const cacheTex = new Map<string, THREE.CanvasTexture>();
const tex = (cle: string, l: number, h: number, dessin: (g: CanvasRenderingContext2D) => void, rep: [number, number]) => {
  const k = `${cle}${rep}`;
  if (cacheTex.has(k)) return cacheTex.get(k)!;
  const c = document.createElement("canvas");
  c.width = l;
  c.height = h;
  dessin(c.getContext("2d")!);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(...rep);
  t.anisotropy = 8;
  cacheTex.set(k, t);
  return t;
};
// pelouse rayée (tonte)
const pelouse = () =>
  tex("pelouse", 256, 256, (g) => {
    g.fillStyle = "#4caf50";
    g.fillRect(0, 0, 256, 256);
    g.fillStyle = "#43a047";
    g.fillRect(0, 0, 256, 128);
    for (let i = 0; i < 1500; i++) {
      g.fillStyle = random(`pl${i}`) > 0.5 ? "rgba(255,255,255,0.05)" : "rgba(0,0,0,0.06)";
      g.fillRect(random(`px${i}`) * 256, random(`py${i}`) * 256, 2, 3);
    }
  }, [6, 12]);
const tartan = () =>
  tex("tartan", 128, 128, (g) => {
    g.fillStyle = "#c2452f";
    g.fillRect(0, 0, 128, 128);
    for (let i = 0; i < 600; i++) {
      g.fillStyle = random(`tt${i}`) > 0.5 ? "rgba(255,255,255,0.05)" : "rgba(0,0,0,0.08)";
      g.fillRect(random(`tx${i}`) * 128, random(`ty${i}`) * 128, 2, 2);
    }
  }, [20, 2]);

/* ---------- éléments ---------- */
export const PanierBasket: React.FC<{ p: V3; rotY?: number }> = ({ p, rotY = 0 }) => (
  <group position={p} rotation={[0, rotY, 0]}>
    <Bloc t={[3.4, 2.2, 0.15]} p={[0, 6.4, 0]} c="#fafafa" r={0.04} />
    <Bloc t={[1.3, 0.9, 0.05]} p={[0, 6.1, 0.1]} c="#e74c3c" r={0.02} ombre={false} />
    <Bloc t={[1.1, 0.7, 0.06]} p={[0, 6.1, 0.12]} c="#fafafa" r={0.02} ombre={false} />
    <mesh position={[0, 5.45, 0.75]} rotation={[Math.PI / 2, 0, 0]}>
      <torusGeometry args={[0.5, 0.045, 8, 32]} />
      <meshStandardMaterial color="#ff6a2b" />
    </mesh>
    {/* filet */}
    <mesh position={[0, 5.0, 0.75]}>
      <cylinderGeometry args={[0.5, 0.3, 0.9, 16, 1, true]} />
      <meshStandardMaterial color="#ffffff" wireframe transparent opacity={0.7} />
    </mesh>
  </group>
);

const Cage: React.FC<{ p: V3 }> = ({ p }) => (
  <group position={p}>
    <Bloc t={[0.25, 4.2, 0.25]} p={[-6, 2.1, 0]} c="#fafafa" r={0.08} />
    <Bloc t={[0.25, 4.2, 0.25]} p={[6, 2.1, 0]} c="#fafafa" r={0.08} />
    <Bloc t={[12.25, 0.25, 0.25]} p={[0, 4.2, 0]} c="#fafafa" r={0.08} />
    <mesh position={[0, 2.1, -1.5]}>
      <boxGeometry args={[12, 4.2, 3]} />
      <meshStandardMaterial color="#ffffff" wireframe transparent opacity={0.35} />
    </mesh>
  </group>
);

const Gradins: React.FC<{ p: V3; rotY?: number; rangs?: number; largeur?: number; graine?: number; spectateurs?: boolean }> = ({
  p,
  rotY = 0,
  rangs = 4,
  largeur = 18,
  graine = 0,
  spectateurs = true,
}) => (
  <group position={p} rotation={[0, rotY, 0]}>
    {Array.from({ length: rangs }).map((_, r) => (
      <group key={r}>
        <Bloc t={[largeur, 0.8 * (r + 1), 1.6]} p={[0, 0.4 * (r + 1), -r * 1.6]} c={r % 2 ? "#3a6fb5" : "#2f5f9e"} r={0.05} />
        {spectateurs &&
          Array.from({ length: Math.floor(largeur / 2) }).map((_, i) =>
            random(`gr${graine}${r}${i}`) > 0.35 ? (
              <group key={i} position={[-largeur / 2 + 1 + i * 2, 0.8 * (r + 1) - 0.95, -r * 1.6]}>
                <Personnage
                  tenue={figurant(500 + graine * 50 + r * 10 + i)}
                  expression={random(`ge${graine}${r}${i}`) > 0.5 ? "content" : "surpris"}
                  position={[0, 0, 0]}
                  rotationY={0}
                  anim={random(`ga${graine}${r}${i}`) > 0.8 ? "applaudit" : "idle"}
                  opacite={1}
                  graine={r * 10 + i}
                />
              </group>
            ) : null
          )}
      </group>
    ))}
  </group>
);

/* ==================== Gymnase ==================== */
export const Gymnase: React.FC<{ texte?: string }> = ({ texte = "GYMNASE" }) => (
  <>
    <Piece demiLargeur={12} fond={8} hauteur={11} murBas="#4a78b8" murHaut="#f3ead2" sol={parquet([6, 8], "#d9a86a")} plinthe="#2f5f9e" plafond="#d9d2c4" />
    <LumiereInterieur chaude soleil={[-14, 16, 8]} intensite={1.1} />
    {/* lignes du terrain */}
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.012, 2]}>
      <ringGeometry args={[2.6, 2.75, 64]} />
      <meshStandardMaterial color="#ffffff" />
    </mesh>
    {[-1, 1].map((s) => (
      <mesh key={s} rotation={[-Math.PI / 2, 0, 0]} position={[s * 9.5, 0.012, 3]}>
        <planeGeometry args={[0.15, 22]} />
        <meshStandardMaterial color="#ffffff" />
      </mesh>
    ))}
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.011, -5.2]}>
      <planeGeometry args={[6, 5.5]} />
      <meshStandardMaterial color="#c0392b" roughness={0.9} />
    </mesh>
    <PanierBasket p={[0, 0, -7.9]} />
    <Panneau texte={texte} t={[6, 1.1]} p={[0, 9.6, -7.85]} fond="#2f5f9e" couleur="#ffffff" police="800" />
    <Horloge p={[7.5, 8.5, -7.85]} r={0.6} />
    <Gradins p={[-10.5, 0, 6]} rotY={Math.PI / 2} rangs={3} largeur={14} graine={1} />
    {[-6, 6].map((x) => (
      <FenetreMur key={x} p={[x, 9, -7.9]} t={[3.4, 1.6]} />
    ))}
    {/* tapis de gym et plots */}
    <Bloc t={[3, 0.35, 2]} p={[8.6, 0.17, -5.5]} c="#2e86de" r={0.12} />
    <Bloc t={[3, 0.35, 2]} p={[8.6, 0.52, -5.4]} c="#e84393" r={0.12} />
    {[-2, -1, 0, 1].map((i) => (
      <mesh key={i} position={[7 + i * 0.8, 0.3, 4]}>
        <coneGeometry args={[0.25, 0.6, 16]} />
        <meshStandardMaterial color="#ff9f1a" />
      </mesh>
    ))}
    {[-6, 0, 6].map((x) => [-3, 5].map((z) => <Plafonnier key={`${x}${z}`} p={[x, 10.9, z]} t={[3, 1]} />))}
  </>
);

/* ==================== Stade (pelouse + piste) ==================== */
export const Stade: React.FC<{ texte?: string }> = ({ texte = "STADE MUNICIPAL" }) => (
  <>
    <Ciel haut="#4d9fea" horizon="#d4ebfa" brouillard={[60, 160]} />
    <LumiereJour />
    {/* pelouse derrière, piste au premier plan (z de 3 à 9) */}
    <Sol t={[80, 50]} p={[0, 0, -22]} texture={pelouse()} rugosite={1} />
    <Sol t={[80, 7]} p={[0, 0.005, 6]} texture={tartan()} rugosite={0.9} />
    <Sol t={[80, 30]} p={[0, -0.01, 24]} texture={pelouse()} rugosite={1} />
    {[3.1, 4.8, 6.5, 8.2].map((z) => (
      <mesh key={z} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.012, z]}>
        <planeGeometry args={[80, 0.1]} />
        <meshStandardMaterial color="#ffffff" />
      </mesh>
    ))}
    {/* lignes du terrain */}
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.01, -2]}>
      <planeGeometry args={[60, 0.18]} />
      <meshStandardMaterial color="#ffffff" />
    </mesh>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.01, -16]}>
      <planeGeometry args={[24, 0.18]} />
      <meshStandardMaterial color="#ffffff" />
    </mesh>
    <Cage p={[0, 0, -20]} />
    <Gradins p={[0, 0, -26]} rangs={4} largeur={30} graine={2} />
    <Panneau texte={texte} t={[10, 1.4]} p={[0, 6.4, -33]} fond="#1b3b6f" couleur="#ffffff" police="800" />
    {/* projecteurs */}
    {[-18, 18].map((x) => (
      <group key={x} position={[x, 0, -24]}>
        <Bloc t={[0.5, 16, 0.5]} p={[0, 8, 0]} c="#9aa3ad" r={0.1} metal={0.5} />
        <Bloc t={[3.5, 2, 0.6]} p={[0, 16.5, 0.3]} c="#e8e8e8" emissif="#ffffff" r={0.1} />
      </group>
    ))}
    <Lampadaire p={[-12, 0, 11]} nuit={false} cote={1} />
  </>
);

/* ==================== Bibliothèque ==================== */
const LampeBanquier: React.FC<{ p: V3 }> = ({ p }) => (
  <group position={p}>
    <Bloc t={[0.5, 0.1, 0.35]} c="#c9a15a" r={0.03} metal={0.6} />
    <Bloc t={[0.06, 0.6, 0.06]} p={[0, 0.3, 0]} c="#c9a15a" r={0.02} metal={0.6} />
    <mesh position={[0, 0.65, 0.05]} rotation={[0, 0, Math.PI / 2]}>
      <cylinderGeometry args={[0.18, 0.18, 0.8, 16, 1, false, 0, Math.PI]} />
      <meshStandardMaterial color="#1e7a4c" emissive="#0d3b24" side={THREE.DoubleSide} />
    </mesh>
    <pointLight position={[0, 0.5, 0]} intensity={4} distance={3} color="#ffe6a8" />
  </group>
);

export const Bibliotheque: React.FC<{ texte?: string }> = ({ texte = "BIBLIOTHÈQUE" }) => (
  <>
    <Piece murBas="#8a5a33" murHaut="#efe3c8" sol={parquet([5, 7], "#9b6a3f")} plinthe="#5e3820" plafond="#d8ccb4" />
    <LumiereInterieur chaude soleil={[-14, 13, 6]} intensite={0.95} />
    <Panneau texte={texte} t={[6, 1]} p={[0, 7.6, -6.85]} fond="#5e3820" couleur="#f3e6c8" police="800" />
    {[-7, -3.5, 3.5, 7].map((x, i) => (
      <Etagere key={x} p={[x, 0, -6.4]} seed={60 + i} l={3.2} />
    ))}
    <group position={[0, 0, -6.6]}>
      <Bloc t={[2.6, 1.1, 0.06]} p={[0, 5.2, 0.3]} c="#fffbe6" r={0.03} ombre={false} />
    </group>
    <Panneau texte={"SILENCE"} t={[2.2, 0.7]} p={[0, 5.3, -6.25]} fond="#c0392b" couleur="#ffffff" />
    <Etagere p={[-9.4, 0, 1]} rot={[0, Math.PI / 2, 0]} seed={70} l={4} />
    <Etagere p={[9.4, 0, 1]} rot={[0, -Math.PI / 2, 0]} seed={71} l={4} />
    {/* tables de lecture avec lampes et piles de livres */}
    {[-5.5, 5.5].map((x, i) => (
      <group key={x}>
        <Table p={[x, 0, -2]} t={[3.4, 2]} h={2.0} c="#7a4a2a" />
        <LampeBanquier p={[x - 0.8, 2.1, -2.4]} />
        {[0, 1, 2].map((k) => (
          <Bloc key={k} t={[0.9, 0.2, 0.65]} p={[x + 0.7, 2.18 + k * 0.21, -1.9]} rot={[0, k * 0.2, 0]} c={["#c0392b", "#2980b9", "#27ae60"][(k + i) % 3]} r={0.03} />
        ))}
      </group>
    ))}
    <Plante p={[8.6, 0, 5]} />
    <Horloge p={[-8.5, 6.8, -6.85]} r={0.5} />
    <Affiche p={[9.9, 5.6, -3]} rot={[0, -Math.PI / 2, 0]} seed={33} />
    <FenetreMur p={[-9.9, 5, 6]} rot={[0, Math.PI / 2, 0]} />
    {[-4, 4].map((x) => [-1, 6].map((z) => <Plafonnier key={`${x}${z}`} p={[x, 8.4, z]} />))}
  </>
);
