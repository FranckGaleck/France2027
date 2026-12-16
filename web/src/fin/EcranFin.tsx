// Écran de fin du mois 12 (j1-perimetre-demo.md §7.2 et §7.3 ; maquette 20, temps 6 ; maquette 23 ; maquette 40 c).
//
// Ordre : titre de fait et résumé ; « Rejouer ce monde » et « Autre monde » en tête, même forme (P0b : rien ne passe
// avant eux) ; la carte de fin ; le code de partie ; l'export de la sauvegarde ; « Suivre le développement » (Steam,
// discret, en dernier, lien de configuration) ; mentions ; graine et ligne de la limite connue derrière un lien.
// Même écran pour tous : aucun texte ne dépend de la famille, de la voie, des objectifs ni du résultat.
//
// Points d'accroche pour `dev-interface` : les rappels (`surRejouerCeMonde`, `surAutreMonde` : Q-C d'abord dans la
// version de test ; `surExporter` ; `surRelireBilan`), le modèle de carte (`modeleCarte`), le lien de défi
// (J1-DIF-2) et `Hote.partage`.

import { useState } from "preact/hooks";
import type { Partage } from "../hote";
import { t } from "../i18n/t";
import { STYLE_THEME } from "../ux/style-theme";
import { BlocCarte, type LienDefi } from "./carte/BlocCarte";
import type { FormatCarte, ModeleCarte } from "./carte/modele";
import type { ConfigurationFin } from "./configuration";
import "./fin.css";

export interface ProprietesEcranFin {
  /** Fin de la démo (mois atteint, texte déjà mis en forme) ou défaite K1 (mois de la défaite). */
  readonly issue: { readonly nature: "mois_12"; readonly debut: string; readonly fin: string } | { readonly nature: "defaite"; readonly mois: string };
  readonly graine: string;
  readonly code: string | null;
  readonly carte: ModeleCarte;
  readonly lien: LienDefi | null;
  readonly partage: Partage;
  readonly configuration: ConfigurationFin;
  readonly surRejouerCeMonde: () => void;
  readonly surAutreMonde: () => void;
  readonly surExporter: (() => void) | null;
  readonly surRelireBilan: (() => void) | null;
  readonly surSteam?: () => void;
  readonly surPartage?: (format: FormatCarte, moyen: string) => void;
  readonly dessiner?: (m: ModeleCarte, f: FormatCarte) => Promise<Blob>;
}

export function EcranFin(props: ProprietesEcranFin) {
  const { issue } = props;
  const [codeCopie, setCodeCopie] = useState("");
  const titre =
    issue.nature === "mois_12" ? t("fin_demo.titre_mois_12", { mois: issue.fin }) : t("fin_demo.titre_defaite", { mois: issue.mois });
  const resume =
    issue.nature === "mois_12"
      ? t("fin_demo.resume_mois_12", { debut: issue.debut, fin: issue.fin })
      : t("fin_demo.resume_defaite", { mois: issue.mois });
  const capacites = props.partage.capacites();

  return (
    <main class="ef" style={STYLE_THEME} data-testid="ecran-fin">
      <section class="ef-zone ef-tete">
        <h1>{titre}</h1>
        <p>{resume}</p>
        <div class="ef-rejeu">
          <div>
            <button type="button" class="ux-bouton principal ef-gros" onClick={props.surRejouerCeMonde} aria-describedby="ef-rejouer-detail">
              {t("fin_demo.rejouer_ce_monde")}
            </button>
            <p id="ef-rejouer-detail" class="ef-secondaire">{t("fin_demo.rejouer_ce_monde_detail")}</p>
          </div>
          <div>
            <button type="button" class="ux-bouton ef-gros" onClick={props.surAutreMonde} aria-describedby="ef-autre-detail">
              {t("fin_demo.autre_monde")}
            </button>
            <p id="ef-autre-detail" class="ef-secondaire">{t("fin_demo.autre_monde_detail")}</p>
          </div>
        </div>
        {props.surRelireBilan !== null && (
          <p>
            <button type="button" class="ux-bouton lien" onClick={props.surRelireBilan}>
              {t("fin_demo.relire_bilan")}
            </button>
          </p>
        )}
      </section>

      <div class="ef-zone">
        <BlocCarte modele={props.carte} partage={props.partage} lien={props.lien} surPartage={props.surPartage} dessiner={props.dessiner} />
      </div>

      {props.code !== null && (
        <section class="ef-zone" aria-labelledby="ef-code">
          <h2 id="ef-code">{t("fin_demo.code_libelle")}</h2>
          <p>
            <span class="ef-code" data-testid="code-partie">{props.code}</span>{" "}
            {capacites.copierTexte && (
              <button
                type="button"
                class="ux-bouton"
                onClick={() => {
                  void props.partage.copierTexte(props.code ?? "").then((r) => {
                    setCodeCopie(r === "fait" ? t("fin_demo.code_copie") : t("fin_demo.copie_impossible"));
                  });
                }}
              >
                {t("fin_demo.code_copier")}
              </button>
            )}
            <span role="status" class="ef-secondaire">{codeCopie}</span>
          </p>
          <p class="ef-secondaire">{t("fin_demo.code_detail")}</p>
        </section>
      )}

      {props.surExporter !== null && (
        <section class="ef-zone" aria-labelledby="ef-sauvegarde">
          <h2 id="ef-sauvegarde">{t("fin_demo.sauvegarde_titre")}</h2>
          <p>
            <button type="button" class="ux-bouton" onClick={props.surExporter}>
              {t("fin_demo.sauvegarde_bouton")}
            </button>
          </p>
        </section>
      )}

      <section class="ef-zone ef-discret" aria-labelledby="ef-steam" data-testid="steam">
        <h2 id="ef-steam">{t("fin_demo.steam_titre")}</h2>
        <p>{t("fin_demo.steam_texte")}</p>
        {props.configuration.adresseSteam !== null && (
          <p>
            <a
              class="ux-bouton ef-lien-bouton"
              href={props.configuration.adresseSteam}
              target="_blank"
              rel="noopener noreferrer"
              referrerpolicy="no-referrer"
              onClick={props.surSteam}
              aria-describedby="ef-steam-note"
            >
              {t("fin_demo.steam_bouton")}
            </a>{" "}
            <span id="ef-steam-note" class="ef-secondaire">{t("fin_demo.steam_note")}</span>
          </p>
        )}
      </section>

      <footer class="ef-pied">
        <p>{t("fin_demo.mentions")}</p>
        <details>
          <summary>{t("revelation.limite_lien")}</summary>
          <p>{t("revelation.graine", { graine: props.graine })}</p>
          <p>{t("revelation.limite")}</p>
        </details>
      </footer>
    </main>
  );
}
