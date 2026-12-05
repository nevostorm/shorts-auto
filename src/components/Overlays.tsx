import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import type { MotCalcule } from "../types";

const POLICE = "Poppins, 'DejaVu Sans', sans-serif";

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
export const TexteEcran: React.FC<{ texte: string; immediat?: boolean }> = ({ texte, immediat }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  // immediat (1er plan) : déjà visible à l'image 0 (petite pulsation), sinon il « pousse » avec un ressort
  const s = immediat ? 1 + 0.06 * Math.sin(frame * 0.5) * Math.exp(-frame / 20) : spring({ frame, fps, config: { damping: 8, stiffness: 180 } });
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

/** Bandeau d'accroche : lisible dès l'image 0 (c'est là que le spectateur décide de rester), disparaît vers 2,5 s. */
export const Accroche: React.FC<{ texte: string }> = ({ texte }) => {
  const frame = useCurrentFrame();
  const o = interpolate(frame, [62, 75], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const [l1, ...reste] = texte.split("\n");
  return (
    <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 140, opacity: o }}>
      <div style={{ background: "white", borderRadius: 36, padding: "14px 38px 18px", boxShadow: "8px 10px 0 rgba(20,20,20,0.75)",
        textAlign: "center", fontFamily: POLICE, fontWeight: 900, lineHeight: 1.08, maxWidth: 960 }}>
        <div style={{ fontSize: 58, color: "#111" }}>{l1}</div>
        {reste.length > 0 && <div style={{ fontSize: 84, color: "#ff3b3b" }}>{reste.join(" ")}</div>}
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
