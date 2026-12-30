import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import type { Script } from "./types";
import "./lib/polices";
import { calculerTimeline, FPS } from "./lib/timeline";
import { Scene } from "./components/Scene";
import { Accroche, Flash, SousTitres, SousTitresGroupes, TexteEcran } from "./components/Overlays";

// Image 3D déjà rendue par Blender (public/<fond>/<image globale sur 5 chiffres>.png) : remplace <Scene>.
// Remotion n'ajoute alors que les textes (sous-titres, texteEcran, flash) et les bruitages.
const FondImages: React.FC<{ dossier: string; debut: number }> = ({ dossier, debut }) => {
  const f = debut + useCurrentFrame();
  return (
    <AbsoluteFill>
      <Img src={staticFile(`${dossier}/${String(f).padStart(5, "0")}.png`)} style={{ width: "100%", height: "100%" }} />
    </AbsoluteFill>
  );
};

// fond : dossier de public/ contenant les images Blender (moteur=blender) ; absent = rendu 3D Remotion.
export const Short: React.FC<{ script: Script; fond?: string }> = ({ script, fond }) => {
  const { plans, mots, total } = calculerTimeline(script);
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      {plans.map((plan, i) => {
        const flash = plan.flash ?? i > 0;
        return (
          <Sequence key={i} from={plan.debut} durationInFrames={plan.duree} name={`Plan ${i + 1}`}>
            {fond ? <FondImages dossier={fond} debut={plan.debut} /> : <Scene plan={plan} script={script} mots={mots} />}
            {plan.texteEcran && (
              <Sequence from={Math.round((plan.texteEcranA ?? 0) * plan.duree)} layout="none">
                <TexteEcran texte={plan.texteEcran} immediat={i === 0} chute={plan.texteChute} taille={plan.texteEcranTaille} />
                {i > 0 && !plan.texteChute && <Audio src={staticFile("sons/pop.wav")} volume={0.5} />}
              </Sequence>
            )}
            {flash && <Flash />}
            {/* bruitages automatiques : « whoosh » sur les flashs, « pop » sur les textes */}
            {flash && <Audio src={staticFile("sons/whoosh.wav")} volume={0.25} />}
            {i === 0 && <Audio src={staticFile("sons/whoosh.wav")} volume={0.45} />}
            {plan.sons?.map((s, k) => (
              <Sequence key={k} from={Math.round((s.a ?? 0) * plan.duree)}>
                <Audio src={staticFile(`sons/${s.son}.wav`)} volume={s.volume ?? 0.6} />
              </Sequence>
            ))}
          </Sequence>
        );
      })}
      {/* musiques : sous la voix, avec fondus d'entrée et de sortie */}
      {[...(script.ambiances ?? []), ...(script.musiques ?? [])].map((m, k) => {
        const debut = plans[m.dePlan - 1]?.debut ?? 0;
        const dernier = plans[(m.aPlan ?? plans.length) - 1];
        const fin = dernier ? dernier.debut + dernier.duree : total;
        const duree = Math.max(1, fin - debut);
        const v = m.volume ?? 0.16;
        return (
          <Sequence key={`m${k}`} from={debut} durationInFrames={duree}>
            <Audio
              src={staticFile(m.fichier)}
              loop={m.boucle}
              startFrom={Math.round((m.depuis ?? 0) * FPS)}
              volume={(f) =>
                interpolate(f, [0, FPS, duree - FPS * 1.2, duree], [0, v, v, 0], {
                  extrapolateLeft: "clamp",
                  extrapolateRight: "clamp",
                })
              }
            />
          </Sequence>
        );
      })}
      {script.sousTitres === "groupes" ? <SousTitresGroupes mots={mots} motActif={script.motActif} /> : <SousTitres mots={mots} />}
      {script.accroche && (
        <Sequence from={0} durationInFrames={76} name="Accroche">
          <Accroche texte={script.accroche} />
        </Sequence>
      )}
      {script.audio && <Audio src={staticFile(script.audio)} />}
    </AbsoluteFill>
  );
};
