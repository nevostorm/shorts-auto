import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile } from "remotion";
import type { Script } from "./types";
import "./lib/polices";
import { calculerTimeline } from "./lib/timeline";
import { Scene } from "./components/Scene";
import { Flash, SousTitres, TexteEcran } from "./components/Overlays";

export const Short: React.FC<{ script: Script }> = ({ script }) => {
  const { plans, mots } = calculerTimeline(script);
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      {plans.map((plan, i) => (
        <Sequence key={i} from={plan.debut} durationInFrames={plan.duree} name={`Plan ${i + 1}`}>
          <Scene plan={plan} script={script} mots={mots} />
          {plan.texteEcran && <TexteEcran texte={plan.texteEcran} />}
          {(plan.flash ?? i > 0) && <Flash />}
        </Sequence>
      ))}
      <SousTitres mots={mots} />
      {script.audio && <Audio src={staticFile(script.audio)} />}
    </AbsoluteFill>
  );
};
