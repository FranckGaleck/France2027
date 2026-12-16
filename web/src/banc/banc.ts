// Banc de déterminisme multi-hôtes du J0 (qa, T16) : protocole de `tests/determinisme/banc_j0.json` joué à travers
// le client du moteur. Le même code tourne sous Node (vitest, WASM derrière un canal en mémoire) et dans chaque
// navigateur (Playwright, Worker réel) ; pytest et `cargo test` jouent le même protocole dans leur langage. Chaque
// hôte compare son `resultat` à la section `attendu` du fichier, au bit près.

import type { ClientMoteur } from "../moteur/client";
import { ErreurMoteur } from "../moteur/erreurs";
import type { AgregatNational, AgregatTerritoire, Commande, DonneesBrutes, EntreeJournal } from "../moteur/types";

/** Action du protocole : commande envoyée au mois `mois` ; `refus` = code d'erreur attendu (sinon acceptée). */
export interface ActionBanc {
  readonly mois: number;
  /** Forme JSON d'hôte ; volontairement mal formée pour le cas `COMMANDE_INVALIDE`. */
  readonly commande: Commande;
  readonly refus?: string;
}

/** Résultat d'un hôte, comparé à `attendu`. */
export interface ResultatBanc {
  readonly graine: string;
  readonly empreinte_donnees: string;
  /** Pour chaque action, dans l'ordre : « OK » ou le code de l'erreur typée. */
  readonly issues: string[];
  readonly journal: EntreeJournal[];
  /** Empreintes des mois 0 à `mois_final`. */
  readonly empreintes: string[];
  /** Empreinte du mois `mois_final + 1`, après application des commandes restées en attente. */
  readonly empreinte_suite: string;
  readonly agregat_national_final: AgregatNational;
  readonly agregats_territoires_final: AgregatTerritoire[];
  readonly empreintes_graine_autre: string[];
  readonly banc_libm: string;
  readonly refus_sauvegarde: Record<string, string>;
}

/** Forme du fichier `banc_j0.json` (champs lus ici). */
export interface Banc {
  readonly graine_saisie: string;
  readonly graine: string;
  readonly graine_autre: string;
  readonly mois_final: number;
  readonly mois_sauvegarde_intermediaire: number;
  readonly actions: readonly ActionBanc[];
  readonly refus_sauvegarde: Readonly<Record<string, string>>;
  readonly attendu: ResultatBanc;
}

/** Empreintes (mois 0 à `mois_final + 1`) obtenues après chaque reprise d'une sauvegarde. */
export type Reprises = Record<"charger_fin" | "rejouer_fin" | "charger_intermediaire" | "rejouer_intermediaire", string[]>;

const TAILLE_EMPREINTE = 32;
const TAILLE_EN_TETE = 10;

/** « OK » si la promesse aboutit, sinon le code de l'`ErreurMoteur` (toute autre erreur est relancée). */
async function issue(p: Promise<unknown>): Promise<string> {
  try {
    await p;
    return "OK";
  } catch (e) {
    if (e instanceof ErreurMoteur) return e.code;
    throw e;
  }
}

function actionsDu(banc: Banc, mois: number, accepteesSeulement: boolean): ActionBanc[] {
  return banc.actions.filter((a) => a.mois === mois && !(accepteesSeulement && a.refus !== undefined));
}

async function poursuivre(client: ClientMoteur, banc: Banc, depuis: number): Promise<string[]> {
  for (let k = depuis; k <= banc.mois_final; k++) {
    if (k > depuis) {
      for (const a of actionsDu(banc, k, true)) await client.appliquer(a.commande);
    }
    await client.avancerMois();
  }
  return client.empreintes();
}

async function transformer(octets: Uint8Array, flux: CompressionStream | DecompressionStream): Promise<Uint8Array> {
  const sortie = new Blob([octets.slice()]).stream().pipeThrough(flux);
  return new Uint8Array(await new Response(sortie).arrayBuffer());
}

/**
 * Sauvegarde dont l'empreinte du mois `mois` est altérée : le corps postcard finit par `empreintes: Vec<[u8; 32]>`
 * (ADR 0003, D9). L'enveloppe zlib est recompressée (« deflate » des flux de compression = zlib, RFC 1950).
 */
export async function historiqueAltere(sauvegarde: Uint8Array, mois: number, moisFinal: number): Promise<Uint8Array> {
  const corps = await transformer(sauvegarde.subarray(TAILLE_EN_TETE), new DecompressionStream("deflate"));
  const i = corps.length - (moisFinal + 1 - mois) * TAILLE_EMPREINTE;
  corps[i] = (corps[i] ?? 0) ^ 0x01;
  const compresse = await transformer(corps, new CompressionStream("deflate"));
  const sortie = new Uint8Array(TAILLE_EN_TETE + compresse.length);
  sortie.set(sauvegarde.subarray(0, TAILLE_EN_TETE));
  sortie.set(compresse, TAILLE_EN_TETE);
  return sortie;
}

/**
 * Joue le protocole du banc. `donnees` : paquet de jeu (`data/jeu`) ; `autres` : un autre paquet (fixtures du
 * moteur), pour le refus `PAQUET_DIFFERENT`. Le client finit avec `donnees` fournies.
 */
export async function jouerBanc(
  client: ClientMoteur,
  banc: Banc,
  donnees: DonneesBrutes,
  autres: DonneesBrutes,
): Promise<{ resultat: ResultatBanc; reprises: Reprises }> {
  const moisFinal = banc.mois_final;
  const moisInter = banc.mois_sauvegarde_intermediaire;
  await client.fournirDonnees(donnees);

  await client.creerPartie(banc.graine_saisie);
  const issues: string[] = [];
  let sauvegardeInter: Uint8Array = new Uint8Array();
  for (let k = 0; k <= moisFinal; k++) {
    for (const a of actionsDu(banc, k, false)) issues.push(await issue(client.appliquer(a.commande)));
    if (k === moisInter) sauvegardeInter = await client.sauver();
    if (k < moisFinal) await client.avancerMois();
  }
  const info = await client.infoPartie();
  const empreintes = await client.empreintes();
  const journal = await client.journal();
  const national = await client.agregatNational();
  const territoires = await client.agregatsTerritoires();
  const sauvegardeFin = await client.sauver();
  const empreinteSuite = await client.avancerMois();

  await client.creerPartie(banc.graine_autre);
  for (let k = 0; k < moisFinal; k++) {
    for (const a of actionsDu(banc, k, true)) await client.appliquer(a.commande);
    await client.avancerMois();
  }
  const empreintesAutre = await client.empreintes();

  await client.charger(sauvegardeFin);
  const chargerFin = await poursuivre(client, banc, moisFinal);
  await client.rejouer(sauvegardeFin);
  const rejouerFin = await poursuivre(client, banc, moisFinal);
  await client.charger(sauvegardeInter);
  const chargerInter = await poursuivre(client, banc, moisInter);
  await client.rejouer(sauvegardeInter);
  const rejouerInter = await poursuivre(client, banc, moisInter);

  // Version de format inconnue : la suivante de la version courante (`VERSION_FORMAT + 1`), lue dans l'en-tête de la
  // sauvegarde qui vient d'être écrite (u16 petit-boutiste aux octets 8 et 9), comme les hôtes Rust et Python.
  const versionInconnue = sauvegardeFin.slice();
  const enTete = new DataView(versionInconnue.buffer, versionInconnue.byteOffset, versionInconnue.byteLength);
  enTete.setUint16(8, enTete.getUint16(8, true) + 1, true);
  const magique = sauvegardeFin.slice();
  magique[0] = "X".charCodeAt(0);
  const tronquee = sauvegardeFin.slice(0, sauvegardeFin.length >> 1);
  const alteree = await historiqueAltere(sauvegardeFin, moisInter, moisFinal);
  const refus: Record<string, string> = {};
  refus["graine_invalide"] = await issue(client.creerPartie("0000-000U"));
  await client.fournirDonnees(autres);
  refus["paquet_different_charger"] = await issue(client.charger(sauvegardeFin));
  refus["paquet_different_rejouer"] = await issue(client.rejouer(sauvegardeFin));
  await client.fournirDonnees(donnees);
  refus["version_incompatible"] = await issue(client.charger(versionInconnue));
  refus["magique_alteree"] = await issue(client.charger(magique));
  refus["sauvegarde_tronquee"] = await issue(client.charger(tronquee));
  refus["historique_altere_rejouer"] = await issue(client.rejouer(alteree));

  return {
    resultat: {
      graine: info.graine,
      empreinte_donnees: info.empreinteDonnees,
      issues,
      journal,
      empreintes,
      empreinte_suite: empreinteSuite,
      agregat_national_final: national,
      agregats_territoires_final: territoires,
      empreintes_graine_autre: empreintesAutre,
      banc_libm: (await client.bancLibm()).empreinte,
      refus_sauvegarde: refus,
    },
    reprises: {
      charger_fin: chargerFin,
      rejouer_fin: rejouerFin,
      charger_intermediaire: chargerInter,
      rejouer_intermediaire: rejouerInter,
    },
  };
}
