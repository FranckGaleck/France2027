// Démarrage : l'hôte est créé une fois ; son profil choisit l'écran d'entrée (ADR 0010, point 1.9).
// - `large` : le jeu.
// - `mobile` : l'accueil mobile M0, avec « Essayer quand même » vers le jeu. Le fragment de l'adresse (lien de défi)
//   n'est jamais modifié ici.
// Le jeu (carte, Worker du moteur) est chargé à la demande : l'accueil mobile s'affiche sans lui.

import { render } from "preact";
import { AccueilMobile } from "./accueil/AccueilMobile";
import { adresseAPartager, lireLienRecu } from "./accueil/lien-recu";
import { creerHote } from "./hote";

const hote = creerHote();
document.documentElement.dataset["profil"] = hote.profil;

async function afficherJeu(racine: HTMLElement): Promise<void> {
  const { App } = await import("./application");
  render(<App hote={hote} />, racine);
}

const racine = document.getElementById("app");
if (racine) {
  if (hote.profil === "mobile") {
    const lien = lireLienRecu(location.hash);
    render(
      <AccueilMobile
        hote={hote}
        lien={lien}
        adresse={adresseAPartager(location, lien)}
        surEssayer={() => {
          render(null, racine);
          void afficherJeu(racine);
        }}
      />,
      racine,
    );
  } else {
    void afficherJeu(racine);
  }
}
