// « Une » de journal (docs/ux/j1-moments.md §5 ; maquette 33 ; fragments `textes.presse_une.*`, journaux de
// `content/presse/journaux.yaml`, J1-N11). Fonctions pures de `VueJoueur.faits` et des fragments.
//
// - Déclencheur : faits de priorité ≥ 70 (types `presse.une.*`), une « une » par mois au plus (le fait de plus haute
//   priorité du mois, puis l'ordre de la table), avec l'absorption de la carte de fin.
// - Journal, sans hasard (commentaire de `content/textes/presse_une.yaml`) : rang de la « une » parmi celles de la
//   partie, modulo l'ordre de `journaux.yaml`. Ce fichier range les journaux en alternance de blocs (G, D, C) : deux
//   « unes » consécutives viennent de blocs différents. NB : j1-moments.md §5.6, point 4, ajoutait la graine au rang ;
//   le commentaire du fichier de contenu, plus récent, ne l'ajoute pas. On suit le contenu (écart signalé au manager).
// - Variante (`a`, `b`…) : règle de la carte de fin, `(graine numérique + nombre de commandes) mod nombre de
//   variantes écrites pour ce journal et ce type`.
// Le titre ne dépend ni de la famille ni du camp du joueur : seuls le fait et le journal le choisissent.

import brutJournaux from "../../../content/presse/journaux.yaml?raw";
import { t } from "../i18n/t";
import { type Calendrier, capitale, ecrireMoisAnnee, indiceVariante, nomDuMois, moisDuJeu } from "../ux/format";
import type { TextesJeu } from "../ux/textes";
import { type FaitCarte, faitsTypes, parPriorite, type TypeFaitCarte } from "../fin/carte/faits";
import type { FragmentsFinCarte } from "../fin/carte/modele";
import { type FaitPublic, valeurDuFait } from "../fin/types-attendus";

/** Types de fait qui ont une « une » (`presse.une.<type>`), priorité ≥ 70. */
export const TYPES_UNE: readonly TypeFaitCarte[] = [
  "defaite_k1",
  "censure_adoptee",
  "loi_speciale",
  "ministre_demission",
  "crise_k1",
  "mobilisation",
  "budget_non_depose",
  "mise_en_cause",
  "budget_49_3",
];

export interface Journal {
  readonly id: string;
  readonly entite: string;
}

/** Journaux dans l'ordre de rotation du fichier de contenu. */
export function lireJournaux(texte: string = brutJournaux): readonly Journal[] {
  const sortie: Journal[] = [];
  for (const m of texte.matchAll(/^ {2}- \{id: ([a-z0-9_]+), entite: ([a-z0-9_]+)/gm)) {
    if (m[1] !== undefined && m[2] !== undefined) sortie.push({ id: m[1], entite: m[2] });
  }
  return sortie;
}

/** Une « une » de la partie : le fait retenu pour son mois. */
export interface UneDuMois {
  readonly fait: FaitCarte;
  readonly mois: number;
  /** Rang parmi les « unes » de la partie (0 pour la première). */
  readonly rang: number;
}

/** Les « unes » de la partie, une par mois au plus, dans l'ordre des mois. */
export function unesDeLaPartie(faits: readonly FaitPublic[]): UneDuMois[] {
  const parMois = new Map<number, FaitPublic[]>();
  for (const f of faits) parMois.set(f.mois, [...(parMois.get(f.mois) ?? []), f]);
  const mois = [...parMois.keys()].sort((a, b) => a - b);
  const unes: UneDuMois[] = [];
  for (const m of mois) {
    const candidats = faitsTypes(parMois.get(m) ?? [])
      .filter((f) => TYPES_UNE.includes(f.type))
      .sort(parPriorite);
    const premier = candidats[0];
    if (premier !== undefined) unes.push({ fait: premier, mois: m, rang: unes.length });
  }
  return unes;
}

/** Les « unes » nouvelles entre deux vues (faits devenus publics pendant l'avance du mois). */
export function unesNouvelles(avant: readonly FaitPublic[], apres: readonly FaitPublic[]): UneDuMois[] {
  const deja = new Set(unesDeLaPartie(avant).map((u) => u.mois));
  return unesDeLaPartie(apres).filter((u) => !deja.has(u.mois));
}

export interface EntreeUne {
  readonly faits: readonly FaitPublic[];
  readonly graine: string;
  readonly commandes: number;
  readonly calendrier: Calendrier;
  readonly textes: TextesJeu;
  /** Libellés neutres de la carte de fin (encart « Le fait » et brèves). */
  readonly fragmentsCarte: FragmentsFinCarte;
  readonly journaux?: readonly Journal[];
}

export interface ModeleUne {
  readonly type: TypeFaitCarte;
  readonly journal: string;
  readonly devise: string;
  readonly date: string;
  readonly edition: string;
  readonly titre: string;
  readonly titreCourt: string;
  readonly chapo: string;
  /** « Novembre · Mobilisation contre la mesure » ; `null` sans libellé de la carte. */
  readonly fait: string | null;
  readonly breves: readonly { readonly long: string; readonly court: string }[];
  readonly mention: string;
  /** Résumé en texte réel, description accessible de la scène. */
  readonly resume: string;
}

function argsDuFait(f: FaitCarte, e: EntreeUne): Record<string, string | number> {
  const args: Record<string, string | number> = { mois: ecrireMoisAnnee(f.fait.mois, e.calendrier) };
  const personnage = valeurDuFait(f.fait, "personnage");
  if (typeof personnage === "string") {
    args["personnage"] = e.textes.entite(personnage);
    args["personnage_genre"] = e.textes.genre(personnage);
  }
  const duree = valeurDuFait(f.fait, "duree");
  if (typeof duree === "number") args["duree"] = duree;
  const forme = valeurDuFait(f.fait, "forme");
  args["forme"] = typeof forme === "string" ? forme : "other";
  return args;
}

function ligneFait(f: FaitCarte, e: EntreeUne): { long: string; court: string } | null {
  const lib = e.fragmentsCarte.evenement(f);
  if (lib === null) return null;
  const mois = capitale(nomDuMois(moisDuJeu(f.fait.mois, e.calendrier).mois));
  return { long: `${mois} · ${lib.long}`, court: `${mois} · ${lib.court}` };
}

const LETTRES = ["a", "b", "c", "d"] as const;

/**
 * Modèle de la « une » d'un mois. Même entrée, même modèle. `null` si un fragment demande une valeur que le fait ne
 * porte pas (par exemple `personnage` pour la mise en cause, que `carte.choix` ne donne pas encore) : la « une » est
 * alors sautée plutôt que remplie d'une valeur inventée.
 */
export function modeleUne(une: UneDuMois, e: EntreeUne): ModeleUne | null {
  try {
    return construireUne(une, e);
  } catch {
    return null;
  }
}

function construireUne(une: UneDuMois, e: EntreeUne): ModeleUne {
  const journaux = e.journaux ?? lireJournaux();
  const journal = journaux[une.rang % journaux.length];
  if (journal === undefined) throw new Error("aucun journal");
  const base = `textes.presse_une.${une.fait.type}.${journal.id}`;
  const variantes = LETTRES.filter((l) => e.textes.existe(`${base}.${l}.titre`));
  if (variantes.length === 0) throw new Error(`aucune variante pour ${base}`);
  const lettre = variantes[indiceVariante(e.graine, e.commandes, variantes.length)] ?? "a";
  const args = argsDuFait(une.fait, e);
  const nom = e.textes.entite(journal.entite);
  const titre = e.textes.fragment(`${base}.${lettre}.titre`, args);
  const date = capitale(ecrireMoisAnnee(une.mois, e.calendrier));
  const precedentes = unesDeLaPartie(e.faits)
    .filter((u) => u.mois < une.mois)
    .reverse()
    .slice(0, 2);
  const breves = precedentes
    .map((u) => ligneFait(u.fait, e)).filter((x): x is { long: string; court: string } => x !== null);
  return {
    type: une.fait.type,
    journal: nom,
    devise: e.textes.fragment(`textes.presse_une.journal.${journal.id}.devise`),
    date,
    edition: t("moment.une.edition"),
    titre,
    titreCourt: e.textes.fragment(`${base}.${lettre}.court`, args),
    chapo: e.textes.fragment(`${base}.${lettre}.chapo`, args),
    fait: ligneFait(une.fait, e)?.long ?? null,
    breves,
    mention: t("moment.mention.une", { jeu: t("jeu.nom") }),
    resume: t("spectacle.une.resume", { journal: nom, date, titre }),
  };
}
