// Outils partagés des tests du pont (Node, vitest) : module WASM réel, fixtures du moteur, erreurs attendues,
// ordre d'arrivée pseudo-aléatoire. Jamais importé par le code de l'interface.

import { existsSync, readFileSync } from "node:fs";
import { canalMemoire } from "./canal-memoire";
import { ClientMoteur } from "./client";
import { ErreurMoteur } from "./erreurs";
import type { ModuleMoteur } from "./executeur";
import { ExecuteurMoteur } from "./executeur";
import { ExecuteurPrevision } from "./executeur-prevision";
import { ClientPrevision, GroupePrevision } from "./groupe-prevision";
import type { DonneesBrutes } from "./types";

const urlWasm = new URL("./pkg/moteur_bg.wasm", import.meta.url);
const urlGlue = new URL("./pkg/moteur.js", import.meta.url);

/** Vrai si `make wasm` a produit le module. */
export const moteurConstruit = existsSync(urlWasm) && existsSync(urlGlue);

/**
 * Charge une instance du module WASM. Chaque `instance` distincte importe la colle sous une autre URL : c'est un
 * autre module ES, donc une autre instance WASM avec sa propre mémoire, comme un Worker de prévision réel.
 */
export async function chargerModule(instance = "moteur"): Promise<ModuleMoteur> {
  const pkg = (await import(/* @vite-ignore */ `${urlGlue.href}?instance=${instance}`)) as ModuleMoteur & {
    initSync: (o: { module: Uint8Array }) => unknown;
  };
  pkg.initSync({ module: new Uint8Array(readFileSync(urlWasm)) });
  return pkg;
}

const racine = (chemin: string): URL => new URL(`../../../${chemin}`, import.meta.url);
const lire = (chemin: string): Uint8Array => new Uint8Array(readFileSync(racine(chemin)));

/** Fixtures du moteur (`engine/tests/fixtures`). */
export const FIXTURES: DonneesBrutes = {
  menages: lire("engine/tests/fixtures/menages.json"),
  params: lire("engine/tests/fixtures/params.json"),
  territoires: lire("engine/tests/fixtures/territoires.json"),
};

/** Ensemble de repli des tests, comme `engine/crates/api/tests/commun/mod.rs` (JEU-001 en brouillon). */
export const CONSEILLERS: readonly (readonly [string, string, number])[] = [
  ["jeu.conseillers.nb_membres", "entier", 30],
  ["jeu.conseillers.quantile_bas", "part", 0.1],
  ["jeu.conseillers.quantile_haut", "part", 0.9],
];

interface ParamsJson {
  parametres: { id: string }[];
}

/** Ajoute à un `params.json` les paramètres de jeu absents (repli des tests seulement), triés par identifiant. */
export function avecParametresJeu(params: Uint8Array, extra: readonly (readonly [string, string, number])[]): Uint8Array {
  const v = JSON.parse(new TextDecoder().decode(params)) as ParamsJson;
  for (const [id, unite, valeur] of extra) {
    if (v.parametres.some((p) => p.id === id)) continue;
    v.parametres.push({
      id,
      libelle: "repli de test",
      unite,
      centrale: valeur,
      basse: valeur,
      haute: valeur,
      distribution: "fixe",
      domaine_validite: "tests",
      statut: "hypothese_de_jeu",
      nature: "jeu",
      sources: [],
      verifie_par: null,
      verifie_le: null,
      note: "repli de test",
      fichier: "tests",
    } as { id: string });
  }
  // Tri par octets de l'identifiant (ordre du moteur) : identifiants ASCII, la comparaison de chaînes suffit.
  v.parametres.sort((a, b) => (a.id < b.id ? -1 : a.id > b.id ? 1 : 0));
  return new TextEncoder().encode(JSON.stringify(v));
}

/** Fixtures avec un ensemble de 30 conseillers. */
export const FIXTURES_ENSEMBLE: DonneesBrutes = { ...FIXTURES, params: avecParametresJeu(FIXTURES.params, CONSEILLERS) };

/**
 * Paquet du jeu (`data/jeu`) s'il porte le calendrier exigé à la création. L'ensemble de repli des tests est ajouté
 * s'il manque (JEU-001 en brouillon : aucune valeur validée de `jeu.conseillers.*` au paquet).
 */
export function paquetDuJeu(): DonneesBrutes | null {
  const chemins = ["data/jeu/menages.json", "data/jeu/params.json", "data/jeu/territoires.json"];
  if (!chemins.every((c) => existsSync(racine(c)))) return null;
  const params = lire("data/jeu/params.json");
  const ids = new Set((JSON.parse(new TextDecoder().decode(params)) as ParamsJson).parametres.map((p) => p.id));
  const exiges = ["jeu.calendrier.depart_annee", "jeu.calendrier.depart_mois"];
  if (!exiges.every((id) => ids.has(id))) return null;
  return {
    menages: lire("data/jeu/menages.json"),
    params: avecParametresJeu(params, CONSEILLERS),
    territoires: lire("data/jeu/territoires.json"),
  };
}

/** Client du Worker moteur sur un canal en mémoire, sans réseau. */
export async function clientMoteur(module: ModuleMoteur, donnees: DonneesBrutes): Promise<ClientMoteur> {
  const client = new ClientMoteur(
    canalMemoire(new ExecuteurMoteur(module, () => Promise.reject(new Error("aucun réseau dans les tests")))),
    { baseDonnees: null },
  );
  await client.fournirDonnees(donnees);
  return client;
}

/** Générateur pseudo-aléatoire entier (MINSTD), pour permuter l'ordre d'arrivée sans aléa du navigateur. */
export function generateur(graine: number): () => number {
  let etat = graine % 2147483647 || 1;
  return () => {
    etat = (etat * 48271) % 2147483647;
    return etat;
  };
}

/**
 * Groupe de `k` Workers de prévision en mémoire, chacun avec son exécuteur et son module ; chaque réponse est
 * retardée d'un nombre pseudo-aléatoire de tours (0 à 3) pour mélanger l'ordre d'arrivée des membres.
 */
export function groupeEnMemoire(modules: readonly ModuleMoteur[], graineOrdre: number): GroupePrevision {
  const tirer = generateur(graineOrdre);
  return new GroupePrevision(
    modules.map(
      (module) => new ClientPrevision(canalMemoire(new ExecuteurPrevision(module), { retard: () => tirer() % 4 })),
    ),
  );
}

/** Erreur du moteur levée par une promesse (échec du test si elle réussit). */
export async function erreurDe(p: Promise<unknown>): Promise<ErreurMoteur> {
  try {
    await p;
  } catch (e) {
    if (e instanceof ErreurMoteur) return e;
    throw e;
  }
  throw new Error("aucune erreur levée");
}
