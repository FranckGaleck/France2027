// Panneau « Pourquoi ce chiffre ? » (maquette 04) : non modal, dans la colonne de droite (aucun chevauchement),
// trois niveaux en trois clics au plus depuis le tableau de bord ; Échap le ferme.

import { useEffect, useRef, useState } from "preact/hooks";
import { t } from "../../i18n/t";
import type { IdIndicateur } from "../indicateurs";
import type { Jeu } from "../partie";
import { expliquer, FICHES } from "../pourquoi";
import { rendre } from "./textes";

export function Pourquoi({ jeu, id }: { readonly jeu: Jeu; readonly id: IdIndicateur }) {
  const vue = jeu.vue.value;
  const [detail, setDetail] = useState(false);
  const titre = useRef<HTMLHeadingElement>(null);
  useEffect(() => {
    setDetail(false);
    titre.current?.focus();
  }, [id]);
  useEffect(() => {
    const touche = (e: KeyboardEvent) => {
      if (e.key === "Escape") jeu.fermerPourquoi();
    };
    addEventListener("keydown", touche);
    return () => {
      removeEventListener("keydown", touche);
    };
  }, [jeu]);
  if (vue === null) return null;
  const x = expliquer(id, vue);
  return (
    <aside class="pourquoi" aria-labelledby="pourquoi-titre" data-testid="pourquoi" data-indicateur={id}>
      <div class="pourquoi-tete">
        <h2 id="pourquoi-titre" tabIndex={-1} ref={titre}>
          {t("pourquoi.titre")}
        </h2>
        <button type="button" onClick={() => { jeu.fermerPourquoi(); }}>
          {t("pourquoi.fermer")}
        </button>
      </div>
      <p class="pourquoi-nom">{rendre(x.titre)}</p>
      <section>
        <h3>{t("pourquoi.niveau1")}</h3>
        <p>{rendre(x.definition)}</p>
        {id.startsWith("publication:") ? <p class="secondaire">{t("pourquoi.bilan")}</p> : null}
      </section>
      {detail ? (
        <section data-testid="pourquoi-niveau2">
          <h3>{t("pourquoi.niveau2")}</h3>
          <p>{rendre(x.provenance)}</p>
          {x.attente === null ? null : (
            <p class="attente">
              <b>{t("pourquoi.attente")}</b> {rendre(x.attente)}
            </p>
          )}
          {x.fiche === null ? null : (
            <p>
              <a href={FICHES[x.fiche]} target="_blank" rel="noopener">
                {t("pourquoi.fiche", { id: x.fiche })}
              </a>
            </p>
          )}
        </section>
      ) : (
        <button type="button" onClick={() => { setDetail(true); }}>
          {t("pourquoi.detail")}
        </button>
      )}
    </aside>
  );
}

/** Bouton « Pourquoi ? » d'un chiffre. */
export function BoutonPourquoi({ jeu, id }: { readonly jeu: Jeu; readonly id: IdIndicateur }) {
  return (
    <button
      type="button"
      class="bouton-pourquoi"
      aria-pressed={jeu.pourquoi.value === id}
      data-pourquoi={id}
      onClick={() => {
        jeu.ouvrirPourquoi(id);
      }}
    >
      {t("tableau.pourquoi")}
    </button>
  );
}
