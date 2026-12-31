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

/**
 * Sous-titres groupés (format « monde visible », script.sousTitres = "groupes") : 2 à 4 mots en capitales, au tiers bas,
 * comme les vidéos concurrentes qui marchent. Un groupe s'arrête à la ponctuation ou vers 17 lettres.
 */
export const SousTitresGroupes: React.FC<{ mots: MotCalcule[]; motActif?: boolean }> = ({ mots, motActif }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const groupes: { texte: string; debut: number; fin: number; mots: MotCalcule[] }[] = [];
  let g: MotCalcule[] = [];
  const clore = () => {
    if (g.length) groupes.push({ texte: g.map((m) => m.mot).join(" "), debut: g[0].debut, fin: g[g.length - 1].debut + g[g.length - 1].duree, mots: g });
    g = [];
  };
  // Un guillemet fermant isolé (« pas. » + « » ») reste collé au mot d'avant : sinon il s'affiche tout seul à l'écran
  const colles: MotCalcule[] = [];
  mots.forEach((m) => {
    const p = colles[colles.length - 1];
    if (p && /^(?:»[.,?!…]*|[:;?!])$/.test(m.mot)) colles[colles.length - 1] = { ...p, mot: `${p.mot}\u00a0${m.mot}`, duree: m.debut + m.duree - p.debut };
    else colles.push(m);
  });
  const long = (t: string) => t.replace(/\s*».*$/, "").length;
  colles.forEach((m) => {
    const vide = g.length > 0 && m.debut - (g[g.length - 1].debut + g[g.length - 1].duree) > 4;
    const signe = /^[?!:…]+$/.test(m.mot);
    if (!signe && (vide || g.length >= 4 || g.map((x) => x.mot).join(" ").length + long(m.mot) > 17)) clore();
    g.push(m);
    if (/[.!?…,:»]$/.test(m.mot)) clore();
  });
  clore();
  const a = [...groupes].reverse().find((x) => frame >= x.debut && frame < x.fin + 5);
  if (!a) return null;
  const pop = spring({ frame: frame - a.debut, fps, config: { damping: 14, stiffness: 240 }, durationInFrames: 7 });
  return (
    <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 1290 }}>
      <div style={{ fontFamily: POLICE, fontWeight: 900, fontSize: 88, lineHeight: 1.08, color: "white", textAlign: "center", maxWidth: 900,
        textTransform: "uppercase", WebkitTextStroke: "18px black", paintOrder: "stroke fill", transform: `scale(${0.88 + pop * 0.12})` }}>
        {motActif
          ? a.mots.map((m, i) => {
              const suivant = a.mots[i + 1];
              const dit = frame >= m.debut && (!suivant || frame < suivant.debut);
              return <React.Fragment key={i}>{i > 0 && " "}<span style={{ color: dit ? "#ffd21f" : "white" }}>{m.mot}</span></React.Fragment>;
            })
          : a.texte}
      </div>
    </AbsoluteFill>
  );
};

/** Gros texte d'effet ("BOUH", "MINUIT") qui apparaît avec un rebond. */
export const TexteEcran: React.FC<{ texte: string; immediat?: boolean; chute?: boolean; taille?: number }> = ({ texte, immediat, chute, taille }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  // immediat (1er plan) : déjà visible à l'image 0 (petite pulsation), sinon il « pousse » avec un ressort
  // chute : le texte est déjà là, se décroche d'un côté puis tombe hors de l'écran
  const t = Math.max(0, frame - 14);
  const tombe = chute ? 0.9 * t * t : 0;
  const s = chute ? 1 : immediat ? 1 + 0.06 * Math.sin(frame * 0.5) * Math.exp(-frame / 20) : spring({ frame, fps, config: { damping: 8, stiffness: 180 } });
  const rot = chute ? interpolate(frame, [0, 6, 14, 40], [-4, 14, 9, 40], { extrapolateRight: "clamp" }) : interpolate(frame, [0, 10], [-8, -4], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 300 }}>
      <div
        style={{
          fontFamily: POLICE,
          fontWeight: 900,
          fontSize: taille ?? 170,
          whiteSpace: taille ? "nowrap" : undefined, // taille choisie = une seule ligne
          color: "#ff4a3d",
          WebkitTextStroke: "16px white",
          paintOrder: "stroke fill",
          transform: `translateY(${tombe}px) scale(${s}) rotate(${rot}deg)`,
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
