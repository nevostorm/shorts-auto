import React from "react";
import { AbsoluteFill, Audio, interpolate, Sequence, staticFile } from "remotion";
import type { Script } from "./types";
import "./lib/polices";
import { calculerTimeline, FPS } from "./lib/timeline";
import { Scene } from "./components/Scene";
import { Flash, SousTitres, TexteEcran } from "./components/Overlays";

export const Short: React.FC<{ script: Script }> = ({ script }) => {
  const { plans, mots, total } = calculerTimeline(script);
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      {plans.map((plan, i) => {
        const flash = plan.flash ?? i > 0;
        return (
          <Sequence key={i} from={plan.debut} durationInFrames={plan.duree} name={`Plan ${i + 1}`}>
            <Scene plan={plan} script={script} mots={mots} />
            {plan.texteEcran && <TexteEcran texte={plan.texteEcran} />}
            {flash && <Flash />}
            {/* bruitages automatiques : « whoosh » sur les flashs, « pop » sur les textes */}
            {flash && <Audio src={staticFile("sons/whoosh.wav")} volume={0.25} />}
            {plan.texteEcran && <Audio src={staticFile("sons/pop.wav")} volume={0.5} />}
            {plan.sons?.map((s, k) => (
              <Sequence key={k} from={Math.round((s.a ?? 0) * plan.duree)}>
                <Audio src={staticFile(`sons/${s.son}.wav`)} volume={s.volume ?? 0.6} />
              </Sequence>
            ))}
          </Sequence>
        );
      })}
      {/* musiques : sous la voix, avec fondus d'entrée et de sortie */}
      {script.musiques?.map((m, k) => {
        const debut = plans[m.dePlan - 1]?.debut ?? 0;
        const dernier = plans[(m.aPlan ?? plans.length) - 1];
        const fin = dernier ? dernier.debut + dernier.duree : total;
        const duree = Math.max(1, fin - debut);
        const v = m.volume ?? 0.16;
        return (
          <Sequence key={`m${k}`} from={debut} durationInFrames={duree}>
            <Audio
              src={staticFile(m.fichier)}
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
      <SousTitres mots={mots} />
      {script.audio && <Audio src={staticFile(script.audio)} />}
    </AbsoluteFill>
  );
};
