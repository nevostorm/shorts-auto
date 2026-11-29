import React, { useLayoutEffect } from "react";
import { useThree } from "@react-three/fiber";
import { AbsoluteFill, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { Personnage } from "./components/Personnage";
import type { Anim, ObjetType } from "./types";
import "./lib/polices";

// Planche de contrôle : tous les gestes, vus de trois quarts.
const GESTES: [Anim, ObjetType?][] = [
  ["idle"], ["marche"], ["court"], ["pointe"], ["tend", "cadeau"],
  ["bras-croises"], ["bras-leves"], ["victoire", "trophee"], ["salut"], ["applaudit"],
  ["haussement"], ["mains-hanches"], ["reflechit"], ["telephone", "telephone"], ["moque"],
  ["agenouille", "ecrin"], ["assis"], ["tombe"], ["essouffle"], ["lance", "ballon"],
  ["danse"], ["lit", "livre"], ["tremble"], ["saute"], ["allonge"],
];
const COLS = 5;

const Vise: React.FC = () => {
  const { camera } = useThree();
  useLayoutEffect(() => {
    camera.position.set(14, 9, 60);
    camera.lookAt(0, 0, 0);
    camera.updateProjectionMatrix();
  }, [camera]);
  return null;
};

export const PlanchePoses: React.FC = () => {
  const { width, height } = useVideoConfig();
  const pasX = 6.0;
  const pasZ = 6.6;
  return (
    <AbsoluteFill style={{ backgroundColor: "#dcecf7" }}>
      <ThreeCanvas width={width} height={height} orthographic shadows camera={{ zoom: 52, near: 0.1, far: 300 }}>
        <Vise />
        <hemisphereLight args={["#ffffff", "#9a8f80", 1.3]} />
        <directionalLight position={[10, 20, 14]} intensity={2.2} castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-40} shadow-camera-right={40} shadow-camera-top={40} shadow-camera-bottom={-40} />
        {GESTES.map(([a, obj], i) => {
          const c = i % COLS;
          const l = Math.floor(i / COLS);
          return (
            <Personnage key={a} tenue={{ coiffure: "courte" }} expression={a === "tombe" || a === "allonge" ? "etourdi" : a === "moque" ? "rire" : "content"}
              position={[(c - 2) * pasX, (2 - l) * pasZ - 1, l * 6]} rotationY={0.35} anim={a} tient={obj} opacite={1} graine={i * 9} />
          );
        })}
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
