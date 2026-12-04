import React from "react";
import { RoundedBox } from "@react-three/drei";
import { useCurrentFrame } from "remotion";
import type { Accessoire, Anim, Expression, ObjetType, Tenue } from "../types";
import { gestesParole, poseDe, type Pose } from "./poses";
import { Objet } from "./Objets";
import { Visage } from "./Visage";

// Personnage en blocs arrondis (proportions type Roblox).
// Pieds en y = 0 ; centre de la tête en y = HAUTEUR_TETE.
export const HAUTEUR_TETE = 4.72;

type Props = {
  tenue: Tenue;
  expression: Expression;
  position: [number, number, number];
  rotationY: number; // radians
  anim: Anim;
  opacite: number;
  regard?: number; // -1 gauche … 1 droite
  graine?: number; // décale clignements et micro-mouvements
  parole?: number; // 0..1 ouverture de bouche
  pop?: number; // image depuis le dernier changement d'expression (rebond de la tête)
  gesteParole?: number; // 0 → 1 lissé : mains qui accompagnent la parole
  pose?: Pose; // pose imposée (fondu entre deux gestes calculé par la scène)
  tient?: ObjetType;
  couleurObjet?: string;
};

type V3 = [number, number, number];

/**
 * Invisibilité propre : quand le personnage est translucide, on le dessine deux fois.
 * Passe 1 (prepass) : uniquement la profondeur, rien de visible.
 * Passe 2 : la couleur translucide, qui ne garde que la surface la plus proche.
 * Résultat : un fantôme « plein », sans voir l'intérieur du corps.
 */
export const PasseCtx = React.createContext<{ o: number; prepass: boolean }>({ o: 1, prepass: false });

export const Matiere: React.FC<{ c: string; rugosite?: number; metal?: number; basique?: boolean }> = ({
  c,
  rugosite = 0.75,
  metal = 0,
  basique,
}) => {
  const { o, prepass } = React.useContext(PasseCtx);
  if (prepass) return <meshBasicMaterial colorWrite={false} depthWrite />;
  return basique ? (
    <meshBasicMaterial color={c} transparent={o < 1} opacity={o} depthWrite={o >= 1} toneMapped={false} />
  ) : (
    <meshStandardMaterial color={c} roughness={rugosite} metalness={metal} transparent={o < 1} opacity={o} depthWrite={o >= 1} />
  );
};

// Bloc arrondi avec matériau mat ; gère la transparence pour l'invisibilité.
const Bloc: React.FC<{
  t: V3;
  p?: V3;
  c: string;
  o: number;
  r?: number;
  rot?: V3;
  rugosite?: number;
}> = ({ t, p = [0, 0, 0], c, o, r = 0.12, rot, rugosite = 0.75 }) => (
  <RoundedBox
    args={t}
    radius={Math.min(r, Math.min(...t) / 2 - 0.001)}
    smoothness={4}
    position={p}
    rotation={rot}
    castShadow={o > 0.99}
    receiveShadow
  >
    <Matiere c={c} rugosite={rugosite} />
  </RoundedBox>
);

const assombrir = (hex: string, f: number) => {
  const n = parseInt(hex.replace("#", ""), 16);
  const ch = (s: number) => Math.max(0, Math.min(255, Math.round(((n >> s) & 255) * f)));
  return `#${((ch(16) << 16) | (ch(8) << 8) | ch(0)).toString(16).padStart(6, "0")}`;
};

/* ---------- Coiffures ---------- */
const Cheveux: React.FC<{ tenue: Tenue; o: number }> = ({ tenue, o }) => {
  const c = tenue.cheveux ?? "#4a2f1d";
  const style = tenue.coiffure ?? "courte";
  if (style === "aucune") return null;
  if (style === "boucles") {
    const pts: V3[] = [
      [-0.42, 0.66, 0.3], [0, 0.72, 0.34], [0.42, 0.66, 0.3],
      [-0.45, 0.7, -0.1], [0, 0.78, -0.05], [0.45, 0.7, -0.1],
      [-0.4, 0.62, -0.45], [0.05, 0.66, -0.48], [0.42, 0.62, -0.45],
    ];
    return (
      <group>
        <Bloc t={[1.34, 0.3, 1.34]} p={[0, 0.5, -0.02]} c={c} o={o} r={0.12} />
        <Bloc t={[1.34, 0.9, 0.3]} p={[0, 0.12, -0.55]} c={c} o={o} r={0.12} />
        {pts.map((pt, i) => (
          <Bloc key={i} t={[0.52, 0.34, 0.52]} p={pt} c={i % 2 ? c : assombrir(c, 0.85)} o={o} r={0.15} />
        ))}
      </group>
    );
  }
  if (style === "chignon") {
    return (
      <group>
        <Bloc t={[1.34, 0.3, 1.34]} p={[0, 0.55, -0.03]} c={c} o={o} r={0.14} />
        <Bloc t={[1.34, 0.75, 0.3]} p={[0, 0.2, -0.55]} c={c} o={o} r={0.12} />
        <mesh position={[0, 0.92, -0.15]} castShadow={o > 0.99}>
          <sphereGeometry args={[0.36, 24, 16]} />
          <Matiere c={c} rugosite={0.8} />
        </mesh>
      </group>
    );
  }
  if (style === "longue") {
    return (
      <group>
        <Bloc t={[1.36, 0.34, 1.36]} p={[0, 0.54, -0.02]} c={c} o={o} r={0.15} />
        <Bloc t={[1.36, 1.7, 0.32]} p={[0, -0.2, -0.56]} c={c} o={o} r={0.14} />
        <Bloc t={[0.2, 1.4, 1.1]} p={[-0.66, -0.1, -0.1]} c={c} o={o} r={0.08} />
        <Bloc t={[0.2, 1.4, 1.1]} p={[0.66, -0.1, -0.1]} c={c} o={o} r={0.08} />
      </group>
    );
  }
  if (style === "bol") {
    // coupe au bol : casque arrondi, frange droite jusqu'aux sourcils
    return (
      <group>
        <Bloc t={[1.42, 0.42, 1.42]} p={[0, 0.56, -0.02]} c={c} o={o} r={0.2} />
        <Bloc t={[1.42, 0.26, 0.14]} p={[0, 0.36, 0.66]} c={c} o={o} r={0.06} />
        <Bloc t={[0.14, 0.7, 1.42]} p={[-0.7, 0.2, -0.02]} c={c} o={o} r={0.06} />
        <Bloc t={[0.14, 0.7, 1.42]} p={[0.7, 0.2, -0.02]} c={c} o={o} r={0.06} />
        <Bloc t={[1.42, 0.7, 0.14]} p={[0, 0.2, -0.7]} c={c} o={o} r={0.06} />
      </group>
    );
  }
  // courte
  return (
    <group>
      <Bloc t={[1.36, 0.38, 1.36]} p={[0, 0.54, -0.02]} c={c} o={o} r={0.16} />
      <Bloc t={[1.36, 0.85, 0.3]} p={[0, 0.18, -0.55]} c={c} o={o} r={0.12} />
      <Bloc t={[0.55, 0.22, 0.2]} p={[-0.3, 0.52, 0.6]} c={c} o={o} r={0.08} rot={[0, 0, 0.15]} />
      <Bloc t={[0.2, 0.55, 1.0]} p={[-0.64, 0.2, -0.12]} c={c} o={o} r={0.08} />
      <Bloc t={[0.2, 0.55, 1.0]} p={[0.64, 0.2, -0.12]} c={c} o={o} r={0.08} />
    </group>
  );
};

/* ---------- Accessoires de tête ---------- */
const AccessoireTete: React.FC<{ a: Accessoire; o: number }> = ({ a, o }) => {
  if (a === "lunettes") {
    return (
      <group position={[0, 0.08, 0.645]}>
        {[-0.23, 0.23].map((x) => (
          <mesh key={x} position={[x, 0, 0]} rotation={[0, 0, Math.PI / 4]}>
            <ringGeometry args={[0.2, 0.25, 4]} />
            <Matiere c="#1a1a1a" basique />
          </mesh>
        ))}
        <mesh>
          <planeGeometry args={[0.14, 0.04]} />
          <Matiere c="#1a1a1a" basique />
        </mesh>
      </group>
    );
  }
  if (a === "moustache") {
    return (
      <group position={[0, -0.07, 0.64]}>
        <Bloc t={[0.24, 0.09, 0.04]} p={[-0.12, 0, 0]} rot={[0, 0, 0.18]} c="#2a1c14" o={o} r={0.03} />
        <Bloc t={[0.24, 0.09, 0.04]} p={[0.12, 0, 0]} rot={[0, 0, -0.18]} c="#2a1c14" o={o} r={0.03} />
      </group>
    );
  }
  if (a === "casquette") {
    return (
      <group>
        <Bloc t={[1.38, 0.42, 1.38]} p={[0, 0.6, 0]} c="#d8342c" o={o} r={0.18} />
        <Bloc t={[1.05, 0.08, 0.55]} p={[0, 0.44, 0.88]} c="#b52a23" o={o} r={0.03} />
      </group>
    );
  }
  if (a === "coiffe-infirmiere") {
    return (
      <group>
        <Bloc t={[1.1, 0.35, 0.9]} p={[0, 0.78, 0.05]} c="#ffffff" o={o} r={0.1} />
        <Bloc t={[0.3, 0.22, 0.05]} p={[0, 0.8, 0.52]} c="#e74c3c" o={o} r={0.02} />
        <Bloc t={[0.08, 0.22, 0.05]} p={[0, 0.8, 0.55]} c="#ffffff" o={o} r={0.01} />
        <Bloc t={[0.22, 0.08, 0.05]} p={[0, 0.8, 0.55]} c="#ffffff" o={o} r={0.01} />
      </group>
    );
  }
  if (a === "kepi") {
    return (
      <group>
        <Bloc t={[1.42, 0.55, 1.42]} p={[0, 0.66, 0]} c="#1f3a8a" o={o} r={0.1} />
        <Bloc t={[1.44, 0.14, 1.44]} p={[0, 0.45, 0]} c="#c8283a" o={o} r={0.04} />
        <Bloc t={[1.05, 0.07, 0.5]} p={[0, 0.38, 0.86]} c="#111111" o={o} r={0.03} rugosite={0.3} />
        <Bloc t={[0.22, 0.22, 0.05]} p={[0, 0.7, 0.72]} c="#e8b923" o={o} r={0.04} rugosite={0.3} />
      </group>
    );
  }
  return null;
};

/* ---------- Haut du corps (vêtement) ---------- */
const Torse: React.FC<{ tenue: Tenue; o: number }> = ({ tenue, o }) => {
  const haut = tenue.haut ?? "#348ed7";
  const type = tenue.typeHaut ?? "sweat";
  const sombre = assombrir(haut, 0.82);
  return (
    <group>
      <Bloc t={[2, 2, 1]} c={haut} o={o} r={0.16} />
      {type === "sweat" && (
        <>
          {/* poche kangourou */}
          <Bloc t={[1.25, 0.5, 0.06]} p={[0, -0.5, 0.5]} c={sombre} o={o} r={0.03} />
          {/* cordons */}
          <Bloc t={[0.07, 0.5, 0.05]} p={[-0.25, 0.55, 0.52]} c="#f4f4f4" o={o} r={0.02} />
          <Bloc t={[0.07, 0.5, 0.05]} p={[0.25, 0.55, 0.52]} c="#f4f4f4" o={o} r={0.02} />
          {/* capuche dans le dos */}
          <Bloc t={[1.5, 0.5, 0.55]} p={[0, 0.95, -0.38]} c={sombre} o={o} r={0.2} />
        </>
      )}
      {type === "tshirt" && <Bloc t={[0.8, 0.12, 0.06]} p={[0, 0.92, 0.48]} c={sombre} o={o} r={0.04} />}
      {type === "chemise" && (
        <>
          <Bloc t={[0.45, 0.25, 0.05]} p={[-0.25, 0.85, 0.51]} rot={[0, 0, -0.5]} c="#ffffff" o={o} r={0.02} />
          <Bloc t={[0.45, 0.25, 0.05]} p={[0.25, 0.85, 0.51]} rot={[0, 0, 0.5]} c="#ffffff" o={o} r={0.02} />
          {[0.4, 0, -0.4].map((y) => (
            <mesh key={y} position={[0, y, 0.52]}>
              <circleGeometry args={[0.05, 16]} />
              <Matiere c="#f0f0f0" />
            </mesh>
          ))}
        </>
      )}
      {type === "costume" && (
        <>
          {/* chemise blanche en V + cravate */}
          <Bloc t={[0.55, 1.0, 0.05]} p={[0, 0.48, 0.5]} c="#f6f6f6" o={o} r={0.03} />
          <Bloc t={[0.16, 0.9, 0.05]} p={[0, 0.45, 0.53]} c="#c62d2d" o={o} r={0.03} />
          <Bloc t={[0.5, 1.15, 0.06]} p={[-0.42, 0.4, 0.51]} rot={[0, 0, 0.22]} c={sombre} o={o} r={0.03} />
          <Bloc t={[0.5, 1.15, 0.06]} p={[0.42, 0.4, 0.51]} rot={[0, 0, -0.22]} c={sombre} o={o} r={0.03} />
        </>
      )}
      {tenue.accessoires?.includes("sifflet") && (
        <group position={[0, 0.35, 0.53]}>
          <Bloc t={[0.05, 0.75, 0.03]} p={[-0.25, 0.35, 0]} rot={[0, 0, 0.5]} c="#c0392b" o={o} r={0.01} />
          <Bloc t={[0.05, 0.75, 0.03]} p={[0.25, 0.35, 0]} rot={[0, 0, -0.5]} c="#c0392b" o={o} r={0.01} />
          <Bloc t={[0.32, 0.18, 0.16]} p={[0, -0.02, 0.05]} c="#d0d0d0" o={o} r={0.06} rugosite={0.2} />
        </group>
      )}
      {tenue.accessoires?.includes("echarpe-maire") && (
        <group position={[0, 0, 0.53]} rotation={[0, 0, -0.75]}>
          <Bloc t={[0.14, 2.7, 0.04]} p={[-0.14, 0, 0]} c="#1f4fb5" o={o} r={0.02} />
          <Bloc t={[0.14, 2.7, 0.04]} p={[0, 0, 0.005]} c="#f6f6f6" o={o} r={0.02} />
          <Bloc t={[0.14, 2.7, 0.04]} p={[0.14, 0, 0]} c="#d32a2a" o={o} r={0.02} />
        </group>
      )}
    </group>
  );
};

export const Personnage: React.FC<Props> = (props) => {
  const o = props.opacite;
  if (o <= 0.001) return null;
  if (o >= 0.999) {
    return (
      <PasseCtx.Provider value={{ o: 1, prepass: false }}>
        <Corps {...props} />
      </PasseCtx.Provider>
    );
  }
  return (
    <>
      <PasseCtx.Provider value={{ o, prepass: true }}>
        <Corps {...props} />
      </PasseCtx.Provider>
      <PasseCtx.Provider value={{ o, prepass: false }}>
        <Corps {...props} />
      </PasseCtx.Provider>
    </>
  );
};

const Corps: React.FC<Props> = ({
  tenue,
  expression,
  position,
  rotationY,
  anim,
  opacite: o,
  regard,
  graine = 0,
  parole = 0,
  pop = 99,
  gesteParole = 0,
  pose: poseForcee,
  tient,
  couleurObjet,
}) => {
  const frame = useCurrentFrame();

  const peau = tenue.peau ?? "#eab892";
  const haut = tenue.haut ?? "#348ed7";
  const bas = tenue.bas ?? "#23283c";
  const chaussures = tenue.chaussures ?? "#2b2b2b";

  const P = gestesParole(poseForcee ?? poseDe(anim, frame, graine), anim, gesteParole, frame, graine);
  const respire = Math.sin((frame + graine * 7) / 12) * 0.025;
  // petit rebond de la tête quand l'expression change (lisibilité de la réaction)
  const rebond = pop < 12 ? 1 + Math.sin((pop / 12) * Math.PI) * 0.09 * (1 - pop / 12) : 1;
  const hocheParole = parole * 0.04 * Math.sin(frame * 0.6);
  const tremble = anim === "tremble" ? Math.sin(frame * 2.1) * 0.05 : 0;
  const deuxMains = anim === "tend" || anim === "lit";

  // fonction (et non composant) : évite de recréer les maillages à chaque image
  const bras = (cote: -1 | 1) => {
    const [avant, ecart, dedans = 0] = cote === -1 ? P.brasG : P.brasD;
    const objetIci = !!tient && cote === 1;
    return (
      <group key={cote} position={[cote * 1.52, 0.86, 0]} rotation={[0, -cote * dedans, cote * ecart]}>
        <group rotation={[-avant, 0, 0]}>
          <Bloc t={[0.94, 1.6, 0.94]} p={[0, -0.78, 0]} c={tenue.typeHaut === "tshirt" ? peau : haut} o={o} r={0.14} />
          {tenue.typeHaut === "tshirt" && <Bloc t={[0.98, 0.6, 0.98]} p={[0, -0.25, 0]} c={haut} o={o} r={0.14} />}
          <Bloc t={[0.86, 0.42, 0.86]} p={[0, -1.78, 0]} c={peau} o={o} r={0.16} />
          {objetIci && (
            // objet tenu dans la main droite ; à deux mains, il est recentré devant le corps
            <group position={[deuxMains ? -0.75 : 0, -2.15, deuxMains ? 0.25 : 0.15]} rotation={[avant, 0, 0]}>
              <Objet type={tient!} couleur={couleurObjet} />
            </group>
          )}
        </group>
      </group>
    );
  };

  const echelle = tenue.taille ?? 1;
  return (
    <group position={[position[0] + tremble, position[1] + P.y * echelle, position[2]]} rotation={[0, rotationY, 0]} scale={echelle}>
      <group rotation={[P.couche, 0, P.roulis]} position={[0, 0, P.avance]}>
        {/* Jambes + chaussures (pivot à la hanche) */}
        {([-1, 1] as const).map((cote) => (
          <group key={cote} position={[cote * 0.5, 2.05, 0]} rotation={[-(cote === -1 ? P.jambeG : P.jambeD), 0, 0]}>
            <Bloc t={[0.96, 1.78, 0.96]} p={[0, -0.88, 0]} c={bas} o={o} r={0.14} />
            <Bloc t={[1.0, 0.34, 1.16]} p={[0, -1.88, 0.08]} c={chaussures} o={o} r={0.13} rugosite={0.5} />
            <Bloc t={[1.02, 0.09, 1.18]} p={[0, -2.0, 0.08]} c="#f2f2f2" o={o} r={0.04} />
          </group>
        ))}
        {/* Haut du corps : pivote à la hanche (se pencher, se tourner) */}
        <group position={[0, 2.05, 0]} rotation={[P.buste[0], P.buste[1], 0]}>
          <group position={[0, 0.97 + respire, 0]}>
            <Torse tenue={tenue} o={o} />
          </group>
          <group position={[0, 0.97 + respire, 0]}>
            {bras(-1)}
            {bras(1)}
          </group>
          {/* Tête */}
          <group
            position={[0, HAUTEUR_TETE - 2.05 + respire, 0]}
            rotation={[P.tete[0] + hocheParole, P.tete[1], P.tete[2]]}
            scale={rebond}
          >
            <Bloc t={[1.26, 1.26, 1.26]} c={peau} o={o} r={0.22} rugosite={0.65} />
            <Visage expression={expression} z={0.632} opacite={o} regard={regard} peau={peau} frame={frame} graine={graine} parole={parole} />
            <Cheveux tenue={tenue} o={o} />
            {tenue.accessoires?.map((a) => <AccessoireTete key={a} a={a} o={o} />)}
          </group>
        </group>
      </group>
    </group>
  );
};
