// Interface `Hote` (ADR 0007, point 1 ; membres de l'ADR 0010, point 4.1).
//
// Tout ce qui dépend de la plateforme passe par cette interface. Le reste de l'interface ne connaît que `Hote` et
// l'obtient une fois, au démarrage (`creerHote()`). `Hote` ne parle jamais au moteur et ne lit aucune donnée de jeu.
//
// Ce fichier porte les membres `profil`, `partage` et `horloge` (tâche J1-DIF-1). Les autres membres de l'ADR 0007
// (`nature`, `version`, `stockage`, `reglages`, `telemetrie`, `liens`, `pleinEcran`, `fichiers`) viennent avec la
// tâche J1-HOTE-1, sans changer ceux-ci.

/**
 * Profil d'affichage, fixé une fois au démarrage (ADR 0010, point 1.1). Il règle la mise en page, le nombre de
 * Workers de prévision et l'ordre des calculs d'arrière-plan, **jamais un résultat**.
 */
export type Profil = "large" | "mobile";

/** Semaine ISO 8601 de la date UTC, `AAAA-Wss` (par exemple `2027-W19`). */
export type SemaineIso = `${number}-W${number}`;

/** Seul accès à la date pour un usage de jeu (ADR 0010, point 4.2). Jamais lu dans `web/src/moteur/`. */
export interface Horloge {
  semaineIsoUtc(): SemaineIso;
}

/** Capacités de partage détectées ; un bouton dont la capacité manque n'est pas affiché (ADR 0010, point 2.5). */
export interface CapacitesPartage {
  readonly copierImage: boolean;
  readonly copierTexte: boolean;
  readonly partagerFichiers: boolean;
  readonly partagerLien: boolean;
}

export type ResultatCopie = "fait" | "refuse" | "indisponible";
export type ResultatPartage = "fait" | "annule" | "indisponible";

export interface ContenuPartage {
  readonly fichiers?: File[];
  readonly titre?: string;
  readonly texte?: string;
  readonly url?: string;
}

/**
 * Partage natif et presse-papiers. Rien n'est envoyé par le jeu : la feuille de partage appartient au système, et le
 * jeu ne voit pas l'application choisie. Aucune adresse n'est demandée ni collectée (ADR 0006, points 28 à 31).
 */
export interface Partage {
  capacites(): CapacitesPartage;
  /** Appelé dans le geste du joueur (Safari), avec la promesse du PNG. */
  copierImage(png: Promise<Blob>): Promise<ResultatCopie>;
  copierTexte(texte: string): Promise<ResultatCopie>;
  /** Appelé dans le geste du joueur. */
  partager(contenu: ContenuPartage): Promise<ResultatPartage>;
}

export interface Hote {
  readonly profil: Profil;
  readonly partage: Partage;
  readonly horloge: Horloge;
}
