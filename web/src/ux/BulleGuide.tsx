// Bulle de première rencontre du guide (docs/ux/j1-parcours.md §5 ; forme de base : `jeu/ecrans/Bulle.tsx`,
// dev-interface). Une seule à la fois, rôle `note`, annoncée une fois (`aria-live="polite"`), reliée à l'élément visé
// par `aria-describedby`, jamais bloquante : le focus ne s'y déplace pas, cliquer ailleurs la laisse ouverte, Échap la
// range comme « Plus tard ». L'élément visé reçoit un contour en tirets (sans animation) tant que la bulle est ouverte.
// Contenu : la question du script en gras, une ligne d'aide facultative ; aucune consigne, aucun levier, aucun sens.

import { useEffect } from "preact/hooks";
import { t } from "../i18n/t";
import "./ux.css";
import "./bulle.css";

export interface ProprietesBulle {
  /** Identifiant de la notion (télémétrie `guide_bulle`). */
  readonly id: string;
  /** Identifiant DOM de l'élément visé (`aria-describedby`, contour). */
  readonly cible: string | null;
  /** Question du script (une phrase), déjà traduite. */
  readonly question: string;
  readonly aide?: string;
  readonly surCompris: () => void;
  readonly surPlusTard: () => void;
}

export function BulleGuide(props: ProprietesBulle) {
  const idBulle = `bulle-${props.id}`;

  // Lien accessible et contour de l'élément visé, retirés à la fermeture.
  useEffect(() => {
    if (props.cible === null) return;
    const cible = document.getElementById(props.cible);
    if (cible === null) return;
    const avant = cible.getAttribute("aria-describedby");
    cible.setAttribute("aria-describedby", avant === null ? idBulle : `${avant} ${idBulle}`);
    cible.classList.add("ux-cible-bulle");
    return () => {
      if (avant === null) cible.removeAttribute("aria-describedby");
      else cible.setAttribute("aria-describedby", avant);
      cible.classList.remove("ux-cible-bulle");
    };
  }, [props.cible, idBulle]);

  // Échap range la bulle (« Plus tard »).
  useEffect(() => {
    const echap = (ev: KeyboardEvent): void => {
      if (ev.key === "Escape") props.surPlusTard();
    };
    addEventListener("keydown", echap);
    return () => {
      removeEventListener("keydown", echap);
    };
  }, [props.surPlusTard]);

  return (
    <div class="ux-bulle" role="note" aria-live="polite" id={idBulle} data-bulle={props.id}>
      <p class="ux-bulle-question">
        <b>{props.question}</b>
      </p>
      {props.aide !== undefined && <p class="ux-bulle-aide">{props.aide}</p>}
      <p class="ux-bulle-boutons">
        <button type="button" class="ux-bouton principal" onClick={props.surCompris}>
          {t("guide.compris")}
        </button>
        <button type="button" class="ux-bouton" onClick={props.surPlusTard}>
          {t("guide.plus_tard")}
        </button>
      </p>
    </div>
  );
}
