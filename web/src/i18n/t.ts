// `t()` : texte d'interface par clé de traduction (ADR 0008). Socle provisoire de la tâche J1-DIF-1 : langue `fr`
// seulement, messages à emplacements simples `{nom}`. Les pluriels, les choix, les formes des entités, les formats
// typés et le changement de langue arrivent avec la tâche J1-I18N-2, qui remplace ce module sans changer les appels.

import brut from "../../../content/i18n/fr/interface.yaml?raw";
import { lireCatalogue } from "./catalogue";
import type { ArgsCles, Cle } from "./cles.gen";

/** Clés du catalogue d'interface (les libellés des paramètres vivent dans `parametres.yaml`). */
export type CleInterface = Exclude<Cle, `parametres.${string}`>;

type Arguments<C extends CleInterface> = ArgsCles[C] extends Record<string, never> ? [] : [args: ArgsCles[C]];

const CATALOGUE = lireCatalogue(brut);

/** Remplace les emplacements `{nom}` ; refuse toute autre syntaxe (réservée à J1-I18N-2). */
export function formater(message: string, args: Readonly<Record<string, string | number>> = {}): string {
  return message.replace(/\{([^{}]*)\}|[{}<]/g, (tout, nom: string | undefined) => {
    if (nom === undefined || !/^[a-z][a-z0-9_]*$/.test(nom)) {
      throw new Error(`message hors du socle provisoire de t() : « ${tout} »`);
    }
    const v = args[nom];
    if (v === undefined) throw new Error(`argument manquant : ${nom}`);
    return String(v);
  });
}

export function t<C extends CleInterface>(cle: C, ...args: Arguments<C>): string {
  const message = CATALOGUE.get(cle);
  if (message === undefined || message === null) throw new Error(`clé de traduction absente : ${cle}`);
  return formater(message, args[0]);
}
