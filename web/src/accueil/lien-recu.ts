// Lien reçu par l'accueil mobile : reconnaît un fragment de défi et compose l'adresse à partager (ADR 0010,
// points 1.9 et 3.2 à 3.5 ; DATA_CONTRACTS.md, section « Hôte »).
//
// Contrôle de grammaire seulement, provisoire : la lecture complète du lien (`lireLienDefi` : `N` du chemin,
// compatibilité des versions, bilan décodé) est la tâche J1-DIF-2, qui remplacera cette fonction. Règles déjà
// tenues ici :
// - une seule fonction lit le fragment, avec une grammaire exacte et une longueur bornée à 80 caractères ;
// - tout écart fait rejeter le lien en entier, et l'écran affiche alors un message fixe, jamais le contenu de l'URL ;
// - le code affiché est recomposé par notre code à partir des groupes reconnus ; le bilan annoncé n'est jamais lu
//   ni montré avant la fin de la partie (point 3.4) ;
// - un fragment accepté est gardé tel quel dans l'adresse partagée : l'ami se renvoie le même défi.

/** Codes de scénario de la liste fermée du build (`B28` ↔ `budget2028`). */
const SCENARIOS_CONNUS: readonly string[] = ["B28"];

const LONGUEUR_MAX_FRAGMENT = 80;
const CROCKFORD = "[0-9A-HJKMNP-TV-Z]";
const CODE = `([A-Z][A-Z0-9]{1,3})-([1-9][0-9]{0,5})-(${CROCKFORD}{4})-(${CROCKFORD}{4})`;
const FRAGMENT_DEFI = new RegExp(`^#/defi/${CODE}(?:/1${CROCKFORD}+)?$`);
const PREFIXE_DEFI = "#/defi/";

export type LienRecu =
  | { readonly nature: "aucun" }
  | { readonly nature: "defi"; readonly code: string; readonly fragment: string }
  | { readonly nature: "illisible" };

export function lireLienRecu(fragment: string): LienRecu {
  if (!fragment.startsWith(PREFIXE_DEFI)) return { nature: "aucun" };
  if (fragment.length > LONGUEUR_MAX_FRAGMENT) return { nature: "illisible" };
  const m = FRAGMENT_DEFI.exec(fragment);
  if (m === null) return { nature: "illisible" };
  const [, scenario, version, g1, g2] = m;
  if (scenario === undefined || version === undefined || g1 === undefined || g2 === undefined) {
    return { nature: "illisible" };
  }
  if (!SCENARIOS_CONNUS.includes(scenario)) return { nature: "illisible" };
  return { nature: "defi", code: [scenario, version, g1, g2].join("-"), fragment };
}

/** Adresse de la version (sans requête), plus le fragment d'un défi reconnu. Rien d'autre de l'URL n'est repris. */
export function adresseAPartager(emplacement: { readonly origin: string; readonly pathname: string }, lien: LienRecu): string {
  return `${emplacement.origin}${emplacement.pathname}${lien.nature === "defi" ? lien.fragment : ""}`;
}
