// Atelier de loi (maquettes 06 à 11, parcours B) : choix du texte à préparer (de même rang, « Ne rien préparer »
// compris), leviers et étiquette discrète de chaque levier, réponse immédiate (règle avant et après, bornes, refus,
// effet mécanique étiqueté), prévision des conseillers avec son attente lisible (F7), bandeau de coût, « Préparer
// pour plus tard » et « Déposer », avec la raison écrite quand il est inactif. Tout vient du moteur.

import { t } from "../../i18n/t";
import type { Bornes, Refus } from "../../moteur/client";
import { libelleParametre } from "../../i18n/parametres";
import type { Atelier } from "../atelier";
import type { LevierAtelier } from "../leviers";
import { leviersAtelier, TEXTES } from "../leviers";
import { nombre, selonUnite } from "../format";
import type { Jeu } from "../partie";
import { chiffreSerie, lignesEffet, serieDegeneree, termesBandeau } from "../vues";
import { Bulle } from "./Bulle";
import { ValeurChiffre } from "./Chiffre";
import { BoutonPourquoi } from "./Pourquoi";
import { rendre, texteTrimestre } from "./textes";

/** Facteur d'affichage d'une unité du registre (une part s'écrit en pour cent). */
const facteur = (unite: string): number => (unite === "part" ? 100 : 1);

/** Décimales d'affichage déduites du pas de la loi. */
function decimales(quantum: number | null, unite: string): number {
  if (quantum === null) return 2;
  const q = quantum * facteur(unite);
  return q >= 1 ? 0 : Math.min(6, Math.ceil(-Math.log10(q) - 1e-9));
}

function texteValeur(v: number, unite: string, b: Bornes | undefined): string {
  if (unite === "part") return t("format.pourcent", { v: nombre(v * 100, decimales(b?.quantum ?? null, unite)) });
  return selonUnite(v, unite);
}

function LigneParametre({ atelier, id, bornes }: { readonly atelier: Atelier; readonly id: string; readonly bornes: Bornes | undefined }) {
  const unite = bornes?.unite ?? "part";
  const enVigueur = atelier.enVigueur(id);
  const valeur = atelier.valeur(id);
  const modifie = atelier.courant.value.changements.has(id);
  const k = facteur(unite);
  const pas = bornes?.quantum ?? null;
  const d = decimales(pas, unite);
  const desactive = atelier.suspendu.value;
  if (enVigueur === null || valeur === null) return null;
  return (
    <div class={modifie ? "parametre modifie" : "parametre"} data-parametre={id}>
      <label for={`p-${id}`}>{libelleParametre(id)}</label>
      <span class="secondaire">{t("atelier.valeur_actuelle", { valeur: texteValeur(enVigueur, unite, bornes) })}</span>
      <div class="saisie">
        <button
          type="button"
          disabled={desactive || pas === null}
          onClick={() => { atelier.modifier(id, valeur - (pas ?? 0)); }}
          aria-label={t("atelier.baisse")}
        >
          {"−"}
        </button>
        <input
          id={`p-${id}`}
          type="number"
          step={pas === null ? "any" : String(pas * k)}
          value={(valeur * k).toFixed(d)}
          disabled={desactive}
          onChange={(e) => {
            const v = Number(e.currentTarget.value.replace(",", "."));
            if (Number.isFinite(v)) atelier.modifier(id, v / k);
          }}
        />
        <span>{unite === "part" ? "%" : unite === "euros" ? "€" : ""}</span>
        <button
          type="button"
          disabled={desactive || pas === null}
          onClick={() => { atelier.modifier(id, valeur + (pas ?? 0)); }}
          aria-label={t("atelier.hausse")}
        >
          {"+"}
        </button>
        {modifie ? (
          <button type="button" class="lien" onClick={() => { atelier.retirer(id); }}>
            {t("atelier.annuler")}
          </button>
        ) : null}
      </div>
      {bornes === undefined ? null : (
        <span class="secondaire">
          {bornes.max >= Number.MAX_SAFE_INTEGER
            ? t("atelier.bornes_min", { min: texteValeur(bornes.min, unite, bornes) })
            : t("atelier.bornes", { min: texteValeur(bornes.min, unite, bornes), max: texteValeur(bornes.max, unite, bornes) })}
        </span>
      )}
    </div>
  );
}

function Levier({ atelier, levier }: { readonly atelier: Atelier; readonly levier: LevierAtelier }) {
  const r = atelier.reponse.value;
  const bornes = r?.version === atelier.version.value ? r.valeur.bornes : null;
  return (
    <fieldset class="levier" data-levier={levier.id}>
      <legend>
        {levier.id === "bareme_ir" ? t("atelier.levier.bareme_ir") : levier.id}{" "}
        <span class="etiquette-levier" data-testid="etiquette-levier">{t(`atelier.etiquette_levier.${levier.etiquette}`)}</span>
      </legend>
      {levier.biais === null ? null : <p class="biais">{t(`levier.biais.${levier.biais}`)}</p>}
      {levier.parametres.map((p) => (
        <LigneParametre key={p} atelier={atelier} id={p} bornes={bornes?.get(p) ?? atelier.dernieresBornes.get(p)} />
      ))}
    </fieldset>
  );
}

function TexteRefus({ refus }: { readonly refus: Refus }) {
  if (refus.motif === "HORS_BORNE" && refus.admissible !== null && refus.parametre !== null) {
    const unite = refus.unite ?? "";
    return (
      <>
        {t("atelier.refus.hors_borne", {
          parametre: libelleParametre(refus.parametre),
          min: selonUnite(refus.admissible.min, unite),
          max: selonUnite(refus.admissible.max, unite),
        })}
      </>
    );
  }
  if (refus.motif === "RESSOURCE_INSUFFISANTE" && refus.requis !== null && refus.disponible !== null) {
    return <>{t("atelier.refus.ressource", { requis: refus.requis, disponible: refus.disponible })}</>;
  }
  return <>{t("atelier.refus.generique", { motif: refus.motif })}</>;
}

function Prevision({ atelier }: { readonly atelier: Atelier }) {
  const p = atelier.prevision.value;
  const perimee = atelier.previsionPerimee.value;
  return (
    <section class="zone prevision" aria-labelledby="t-prevision" data-testid="prevision" data-etat={p.etat}>
      <h2 id="t-prevision">{t("atelier.prevision.titre")}</h2>
      <div role="status" aria-live="polite">
        {p.etat === "attente" ? (
          <p>
            {t("atelier.prevision.attente")}{" "}
            <button type="button" onClick={() => { atelier.prevoirMaintenant(); }}>
              {t("atelier.prevision.maintenant")}
            </button>
          </p>
        ) : null}
        {p.etat === "en_cours" ? (
          <div class="tirages">
            <p>{t("atelier.prevision.en_cours", { recus: p.recus, total: p.total })}</p>
            <ol class="points-tirages" aria-label={t("atelier.prevision.tirages")}>
              {Array.from({ length: p.total }, (_, i) => (
                <li key={i} class={i < p.recus ? "recu" : ""} />
              ))}
            </ol>
          </div>
        ) : null}
        {p.etat === "sans_ensemble" ? <p>{t("atelier.prevision.sans_ensemble")}</p> : null}
        {p.etat === "erreur" ? <p class="alerte">{t("atelier.prevision.erreur", { code: p.code })}</p> : null}
      </div>
      {p.etat === "faite" ? (
        <div>
          <p class="secondaire">{t("atelier.prevision.faite")}</p>
          <TableauPrevision prevision={p.prevision} />
        </div>
      ) : perimee !== null && p.etat !== "aucune" ? (
        <div class="perime">
          <p>{t("chiffre.etat.perime")}</p>
          <TableauPrevision prevision={perimee} />
        </div>
      ) : null}
    </section>
  );
}

function TableauPrevision({ prevision }: { readonly prevision: import("../../moteur/client").Prevision }) {
  return (
    <>
      {prevision.series.map((s) => (
        <div key={s.variable} class="serie">
          {serieDegeneree(s) && s.nature !== "mecanique_avant_comportements" ? <p>{t("atelier.prevision.degeneree")}</p> : null}
          <table>
            <tbody>
              {s.points.slice(0, 4).map((pt, i) => {
                const c = chiffreSerie(s, i);
                return (
                  <tr key={`${String(pt.trimestre.annee)}-${String(pt.trimestre.trimestre)}`}>
                    <th scope="row">
                      {t("atelier.prevision.serie", {
                        variable: s.variable === "recettes_ir_euros" ? t("indicateur.recettes_ir") : s.variable,
                        trimestre: texteTrimestre(pt.trimestre),
                      })}
                    </th>
                    <td>{c === null ? null : <ValeurChiffre chiffre={c} />}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      ))}
    </>
  );
}

export function AtelierEcran({ jeu }: { readonly jeu: Jeu }) {
  const atelier = jeu.atelier;
  const vue = jeu.vue.value;
  if (atelier === null || vue === null) return null;
  const texte = atelier.texte.value;
  const leviers = leviersAtelier(vue);
  const r = atelier.reponse.value;
  const actuelle = r?.version === atelier.version.value ? r.valeur : null;
  const refus = actuelle?.immediat.refus ?? null;
  const refusAffiche = refus !== null && refus.motif !== "LOT_VIDE" ? refus : null;
  const lignes = actuelle === null ? [] : lignesEffet(actuelle.immediat);
  const prix = atelier.prixComplet.value?.version === atelier.version.value ? atelier.prixComplet.value.valeur : (actuelle?.immediat.prix ?? null);
  const depot = atelier.depot.value;
  const vide = atelier.courant.value.changements.size === 0;
  return (
    <div class="atelier" data-testid="atelier">
      <h1>{t("atelier.titre")}</h1>
      <p class="resume">{t("atelier.resume")}</p>
      <section class="zone" aria-labelledby="t-textes">
        <h2 id="t-textes">{t("atelier.textes")}</h2>
        <div class="textes" role="radiogroup" aria-labelledby="t-textes">
          {TEXTES.map((x) => (
            <button
              type="button"
              key={x.id}
              role="radio"
              aria-checked={texte === x.id}
              data-texte={x.id}
              onClick={() => { atelier.choisirTexte(x.id); }}
            >
              {t(x.id === "juillet" ? "atelier.texte.juillet" : "atelier.texte.budget")}
            </button>
          ))}
          <button type="button" role="radio" aria-checked={texte === null} data-texte="rien" onClick={() => { atelier.choisirTexte(null); }}>
            {t("atelier.rien")}
          </button>
        </div>
        <p class="attente">{t("atelier.attente_textes")}</p>
      </section>

      {texte === null ? (
        <p class="resume">{t("atelier.rien_choisi")}</p>
      ) : (
        <div class="atelier-corps">
          <section class="zone leviers" aria-labelledby="t-leviers">
            <h2 id="t-leviers">{t("atelier.leviers")}</h2>
            {leviers.some((l) => l.provisoire) ? <p class="attente">{t("atelier.leviers_provisoires")}</p> : null}
            {leviers.map((l) => (
              <Levier key={l.id} atelier={atelier} levier={l} />
            ))}
          </section>

          <div class="atelier-effets">
            <section class="zone" aria-labelledby="t-effet" data-testid="effet">
              <h2 id="t-effet">
                {t("atelier.effet.titre")} <BoutonPourquoi jeu={jeu} id="atelier:effet_mecanique" />
              </h2>
              {refusAffiche === null ? null : (
                <p class="refus" role="alert" data-testid="refus">
                  <b>{t("atelier.refus.titre")}</b> <TexteRefus refus={refusAffiche} />
                </p>
              )}
              {vide || lignes.length === 0 ? (
                <p class="secondaire">{t("atelier.effet.vide")}</p>
              ) : (
                <dl class="effets">
                  {lignes.map((l) => (
                    <div key={l.libelle}>
                      <dt>{rendre({ cle: l.libelle })}</dt>
                      <dd>
                        <ValeurChiffre chiffre={l.chiffre} />
                      </dd>
                    </div>
                  ))}
                </dl>
              )}
            </section>

            {vide ? null : <Prevision atelier={atelier} />}

            {vide || prix === null ? null : (
              <section class="zone bandeau" aria-labelledby="t-bandeau" data-testid="bandeau" data-complet={prix.complet}>
                <h2 id="t-bandeau">
                  {t("atelier.bandeau.titre")} <BoutonPourquoi jeu={jeu} id="atelier:prix" />
                </h2>
                <dl>
                  {termesBandeau(prix, actuelle?.immediat ?? null).map((terme) => (
                    <div key={terme.libelle}>
                      <dt>{rendre({ cle: terme.libelle })}</dt>
                      <dd>
                        {terme.contenu.nature === "texte" ? (
                          rendre({ cle: terme.contenu.cle, args: terme.contenu.args })
                        ) : (
                          <ValeurChiffre chiffre={terme.contenu.chiffre} />
                        )}
                      </dd>
                    </div>
                  ))}
                </dl>
                {prix.complet && atelier.prevision.value.etat === "sans_ensemble" ? (
                  <p class="secondaire">{t("atelier.bandeau.complet_sans_ensemble")}</p>
                ) : null}
                <Bulle jeu={jeu} id="bandeau" texte="bulle.bandeau" />
              </section>
            )}

            <div class="actions-atelier">
              <button type="button" disabled={vide} onClick={() => { atelier.preparer(); }}>
                {t("atelier.preparer")}
              </button>
              <button
                type="button"
                class="principal"
                disabled={!depot.actif}
                aria-describedby="raison-depot"
                onClick={() => void atelier.deposer()}
                data-testid="deposer"
              >
                {t("atelier.deposer")}
              </button>
              <span id="raison-depot" class="raison" data-testid="raison-depot">
                {depot.raison === null ? "" : rendre({ cle: depot.raison })}
              </span>
            </div>
            {atelier.courant.value.prepare && !vide ? <p class="secondaire">{t("atelier.prepare")}</p> : null}
            {atelier.refusDepot.value === null ? null : (
              <p class="refus" role="alert">
                <TexteRefus refus={atelier.refusDepot.value} />
              </p>
            )}
            {atelier.depose.value === null ? null : (
              <p class="succes" role="status" data-testid="depose">
                {t("atelier.depose", { total: atelier.depose.value.capital_politique.total })}
              </p>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
