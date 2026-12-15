// Axe de la révélation : les avis des conseillers (cercles creux), leur fourchette (bande et butées), leur médiane
// (trait), les limites des quarts (pointillés) et la valeur du monde (triangle plein, pointe en bas). Le triangle se
// distingue des points par sa forme, sa taille et son remplissage : lisible en noir et blanc. Positions en % de la
// largeur (les formes gardent leur taille à toutes les largeurs). Dessin seul (`aria-hidden`) : tout ce qu'il montre
// est dit en texte à côté (Revelation.tsx).

import type { ModeleAxe } from "./modele";

const pc = (x: number): string => `${(x * 100).toFixed(2)}%`;

export interface ProprietesAxe {
  readonly axe: ModeleAxe;
  /** La valeur du monde est-elle tombée ? Avant, son emplacement est vide. */
  readonly valeurVisible: boolean;
  /** Chute animée (sinon le triangle est posé d'emblée). */
  readonly chute: boolean;
}

/** Triangle de la valeur du monde (SVG de taille fixe). */
export function Triangle(props: { readonly classe?: string }) {
  return (
    <svg class={`rv-triangle ${props.classe ?? ""}`} viewBox="0 0 20 18" aria-hidden="true" focusable="false">
      <polygon points="1,1 19,1 10,17" />
    </svg>
  );
}

export function Axe({ axe, valeurVisible, chute }: ProprietesAxe) {
  return (
    <div class="rv-axe" aria-hidden="true" data-points={String(axe.points.length)}>
      <span class="rv-axe-ligne" />
      {axe.bas !== null && axe.haut !== null && (
        <>
          <span class="rv-bande" style={{ left: pc(axe.bas), width: pc(axe.haut - axe.bas) }} />
          <span class="rv-butee" style={{ left: pc(axe.bas) }} />
          <span class="rv-butee" style={{ left: pc(axe.haut) }} />
        </>
      )}
      {axe.limites.map((x, i) => (
        <span key={`q${String(i)}`} class="rv-limite" style={{ left: pc(x) }} />
      ))}
      <span class="rv-mediane" style={{ left: pc(axe.mediane) }} />
      {axe.points.map((p, i) => (
        <span key={`p${String(i)}`} class={`rv-avis r${String(p.rangee)}`} style={{ left: pc(p.x) }} />
      ))}
      {valeurVisible && (
        <span class={chute ? "rv-valeur rv-chute" : "rv-valeur"} data-valeur="tombee" style={{ left: pc(axe.valeur) }}>
          <span class="rv-trace" />
          <Triangle />
        </span>
      )}
    </div>
  );
}

/** Légende des formes : dessins décoratifs, libellés en texte. */
export function LegendeAxe(props: {
  readonly avis: string | null;
  readonly mediane: string;
  readonly fourchette: string | null;
  readonly valeur: string;
}) {
  return (
    <ul class="rv-legende">
      {props.avis !== null && (
        <li>
          <span class="rv-avis legende" aria-hidden="true" />
          {props.avis}
        </li>
      )}
      <li>
        <span class="rv-mediane legende" aria-hidden="true" />
        {props.mediane}
      </li>
      {props.fourchette !== null && (
        <li>
          <span class="rv-bande legende" aria-hidden="true" />
          {props.fourchette}
        </li>
      )}
      <li>
        <Triangle classe="legende" />
        {props.valeur}
      </li>
    </ul>
  );
}
