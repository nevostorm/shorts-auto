import React from "react";
import { AbsoluteFill, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { Personnage, HAUTEUR_TETE } from "./components/Personnage";
import { EXPRESSIONS } from "./components/Visage";
import "./lib/polices";

// Planche de contrôle : toutes les expressions côte à côte (gros plan sur les têtes).
const COLS = 4;

export const PlancheExpressions: React.FC = () => {
  const { width, height } = useVideoConfig();
  const lignes = Math.ceil(EXPRESSIONS.length / COLS);
  const pasX = 2.2;
  const pasY = 2.3;
  return (
    <AbsoluteFill style={{ backgroundColor: "#cfe6f7" }}>
      <ThreeCanvas width={width} height={height} orthographic camera={{ zoom: 125, position: [0, 0, 30], near: 0.1, far: 100 }}>
        <hemisphereLight args={["#ffffff", "#9a8f80", 1.4]} />
        <directionalLight position={[4, 8, 12]} intensity={2.2} />
        {EXPRESSIONS.map((e, i) => {
          const c = i % COLS;
          const l = Math.floor(i / COLS);
          const x = (c - (COLS - 1) / 2) * pasX;
          const y = ((lignes - 1) / 2 - l) * pasY - HAUTEUR_TETE - 0.35;
          return (
            <Personnage key={e} tenue={{ coiffure: "courte" }} expression={e} position={[x, y, l * 3]} rotationY={0} anim="idle" opacite={1} graine={i * 7 + 50} />
          );
        })}
      </ThreeCanvas>
      {EXPRESSIONS.map((e, i) => {
        const c = i % COLS;
        const l = Math.floor(i / COLS);
        const x = width / 2 + (c - (COLS - 1) / 2) * 2.2 * 125;
        const y = height / 2 - (((lignes - 1) / 2 - l) * 2.3 - 1.05) * 125;
        return (
          <div key={e} style={{ position: "absolute", left: x - 120, top: y, width: 240, textAlign: "center", fontFamily: "Poppins", fontWeight: 800, fontSize: 30, color: "#1b2a3a" }}>
            {e}
          </div>
        );
      })}
    </AbsoluteFill>
  );
};
