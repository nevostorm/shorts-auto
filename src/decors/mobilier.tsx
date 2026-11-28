import React, { useEffect, useMemo, useRef, useState } from "react";
import { useThree } from "@react-three/fiber";
import { continueRender, delayRender, random } from "remotion";
import * as THREE from "three";
import { Bloc, type V3 } from "./commun";
import { policesPretes } from "../lib/polices";

// Éléments de décor réutilisables : texte peint, pièces intérieures, meubles.

/* ---------- Texte peint (panneaux, enseignes, tableau) ---------- */

export const Panneau: React.FC<{
  texte: string;
  t: [number, number]; // largeur, hauteur en unités 3D
  p?: V3;
  rot?: V3;
  fond?: string;
  couleur?: string;
  bord?: string;
  police?: string; // poids Poppins ou police CSS complète
  craie?: boolean; // effet craie (tableau d'école)
  emissif?: boolean;
  epaisseur?: number;
}> = ({ texte, t, p, rot, fond = "#ffffff", couleur = "#c62828", bord, police = "900", craie, emissif, epaisseur = 0.08 }) => {
  const [texture, setTexture] = useState<THREE.CanvasTexture | null>(null);
  const { advance } = useThree();
  const attente = useRef<number | null>(null);
  const cle = `${texte}|${t[0]}x${t[1]}|${fond}|${couleur}|${bord}|${police}|${craie}`;
  // Le canevas 3D n'est redessiné qu'à chaque image : une fois la texture prête,
  // on force un nouveau rendu avant de libérer la capture.
  useEffect(() => {
    if (!texture || attente.current === null) return;
    const h = attente.current;
    attente.current = null;
    requestAnimationFrame(() => {
      advance(performance.now());
      continueRender(h);
    });
  }, [texture, advance]);
  useEffect(() => {
    const h = delayRender(`Panneau ${texte}`);
    attente.current = h;
    policesPretes.then(() => {
      const px = 256;
      const c = document.createElement("canvas");
      c.width = Math.round(t[0] * px);
      c.height = Math.round(t[1] * px);
      const g = c.getContext("2d")!;
      g.fillStyle = fond;
      g.fillRect(0, 0, c.width, c.height);
      if (bord) {
        g.strokeStyle = bord;
        g.lineWidth = c.height * 0.06;
        g.strokeRect(g.lineWidth / 2, g.lineWidth / 2, c.width - g.lineWidth, c.height - g.lineWidth);
      }
      const lignes = texte.split("\n");
      // taille de police maximale qui tient dans le panneau
      let taille = (c.height * 0.72) / lignes.length;
      const fontCss = (s: number) => (craie ? `700 ${s}px Poppins` : `${police} ${s}px Poppins`);
      g.font = fontCss(taille);
      const plusLongue = Math.max(...lignes.map((l) => g.measureText(l).width));
      if (plusLongue > c.width * 0.86) taille *= (c.width * 0.86) / plusLongue;
      g.font = fontCss(taille);
      g.textAlign = "center";
      g.textBaseline = "middle";
      g.fillStyle = couleur;
      if (craie) g.globalAlpha = 0.88;
      lignes.forEach((l, i) =>
        g.fillText(l, c.width / 2, c.height / 2 + (i - (lignes.length - 1) / 2) * taille * 1.12)
      );
      const tex = new THREE.CanvasTexture(c);
      tex.colorSpace = THREE.SRGBColorSpace;
      tex.anisotropy = 8;
      setTexture(tex);
    });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [cle]);

  return (
    <group position={p} rotation={rot}>
      <mesh castShadow receiveShadow position={[0, 0, -epaisseur / 2]}>
        <boxGeometry args={[t[0], t[1], epaisseur]} />
        <meshStandardMaterial color={fond} roughness={0.8} />
      </mesh>
      {texture && (
        <mesh position={[0, 0, 0.002]}>
          <planeGeometry args={t} />
          {emissif ? (
            <meshBasicMaterial map={texture} toneMapped={false} />
          ) : (
            <meshStandardMaterial map={texture} roughness={craie ? 1 : 0.7} />
          )}
        </mesh>
      )}
    </group>
  );
};

/* ---------- Sol texturé ---------- */

export const Sol: React.FC<{ t: [number, number]; p?: V3; texture: THREE.Texture; rugosite?: number }> = ({
  t,
  p = [0, 0, 0],
  texture,
  rugosite = 0.85,
}) => (
  <mesh rotation={[-Math.PI / 2, 0, 0]} position={p} receiveShadow>
    <planeGeometry args={t} />
    <meshStandardMaterial map={texture} roughness={rugosite} />
  </mesh>
);

/* ---------- Pièce intérieure ---------- */
// Repères : fond à z = -fond, murs latéraux à x = ±demiLargeur, ouverte vers la caméra (+z).

export const Piece: React.FC<{
  demiLargeur?: number;
  fond?: number;
  hauteur?: number;
  murBas: string;
  murHaut?: string;
  plafond?: string;
  sol: THREE.Texture;
  plinthe?: string;
}> = ({ demiLargeur = 10, fond = 7, hauteur = 8.5, murBas, murHaut, plafond = "#cfc8bc", sol, plinthe = "#ffffff" }) => {
  const prof = 26;
  const zc = -fond + prof / 2;
  const haut = murHaut ?? murBas;
  const lambris = murHaut ? 3 : hauteur;
  const { scene } = useThree();
  useEffect(() => {
    scene.background = new THREE.Color(haut);
    scene.fog = new THREE.Fog(haut, 60, 120);
  }, [scene, haut]);
  const Mur: React.FC<{ p: V3; rot: V3; largeur: number }> = ({ p, rot, largeur }) => (
    <group position={p} rotation={rot}>
      <mesh position={[0, lambris / 2, 0]} receiveShadow>
        <planeGeometry args={[largeur, lambris]} />
        <meshStandardMaterial color={murBas} roughness={0.9} />
      </mesh>
      {murHaut && (
        <mesh position={[0, lambris + (hauteur - lambris) / 2, 0]} receiveShadow>
          <planeGeometry args={[largeur, hauteur - lambris]} />
          <meshStandardMaterial color={murHaut} roughness={0.95} />
        </mesh>
      )}
      <Bloc t={[largeur, 0.35, 0.1]} p={[0, 0.17, 0.05]} c={plinthe} r={0.02} ombre={false} />
      {murHaut && <Bloc t={[largeur, 0.14, 0.1]} p={[0, lambris, 0.05]} c={plinthe} r={0.02} ombre={false} />}
    </group>
  );
  return (
    <>
      <Sol t={[demiLargeur * 2, prof]} p={[0, 0, zc]} texture={sol} />
      <Mur p={[0, 0, -fond]} rot={[0, 0, 0]} largeur={demiLargeur * 2} />
      <Mur p={[-demiLargeur, 0, zc]} rot={[0, Math.PI / 2, 0]} largeur={prof} />
      <Mur p={[demiLargeur, 0, zc]} rot={[0, -Math.PI / 2, 0]} largeur={prof} />
      <mesh rotation={[Math.PI / 2, 0, 0]} position={[0, hauteur, zc]}>
        <planeGeometry args={[demiLargeur * 2, prof]} />
        <meshBasicMaterial color={plafond} />
      </mesh>
    </>
  );
};

/** Éclairage intérieur : lumière douce + « soleil » entrant par une fenêtre. */
export const LumiereInterieur: React.FC<{ chaude?: boolean; soleil?: V3; intensite?: number }> = ({
  chaude = true,
  soleil = [-14, 14, 8],
  intensite = 1,
}) => (
  <>
    <hemisphereLight args={[chaude ? "#fff4e2" : "#eef4ff", "#8a7a68", 1.5 * intensite]} />
    <directionalLight
      position={soleil}
      intensity={1.6 * intensite}
      color={chaude ? "#ffe9c9" : "#f2f6ff"}
      castShadow
      shadow-mapSize={[2048, 2048]}
      shadow-bias={-0.0004}
      shadow-normalBias={0.03}
      shadow-radius={8}
      shadow-camera-left={-20}
      shadow-camera-right={20}
      shadow-camera-top={20}
      shadow-camera-bottom={-20}
    />
    <pointLight position={[0, 7.5, 6]} intensity={40 * intensite} distance={26} color={chaude ? "#fff0d8" : "#ffffff"} />
  </>
);

/* ---------- Meubles et objets ---------- */

export const FenetreMur: React.FC<{ p: V3; rot?: V3; t?: [number, number]; nuit?: boolean }> = ({
  p,
  rot,
  t = [3, 3.4],
  nuit,
}) => (
  <group position={p} rotation={rot}>
    <Bloc t={[t[0] + 0.3, t[1] + 0.3, 0.2]} c="#fafafa" r={0.05} />
    <mesh position={[0, 0, 0.11]}>
      <planeGeometry args={t} />
      <meshBasicMaterial color={nuit ? "#1a2a52" : "#bfe3ff"} toneMapped={false} />
    </mesh>
    <Bloc t={[0.12, t[1], 0.1]} p={[0, 0, 0.14]} c="#fafafa" r={0.03} ombre={false} />
    <Bloc t={[t[0], 0.12, 0.1]} p={[0, 0, 0.14]} c="#fafafa" r={0.03} ombre={false} />
    <Bloc t={[t[0] + 0.6, 0.16, 0.45]} p={[0, -t[1] / 2 - 0.2, 0.2]} c="#e8e8e8" r={0.04} />
  </group>
);

export const Horloge: React.FC<{ p: V3; rot?: V3; r?: number; heure?: number; minute?: number }> = ({
  p,
  rot,
  r = 0.7,
  heure = 10,
  minute = 10,
}) => {
  const aH = -((heure % 12) + minute / 60) * (Math.PI / 6);
  const aM = -minute * (Math.PI / 30);
  return (
    <group position={p} rotation={rot}>
      <mesh rotation={[Math.PI / 2, 0, 0]} castShadow>
        <cylinderGeometry args={[r + 0.08, r + 0.08, 0.14, 48]} />
        <meshStandardMaterial color="#2a2a2a" roughness={0.4} />
      </mesh>
      <mesh position={[0, 0, 0.075]}>
        <circleGeometry args={[r, 48]} />
        <meshStandardMaterial color="#fbfbf7" roughness={0.6} />
      </mesh>
      {Array.from({ length: 12 }).map((_, i) => (
        <mesh key={i} position={[Math.sin((i * Math.PI) / 6) * r * 0.82, Math.cos((i * Math.PI) / 6) * r * 0.82, 0.08]}>
          <circleGeometry args={[r * 0.05, 12]} />
          <meshBasicMaterial color="#222" />
        </mesh>
      ))}
      <group rotation={[0, 0, aH]} position={[0, 0, 0.09]}>
        <Bloc t={[r * 0.08, r * 0.55, 0.02]} p={[0, r * 0.25, 0]} c="#111" r={0.01} ombre={false} />
      </group>
      <group rotation={[0, 0, aM]} position={[0, 0, 0.1]}>
        <Bloc t={[r * 0.05, r * 0.8, 0.02]} p={[0, r * 0.37, 0]} c="#111" r={0.01} ombre={false} />
      </group>
    </group>
  );
};

export const Affiche: React.FC<{ p: V3; rot?: V3; t?: [number, number]; seed: number }> = ({ p, rot, t = [1.6, 2.2], seed }) => {
  const couleurs = ["#f2b134", "#ed553b", "#20639b", "#3caea3", "#a05195", "#f95d6a"];
  const c1 = couleurs[Math.floor(random(`af${seed}`) * couleurs.length)];
  const c2 = couleurs[Math.floor(random(`af2${seed}`) * couleurs.length)];
  return (
    <group position={p} rotation={rot}>
      <Bloc t={[t[0], t[1], 0.05]} c={c1} r={0.02} ombre={false} />
      <mesh position={[0, t[1] * 0.1, 0.03]}>
        <circleGeometry args={[t[0] * 0.28, 32]} />
        <meshStandardMaterial color={c2} />
      </mesh>
      <Bloc t={[t[0] * 0.7, t[1] * 0.08, 0.02]} p={[0, -t[1] * 0.3, 0.03]} c="#ffffff" r={0.01} ombre={false} />
    </group>
  );
};

export const Plante: React.FC<{ p: V3; taille?: number }> = ({ p, taille = 1 }) => (
  <group position={p} scale={taille}>
    <Bloc t={[0.9, 0.9, 0.9]} p={[0, 0.45, 0]} c="#c46a3f" r={0.12} />
    <Bloc t={[1.3, 1.2, 1.3]} p={[0, 1.5, 0]} c="#4f9d4a" r={0.4} />
    <Bloc t={[0.9, 0.9, 0.9]} p={[0.1, 2.3, 0.05]} c="#5aad52" r={0.35} />
  </group>
);

export const Table: React.FC<{ p: V3; t?: [number, number]; h?: number; c?: string; rotY?: number; pieds?: string }> = ({
  p,
  t = [2.4, 1.6],
  h = 1.9,
  c = "#b98552",
  rotY = 0,
  pieds,
}) => (
  <group position={p} rotation={[0, rotY, 0]}>
    <Bloc t={[t[0], 0.14, t[1]]} p={[0, h, 0]} c={c} r={0.04} />
    {[-1, 1].flatMap((sx) =>
      [-1, 1].map((sz) => (
        <Bloc
          key={`${sx}${sz}`}
          t={[0.14, h, 0.14]}
          p={[sx * (t[0] / 2 - 0.15), h / 2, sz * (t[1] / 2 - 0.15)]}
          c={pieds ?? c}
          r={0.04}
        />
      ))
    )}
  </group>
);

export const Chaise: React.FC<{ p: V3; rotY?: number; c?: string }> = ({ p, rotY = 0, c = "#2f6fb5" }) => (
  <group position={p} rotation={[0, rotY, 0]}>
    <Bloc t={[1.1, 0.12, 1.0]} p={[0, 1.15, 0]} c={c} r={0.04} />
    <Bloc t={[1.1, 1.0, 0.12]} p={[0, 1.7, -0.45]} c={c} r={0.04} />
    {[-1, 1].flatMap((sx) =>
      [-1, 1].map((sz) => (
        <Bloc key={`${sx}${sz}`} t={[0.1, 1.15, 0.1]} p={[sx * 0.45, 0.57, sz * 0.4]} c="#3a3d45" r={0.03} metal={0.3} rugosite={0.4} />
      ))
    )}
  </group>
);

export const Plafonnier: React.FC<{ p: V3; t?: [number, number] }> = ({ p, t = [2.4, 0.8] }) => (
  <Bloc t={[t[0], 0.12, t[1]]} p={p} c="#ffffff" emissif="#fff6e5" r={0.04} ombre={false} />
);

export const Etagere: React.FC<{ p: V3; rot?: V3; seed: number; l?: number }> = ({ p, rot, seed, l = 3 }) => {
  const couleurs = ["#c0392b", "#2980b9", "#27ae60", "#f39c12", "#8e44ad", "#16a085", "#d35400"];
  return (
    <group position={p} rotation={rot}>
      <Bloc t={[l, 4, 0.9]} p={[0, 2, 0]} c="#a87648" r={0.05} />
      {[0.9, 2.1, 3.3].map((y, r) => (
        <group key={y}>
          <Bloc t={[l - 0.2, 0.1, 0.8]} p={[0, y - 0.45, 0.06]} c="#8e6239" r={0.02} ombre={false} />
          {Array.from({ length: Math.floor(l / 0.3) - 1 }).map((_, i) => {
            const h = 0.55 + random(`liv${seed}${r}${i}`) * 0.3;
            return random(`vide${seed}${r}${i}`) > 0.82 ? null : (
              <Bloc
                key={i}
                t={[0.22, h, 0.6]}
                p={[-l / 2 + 0.35 + i * 0.3, y - 0.4 + h / 2, 0.15]}
                c={couleurs[Math.floor(random(`lc${seed}${r}${i}`) * couleurs.length)]}
                r={0.02}
                ombre={false}
              />
            );
          })}
        </group>
      ))}
    </group>
  );
};

/** Guirlande de fanions colorés entre deux points. */
export const Fanions: React.FC<{ de: V3; a: V3; n?: number }> = ({ de, a, n = 14 }) => {
  const couleurs = ["#e74c3c", "#f1c40f", "#2ecc71", "#3498db", "#9b59b6", "#ffffff"];
  const pts = useMemo(
    () =>
      Array.from({ length: n }).map((_, i) => {
        const k = (i + 0.5) / n;
        const fleche = Math.sin(k * Math.PI) * 1.2;
        return [de[0] + (a[0] - de[0]) * k, de[1] + (a[1] - de[1]) * k - fleche, de[2] + (a[2] - de[2]) * k] as V3;
      }),
    [de, a, n]
  );
  const ang = Math.atan2(a[2] - de[2], a[0] - de[0]);
  return (
    <>
      {pts.map((pt, i) => (
        <mesh key={i} position={pt} rotation={[0, -ang, Math.PI]}>
          <coneGeometry args={[0.32, 0.7, 3]} />
          <meshStandardMaterial color={couleurs[i % couleurs.length]} roughness={0.7} side={THREE.DoubleSide} />
        </mesh>
      ))}
    </>
  );
};
