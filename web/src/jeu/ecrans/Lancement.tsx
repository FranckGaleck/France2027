// Lancement en deux écrans (parcours B) : « Votre famille », puis « Votre cap ». La partie est déjà créée (ADR
// 0003-A7, point 7) : les prévisions se préparent pendant ces écrans. Le moteur du J0 n'a pas encore de commande de
// lancement : le choix de famille n'est pas transmis, et les objectifs sont un emplacement marqué.

import { t } from "../../i18n/t";
import type { Jeu } from "../partie";
import { FAMILLES } from "../partis";
import { texteDate } from "./textes";

export function Lancement({ jeu }: { readonly jeu: Jeu }) {
  const vue = jeu.vue.value;
  if (jeu.etape.value === "famille") {
    const choisie = jeu.famille.value;
    return (
      <main class="lancement" aria-labelledby="lancement-titre">
        <h1 id="lancement-titre">{t("lancement.famille.titre")}</h1>
        <p class="resume">{t("lancement.famille.resume")}</p>
        <div class="familles" role="radiogroup" aria-labelledby="lancement-titre">
          {FAMILLES.map((f) => (
            <button
              type="button"
              key={f.id}
              role="radio"
              aria-checked={choisie === f.id}
              class="famille"
              data-famille={f.id}
              onClick={() => {
                jeu.choisirFamille(f.id);
              }}
            >
              <b>{f.famille}</b>
              <span>{t("lancement.famille.sigle", { nom: f.nom, sigle: f.sigle })}</span>
            </button>
          ))}
        </div>
        <p class="attente">{t("lancement.famille.attente")}</p>
        <div class="actions">
          <button type="button" class="principal" disabled={choisie === null} onClick={() => { jeu.allerAuCap(); }}>
            {t("lancement.famille.continuer")}
          </button>
          {choisie === null ? <span class="raison">{t("lancement.famille.manque")}</span> : null}
        </div>
      </main>
    );
  }
  return (
    <main class="lancement" aria-labelledby="cap-titre">
      <h1 id="cap-titre">{t("lancement.cap.titre")}</h1>
      <p class="resume">{t("lancement.cap.resume")}</p>
      <p class="attente">{t("lancement.cap.attente")}</p>
      <details class="options">
        <summary>{t("lancement.cap.options")}</summary>
        <label>
          {t("lancement.cap.graine")}
          <input
            type="text"
            value={jeu.graine.value}
            spellcheck={false}
            aria-describedby="graine-aide"
            onInput={(e) => {
              jeu.graine.value = e.currentTarget.value;
              jeu.graineInvalide.value = false;
            }}
          />
        </label>
        <p id="graine-aide" class="secondaire">{t("lancement.cap.graine_aide")}</p>
        <label class="case">
          <input
            type="checkbox"
            checked={jeu.guide.value}
            onChange={(e) => {
              jeu.guide.value = e.currentTarget.checked;
            }}
          />
          {t("lancement.cap.guide")}
        </label>
      </details>
      {jeu.graineInvalide.value ? <p role="alert" class="alerte">{t("lancement.cap.graine_invalide")}</p> : null}
      <div class="actions">
        <button type="button" onClick={() => { jeu.etape.value = "famille"; }}>
          {t("lancement.cap.retour")}
        </button>
        <button
          type="button"
          class="principal"
          disabled={vue === null || jeu.chargement.value}
          onClick={() => void jeu.commencer()}
          data-testid="commencer"
        >
          {t("lancement.cap.commencer", { date: vue === null ? "" : texteDate(vue.date) })}
        </button>
      </div>
    </main>
  );
}
