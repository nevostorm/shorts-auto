import React from "react";
import type { DecorId } from "../types";
import { Rue } from "./Rue";
import { Classe, Cour, Cantine } from "./Ecole";
import { Boulangerie, Mairie, Place, SalleMariage } from "./Ville";
import { Bibliotheque, Gymnase, Stade } from "./Sport";
import { Chambre, Cinema, CinemaEcran, Maternite, Salon } from "./Interieurs";

// Registre des décors : un identifiant de script -> un composant 3D.
// `nuit` règle le post-traitement (halo des lumières plus fort).
type Def = { rendu: (texte?: string) => React.ReactNode; nuit?: boolean };

export const DECORS: Record<DecorId, Def> = {
  "rue-jour": { rendu: () => <Rue nuit={false} /> },
  "rue-nuit": { rendu: () => <Rue nuit />, nuit: true },
  classe: { rendu: (t) => <Classe texte={t} /> },
  cour: { rendu: (t) => <Cour texte={t} /> },
  "cour-foule": { rendu: (t) => <Cour texte={t} foule={18} /> },
  cantine: { rendu: (t) => <Cantine texte={t} /> },
  mairie: { rendu: (t) => <Mairie texte={t} /> },
  "mairie-nuit": { rendu: (t) => <Mairie texte={t} nuit />, nuit: true },
  "salle-mariage": { rendu: (t) => <SalleMariage texte={t} /> },
  boulangerie: { rendu: (t) => <Boulangerie texte={t} /> },
  place: { rendu: () => <Place /> },
  "place-nuit": { rendu: () => <Place nuit />, nuit: true },
  chambre: { rendu: () => <Chambre /> },
  "chambre-nuit": { rendu: () => <Chambre nuit />, nuit: true },
  salon: { rendu: () => <Salon /> },
  "salon-nuit": { rendu: () => <Salon nuit />, nuit: true },
  gymnase: { rendu: (t) => <Gymnase texte={t} /> },
  stade: { rendu: (t) => <Stade texte={t} /> },
  bibliotheque: { rendu: (t) => <Bibliotheque texte={t} /> },
  maternite: { rendu: (t) => <Maternite texte={t} /> },
  cinema: { rendu: () => <Cinema />, nuit: true },
  "cinema-ecran": { rendu: (t) => <CinemaEcran texte={t} />, nuit: true },
};
