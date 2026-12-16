// Page du banc de déterminisme (`banc.html`) : démarre le Worker du moteur, affiche sa version et l'empreinte du
// banc `libm`, et expose le client à Playwright (`window.bancMoteur`). Banc multi-hôtes de qa : `jouerBanc` (T16).
// Le profil détecté et l'ouverture d'une session servent au test « même résultat en profil mobile et large »
// (J1-DIF-1).

import { detecterProfil, environnementNavigateur, reglagesProfil } from "../hote/profil";
import type { Profil } from "../hote/hote";
import { creerClientMoteur } from "../moteur/client";
import type { ClientMoteur } from "../moteur/client";
import { nombreWorkersPrevision } from "../moteur/groupe-prevision";
import { ouvrirPartie } from "../moteur/session";
import { historiqueAltere, jouerBanc } from "./banc";
import { jouerPartieReference } from "./reference";

export interface BancMoteur {
  readonly client: ClientMoteur;
  readonly jouerPartieReference: typeof jouerPartieReference;
  /** Banc multi-hôtes de qa (`tests/determinisme/banc_j0.json`). */
  readonly jouerBanc: typeof jouerBanc;
  readonly historiqueAltere: typeof historiqueAltere;
  /** Profil détecté au démarrage, comme par `Hote` (ADR 0010, point 1.1) : déterminisme mobile contre large. */
  readonly profil: Profil;
  readonly reglagesProfil: typeof reglagesProfil;
  readonly nombreWorkersPrevision: typeof nombreWorkersPrevision;
  /** Session complète (Worker moteur et groupe de prévision réels). */
  readonly ouvrirPartie: typeof ouvrirPartie;
}

declare global {
  interface Window {
    bancMoteur?: BancMoteur;
  }
}

function ecrire(id: string, texte: string): void {
  const element = document.getElementById(id);
  if (element) element.textContent = texte;
}

const client = creerClientMoteur();
window.bancMoteur = {
  client,
  jouerPartieReference,
  jouerBanc,
  historiqueAltere,
  profil: detecterProfil(environnementNavigateur()),
  reglagesProfil,
  nombreWorkersPrevision,
  ouvrirPartie,
};

async function afficher(): Promise<void> {
  try {
    const { versionMoteur } = await client.pret;
    ecrire("version", versionMoteur);
    const banc = await client.bancLibm();
    ecrire("libm", banc.empreinte);
    ecrire("etat", "prêt");
  } catch (e) {
    ecrire("etat", e instanceof Error ? e.message : String(e));
  }
}

void afficher();
