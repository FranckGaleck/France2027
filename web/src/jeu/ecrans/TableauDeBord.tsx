// Tableau de bord du mois (maquettes 02 et 03 ; parcours B) : résumé en une ligne, pause automatique en bandeau non
// modal, « Ce qui est en jeu », l'année en 4 chiffres (BILAN_V1), indicateurs nationaux, agrégats du modèle. Chaque
// chiffre a son état et son « Pourquoi ? » ; un chiffre que le moteur ne rend pas encore a un emplacement marqué.

import { t } from "../../i18n/t";
import { points } from "../format";
import type { ChiffreAnnee, Tuile } from "../indicateurs";
import { chiffresAnnee, publieesCeMois, tuilesModele, tuilesNationales } from "../indicateurs";
import type { Jeu } from "../partie";
import { nomVariable } from "../pourquoi";
import { etendre } from "../vue-a-venir";
import { ActionDepot, BandeauCout, Prevision, ResultatDepot } from "./Atelier";
import { Bulle } from "./Bulle";
import { ValeurChiffre } from "./Chiffre";
import { BoutonPourquoi } from "./Pourquoi";
import { rendre, texteDate, texteIndice, texteTrimestre } from "./textes";

function CarteIndicateur({ jeu, tuile, attente }: { readonly jeu: Jeu; readonly tuile: Tuile; readonly attente: "tableau.attente" | "tableau.attente_modele" }) {
  return (
    <div class="tuile" data-indicateur={tuile.id} data-hors-bande={tuile.position !== null && tuile.position !== "dans"}>
      <div class="nom">{rendre(nomVariable(tuile.variable))}</div>
      {tuile.chiffre === null ? (
        <p class="emplacement" data-testid="emplacement">{t(attente)}</p>
      ) : (
        <ValeurChiffre chiffre={tuile.chiffre} />
      )}
      {tuile.position === null ? null : <span class="position">{t(`chiffre.position.${tuile.position}`)}</span>}
      <div class="pied">
        <BoutonPourquoi jeu={jeu} id={tuile.id} />
      </div>
    </div>
  );
}

function ChiffreDeLAnnee({ jeu, c }: { readonly jeu: Jeu; readonly c: ChiffreAnnee }) {
  const variation = c.depuisLancement?.variation ?? null;
  return (
    <div class="annee-chiffre" data-indicateur={c.id}>
      <div class="nom">{rendre(nomVariable(c.variable))}</div>
      {c.chiffre === null ? (
        <p class="emplacement" data-testid="emplacement">{t("tableau.attente")}</p>
      ) : (
        <ValeurChiffre chiffre={c.chiffre} compact />
      )}
      <span class="secondaire">
        {variation === null ? t("tableau.bilan.variation_attente") : t("tableau.bilan.variation", { v: points(variation) })}
      </span>
      <BoutonPourquoi jeu={jeu} id={c.id} />
    </div>
  );
}

/** Juin, premier mois : la ministre en deux lignes, puis le brouillon du texte de juillet (maquettes 02 et 34). */
function Ministre({ jeu }: { readonly jeu: Jeu }) {
  return (
    <section class="zone ministre" aria-labelledby="t-ministre" data-testid="ministre">
      <h2 id="t-ministre">{t("juin.ministre")}</h2>
      <p>{t("juin.dossier")}</p>
      <p class="attente">{t("juin.ministre_attente")}</p>
      <div class="actions">
        <button
          type="button"
          class="principal"
          onClick={() => {
            jeu.atelier?.choisirTexte("juillet");
            jeu.ecran.value = "atelier";
          }}
          data-testid="voir-textes"
        >
          {t("juin.voir_textes")}
        </button>
      </div>
    </section>
  );
}

/**
 * Juillet, session extraordinaire (maquette 21) : le brouillon de juin en tête, sa prévision refaite (celle de juin en
 * gris), son bandeau, puis quatre choix de même rang ; après le dépôt ou « Ne rien déposer », l'emplacement de E1.
 */
function SessionJuillet({ jeu }: { readonly jeu: Jeu }) {
  const atelier = jeu.atelier;
  if (atelier === null) return null;
  const brouillon = atelier.brouillons.value.get("juillet");
  const decide = jeu.rienDepose.value || atelier.depose.value !== null;
  const affiche = atelier.texte.value === "juillet" && brouillon !== undefined && brouillon.changements.size > 0;
  const ouvrirAtelier = () => {
    atelier.choisirTexte("juillet");
    jeu.ecran.value = "atelier";
  };
  return (
    <section class="zone session" aria-labelledby="t-session" data-testid="session-juillet">
      <h2 id="t-session">{t("juillet.titre")}</h2>
      {decide ? (
        <>
          {jeu.rienDepose.value ? <p>{t("juillet.rien_fait")}</p> : <ResultatDepot atelier={atelier} />}
          <p class="attente" data-testid="e1">{t("juillet.e1")}</p>
        </>
      ) : (
        <>
          {brouillon === undefined || brouillon.changements.size === 0 ? (
            <p>{t("juillet.sans_brouillon")}</p>
          ) : (
            <p>{t("tableau.enjeu.brouillon", { texte: t("atelier.texte.juillet"), n: brouillon.changements.size })}</p>
          )}
          {affiche ? (
            <>
              <Prevision atelier={atelier} />
              <BandeauCout jeu={jeu} atelier={atelier} bulle={false} />
            </>
          ) : null}
          <div class="actions">
            {affiche ? (
              <ActionDepot atelier={atelier} libelle="juillet.deposer" />
            ) : brouillon !== undefined && brouillon.changements.size > 0 ? (
              <button
                type="button"
                class="principal"
                onClick={() => {
                  atelier.choisirTexte("juillet");
                }}
                data-testid="reprendre-brouillon"
              >
                {t("tableau.enjeu.ouvrir")}
              </button>
            ) : null}
            <button type="button" onClick={ouvrirAtelier}>{t("juillet.modifier")}</button>
            <button type="button" onClick={ouvrirAtelier}>{t("juillet.autre")}</button>
            <button type="button" onClick={() => { jeu.neRienDeposer(); }} data-testid="ne-rien-deposer">
              {t("juillet.rien")}
            </button>
          </div>
          {affiche ? <ResultatDepot atelier={atelier} /> : null}
        </>
      )}
    </section>
  );
}

export function TableauDeBord({ jeu }: { readonly jeu: Jeu }) {
  const brute = jeu.vue.value;
  if (brute === null) return null;
  const vue = etendre(brute);
  const publiees = publieesCeMois(vue);
  const atelier = jeu.atelier;
  const prepares = atelier?.prepares.value ?? [];
  const pauses = jeu.pauses.value;
  const fin = jeu.finDeMois.value;
  const session = pauses.includes("session_extraordinaire");
  const bulle = jeu.premiereBulle([
    "tableau",
    ...(prepares.length > 0 ? (["brouillon"] as const) : []),
    ...(publiees.length > 0 ? (["publication"] as const) : []),
  ]);
  return (
    <div class="tableau" data-testid="tableau-de-bord">
      <h1 class="visuellement-cache">{t("tableau.titre")}</h1>
      {pauses.length === 0 ? null : (
        <section class="pause-auto" aria-label={t("pause_auto.region")} data-testid="pause-auto" tabIndex={-1}>
          {pauses.map((m) => (
            <p key={m}>
              {m === "session_extraordinaire"
                ? t("pause_auto.session_extraordinaire")
                : m === "etude_rendue"
                ? t("pause_auto.etude_rendue")
                : publiees[0] === undefined
                  ? t("pause_auto.publication_attente")
                  : t("pause_auto.publication", { trimestre: texteTrimestre(publiees[0].trimestre) })}
            </p>
          ))}
          <div class="actions">
            <button type="button" onClick={() => { jeu.fermerPause(); }}>
              {t("pause_auto.continuer")}
            </button>
          </div>
        </section>
      )}
      <p class="resume" data-testid="resume">
        {t("tableau.resume", {
          date: texteDate(vue.date),
          publications:
            publiees.length === 0 ? t("tableau.resume_sans_publication") : t("tableau.resume_publications", { n: publiees.length }),
          brouillons: prepares.length === 0 ? t("tableau.resume_sans_brouillon") : t("tableau.resume_brouillons", { n: prepares.length }),
        })}
      </p>
      {fin === null ? null : <p class="fin-de-mois">{t("barre.fin_de_mois", fin)}</p>}
      {session ? <SessionJuillet jeu={jeu} /> : null}
      {vue.mois === 0 ? <Ministre jeu={jeu} /> : null}
      {bulle === "tableau" ? <Bulle jeu={jeu} id="tableau" texte="bulle.tableau" /> : null}

      <section class="zone" aria-labelledby="t-enjeu" data-testid="en-jeu">
        <h2 id="t-enjeu">{t("tableau.enjeu.titre")}</h2>
        <ul>
          {prepares.map(({ id, b }) => (
            <li key={id}>
              {t("tableau.enjeu.brouillon", { texte: t(id === "juillet" ? "atelier.texte.juillet" : "atelier.texte.budget"), n: b.changements.size })}{" "}
              <button
                type="button"
                onClick={() => {
                  atelier?.choisirTexte(id);
                  jeu.ecran.value = "atelier";
                }}
              >
                {t("tableau.enjeu.ouvrir")}
              </button>
            </li>
          ))}
          {vue.parlement.textes.map((x) => (
            <li key={x.numero}>
              {t("tableau.enjeu.texte_depose", { numero: x.numero, indice: texteIndice(x.depose_a), n: x.lot.changements.length })}
            </li>
          ))}
          {vue.etudes.en_cours.map((e) => (
            <li key={`${e.question}-${String(e.rang)}`}>{t("tableau.enjeu.etude", { indice: texteIndice(e.mois_rendu) })}</li>
          ))}
          {prepares.length + vue.parlement.textes.length + vue.etudes.en_cours.length === 0 ? <li>{t("tableau.enjeu.vide")}</li> : null}
        </ul>
        {bulle === "brouillon" ? <Bulle jeu={jeu} id="brouillon" texte="bulle.brouillon" /> : null}
      </section>

      <section class="zone" aria-labelledby="t-annee" data-testid="annee-4-chiffres">
        <h2 id="t-annee">{t("tableau.bilan.titre")}</h2>
        <p class="secondaire">{t("tableau.bilan.aide")}</p>
        <div class="grille4">
          {chiffresAnnee(vue).map((c) => (
            <ChiffreDeLAnnee key={c.id} jeu={jeu} c={c} />
          ))}
        </div>
      </section>

      <section class="zone" aria-labelledby="t-ind">
        <h2 id="t-ind">{t("tableau.indicateurs.titre")}</h2>
        <p class="secondaire">{t("tableau.indicateurs.aide")}</p>
        {bulle === "publication" ? <Bulle jeu={jeu} id="publication" texte="bulle.publication" /> : null}
        <div class="grille3">
          {tuilesNationales(vue).map((tuile) => (
            <CarteIndicateur key={tuile.id} jeu={jeu} tuile={tuile} attente="tableau.attente" />
          ))}
        </div>
      </section>

      <section class="zone" aria-labelledby="t-modele">
        <h2 id="t-modele">{t("tableau.modele.titre")}</h2>
        <div class="grille3">
          {tuilesModele(vue).map((tuile) => (
            <CarteIndicateur key={tuile.id} jeu={jeu} tuile={tuile} attente="tableau.attente_modele" />
          ))}
        </div>
      </section>
    </div>
  );
}
