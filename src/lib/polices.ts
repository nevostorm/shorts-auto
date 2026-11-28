import { continueRender, delayRender, staticFile } from "remotion";

// Charge Poppins (OFL, fichiers dans public/polices) avant tout rendu,
// pour les sous-titres comme pour les textes peints dans les décors.

const FICHIERS: [string, string][] = [
  ["700", "polices/Poppins-Bold.ttf"],
  ["800", "polices/Poppins-ExtraBold.ttf"],
  ["900", "polices/Poppins-Black.ttf"],
];

const attente = delayRender("Chargement des polices");

export const policesPretes: Promise<void> = Promise.all(
  FICHIERS.map(async ([poids, fichier]) => {
    const f = new FontFace("Poppins", `url(${staticFile(fichier)})`, { weight: poids });
    await f.load();
    document.fonts.add(f);
  })
)
  .then(() => undefined)
  .catch((e) => console.error("Polices non chargées", e))
  .finally(() => continueRender(attente));
