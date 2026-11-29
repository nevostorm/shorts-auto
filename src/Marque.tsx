import React, { useLayoutEffect } from "react";
import { AbsoluteFill, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { Bloom, EffectComposer, N8AO, SMAA } from "@react-three/postprocessing";
import { Personnage } from "./components/Personnage";
import { Place } from "./decors/Ville";
import type { Expression, Tenue, Anim, ObjetType } from "./types";
import "./lib/polices";

// Identité visuelle de la chaîne « Histoires Absurdes » : photo de profil et bannière.

const Vise: React.FC<{ pos: [number, number, number]; cible: [number, number, number]; fov: number }> = ({ pos, cible, fov }) => {
  const { camera } = useThree();
  useLayoutEffect(() => {
    camera.position.set(...pos);
    camera.lookAt(...cible);
    // @ts-expect-error perspective
    camera.fov = fov;
    camera.updateProjectionMatrix();
  }, [camera, pos, cible, fov]);
  return null;
};

const HEROS: Tenue = { peau: "#eab892", haut: "#348ed7", typeHaut: "sweat", bas: "#23283c", cheveux: "#5a3a22", coiffure: "boucles" };
const POLICE = "Poppins, sans-serif";

/** Photo de profil 800×800 : le héros, l'air malicieux, sur fond coloré (zone utile = cercle). */
export const PhotoProfil: React.FC = () => {
  const { width, height } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 40%, #ffd166 0%, #ff8c42 55%, #e2557a 100%)" }}>
      <ThreeCanvas width={width} height={height} gl={{ alpha: true, antialias: true }} camera={{ fov: 30 }}>
        <Vise pos={[0.9, 4.95, 6.2]} cible={[0, 4.45, 0]} fov={30} />
        <hemisphereLight args={["#ffffff", "#c28a6a", 1.4]} />
        <directionalLight position={[4, 8, 10]} intensity={2.4} />
        <Personnage tenue={HEROS} expression="malicieux" position={[0, 0, 0]} rotationY={0.18} anim="idle" opacite={1} graine={3} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

type Figurant = { tenue: Tenue; e: Expression; x: number; z: number; r: number; anim: Anim; tient?: ObjetType };

const GAUCHE: Figurant[] = [
  { tenue: HEROS, e: "surpris", x: -10.6, z: 0, r: 0.35, anim: "haussement" },
  { tenue: { peau: "#d9a27c", haut: "#e84393", typeHaut: "tshirt", bas: "#2c3e50", cheveux: "#2a1c14", coiffure: "longue" }, e: "malicieux", x: -13.4, z: -1, r: 0.4, anim: "bras-croises" },
  { tenue: { peau: "#f0c9a8", haut: "#8e44ad", typeHaut: "chemise", bas: "#4a2f5a", cheveux: "#d8d8d8", coiffure: "chignon", accessoires: ["lunettes"] }, e: "confus", x: -16.2, z: -2, r: 0.5, anim: "reflechit" },
];
const DROITE: Figurant[] = [
  { tenue: { peau: "#d9a27c", haut: "#22283a", typeHaut: "costume", bas: "#22283a", cheveux: "#2a2a2a", coiffure: "courte", accessoires: ["moustache", "echarpe-maire"] }, e: "terrifie", x: 10.6, z: 0, r: -0.35, anim: "bras-leves" },
  { tenue: { peau: "#eab892", haut: "#3f9a5a", typeHaut: "chemise", bas: "#3b3b3b", cheveux: "#4a2f1d", coiffure: "courte", accessoires: ["moustache"] }, e: "rire", x: 13.4, z: -1, r: -0.4, anim: "victoire", tient: "grille-pain" },
  { tenue: { peau: "#d9a27c", haut: "#e67e22", typeHaut: "tshirt", bas: "#1f4f7a", cheveux: "#2a1c14", coiffure: "courte", accessoires: ["casquette"], taille: 0.72 }, e: "malicieux", x: 16.2, z: -2, r: -0.5, anim: "tend", tient: "bonbons" },
];

/** Bannière YouTube 2560×1440 : tout l'essentiel tient dans la bande centrale (1546×423 sur mobile). */
export const Banniere: React.FC = () => {
  const { width, height } = useVideoConfig();
  return (
    <AbsoluteFill>
      <ThreeCanvas width={width} height={height} shadows gl={{ antialias: true }} camera={{ fov: 22 }}>
        <Vise pos={[0, 4.2, 48]} cible={[0, 3.4, 0]} fov={22} />
        <Place foule={0} />
        {[...GAUCHE, ...DROITE].map((f, i) => (
          <Personnage key={i} tenue={f.tenue} expression={f.e} position={[f.x, 0, f.z]} rotationY={f.r} anim={f.anim} tient={f.tient} opacite={1} graine={i * 5} />
        ))}
        <EffectComposer multisampling={0}>
          <N8AO aoRadius={1.5} intensity={1.6} distanceFalloff={1} quality="high" halfRes={false} />
          <Bloom intensity={0.2} luminanceThreshold={0.8} mipmapBlur />
          <SMAA />
        </EffectComposer>
      </ThreeCanvas>
      {/* titre dans la zone visible partout */}
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "column" }}>
        <div style={{ fontFamily: POLICE, fontWeight: 900, fontSize: 132, color: "#ffffff", WebkitTextStroke: "22px #1b1b2f", paintOrder: "stroke fill", letterSpacing: 2, lineHeight: 1, textShadow: "0 12px 0 rgba(0,0,0,0.35)" }}>
          HISTOIRES <span style={{ color: "#ff5d3a" }}>ABSURDES</span>
        </div>
        <div style={{ marginTop: 26, fontFamily: POLICE, fontWeight: 800, fontSize: 46, color: "#1b1b2f", background: "#ffd166", padding: "10px 34px", borderRadius: 40, border: "6px solid #1b1b2f" }}>
          Des mondes aux règles complètement folles
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
