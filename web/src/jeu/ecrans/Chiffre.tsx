// Composant unique d'un chiffre (docs/ux/j1-chiffres.md §1) : la valeur et son état, toujours écrit à côté (jamais
// par la seule couleur). Un chiffre mécanique porte toujours l'étiquette R2, dans un cadre en tirets ; un chiffre
// prévu toujours sa bande ; un chiffre publié sa période et sa date de publication.

import { t } from "../../i18n/t";
import type { Chiffre, UniteAffichage } from "../chiffre";
import { euros, foyers, nombre, pourcent } from "../format";
import { texteIndice, texteTrimestre } from "./textes";

export function valeurTexte(v: number, unite: UniteAffichage, signe = false): string {
  switch (unite) {
    case "euros":
      return euros(v, signe);
    case "part":
      return pourcent(v, 1, signe);
    case "foyers":
      return foyers(v);
    case "entier":
      return nombre(v, 0, signe);
  }
}

export function ValeurChiffre({ chiffre, compact = false }: { readonly chiffre: Chiffre; readonly compact?: boolean }) {
  switch (chiffre.etat) {
    case "publie": {
      const etat = chiffre.scenario ? "chiffre.etat.scenario" : chiffre.estimation === 2 ? "chiffre.etat.publie_revise" : "chiffre.etat.publie";
      return (
        <span class="chiffre" data-etat="publie">
          <b class="valeur">{valeurTexte(chiffre.valeur, chiffre.unite, chiffre.signe)}</b>
          <span class="etat">{"● "}{t(etat)}</span>
          {compact ? null : (
            <span class="periode">
              {t("chiffre.periode", { periode: texteTrimestre(chiffre.trimestre), publication: texteIndice(chiffre.publie_a) })}
            </span>
          )}
        </span>
      );
    }
    case "prevu":
      return (
        <span class="chiffre" data-etat="prevu">
          <b class="valeur">
            {t("chiffre.bande", {
              mediane: valeurTexte(chiffre.mediane, chiffre.unite, chiffre.signe),
              bas: valeurTexte(chiffre.bas, chiffre.unite, chiffre.signe),
              haut: valeurTexte(chiffre.haut, chiffre.unite, chiffre.signe),
            })}
          </b>
          <span class="etat">{"◆ "}{t("chiffre.etat.prevu")}</span>
        </span>
      );
    case "mecanique":
      return (
        <span class="chiffre" data-etat="mecanique">
          <b class="valeur">{valeurTexte(chiffre.valeur, chiffre.unite, chiffre.signe)}</b>
          <span class="etat etiquette-mecanique" title={t("chiffre.mecanique_aide")} data-testid="etiquette-mecanique">
            {t(chiffre.etiquette)}
          </span>
        </span>
      );
    case "modele":
      return (
        <span class="chiffre" data-etat="modele">
          <b class="valeur">{valeurTexte(chiffre.valeur, chiffre.unite, chiffre.signe)}</b>
          <span class="etat">{"≈ "}{t("chiffre.etat.modele")}</span>
        </span>
      );
    case "regle":
      return (
        <span class="chiffre" data-etat="regle">
          <b class="valeur">{valeurTexte(chiffre.valeur, chiffre.unite, chiffre.signe)}</b>
        </span>
      );
    case "en_cours":
      return (
        <span class="chiffre" data-etat="en_cours">
          <span class="etat">{"⋯ "}{t("chiffre.etat.en_cours", { recus: chiffre.recus, total: chiffre.total })}</span>
        </span>
      );
  }
}
