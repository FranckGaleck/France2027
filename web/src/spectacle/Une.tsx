// « Une » de journal (maquette 33) : page posée sur la scène, 16:9 sur ordinateur et en paysage, 9:16 en portrait.
// Mise en page en flux (R-C9) ; tailles en unités de la scène (1 920 ou 1 080 de large), par `cqw`. Repli si le
// contenu ne tient pas : variante courte du titre, brèves au libellé court (j1-moments.md §5.5).

import { t } from "../i18n/t";
import { DUREE_UNE } from "./chronologie";
import { type EtatScene, Scene } from "./Scene";
import type { ModeleUne } from "./une";

export function PageUne({ modele, etat }: { readonly modele: ModeleUne; readonly etat: EtatScene }) {
  return (
    <article class={etat === "en-cours" ? "un-page un-vrille" : "un-page"} data-etat={etat} data-type={modele.type}>
      <header class="un-bandeau" data-bloc="bandeau">
        <p class="un-journal">{modele.journal}</p>
        <p class="un-devise">{modele.devise}</p>
        <p class="un-date">
          <span>{modele.date}</span>
          <span>{modele.edition}</span>
        </p>
      </header>
      <h2 class="un-titre" data-bloc="titre">
        <span class="un-long">{modele.titre}</span>
        <span class="un-court">{modele.titreCourt}</span>
      </h2>
      <div class="un-colonnes">
        <p class="un-chapo" data-bloc="chapo">
          {modele.chapo}
        </p>
        {modele.fait !== null && (
          <aside class="un-fait" data-bloc="fait">
            <span class="un-etiquette">{t("moment.une.fait")}</span>
            <b>{modele.fait}</b>
          </aside>
        )}
      </div>
      {modele.breves.length > 0 && (
        <section class="un-breves" data-bloc="breves">
          <span class="un-etiquette">{t("moment.une.breves")}</span>
          <ul>
            {modele.breves.map((b) => (
              <li key={b.long}>
                <span class="un-long">{b.long}</span>
                <span class="un-court">{b.court}</span>
              </li>
            ))}
          </ul>
        </section>
      )}
      <p class="un-mention" data-bloc="mention">
        {modele.mention}
      </p>
    </article>
  );
}

export interface ProprietesMomentUne {
  readonly modele: ModeleUne;
  readonly surFermer: () => void;
  readonly libellePasser?: string;
  readonly moinsDAnimations?: boolean;
}

/** Moment « une » complet : scène, page, commandes. `jouerMoment` du Journal (« Revoir ») rend le même composant. */
export function MomentUne(props: ProprietesMomentUne) {
  return (
    <Scene
      moment="une"
      titre={t("spectacle.une.titre")}
      resume={props.modele.resume}
      duree={DUREE_UNE}
      surFermer={props.surFermer}
      libellePasser={props.libellePasser}
      moinsDAnimations={props.moinsDAnimations}
    >
      {(etat) => <PageUne modele={props.modele} etat={etat} />}
    </Scene>
  );
}
