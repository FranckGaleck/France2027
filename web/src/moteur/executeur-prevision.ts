// Exécuteur d'un Worker de prévision (ADR 0003-A4a, point 9) : tient le contexte diffusé par le Worker moteur et
// calcule un membre à la fois par la fonction pure `prevoirMembre` du module WASM. Aucun calcul en JavaScript : les
// octets du membre sont opaques et le résumé est produit par le moteur (`resumeMembre`).

import { ErreurMoteur } from "./erreurs";
import type { Gestionnaires } from "./execution";
import { analyser, ExecuteurContrat } from "./execution";
import type { ModulePrevision } from "./executeur";
import type { ContratPrevision, RequetePrevision } from "./messages";
import { estRequetePrevision } from "./messages";
import type { ResumeMembre } from "./types";

export class ExecuteurPrevision extends ExecuteurContrat<ContratPrevision> {
  private contexte: { readonly octets: Uint8Array; readonly empreinte: string } | null = null;

  constructor(private readonly module: ModulePrevision) {
    super();
  }

  protected estRequete(message: unknown): message is RequetePrevision {
    return estRequetePrevision(message);
  }

  protected oublierInstance(): void {
    this.contexte = null;
  }

  protected readonly gestionnaires: Gestionnaires<ContratPrevision> = {
    initialiser: () => ({ versionMoteur: this.module.versionMoteur() }),
    fournirContexte: (r) => {
      this.contexte = { octets: r.octets, empreinte: r.empreinte };
      return null;
    },
    prevoirMembre: (r) => {
      const ctx = this.contexte;
      if (ctx?.empreinte !== r.empreinteContexte) {
        throw new ErreurMoteur(
          "PREVISION_INCOHERENTE",
          `contexte ${r.empreinteContexte} absent du Worker de prévision (tenu : ${ctx?.empreinte ?? "aucun"})`,
        );
      }
      const octets = this.module.prevoirMembre(ctx.octets, r.m, JSON.stringify(r.lot), r.horizon);
      const resume = analyser<ResumeMembre>(this.module.resumeMembre(octets));
      return { octets, resume };
    },
    fermer: () => {
      this.contexte = null;
      return null;
    },
  };
}
