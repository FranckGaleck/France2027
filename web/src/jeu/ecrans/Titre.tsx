// Écran titre (parcours B, 0:00) : nom, promesse, « Nouvelle partie », « Reprendre » s'il existe une sauvegarde, et
// la carte hexagonale. Le moteur se charge derrière.

import type { ComponentChildren } from "preact";
import { t } from "../../i18n/t";
import type { Jeu } from "../partie";
import { texteIndice } from "./textes";

export function Titre({ jeu, titre, carte }: { readonly jeu: Jeu; readonly titre: string; readonly carte: ComponentChildren }) {
  const sauvegarde = jeu.sauvegardeDisponible.value;
  const erreur = jeu.erreurOuverture.value;
  return (
    <main class="jeu-titre">
      <h1>{titre}</h1>
      <p class="promesse">{t("titre_ecran.promesse")}</p>
      <div class="actions-titre">
        <button type="button" class="principal" disabled={jeu.chargement.value} onClick={() => void jeu.nouvellePartie()}>
          {t("titre_ecran.nouvelle")}
        </button>
        {sauvegarde === null ? null : (
          <button type="button" disabled={jeu.chargement.value} onClick={() => void jeu.reprendre()} data-testid="reprendre">
            {t("titre_ecran.reprendre")}
            <small>
              {t("titre_ecran.reprendre_detail", {
                graine: sauvegarde.graine,
                indice: texteIndice(sauvegarde.mois),
                type: t(sauvegarde.type === "auto" ? "titre_ecran.type_auto" : "titre_ecran.type_manuelle"),
              })}
            </small>
          </button>
        )}
      </div>
      {jeu.chargement.value ? <p role="status">{t("titre_ecran.chargement")}</p> : null}
      {erreur === null ? null : (
        <p role="alert" class="alerte">
          {erreur === "PAQUET_DIFFERENT" || erreur === "VERSION_INCOMPATIBLE"
            ? t("titre_ecran.erreur_paquet")
            : t("titre_ecran.erreur", { code: erreur })}
        </p>
      )}
      <p class="secondaire">{t("titre_ecran.memoire")}</p>
      {carte}
    </main>
  );
}
