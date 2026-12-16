// Scène d'un moment spectaculaire (docs/ux/j1-moments.md §2.2, M3, M4) : dialogue modal nommé par son titre et décrit
// par un résumé en texte réel ; la scène dessinée est `aria-hidden`. Un clic, un toucher, Entrée ou Échap termine
// l'animation et montre l'arrivée ; une seconde action ferme. « Passer » est visible dès le départ. Aucune fermeture
// automatique. Le focus revient à l'élément d'origine à la fermeture.

import type { ComponentChildren } from "preact";
import { useEffect, useRef, useState } from "preact/hooks";
import { t } from "../i18n/t";
import { useMouvementReduit } from "../ux/mouvement";
import { STYLE_THEME } from "../ux/style-theme";
import "./spectacle.css";

export type EtatScene = "depart" | "en-cours" | "arrivee";

export interface ProprietesScene {
  readonly moment: "hemicycle" | "carte" | "une";
  /** Titre de la barre (« À la une »), nom du dialogue. */
  readonly titre: string;
  /** Résumé en texte réel : description accessible, lisible au zoom de 200 %. */
  readonly resume: string;
  /** Durée de l'animation (ms). */
  readonly duree: number;
  readonly surFermer: () => void;
  /** Libellé du bouton « Passer » (« Passer les deux » quand un second moment suit, M11). */
  readonly libellePasser?: string;
  readonly moinsDAnimations?: boolean;
  readonly children: (etat: EtatScene) => ComponentChildren;
}

export function Scene(props: ProprietesScene) {
  const reduit = useMouvementReduit(props.moinsDAnimations);
  const [etat, setEtat] = useState<EtatScene>(reduit ? "arrivee" : "en-cours");
  const continuer = useRef<HTMLButtonElement | null>(null);
  const origine = useRef<Element | null>(typeof document === "undefined" ? null : document.activeElement);

  useEffect(() => {
    continuer.current?.focus();
    const o = origine.current;
    return () => {
      if (o instanceof HTMLElement) o.focus();
    };
  }, []);

  useEffect(() => {
    if (etat !== "en-cours") return;
    const fin = setTimeout(() => {
      setEtat("arrivee");
    }, props.duree);
    return () => {
      clearTimeout(fin);
    };
  }, [etat]);

  const agir = (): void => {
    if (etat === "arrivee") props.surFermer();
    else setEtat("arrivee");
  };

  return (
    <div
      class="sc-voile"
      style={STYLE_THEME}
      data-moment={props.moment}
      data-etat={etat}
      data-reduit={reduit ? "oui" : "non"}
      onKeyDown={(ev) => {
        if (ev.key === "Escape") {
          ev.preventDefault();
          agir();
        }
      }}
    >
      <div class="sc-dialogue" role="dialog" aria-modal="true" aria-labelledby="sc-titre" aria-describedby="sc-resume">
        <div class="sc-haut">
          <span id="sc-titre">{props.titre}</span>
          <button type="button" class="ux-bouton" onClick={props.surFermer}>
            {props.libellePasser ?? t("spectacle.passer")}
          </button>
        </div>
        <div
          class="sc-cadre"
          aria-hidden="true"
          onClick={() => {
            if (etat !== "arrivee") setEtat("arrivee");
          }}
        >
          {props.children(etat)}
        </div>
        <div class="sc-bas">
          <button type="button" class="ux-bouton principal" ref={continuer} onClick={agir}>
            {t("spectacle.continuer")}
          </button>
          <p id="sc-resume" class="sc-resume">
            {props.resume}
          </p>
        </div>
      </div>
    </div>
  );
}
