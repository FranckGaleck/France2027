// Sauvegarde de meilleur effort quand l'onglet passe en arrière-plan (ADR 0010, point 1.5 ; amende l'ADR 0007,
// point 2.3). Si des commandes ont été validées depuis la dernière sauvegarde automatique, l'hôte en demande une au
// passage à `visibilitychange = hidden`. Si le système tue l'onglet avant la fin de l'écriture, la perte reste bornée
// aux commandes du mois en cours (elles sont au journal du moteur, D10).
//
// Ce module ne lit ni n'écrit aucune donnée de jeu : il appelle la fonction de sauvegarde qu'on lui donne (les
// octets opaques de `SessionPartie.sauver()`, écrits par `Hote.stockage`, ADR 0007, point 2).

/** Ce que le gardien lit du document (injectable dans les tests). */
export interface DocumentVisibilite {
  readonly visibilityState: DocumentVisibilityState;
  addEventListener(type: "visibilitychange", ecouteur: () => void): void;
  removeEventListener(type: "visibilitychange", ecouteur: () => void): void;
}

export class SauvegardeArrierePlan {
  private aSauvegarder = false;
  private enCours: Promise<void> | null = null;
  private readonly ecouteur = (): void => {
    if (this.doc.visibilityState === "hidden") void this.sauvegarderSiBesoin();
  };

  constructor(
    private readonly doc: DocumentVisibilite,
    private readonly sauvegarder: () => Promise<void>,
  ) {
    doc.addEventListener("visibilitychange", this.ecouteur);
  }

  /** Une commande a été validée (texte déposé, étude lancée…) : il y a de quoi sauvegarder. */
  commandeValidee(): void {
    this.aSauvegarder = true;
  }

  /** La sauvegarde automatique mensuelle vient d'être écrite : plus rien en attente. */
  sauvegardeEcrite(): void {
    this.aSauvegarder = false;
  }

  /** Vrai si des commandes validées attendent une sauvegarde. */
  get enAttente(): boolean {
    return this.aSauvegarder;
  }

  /** Sauvegarde maintenant si des commandes attendent ; une seule écriture à la fois. */
  sauvegarderSiBesoin(): Promise<void> {
    if (this.enCours !== null) return this.enCours;
    if (!this.aSauvegarder) return Promise.resolve();
    this.aSauvegarder = false;
    this.enCours = this.sauvegarder()
      .catch(() => {
        // Meilleur effort : l'échec laisse les commandes en attente pour le prochain passage en arrière-plan.
        this.aSauvegarder = true;
      })
      .finally(() => {
        this.enCours = null;
      });
    return this.enCours;
  }

  arreter(): void {
    this.doc.removeEventListener("visibilitychange", this.ecouteur);
  }
}
