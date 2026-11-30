// Durée d'une vidéo en images, calculée exactement comme dans Remotion (src/lib/timeline.ts).
// usage : node scripts/duree.mjs out/props.json   -> affiche le nombre d'images
import { readFileSync } from "node:fs";
import { calculerTimeline } from "../src/lib/timeline.ts";

const props = JSON.parse(readFileSync(process.argv[2], "utf8"));
console.log(calculerTimeline(props.script).total);
