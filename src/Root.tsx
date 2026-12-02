import React from "react";
import { Composition } from "remotion";
import { Short } from "./Short";
import { PlancheExpressions } from "./PlancheExpressions";
import { PlanchePoses } from "./PlanchePoses";
import { Banniere, PhotoProfil } from "./Marque";
import { calculerTimeline, FPS } from "./lib/timeline";
import type { Script } from "./types";
import demo from "../scripts/demo.json";

export const RemotionRoot: React.FC = () => (
  <>
  <Composition id="PhotoProfil" component={PhotoProfil} width={800} height={800} fps={FPS} durationInFrames={30} />
  <Composition id="Banniere" component={Banniere} width={2560} height={1440} fps={FPS} durationInFrames={30} />
  <Composition id="PlanchePoses" component={PlanchePoses} width={1920} height={1920} fps={FPS} durationInFrames={60} />
  <Composition id="PlancheExpressions" component={PlancheExpressions} width={1080} height={1920} fps={FPS} durationInFrames={60} />
  <Composition
    id="Short"
    component={Short}
    width={1080}
    height={1920}
    fps={FPS}
    durationInFrames={300}
    defaultProps={{ script: demo as Script, fond: undefined as string | undefined }}
    // La durée réelle dépend du script (et de la voix) : calculée avant le rendu.
    calculateMetadata={({ props }) => ({ durationInFrames: calculerTimeline(props.script).total })}
  />
  </>
);
