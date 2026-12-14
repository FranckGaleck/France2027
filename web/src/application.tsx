// Écran du jeu (profil `large`, ou « Essayer quand même » sur mobile), chargé à la demande par `main.tsx` : l'accueil
// mobile ne charge ni la carte ni le moteur.

import { signal } from "@preact/signals";
import { Carte, sourceMoteur } from "./carte";
import { creerClientMoteur, type ClientMoteur } from "./moteur/client";
import { TITRE } from "./titre";

const titre = signal(TITRE);

// Graine d'affichage : les agrégats du J0 ne dépendent pas du hasard (aucun aléa avant J1).
const GRAINE_AFFICHAGE = "0000-0001";

// Source du calque : le client du moteur ; tant que le paquet de données est incomplet (menages.json absent),
// le calque affiche « données du modèle indisponibles ».
// Un seul client (donc un seul Worker) pour la page, créé au premier besoin et fermé quand la page est quittée.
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
      // Abandon : le Worker est libéré ; un nouvel appel en recréera un.
      void c.fermer();
      client = null;
      throw erreur;
    }
  },
});

export function App() {
  return (
    <main>
      <h1>{titre}</h1>
      <Carte source={source} />
    </main>
  );
}
