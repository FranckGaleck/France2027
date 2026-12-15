// `Hote.horloge` du web : seul endroit de `web/src/` qui lit la date pour un usage de jeu (ADR 0010, point 4.2).
// La date ne sert qu'à tirer une semaine, donc une graine qui entre dans le moteur comme toute autre graine, et à
// dater l'entête d'une sauvegarde pour l'affichage (ADR 0007, point 2.2) ; le moteur ne lit jamais l'heure, et le
// rejeu non plus.

import type { Horloge } from "../hote";
import { semaineIsoDepuisMs } from "../semaine";

export function creerHorlogeWeb(maintenant: () => number = () => Date.now()): Horloge {
  return { semaineIsoUtc: () => semaineIsoDepuisMs(maintenant()), instantMs: () => maintenant() };
}
