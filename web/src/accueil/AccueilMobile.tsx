// Accueil mobile M0 (ADR 0010, point 1.9 ; docs/ux/j1-mobile.md §6 ; maquette 28).
//
// - Action principale : la feuille de partage du système (`Hote.partage.partager({url})`), que le joueur adresse
//   lui-même à sa messagerie, à ses notes ou à son courriel ; repli « Copier le lien ». Aucune adresse demandée,
//   aucun envoi, aucun stockage.
// - Deux emplacements de cartes d'exemple, marqués « Exemple » tant que les parties de robots n'existent pas :
//   aucune valeur n'y est inventée.
// - Un lien de défi reçu garde son fragment dans l'adresse partagée ; le bilan annoncé n'est jamais montré ici.
// - « Essayer quand même », discret : rien n'est bloqué.
//
// Ordre de focus = ordre visuel : action principale, puis « Essayer quand même ». Cibles d'au moins 44 px.

import { useState } from "preact/hooks";
import type { Hote } from "../hote";
import { t } from "../i18n/t";
import { INTERFACE, TYPOGRAPHIE } from "../theme";
import type { LienRecu } from "./lien-recu";
import "./accueil.css";

export interface ProprietesAccueil {
  readonly hote: Hote;
  readonly lien: LienRecu;
  /** Adresse partagée : celle de la version, plus le fragment d'un défi reconnu. */
  readonly adresse: string;
  readonly surEssayer: () => void;
}

type Retour = "aucun" | "copie_faite" | "copie_impossible";

/** Jetons du thème passés en propriétés CSS (aucune couleur en dur dans la feuille de style). */
const STYLE_THEME: Readonly<Record<string, string>> = {
  "--fond": INTERFACE.fond,
  "--surface": INTERFACE.surface,
  "--texte": INTERFACE.texte,
  "--texte-2": INTERFACE.texteSecondaire,
  "--bordure-legere": INTERFACE.bordureLegere,
  "--bordure": INTERFACE.bordure,
  "--accent": INTERFACE.accent,
  "--sur-accent": INTERFACE.accentSurTexte,
  "--focus": INTERFACE.focus,
  "--famille": TYPOGRAPHIE.famille,
  "--famille-chiffres": TYPOGRAPHIE.familleChiffres,
};

function EmplacementExemple(props: { readonly libelle: string }) {
  return (
    <figure class="am-exemple" aria-label={props.libelle}>
      <span class="am-marque">{t("accueil_mobile.exemples.marque")}</span>
      <figcaption class="am-emplacement">{t("accueil_mobile.exemples.emplacement")}</figcaption>
    </figure>
  );
}

export function AccueilMobile({ hote, lien, adresse, surEssayer }: ProprietesAccueil) {
  const [retour, setRetour] = useState<Retour>("aucun");
  const partageNatif = hote.partage.capacites().partagerLien;
  const defi = lien.nature === "defi" ? lien : null;

  // Appelé dans le geste du joueur (exigence de Safari pour `navigator.share` et le presse-papiers).
  const envoyer = async (): Promise<void> => {
    setRetour("aucun");
    if (partageNatif) {
      const r = await hote.partage.partager({
        titre: t("jeu.nom"),
        texte: t("accueil_mobile.partage_texte"),
        url: adresse,
      });
      if (r !== "indisponible") return;
    }
    const copie = await hote.partage.copierTexte(adresse);
    setRetour(copie === "fait" ? "copie_faite" : "copie_impossible");
  };

  const libelleAction = defi
    ? t("defi_recu.envoyer")
    : partageNatif
      ? t("accueil_mobile.envoyer")
      : t("accueil_mobile.copier");
  const aideAction = defi
    ? t("defi_recu.envoyer_aide")
    : partageNatif
      ? t("accueil_mobile.envoyer_aide")
      : t("accueil_mobile.copier_aide");

  return (
    <main class="accueil-mobile" style={STYLE_THEME}>
      {defi ? (
        <section class="am-tete" aria-labelledby="am-titre">
          <p class="am-nom">{t("jeu.nom")}</p>
          <h1 id="am-titre">{t("defi_recu.titre")}</h1>
          <p>{t("defi_recu.intro")}</p>
          <div class="am-carte">
            <p class="am-code-libelle">{t("defi_recu.code")}</p>
            <p class="am-code" data-testid="code-defi">
              {defi.code}
            </p>
            <p class="am-secondaire">{t("defi_recu.attente")}</p>
          </div>
        </section>
      ) : (
        <section class="am-tete" aria-labelledby="am-titre">
          <h1 id="am-titre">{t("jeu.nom")}</h1>
          <p class="am-promesse">{t("accueil_mobile.promesse")}</p>
          {lien.nature === "illisible" ? (
            <p class="am-avis" role="status">
              {t("defi_recu.illisible")}
            </p>
          ) : null}
          <div class="am-carte">
            <p class="am-secondaire">{t("accueil_mobile.exemples.legende")}</p>
            <div class="am-exemples">
              <EmplacementExemple libelle={t("accueil_mobile.exemples.premiere")} />
              <EmplacementExemple libelle={t("accueil_mobile.exemples.seconde")} />
            </div>
          </div>
        </section>
      )}

      <div class="am-actions">
        <button
          type="button"
          class="am-principal"
          data-testid="envoyer-lien"
          onClick={() => {
            void envoyer();
          }}
        >
          {libelleAction}
        </button>
        <p class="am-secondaire am-centre">{aideAction}</p>
        <div aria-live="polite" class="am-retour">
          {retour === "copie_faite" ? <p role="status">{t("accueil_mobile.copie_faite")}</p> : null}
          {retour === "copie_impossible" ? (
            <div>
              <p>{t("accueil_mobile.copie_impossible")}</p>
              <p class="am-adresse" data-testid="adresse">
                {adresse}
              </p>
            </div>
          ) : null}
        </div>
        <button type="button" class="am-discret" data-testid="essayer" onClick={surEssayer}>
          {defi ? t("defi_recu.essayer") : t("accueil_mobile.essayer")}
        </button>
        <p class="am-secondaire am-centre">{t("accueil_mobile.essayer_aide")}</p>
      </div>

      <footer class="am-pied">
        <p>{t("accueil_mobile.prerequis")}</p>
        <p class="am-secondaire">{t("accueil_mobile.mentions")}</p>
      </footer>
    </main>
  );
}
