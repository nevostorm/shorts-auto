// Planche de contrôle rapide : une image (basse résolution) au milieu de chaque plan.
// usage : node scripts/planche.mjs out/props.json out/planche [echelle=0.35] [chrome]
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import { readFileSync, mkdirSync } from "node:fs";
import path from "node:path";

const [props, dossier, echelle = "0.35", chrome] = process.argv.slice(2);
const inputProps = JSON.parse(readFileSync(props, "utf8"));
mkdirSync(dossier, { recursive: true });

// mêmes règles que src/lib/timeline.ts
const FPS = 30;
const s = inputProps.script;
const reperes = [];
if (s.mots?.length) {
  let i = 0;
  s.plans.forEach((p, k) => {
    const n = p.texte.split(/\s+/).filter(Boolean).length;
    const debut = Math.round(s.mots[i].debut * FPS);
    i += n;
    const fin = k === s.plans.length - 1 ? Math.round(Math.max(s.mots[i - 1].fin + 0.6, s.dureeAudio ?? 0) * FPS) : Math.round(s.mots[i].debut * FPS);
    reperes.push(Math.round(debut + (fin - debut) * 0.65));
  });
} else {
  let c = 0;
  for (const p of s.plans) {
    const n = p.texte.split(/\s+/).filter(Boolean).length;
    const d = Math.max(54, n * 11 + 9);
    reperes.push(c + Math.round(d * 0.65));
    c += d;
  }
}

const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts") });
const composition = await selectComposition({ serveUrl, id: "Short", inputProps, browserExecutable: chrome, chromiumOptions: { gl: "swangle" } });
const seulement = process.env.PLANS ? process.env.PLANS.split(",").map(Number) : null;
for (const [k, frame] of reperes.entries()) {
  if (seulement && !seulement.includes(k + 1)) continue;
  const t0 = Date.now();
  await renderStill({
    composition, serveUrl, inputProps, frame, scale: Number(echelle),
    output: `${dossier}/p${String(k + 1).padStart(2, "0")}.png`,
    browserExecutable: chrome, chromiumOptions: { gl: "swangle" }, imageFormat: "png",
  });
  console.log(`plan ${k + 1} (image ${frame}) ${((Date.now() - t0) / 1000).toFixed(0)} s`);
}
