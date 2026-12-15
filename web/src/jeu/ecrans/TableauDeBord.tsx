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

export function TableauDeBord({ jeu }: { readonly jeu: Jeu }) {
  const brute = jeu.vue.value;
  if (brute === null) return null;
  const vue = etendre(brute);
  const publiees = publieesCeMois(vue);
  const atelier = jeu.atelier;
  const prepares = atelier?.prepares.value ?? [];
  const pauses = jeu.pauses.value;
  const fin = jeu.finDeMois.value;
  return (
    <div class="tableau" data-testid="tableau-de-bord">
      <h1 class="visuellement-cache">{t("tableau.titre")}</h1>
      {pauses.length === 0 ? null : (
        <section class="pause-auto" aria-label={t("pause_auto.region")} data-testid="pause-auto" tabIndex={-1}>
          {pauses.map((m) => (
            <p key={m}>
              {m === "etude_rendue"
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
      <Bulle jeu={jeu} id="tableau" texte="bulle.tableau" />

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
        {prepares.length > 0 ? <Bulle jeu={jeu} id="brouillon" texte="bulle.brouillon" /> : null}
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
        {publiees.length > 0 ? <Bulle jeu={jeu} id="publication" texte="bulle.publication" /> : null}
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
