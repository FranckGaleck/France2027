// Mouvement réduit (G4 de retours-par-decision.md ; M4 de j1-moments.md) : `prefers-reduced-motion: reduce`, ou le
// réglage « moins d'animations » du jeu, passé par l'écran. Avec lui, l'état final s'affiche d'emblée.

import { useEffect, useState } from "preact/hooks";

const REQUETE = "(prefers-reduced-motion: reduce)";

/** Préférence du système, lue une fois (sans `matchMedia`, par exemple dans les tests : pas de réduction). */
export function mouvementReduitSysteme(): boolean {
  return typeof matchMedia === "function" && matchMedia(REQUETE).matches;
}

/** Préférence du système suivie dans le temps, ou forcée par le réglage du jeu. */
export function useMouvementReduit(reglage?: boolean): boolean {
  const [systeme, setSysteme] = useState(mouvementReduitSysteme);
  useEffect(() => {
    if (typeof matchMedia !== "function") return;
    const mq = matchMedia(REQUETE);
    const suivre = (): void => {
      setSysteme(mq.matches);
    };
    mq.addEventListener("change", suivre);
    return () => {
      mq.removeEventListener("change", suivre);
    };
  }, []);
  return reglage === true || systeme;
}
