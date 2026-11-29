import React, { useMemo } from "react";
import * as THREE from "three";
import { RoundedBox } from "@react-three/drei";
import type { Expression } from "../types";
import { PasseCtx } from "./Personnage";

/*
 * Visage « dessiné » à plat sur l'avant de la tête, façon Roblox.
 * Chaque expression est une combinaison de réglages (yeux, paupières, sourcils, bouche, effets),
 * ce qui permet d'en ajouter facilement. Tout est géométrique : aucune image externe.
 */

const NOIR = "#161616";

type FormeOeil = "rond" | "ferme-heureux" | "ferme" | "coeur" | "spirale" | "croix";
type Bouche =
  | "ligne"
  | "sourire"
  | "moue"
  | "grand-sourire"
  | "cri"
  | "o"
  | "vague"
  | "coin"
  | "langue"
  | "serre";
type Effet = "joues" | "sueur" | "larmes" | "torrent" | "veine" | "rougeur";

type Reglage = {
  oeil: FormeOeil;
  taille: number; // rayon du blanc de l'œil
  pupille: number;
  paupiere?: number; // 0 = ouvert, 1 = fermé (paupière supérieure)
  paupiereBas?: number; // plissement par le bas (yeux rieurs, suspicion)
  sourcils: [number, number]; // angles gauche, droit (radians)
  hauteurSourcils?: [number, number];
  bouche: Bouche;
  tailleBouche?: number;
  effets?: Effet[];
  regardNerveux?: boolean;
};

const E: Record<Expression, Reglage> = {
  neutre: { oeil: "rond", taille: 0.12, pupille: 0.065, sourcils: [0.05, -0.05], bouche: "sourire", tailleBouche: 0.09 },
  content: { oeil: "rond", taille: 0.12, pupille: 0.068, paupiereBas: 0.2, sourcils: [0.12, -0.12], hauteurSourcils: [0.35, 0.35], bouche: "grand-sourire", tailleBouche: 0.15, effets: ["joues"] },
  rire: { oeil: "ferme-heureux", taille: 0.12, pupille: 0.06, sourcils: [0.18, -0.18], hauteurSourcils: [0.36, 0.36], bouche: "grand-sourire", tailleBouche: 0.2, effets: ["joues"] },
  peur: { oeil: "rond", taille: 0.15, pupille: 0.035, sourcils: [0.38, -0.38], hauteurSourcils: [0.38, 0.38], bouche: "vague", tailleBouche: 0.13, effets: ["sueur"], regardNerveux: true },
  terrifie: { oeil: "rond", taille: 0.17, pupille: 0.022, sourcils: [0.45, -0.45], hauteurSourcils: [0.42, 0.42], bouche: "cri", tailleBouche: 0.15, effets: ["sueur"], regardNerveux: true },
  surpris: { oeil: "rond", taille: 0.155, pupille: 0.055, sourcils: [0.08, -0.08], hauteurSourcils: [0.42, 0.42], bouche: "o", tailleBouche: 0.085 },
  choque: { oeil: "rond", taille: 0.17, pupille: 0.0, sourcils: [0.05, -0.05], hauteurSourcils: [0.45, 0.45], bouche: "cri", tailleBouche: 0.13 },
  colere: { oeil: "rond", taille: 0.11, pupille: 0.07, paupiere: 0.3, sourcils: [-0.45, 0.45], hauteurSourcils: [0.25, 0.25], bouche: "moue", tailleBouche: 0.11 },
  furieux: { oeil: "rond", taille: 0.115, pupille: 0.05, paupiere: 0.35, sourcils: [-0.6, 0.6], hauteurSourcils: [0.24, 0.24], bouche: "serre", tailleBouche: 0.16, effets: ["veine", "rougeur"] },
  triste: { oeil: "rond", taille: 0.12, pupille: 0.075, paupiere: 0.25, sourcils: [0.32, -0.32], hauteurSourcils: [0.33, 0.33], bouche: "moue", tailleBouche: 0.1, effets: ["larmes"] },
  pleure: { oeil: "ferme", taille: 0.12, pupille: 0.07, sourcils: [0.42, -0.42], hauteurSourcils: [0.35, 0.35], bouche: "cri", tailleBouche: 0.12, effets: ["torrent"] },
  degout: { oeil: "rond", taille: 0.11, pupille: 0.065, paupiere: 0.35, paupiereBas: 0.25, sourcils: [-0.25, 0.3], hauteurSourcils: [0.28, 0.36], bouche: "langue", tailleBouche: 0.15, effets: ["rougeur"] },
  malicieux: { oeil: "rond", taille: 0.115, pupille: 0.06, paupiere: 0.4, sourcils: [-0.35, -0.15], hauteurSourcils: [0.28, 0.4], bouche: "coin", tailleBouche: 0.14 },
  gene: { oeil: "rond", taille: 0.115, pupille: 0.06, sourcils: [0.3, -0.3], hauteurSourcils: [0.34, 0.34], bouche: "vague", tailleBouche: 0.1, effets: ["rougeur", "sueur"] },
  amoureux: { oeil: "coeur", taille: 0.14, pupille: 0, sourcils: [0.15, -0.15], hauteurSourcils: [0.38, 0.38], bouche: "grand-sourire", tailleBouche: 0.13, effets: ["rougeur"] },
  confus: { oeil: "rond", taille: 0.12, pupille: 0.06, sourcils: [0.0, -0.35], hauteurSourcils: [0.3, 0.42], bouche: "vague", tailleBouche: 0.11 },
  fier: { oeil: "rond", taille: 0.115, pupille: 0.065, paupiere: 0.45, sourcils: [0.1, -0.1], hauteurSourcils: [0.33, 0.33], bouche: "coin", tailleBouche: 0.15 },
  endormi: { oeil: "ferme", taille: 0.12, pupille: 0.06, sourcils: [0.05, -0.05], bouche: "o", tailleBouche: 0.05 },
  etourdi: { oeil: "spirale", taille: 0.14, pupille: 0, sourcils: [0.25, -0.25], hauteurSourcils: [0.38, 0.38], bouche: "vague", tailleBouche: 0.12 },
  determine: { oeil: "rond", taille: 0.115, pupille: 0.07, paupiere: 0.2, sourcils: [-0.35, 0.35], hauteurSourcils: [0.27, 0.27], bouche: "coin", tailleBouche: 0.12 },
  ko: { oeil: "croix", taille: 0.12, pupille: 0, sourcils: [0.2, -0.2], bouche: "langue", tailleBouche: 0.1 },
};

export const EXPRESSIONS = Object.keys(E) as Expression[];

/* ---------- Matériaux (gèrent la passe « fantôme ») ---------- */

const Mat: React.FC<{ color: string; opacite: number }> = ({ color, opacite }) => {
  const { prepass } = React.useContext(PasseCtx);
  if (prepass) return <meshBasicMaterial colorWrite={false} depthWrite={false} />;
  return (
    <meshBasicMaterial
      color={color}
      transparent
      opacity={opacite}
      depthWrite={false}
      toneMapped={false}
      polygonOffset
      polygonOffsetFactor={-2}
      side={THREE.DoubleSide}
    />
  );
};

// Paupière : même matériau éclairé que la tête, pour se fondre dans la peau.
const MatPeau: React.FC<{ color: string; opacite: number }> = ({ color, opacite }) => {
  const { prepass } = React.useContext(PasseCtx);
  if (prepass) return <meshBasicMaterial colorWrite={false} depthWrite={false} />;
  return (
    <meshStandardMaterial
      color={color}
      roughness={0.65}
      transparent
      opacity={opacite}
      depthWrite={false}
      polygonOffset
      polygonOffsetFactor={-3}
    />
  );
};

/* ---------- Géométries utilitaires ---------- */

const segmentCercle = (R: number, couverture: number, depuisLeHaut: boolean) => {
  // portion de disque coupée par une corde horizontale
  const k = Math.min(0.999, Math.max(0.001, couverture));
  const y = R * (1 - 2 * k);
  const a = Math.asin(y / R);
  const s = new THREE.Shape();
  if (depuisLeHaut) s.absarc(0, 0, R, a, Math.PI - a, false);
  else s.absarc(0, 0, R, Math.PI + a, 2 * Math.PI - a, false);
  s.closePath();
  return new THREE.ShapeGeometry(s, 32);
};

const coeur = (r: number) => {
  const s = new THREE.Shape();
  s.moveTo(0, -r);
  s.bezierCurveTo(r * 1.4, -r * 0.1, r * 0.9, r * 1.1, 0, r * 0.45);
  s.bezierCurveTo(-r * 0.9, r * 1.1, -r * 1.4, -r * 0.1, 0, -r);
  return new THREE.ShapeGeometry(s, 24);
};

const tube = (points: [number, number][], epaisseur: number) =>
  new THREE.TubeGeometry(
    new THREE.CatmullRomCurve3(points.map(([x, y]) => new THREE.Vector3(x, y, 0))),
    48,
    epaisseur,
    8,
    false
  );

const Geo: React.FC<{
  g: () => THREE.BufferGeometry;
  deps: unknown[];
  color: string;
  o: number;
  p?: [number, number, number];
  rot?: number;
  peau?: boolean;
}> = ({ g, deps, color, o, p = [0, 0, 0], rot = 0, peau }) => {
  // eslint-disable-next-line react-hooks/exhaustive-deps
  const geo = useMemo(g, deps);
  return (
    <mesh geometry={geo} position={p} rotation={[0, 0, rot]}>
      {peau ? <MatPeau color={color} opacite={o} /> : <Mat color={color} opacite={o} />}
    </mesh>
  );
};

/* ---------- Yeux ---------- */

const Oeil: React.FC<{
  x: number;
  r: Reglage;
  o: number;
  regard: [number, number];
  cligne: number;
  peau: string;
  cote: -1 | 1;
}> = ({ x, r, o, regard, cligne, peau, cote }) => {
  const R = r.taille;
  if (r.oeil === "ferme-heureux")
    return <Geo g={() => tube([[-0.1, -0.02], [0, 0.07], [0.1, -0.02]], 0.026)} deps={[]} color={NOIR} o={o} p={[x, 0.06, 0]} />;
  if (r.oeil === "ferme")
    return <Geo g={() => tube([[-0.1, 0.03], [0, -0.04], [0.1, 0.03]], 0.026)} deps={[]} color={NOIR} o={o} p={[x, 0.06, 0]} />;
  if (r.oeil === "coeur") return <Geo g={() => coeur(R)} deps={[R]} color="#ff3b6b" o={o} p={[x, 0.08, 0]} />;
  if (r.oeil === "croix")
    return (
      <group position={[x, 0.08, 0]}>
        <Geo g={() => tube([[-0.09, -0.09], [0.09, 0.09]], 0.025)} deps={[]} color={NOIR} o={o} />
        <Geo g={() => tube([[-0.09, 0.09], [0.09, -0.09]], 0.025)} deps={[]} color={NOIR} o={o} />
      </group>
    );
  if (r.oeil === "spirale") {
    const pts: [number, number][] = Array.from({ length: 60 }).map((_, i) => {
      const a = i * 0.32 * cote;
      const rr = 0.012 + i * 0.0022;
      return [Math.cos(a) * rr, Math.sin(a) * rr];
    });
    return (
      <group position={[x, 0.08, 0]}>
        <mesh>
          <circleGeometry args={[R + 0.02, 40]} />
          <Mat color={NOIR} opacite={o} />
        </mesh>
        <mesh position={[0, 0, 0.001]}>
          <circleGeometry args={[R, 40]} />
          <Mat color="#ffffff" opacite={o} />
        </mesh>
        <Geo g={() => tube(pts, 0.012)} deps={[cote]} color={NOIR} o={o} p={[0, 0, 0.002]} />
      </group>
    );
  }
  // œil complètement fermé pendant le clignement : simple trait, plus net qu'une paupière
  if (cligne >= 0.9)
    return <Geo g={() => tube([[-0.1, 0.0], [0, -0.03], [0.1, 0.0]], 0.024)} deps={[]} color={NOIR} o={o} p={[x, 0.06, 0]} />;
  const haut = Math.max(r.paupiere ?? 0, cligne);
  const bas = cligne > 0.5 ? 0 : r.paupiereBas ?? 0;
  const Rp = R + 0.03;
  const yCorde = Rp * (1 - 2 * Math.min(haut, 0.999));
  const largeurCorde = 2 * Math.sqrt(Math.max(0, Rp * Rp - yCorde * yCorde)) + 0.01;
  return (
    <group position={[x, 0.08, 0]}>
      <mesh>
        <circleGeometry args={[R + 0.026, 40]} />
        <Mat color={NOIR} opacite={o} />
      </mesh>
      <mesh position={[0, 0, 0.001]}>
        <circleGeometry args={[R, 40]} />
        <Mat color="#ffffff" opacite={o} />
      </mesh>
      {r.pupille > 0 && (
        <>
          <mesh position={[regard[0] * R * 0.4, regard[1] * R * 0.3 - 0.008, 0.002]}>
            <circleGeometry args={[r.pupille, 32]} />
            <Mat color={NOIR} opacite={o} />
          </mesh>
          <mesh position={[regard[0] * R * 0.4 + r.pupille * 0.42, regard[1] * R * 0.3 + r.pupille * 0.4, 0.003]}>
            <circleGeometry args={[Math.max(0.011, r.pupille * 0.3), 16]} />
            <Mat color="#ffffff" opacite={o} />
          </mesh>
        </>
      )}
      {/* paupières : couleur de peau + liseré noir */}
      {haut > 0.02 && (
        <>
          <Geo g={() => segmentCercle(Rp, haut, true)} deps={[Rp, haut]} color={peau} o={o} p={[0, 0, 0.004]} peau />
          <mesh position={[0, yCorde, 0.005]}>
            <planeGeometry args={[largeurCorde, 0.028]} />
            <Mat color={NOIR} opacite={o} />
          </mesh>
        </>
      )}
      {bas > 0.02 && <Geo g={() => segmentCercle(Rp, bas, false)} deps={[Rp, bas]} color={peau} o={o} p={[0, 0, 0.004]} peau />}
    </group>
  );
};

const Sourcil: React.FC<{ x: number; angle: number; y: number; o: number }> = ({ x, angle, y, o }) => (
  <group position={[x, y, 0.006]} rotation={[0, 0, angle]}>
    <RoundedBox args={[0.25, 0.06, 0.005]} radius={0.0025} smoothness={2}>
      <Mat color={NOIR} opacite={o} />
    </RoundedBox>
  </group>
);

/* ---------- Bouche ---------- */

const BoucheOuverte: React.FC<{ l: number; h: number; o: number }> = ({ l, h, o }) => (
  <group scale={[1, h / l, 1]}>
    <mesh>
      <circleGeometry args={[l + 0.024, 40, Math.PI, Math.PI]} />
      <Mat color={NOIR} opacite={o} />
    </mesh>
    <mesh position={[0, -0.01, 0.001]}>
      <circleGeometry args={[l * 0.9, 40, Math.PI, Math.PI]} />
      <Mat color="#6e1a20" opacite={o} />
    </mesh>
    <mesh position={[0, -l * 0.12, 0.002]}>
      <planeGeometry args={[l * 1.5, l * 0.22]} />
      <Mat color="#ffffff" opacite={o} />
    </mesh>
    <mesh position={[0, -l * 0.62, 0.002]}>
      <circleGeometry args={[l * 0.42, 32, 0, Math.PI]} />
      <Mat color="#e0525b" opacite={o} />
    </mesh>
  </group>
);

const Ovale: React.FC<{ rx: number; ry: number; o: number; dents?: boolean }> = ({ rx, ry, o, dents }) => (
  <group scale={[1, ry / rx, 1]}>
    <mesh>
      <circleGeometry args={[rx + 0.022, 40]} />
      <Mat color={NOIR} opacite={o} />
    </mesh>
    <mesh position={[0, 0, 0.001]}>
      <circleGeometry args={[rx * 0.86, 40]} />
      <Mat color="#6e1a20" opacite={o} />
    </mesh>
    {dents && (
      <mesh position={[0, rx * 0.62, 0.002]}>
        <planeGeometry args={[rx * 1.3, rx * 0.3]} />
        <Mat color="#ffffff" opacite={o} />
      </mesh>
    )}
    <mesh position={[0, -rx * 0.45, 0.002]}>
      <circleGeometry args={[rx * 0.45, 24, 0, Math.PI]} />
      <Mat color="#e0525b" opacite={o} />
    </mesh>
  </group>
);

const BoucheVisage: React.FC<{ r: Reglage; o: number; parole: number; frame: number }> = ({ r, o, parole, frame }) => {
  const t = r.tailleBouche ?? 0.12;
  // Quand le personnage parle, une bouche fermée s'ouvre au rythme des mots.
  const fermee = ["ligne", "sourire", "moue", "vague", "coin", "serre"].includes(r.bouche);
  if (parole > 0.05 && fermee) {
    return (
      <group position={[0, -0.2, 0]}>
        <Ovale rx={Math.max(0.08, t * 0.85)} ry={0.03 + parole * 0.09} o={o} />
      </group>
    );
  }
  switch (r.bouche) {
    case "ligne":
      return <Geo g={() => tube([[-t, 0], [t, 0]], 0.026)} deps={[t]} color={NOIR} o={o} p={[0, -0.2, 0]} />;
    case "sourire":
      return (
        <Geo
          g={() => tube([[-t, 0.03], [-t * 0.5, -0.015], [0, -0.025], [t * 0.5, -0.015], [t, 0.03]], 0.026)}
          deps={[t]}
          color={NOIR}
          o={o}
          p={[0, -0.18, 0]}
        />
      );
    case "moue":
      return (
        <Geo
          g={() => tube([[-t, -0.03], [-t * 0.5, 0.015], [0, 0.025], [t * 0.5, 0.015], [t, -0.03]], 0.026)}
          deps={[t]}
          color={NOIR}
          o={o}
          p={[0, -0.27, 0]}
        />
      );
    case "vague": {
      const amp = 0.022;
      const pts: [number, number][] = Array.from({ length: 7 }).map((_, i) => [-t + (i * 2 * t) / 6, i % 2 ? amp : -amp]);
      return <Geo g={() => tube(pts, 0.024)} deps={[t]} color={NOIR} o={o} p={[0, -0.24, 0]} />;
    }
    case "coin":
      return (
        <Geo g={() => tube([[-t * 0.8, -0.01], [0, -0.02], [t * 0.6, 0.0], [t, 0.06]], 0.026)} deps={[t]} color={NOIR} o={o} p={[0.02, -0.2, 0]} />
      );
    case "grand-sourire":
      return (
        <group position={[0, -0.12, 0]}>
          <BoucheOuverte l={t} h={t * (0.95 + parole * 0.25)} o={o} />
        </group>
      );
    case "cri":
      return (
        <group position={[0, -0.27, 0]}>
          <Ovale rx={t * 0.85} ry={t * (1.15 + Math.sin(frame * 0.9) * 0.06)} o={o} dents />
        </group>
      );
    case "o":
      return (
        <group position={[0, -0.25, 0]}>
          <Ovale rx={t} ry={t * 1.2} o={o} />
        </group>
      );
    case "langue":
      return (
        <group position={[0, -0.22, 0]}>
          <Geo g={() => tube([[-t, 0.01], [-t * 0.3, -0.01], [t * 0.4, -0.005], [t, 0.02]], 0.026)} deps={[t]} color={NOIR} o={o} />
          {/* langue tirée */}
          <group position={[t * 0.15, -0.005, 0]} scale={[1, 1.35, 1]}>
            <mesh position={[0, 0, 0.001]}>
              <circleGeometry args={[0.085, 24, Math.PI, Math.PI]} />
              <Mat color="#e0525b" opacite={o} />
            </mesh>
            <mesh position={[0, -0.03, 0.002]}>
              <planeGeometry args={[0.012, 0.05]} />
              <Mat color="#b83a44" opacite={o} />
            </mesh>
            <mesh>
              <circleGeometry args={[0.108, 24, Math.PI, Math.PI]} />
              <Mat color={NOIR} opacite={o} />
            </mesh>
          </group>
        </group>
      );
    case "serre":
      return (
        <group position={[0, -0.25, 0]}>
          <mesh>
            <planeGeometry args={[t * 2 + 0.05, 0.13]} />
            <Mat color={NOIR} opacite={o} />
          </mesh>
          <mesh position={[0, 0, 0.001]}>
            <planeGeometry args={[t * 2, 0.09]} />
            <Mat color="#ffffff" opacite={o} />
          </mesh>
          {[-0.5, 0, 0.5].map((k) => (
            <mesh key={k} position={[k * t, 0, 0.002]}>
              <planeGeometry args={[0.014, 0.09]} />
              <Mat color={NOIR} opacite={o} />
            </mesh>
          ))}
          <mesh position={[0, 0, 0.002]}>
            <planeGeometry args={[t * 2, 0.012]} />
            <Mat color={NOIR} opacite={o} />
          </mesh>
        </group>
      );
  }
};

/* ---------- Effets ---------- */

const formeGoutte = () => {
  const s = new THREE.Shape();
  s.moveTo(0, 0.09);
  s.bezierCurveTo(0.05, 0.01, 0.06, -0.05, 0, -0.06);
  s.bezierCurveTo(-0.06, -0.05, -0.05, 0.01, 0, 0.09);
  return new THREE.ShapeGeometry(s, 16);
};

const Effets: React.FC<{ effets: Effet[]; o: number; frame: number }> = ({ effets, o, frame }) => (
  <>
    {effets.includes("joues") &&
      [-0.37, 0.37].map((x) => (
        <mesh key={x} position={[x, -0.1, 0]}>
          <circleGeometry args={[0.08, 24]} />
          <Mat color="#ff8a8a" opacite={0.4 * o} />
        </mesh>
      ))}
    {effets.includes("rougeur") &&
      [-0.34, 0.34].map((x) => (
        <group key={x} position={[x, -0.08, 0]}>
          <mesh>
            <circleGeometry args={[0.12, 24]} />
            <Mat color="#ff5e6c" opacite={0.38 * o} />
          </mesh>
          {[-0.05, 0, 0.05].map((dx) => (
            <mesh key={dx} position={[dx, 0, 0.001]} rotation={[0, 0, -0.5]}>
              <planeGeometry args={[0.014, 0.08]} />
              <Mat color="#d93a4a" opacite={0.7 * o} />
            </mesh>
          ))}
        </group>
      ))}
    {effets.includes("sueur") && (
      // goutte qui glisse le long de la tempe
      <Geo g={formeGoutte} deps={[]} color="#7cc8ff" o={o} p={[0.48, 0.3 - ((frame % 45) / 45) * 0.25, 0.01]} />
    )}
    {effets.includes("larmes") && (
      <mesh position={[-0.27, -0.06 - ((frame % 40) / 40) * 0.12, 0.007]}>
        <circleGeometry args={[0.035, 16]} />
        <Mat color="#6cc4ff" opacite={o} />
      </mesh>
    )}
    {effets.includes("torrent") &&
      [-0.23, 0.23].map((x) => (
        <group key={x}>
          <mesh position={[x, -0.2, 0.007]}>
            <planeGeometry args={[0.08, 0.42]} />
            <Mat color="#6cc4ff" opacite={0.9 * o} />
          </mesh>
          <mesh position={[x, -0.15 - (frame % 10) * 0.01, 0.008]}>
            <planeGeometry args={[0.025, 0.22]} />
            <Mat color="#d6f0ff" opacite={0.8 * o} />
          </mesh>
        </group>
      ))}
    {effets.includes("veine") && (
      <group position={[0.38, 0.44, 0.008]} scale={1 + Math.sin(frame / 3) * 0.12}>
        {[0, Math.PI / 2, Math.PI, (3 * Math.PI) / 2].map((a) => (
          <group key={a} rotation={[0, 0, a]}>
            <Geo g={() => tube([[0.02, 0.025], [0.06, 0.06]], 0.016)} deps={[]} color="#d61f2c" o={o} />
          </group>
        ))}
      </group>
    )}
  </>
);

/* ---------- Visage complet ---------- */

type Props = {
  expression: Expression;
  z: number;
  opacite: number;
  regard?: number;
  peau: string;
  frame: number;
  graine: number; // décale les clignements d'un personnage à l'autre
  parole?: number; // 0..1, ouverture de la bouche quand il parle
};

export const Visage: React.FC<Props> = ({ expression, z, opacite: o, regard = 0, peau, frame, graine, parole = 0 }) => {
  const r = E[expression] ?? E.neutre;
  // clignement naturel toutes les ~3 s (4 images), sauf yeux déjà fermés
  const cycle = (((frame + graine * 37) % 97) + 97) % 97;
  const cligne = r.oeil === "rond" && cycle < 4 ? [0.6, 1, 1, 0.5][cycle] : 0;
  const nerveux = r.regardNerveux ? Math.round(Math.sin(frame * 0.23 + graine) * 2) / 2 : 0;
  const reg: [number, number] = [regard + nerveux * 0.8, 0];
  const [sg, sd] = r.sourcils;
  const [hg, hd] = r.hauteurSourcils ?? [0.32, 0.32];
  return (
    <group position={[0, 0, z]}>
      <Oeil x={-0.23} r={r} o={o} regard={reg} cligne={cligne} peau={peau} cote={-1} />
      <Oeil x={0.23} r={r} o={o} regard={reg} cligne={cligne} peau={peau} cote={1} />
      <Sourcil x={-0.23} angle={sg} y={hg} o={o} />
      <Sourcil x={0.23} angle={sd} y={hd} o={o} />
      <BoucheVisage r={r} o={o} parole={parole} frame={frame} />
      <Effets effets={r.effets ?? []} o={o} frame={frame} />
    </group>
  );
};
