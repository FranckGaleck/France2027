// Libellés des variables publiées (DATA_CONTRACTS.md, « Variables publiées ») par clé de traduction.

import { t } from "../i18n/t";

const LIBELLES: Readonly<Record<string, () => string>> = {
  "pib.croissance_trimestrielle": () => t("variable_publiee.pib.croissance_trimestrielle"),
  "pib.croissance_annuelle": () => t("variable_publiee.pib.croissance_annuelle"),
  "chomage.taux": () => t("variable_publiee.chomage.taux"),
  "prix.inflation": () => t("variable_publiee.prix.inflation"),
  "apu.solde_part_pib": () => t("variable_publiee.apu.solde_part_pib"),
  "apu.dette_part_pib": () => t("variable_publiee.apu.dette_part_pib"),
  "taux.prime_de_risque": () => t("variable_publiee.taux.prime_de_risque"),
};

/** Libellé d'une variable publiée ; une variable inconnue garde son identifiant (visible en test, jamais inventé). */
export function libelleVariable(id: string): string {
  return LIBELLES[id]?.() ?? id;
}
