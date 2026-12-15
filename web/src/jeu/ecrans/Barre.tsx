// Barre permanente (docs/ux/j1-parcours.md §2.1 et §4.15) : pastille « Cap », date et prochain rendez-vous,
// ressources (chacune avec « Pourquoi ce chiffre ? »), menu, avance du temps. La pastille et le rendez-vous sont des
// emplacements marqués tant que le moteur ne rend ni `objectifs` (D7) ni l'agenda ordonné (D5) : l'écran ne date rien.
// Pendant l'avance, la barre le dit et le contenu reste lisible ; les commandes sont suspendues.

import { t } from "../../i18n/t";
import { regle } from "../chiffre";
import type { Jeu } from "../partie";
import { ValeurChiffre } from "./Chiffre";
import { BoutonPourquoi } from "./Pourquoi";
import { texteDate } from "./textes";

export function Barre({ jeu }: { readonly jeu: Jeu }) {
  const vue = jeu.vue.value;
  if (vue === null) return null;
  const avance = jeu.avance.value;
  const r = vue.ressources;
  return (
    <header class="barre" aria-label={t("barre.region")}>
      <div class="cap" data-testid="cap" title={t("barre.cap_aide")}>
        <b>{t("objectif.cap")}</b>
        <small class="emplacement">{t("barre.cap_attente")}</small>
      </div>
      <div class="date">
        <b data-testid="date">{texteDate(vue.date)}</b>
        <small>{t("barre.mois", { n: vue.mois + 1 })}</small>
        <small class="secondaire" data-testid="prochain">{t("barre.prochain_attente")}</small>
      </div>
      <div class="ressource">
        <span>{t("barre.capital")}</span>
        <span data-testid="capital"><ValeurChiffre chiffre={regle(r.capital_politique)} /></span>
        <BoutonPourquoi jeu={jeu} id="ressource:capital_politique" />
      </div>
      <div class="ressource">
        <span>{t("barre.capacite")}</span>
        <span>{t("barre.capacite_valeur", { n: r.capacite_administrative })}</span>
        <BoutonPourquoi jeu={jeu} id="ressource:capacite_administrative" />
      </div>
      <div class="ressource">
        <span>{t("barre.places")}</span>
        <span>{t("barre.places_valeur", { n: r.places_ordre_du_jour })}</span>
        <BoutonPourquoi jeu={jeu} id="ressource:places_ordre_du_jour" />
      </div>
      <div class="avancer">
        <button type="button" onClick={() => { jeu.menuOuvert.value = !jeu.menuOuvert.value; }} aria-expanded={jeu.menuOuvert.value}>
          {t("barre.menu")}
        </button>
        <button type="button" disabled={avance || jeu.enPause.value} onClick={() => void jeu.passerMois("mois_suivant")} data-testid="mois-suivant">
          {t("barre.mois_suivant")}
        </button>
        <button
          type="button"
          class="principal"
          disabled={avance || jeu.enPause.value}
          onClick={() => void jeu.passerMois("prochain_evenement")}
          data-testid="prochain-evenement"
        >
          {t("barre.prochain")}
        </button>
      </div>
      <p class="etat-avance" role="status" aria-live="polite" data-testid="etat-avance">
        {avance ? t("barre.calcul") : ""}
      </p>
    </header>
  );
}
