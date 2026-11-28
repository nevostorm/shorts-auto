import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import type { MotCalcule } from "../types";

const POLICE = "'Poppins', 'Montserrat', 'Arial Black', 'DejaVu Sans', sans-serif";

/** Sous-titre mot par mot, blanc à contour noir, au centre de l'écran. */
export const SousTitres: React.FC<{ mots: MotCalcule[] }> = ({ mots }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const actif = [...mots].reverse().find((m) => frame >= m.debut && frame < m.debut + m.duree + 6);
  if (!actif) return null;
  const pop = spring({ frame: frame - actif.debut, fps, config: { damping: 12, stiffness: 220 }, durationInFrames: 8 });
  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", top: "24%" }}>
      <div
        style={{
          fontFamily: POLICE,
          fontWeight: 800,
          fontSize: 78,
          color: "white",
          WebkitTextStroke: "14px black",
          paintOrder: "stroke fill",
          transform: `scale(${0.85 + pop * 0.15})`,
          textShadow: "0 6px 0 rgba(0,0,0,0.35)",
        }}
      >
        {actif.mot}
      </div>
    </AbsoluteFill>
  );
};

/** Gros texte d'effet ("BOUH", "MINUIT") qui apparaît avec un rebond. */
export const TexteEcran: React.FC<{ texte: string }> = ({ texte }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 8, stiffness: 180 } });
  const rot = interpolate(frame, [0, 10], [-8, -4], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 300 }}>
      <div
        style={{
          fontFamily: POLICE,
          fontWeight: 900,
          fontSize: 170,
          color: "#ff4a3d",
          WebkitTextStroke: "16px white",
          paintOrder: "stroke fill",
          transform: `scale(${s}) rotate(${rot}deg)`,
          textShadow: "0 10px 0 rgba(0,0,0,0.4)",
        }}
      >
        {texte}
      </div>
    </AbsoluteFill>
  );
};

/** Flash blanc de transition (5 images). */
export const Flash: React.FC = () => {
  const frame = useCurrentFrame();
  const o = interpolate(frame, [0, 5], [0.9, 0], { extrapolateRight: "clamp" });
  return <AbsoluteFill style={{ backgroundColor: "white", opacity: o }} />;
};
