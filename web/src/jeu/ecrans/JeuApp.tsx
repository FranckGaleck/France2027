// Racine des écrans de jeu : écran titre, lancement, mois de jeu (barre, navigation, contenu, panneau « Pourquoi ce
// chiffre ? » dans sa colonne), menu, pause, clôture. Mise en page en grille, sans superposition de blocs (R-C9).

import type { ComponentChildren } from "preact";
import { t } from "../../i18n/t";
import { euros } from "../format";
import type { Ecran, Jeu, Message } from "../partie";
import { AtelierEcran } from "./Atelier";
import { Barre } from "./Barre";
import { Lancement } from "./Lancement";
import { Pourquoi } from "./Pourquoi";
import { TableauDeBord } from "./TableauDeBord";
import { texteIndice } from "./textes";
import { Titre } from "./Titre";
import "./jeu.css";
import { STYLE_THEME } from "./theme";

const ECRANS: readonly { readonly id: Ecran; readonly cle: "nav.tableau" | "nav.atelier" | "nav.carte" }[] = [
  { id: "tableau", cle: "nav.tableau" },
  { id: "atelier", cle: "nav.atelier" },
  { id: "carte", cle: "nav.carte" },
];

function texteMessage(m: Message): string {
  switch (m.nature) {
    case "sauvegarde":
      return t("menu.sauvegarde_faite", { indice: texteIndice(m.mois) });
    case "sauvegarde_echec":
      return t("menu.sauvegarde_echec");
    case "terminer_refus":
      return t("menu.terminer_refus");
    case "erreur":
      return t("erreur.moteur", { code: m.code });
  }
}

function Menu({ jeu }: { readonly jeu: Jeu }) {
  const p = jeu.persistance.value;
  return (
    <nav class="menu" aria-label={t("menu.titre")} data-testid="menu">
      <button type="button" onClick={() => { jeu.basculerPause(); }}>{t("menu.pause")}</button>
      <button type="button" onClick={() => void jeu.sauvegarderEtQuitter()} data-testid="sauvegarder-quitter">
        {t("menu.sauvegarder_quitter")}
      </button>
      <button type="button" onClick={() => { jeu.basculerGuide(); }}>
        {t(jeu.guide.value ? "menu.guide_off" : "menu.guide_on")}
      </button>
      <button type="button" onClick={() => void jeu.terminer()}>{t("menu.terminer")}</button>
      <button type="button" onClick={() => { jeu.menuOuvert.value = false; }}>{t("menu.fermer")}</button>
      {p === "refuse" || p === "indisponible" ? <p class="secondaire">{t("menu.persistance")}</p> : null}
    </nav>
  );
}

function Fin({ jeu }: { readonly jeu: Jeu }) {
  const vue = jeu.vue.value;
  const ecart = jeu.ecart.value;
  return (
    <main class="jeu-titre" data-testid="fin">
      <h1>{t("fin.titre")}</h1>
      {vue === null ? null : <p>{t("fin.resume", { graine: vue.graine, indice: texteIndice(vue.mois) })}</p>}
      {ecart?.ecart_recettes_ir_euros == null ? (
        <p class="secondaire">{t("fin.ecart_attente")}</p>
      ) : (
        <p>
          {t("fin.ecart")}{" "}
          <b>{euros(ecart.ecart_recettes_ir_euros, true)}</b> <span class="etat">{t("chiffre.etat.modele")}</span>
        </p>
      )}
      <button type="button" class="principal" onClick={() => void jeu.revenirAuTitre()}>
        {t("fin.nouvelle")}
      </button>
    </main>
  );
}

export function JeuApp({ jeu, titre, carte }: { readonly jeu: Jeu; readonly titre: string; readonly carte: ComponentChildren }) {
  const phase = jeu.phase.value;
  let contenu: ComponentChildren;
  if (phase === "titre") contenu = <Titre jeu={jeu} titre={titre} carte={carte} />;
  else if (phase === "lancement") contenu = <Lancement jeu={jeu} />;
  else if (phase === "close") contenu = <Fin jeu={jeu} />;
  else {
    const ecran = jeu.ecran.value;
    const pourquoi = jeu.pourquoi.value;
    const message = jeu.message.value;
    contenu = (
      <div class="jeu" data-testid="jeu">
        <Barre jeu={jeu} />
        {jeu.menuOuvert.value ? <Menu jeu={jeu} /> : null}
        {message === null ? null : (
          <p class="message" role="status" data-testid="message">{texteMessage(message)}</p>
        )}
        <nav class="nav" aria-label={t("nav.region")}>
          {ECRANS.map((e) => (
            <button
              type="button"
              key={e.id}
              aria-current={ecran === e.id ? "page" : undefined}
              data-ecran={e.id}
              onClick={() => { jeu.ecran.value = e.id; }}
            >
              {t(e.cle)}
            </button>
          ))}
        </nav>
        <div class={pourquoi === null ? "page" : "page avec-pourquoi"}>
          <main class="contenu">
            {jeu.enPause.value ? (
              <section class="pause" data-testid="pause">
                <h1>{t("menu.pause_titre")}</h1>
                <p>{t("menu.pause_texte")}</p>
                <button type="button" class="principal" onClick={() => { jeu.basculerPause(); }}>
                  {t("menu.reprendre")}
                </button>
              </section>
            ) : ecran === "tableau" ? (
              <TableauDeBord jeu={jeu} />
            ) : ecran === "atelier" ? (
              <AtelierEcran jeu={jeu} />
            ) : (
              carte
            )}
          </main>
          {pourquoi === null ? null : <Pourquoi jeu={jeu} id={pourquoi} />}
        </div>
      </div>
    );
  }
  return (
    <div class="jeu-racine" style={STYLE_THEME}>
      {contenu}
    </div>
  );
}
