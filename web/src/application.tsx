// Écran du jeu (profil `large`, ou « Essayer quand même » sur mobile), chargé à la demande par `main.tsx` : l'accueil
// mobile ne charge ni la carte ni le moteur.
//
// Écran titre (titre, « Nouvelle partie », « Reprendre », carte), puis lancement et mois de jeu (`jeu/`). La carte du
// titre et de l'onglet « Carte » lit encore les agrégats d'une partie d'affichage (branchement sur la partie : B5).

import { Carte, sourceMoteur } from "./carte";
import type { Hote } from "./hote";
import { Jeu } from "./jeu/partie";
import { JeuApp } from "./jeu/ecrans/JeuApp";
import { creerClientMoteur, type ClientMoteur } from "./moteur/client";
import { ouvrirPartie } from "./moteur/session";
import { TITRE } from "./titre";

// Graine d'affichage de la carte : les agrégats du J0 ne dépendent pas du hasard.
const GRAINE_AFFICHAGE = "0000-0001";

// Un seul client pour la carte, créé au premier besoin et fermé quand la page est quittée.
let client: ClientMoteur | null = null;
const clientUnique = (): ClientMoteur => (client ??= creerClientMoteur());
addEventListener("pagehide", () => {
  void client?.fermer();
  client = null;
});

const source = sourceMoteur({
  fournisseur: async () => {
    const c = clientUnique();
    try {
      const info = await c.creerPartie(GRAINE_AFFICHAGE);
      return { agregats: await c.agregatsTerritoires(), millesime: info.millesimeDonnees };
    } catch (erreur) {
      void c.fermer();
      client = null;
      throw erreur;
    }
  },
});

let jeu: Jeu | null = null;

export function App({ hote }: { readonly hote: Hote }) {
  if (jeu === null) {
    // Profil mobile : la base `Ans10` est calculée à la demande seulement (ADR 0010, point 1.5).
    const options = hote.profil === "mobile" ? { horizonsDeFond: ["Ans3" as const] } : {};
    jeu = new Jeu({ hote, ouvrir: (o) => ouvrirPartie(o, options) });
    void jeu.initialiser();
    addEventListener("pagehide", () => {
      void jeu?.sessionOuverte?.fermer();
    });
  }
  return <JeuApp jeu={jeu} titre={TITRE} carte={<Carte source={source} />} />;
}
