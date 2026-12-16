// Révélation en temps successifs (docs/ux/j1-parcours.md §4.14, étape 6 ; maquettes 20 et 40 ;
// docs/experience/retours-par-decision.md A7).
//
// Temps (ordre du brief J1-DX1) :
//   1. les avis des conseillers sur l'axe du paramètre qui a le plus pesé ;
//   2. la valeur du monde tombe (triangle), 3 s plus tard (ou tout de suite au clic, au toucher, à une touche) ;
//   3. le quart, dit en mots ;
//   4. ce que vos conseillers ont manqué (au rythme du joueur) ;
//   puis le crochet de rejeu, la réplique de clôture de la ministre (si le trait est connu) et l'écran de fin.
// Le bandeau de rejeu est collant et accessible dès le temps 1 ; il explique « mêmes chocs ».
// Mouvement réduit : la valeur, le quart et la légende s'affichent d'emblée, sans chute (G4). L'attente de 3 s n'est
// jamais imposée : un geste la termine, et « Montrer maintenant » est un bouton (G3, M3).
//
// Points d'accroche pour `dev-interface` : les trois rappels de rejeu (Q-C de la version de test s'ouvre dans ces
// rappels, avant de relancer), `surEtape` pour la télémétrie `ecran` (`revelation.1`…), et le modèle, construit par
// `modeleRevelation` depuis la demande de révélation au moteur.

import { useEffect, useRef, useState } from "preact/hooks";
import { t } from "../../i18n/t";
import { useMouvementReduit } from "../../ux/mouvement";
import { STYLE_THEME } from "../../ux/style-theme";
import type { TextesJeu } from "../../ux/textes";
import { Axe, LegendeAxe } from "./Axe";
import { DUREES_REVELATION } from "./chronologie";
import type { ModeleErreur, ModeleParametre, ModeleRevelation } from "./modele";
import "./revelation.css";

/** Étapes, numérotées comme la télémétrie de la maquette 20 (`revelation.1`, `.2`, `.4`, `.5`). */
export type EtapeRevelation = "valeur" | "manque" | "crochet" | "cloture";

const NUMERO_ETAPE: Readonly<Record<EtapeRevelation, number>> = { valeur: 1, manque: 2, crochet: 4, cloture: 5 };

export interface ActionsRejeu {
  readonly surRejouerCeMonde: () => void;
  readonly surAutreMonde: () => void;
}

export interface ProprietesRevelation extends ActionsRejeu {
  readonly modele: ModeleRevelation;
  readonly textes: TextesJeu;
  /** Saute les temps restants (bouton « Passer », Échap) et termine la révélation. */
  readonly surPasser: () => void;
  /** Télémétrie : numéro de temps de la maquette 20 (1, 2, 4, 5). */
  readonly surEtape?: (numero: number, etape: EtapeRevelation) => void;
  /** Réglage « moins d'animations » du jeu, en plus de la préférence du système. */
  readonly moinsDAnimations?: boolean;
}

/** Bandeau de rejeu collant (maquette 20 repère 1 ; maquette 40 a). */
export function BandeauRejeu(props: ActionsRejeu & { readonly textes: TextesJeu; readonly surPasser: () => void }) {
  const [aideOuverte, setAideOuverte] = useState(false);
  return (
    <div class="rv-rejeu" role="region" aria-label={t("revelation.region_rejeu")}>
      <div class="rv-rejeu-ligne">
        <b class="rv-rejeu-titre">{t("revelation.titre")}</b>
        <span class="rv-espace" />
        <button type="button" class="ux-bouton principal" onClick={props.surRejouerCeMonde}>
          {t("revelation.rejouer_ce_monde")}
        </button>
        <button type="button" class="ux-bouton" onClick={props.surAutreMonde}>
          {t("revelation.autre_monde")}
        </button>
        <button type="button" class="ux-bouton rv-passer" onClick={props.surPasser}>
          <span class="rv-large">{t("revelation.passer")}</span>
          <span class="rv-etroit">{t("revelation.passer_court")}</span>
        </button>
      </div>
      <p class="rv-aide" id="rv-aide">
        {props.textes.fragment("textes.rejeu.aide.meme")}{" "}
        <span class={aideOuverte ? "rv-aide-suite ouverte" : "rv-aide-suite"} id="rv-aide-suite">
          {props.textes.fragment("textes.rejeu.aide.autre")}
        </span>{" "}
        <button
          type="button"
          class="ux-bouton lien rv-aide-bascule"
          aria-expanded={aideOuverte}
          aria-controls="rv-aide-suite"
          onClick={() => {
            setAideOuverte(!aideOuverte);
          }}
        >
          {aideOuverte ? t("revelation.aide_moins") : t("revelation.aide_plus")}
        </button>
      </p>
    </div>
  );
}

function Parametre(props: {
  readonly p: ModeleParametre;
  readonly tombee: boolean;
  readonly chute: boolean;
  readonly surMontrer: () => void;
}) {
  const { p, tombee } = props;
  return (
    <div class="rv-parametre" data-parametre={p.id} data-quart={p.quart}>
      <h3 class="rv-nom">{p.libelle}</h3>
      <p class="rv-petit rv-secondaire">{p.texteLegendePoints}</p>
      <Axe axe={p.axe} valeurVisible={tombee} chute={props.chute} />
      <LegendeAxe
        avis={p.axe.points.length > 0 ? t("revelation.temps1.legende.avis") : null}
        mediane={t("revelation.temps1.legende.mediane")}
        fourchette={p.axe.bas !== null ? t("revelation.temps1.legende.fourchette") : null}
        valeur={t("revelation.temps1.legende.valeur")}
      />
      <p class="rv-conseillers">{p.texteConseillers}</p>
      <div aria-live="polite">
        {tombee ? (
          <>
            <p class="rv-valeur-texte">
              <b>{p.texteValeur}</b>
            </p>
            <p class="rv-quart" data-bloc="quart">
              <b>{p.texteQuart}</b>
            </p>
          </>
        ) : (
          <p class="rv-attente">
            {t("revelation.temps1.attente")}{" "}
            <button type="button" class="ux-bouton lien" onClick={props.surMontrer}>
              {t("revelation.montrer")}
            </button>
          </p>
        )}
      </div>
      {p.avis.length > 0 && (
        <details class="rv-avis-liste">
          <summary>{t("revelation.temps1.avis", { n: p.avis.length })}</summary>
          <ol>
            {p.avis.map((a, i) => (
              <li key={String(i)}>{a}</li>
            ))}
          </ol>
        </details>
      )}
    </div>
  );
}

function LigneErreur({ e }: { readonly e: ModeleErreur }) {
  return (
    <tr>
      <td>{e.prevision}</td>
      <td class="n">{e.prevu}</td>
      <td class="n">{e.publie}</td>
      <td>{e.position ?? ""}</td>
    </tr>
  );
}

function TableErreurs({ lignes }: { readonly lignes: readonly ModeleErreur[] }) {
  return (
    <div class="rv-table">
      <table>
        <thead>
          <tr>
            <th scope="col">{t("revelation.temps2.colonne_prevision")}</th>
            <th scope="col" class="n">{t("revelation.temps2.colonne_prevu")}</th>
            <th scope="col" class="n">{t("revelation.temps2.colonne_publie")}</th>
            <th scope="col">{t("revelation.temps2.colonne_position")}</th>
          </tr>
        </thead>
        <tbody>
          {lignes.map((e, i) => (
            <LigneErreur key={String(i)} e={e} />
          ))}
        </tbody>
      </table>
    </div>
  );
}

/** Ordre des étapes : celles sans contenu sont sautées (pas de prévision manquée sans erreur, pas de clôture sans trait). */
function etapesDe(m: ModeleRevelation): EtapeRevelation[] {
  const etapes: EtapeRevelation[] = ["valeur"];
  if (m.manque !== null) etapes.push("manque");
  if (m.crochet !== null) etapes.push("crochet");
  if (m.cloture !== null) etapes.push("cloture");
  return etapes;
}

export function Revelation(props: ProprietesRevelation) {
  const { modele } = props;
  const reduit = useMouvementReduit(props.moinsDAnimations);
  const etapes = etapesDe(modele);
  const [nbEtapes, setNbEtapes] = useState(1);
  const [rangParametre, setRangParametre] = useState(0);
  // Indices des paramètres dont la valeur est tombée.
  const [tombees, setTombees] = useState<readonly number[]>(() => (reduit ? [0] : []));
  const derniereEtape = useRef<HTMLHeadingElement | null>(null);
  const p = modele.parametres[rangParametre];
  const tombee = tombees.includes(rangParametre) || reduit;

  const montrer = (): void => {
    setTombees((avant) => (avant.includes(rangParametre) ? avant : [...avant, rangParametre]));
  };

  // Attente avant la chute (3 s), annulée par un geste ; aucune attente en mouvement réduit.
  useEffect(() => {
    if (tombee) return;
    const minuterie = setTimeout(montrer, DUREES_REVELATION.attenteChute);
    const geste = (ev: KeyboardEvent): void => {
      if (ev.key === "Escape" || ev.key === "Tab" || ev.key === "Shift") return;
      montrer();
    };
    addEventListener("keydown", geste);
    return () => {
      clearTimeout(minuterie);
      removeEventListener("keydown", geste);
    };
  }, [tombee, rangParametre]);

  // Échap : « Passer à l'écran de fin » (maquette 20, repère 1).
  useEffect(() => {
    const echap = (ev: KeyboardEvent): void => {
      if (ev.key === "Escape") props.surPasser();
    };
    addEventListener("keydown", echap);
    return () => {
      removeEventListener("keydown", echap);
    };
  }, [props.surPasser]);

  const etapeCourante = etapes[nbEtapes - 1] ?? "valeur";
  useEffect(() => {
    props.surEtape?.(NUMERO_ETAPE[etapeCourante], etapeCourante);
    if (nbEtapes > 1) derniereEtape.current?.focus();
  }, [nbEtapes]);

  const visible = (e: EtapeRevelation): boolean => etapes.indexOf(e) > -1 && etapes.indexOf(e) < nbEtapes;
  const refSi = (e: EtapeRevelation) => (etapeCourante === e && nbEtapes > 1 ? derniereEtape : undefined);
  const toutVu = nbEtapes >= etapes.length;

  return (
    <div class="rv" style={STYLE_THEME} data-reduit={reduit ? "oui" : "non"} data-etape={etapeCourante}>
      <BandeauRejeu
        textes={props.textes}
        surRejouerCeMonde={props.surRejouerCeMonde}
        surAutreMonde={props.surAutreMonde}
        surPasser={props.surPasser}
      />

      <section class="rv-temps" aria-labelledby="rv-t1" data-temps="valeur" onClick={tombee ? undefined : montrer}>
        <h2 id="rv-t1">{t("revelation.temps1.titre")}</h2>
        {modele.ecart !== null && <p class="rv-petit">{modele.ecart}</p>}
        {p !== undefined && (
          <Parametre key={p.id} p={p} tombee={tombee} chute={!reduit} surMontrer={montrer} />
        )}
        {rangParametre + 1 < modele.parametres.length && tombee && (
          <p>
            <button
              type="button"
              class="ux-bouton"
              onClick={() => {
                setRangParametre(rangParametre + 1);
              }}
            >
              {t("revelation.temps1.suivant", { rang: rangParametre + 2, total: modele.parametres.length })}
            </button>
          </p>
        )}
        <p class="rv-petit rv-secondaire">{t("revelation.temps1.methode")}</p>
      </section>

      {visible("manque") && modele.manque !== null && (
        <section class="rv-temps" aria-labelledby="rv-t2" data-temps="manque">
          <h2 id="rv-t2" tabIndex={-1} ref={refSi("manque")}>
            {t("revelation.temps2.titre")}
          </h2>
          <TableErreurs lignes={[modele.manque]} />
          <p class="rv-petit">{t("revelation.temps2.lien")}</p>
          {modele.autres.length > 0 && (
            <details>
              <summary>{t("revelation.temps2.autres", { n: modele.autres.length })}</summary>
              <p class="rv-petit rv-secondaire">{t("revelation.temps2.autres_aide")}</p>
              <TableErreurs lignes={modele.autres} />
            </details>
          )}
        </section>
      )}

      {visible("crochet") && modele.crochet !== null && (
        <section class="rv-temps" aria-labelledby="rv-t4" data-temps="crochet">
          <p id="rv-t4" class={reduit ? "rv-crochet" : "rv-crochet rv-apparait"} tabIndex={-1} ref={refSi("crochet")}>
            {modele.crochet}
          </p>
        </section>
      )}

      {visible("cloture") && modele.cloture !== null && (
        <section class="rv-temps" aria-labelledby="rv-t5" data-temps="cloture">
          <p id="rv-t5" class="rv-replique" tabIndex={-1} ref={refSi("cloture")}>
            {modele.cloture}
          </p>
        </section>
      )}

      <p class="rv-suite">
        {toutVu ? (
          <button type="button" class="ux-bouton principal" onClick={props.surPasser}>
            {t("revelation.vers_fin")}
          </button>
        ) : (
          <button
            type="button"
            class="ux-bouton principal"
            onClick={() => {
              // Jamais bloquant (G3) : avant la chute, « Continuer » montre aussi la valeur.
              montrer();
              setNbEtapes(nbEtapes + 1);
            }}
          >
            {t("revelation.continuer")}
          </button>
        )}
      </p>
    </div>
  );
}
