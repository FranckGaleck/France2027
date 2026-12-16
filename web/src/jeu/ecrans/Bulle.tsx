// Bulle de première rencontre (parcours B, à la place du carnet) : une seule fois par élément, jamais modale, coupée
// dans le menu. L'apparition animée relève de dev-ux ; ici, le contenu et le point d'accroche (`data-bulle`).

import type { CleInterface } from "../../i18n/t";
import { t } from "../../i18n/t";
import type { IdBulle, Jeu } from "../partie";
import { rendre } from "./textes";

export function Bulle({ jeu, id, texte }: { readonly jeu: Jeu; readonly id: IdBulle; readonly texte: CleInterface }) {
  if (!jeu.bulleAMontrer(id)) return null;
  return (
    <div class="bulle" role="note" data-bulle={id}>
      <p>{rendre({ cle: texte })}</p>
      <button
        type="button"
        onClick={() => {
          jeu.bulleVue(id);
        }}
      >
        {t("bulle.compris")}
      </button>
    </div>
  );
}
