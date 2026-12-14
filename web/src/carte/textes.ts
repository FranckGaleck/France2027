// Chaînes de la carte, en français, externalisées pour une traduction ultérieure (docs/spec/51).

export const TEXTES = {
  carteTitre: "Carte",
  canvasEtiquette: "Carte de l'Europe de l'Ouest : revenu après impôt sur le revenu par région",
  chargement: "Chargement de la carte…",
  erreurCarte: "La carte n'a pas pu être chargée.",
  calqueTitre: "Revenu après impôt sur le revenu, par foyer fiscal (sortie du modèle, J0)",
  calqueSousTitre:
    "Pas le revenu disponible au sens de l'Insee — impôt au barème, avant réductions et crédits ; revenus soumis au barème, hors PFU",
  precision:
    "Population synthétique de 5 000 foyers : un écart de moins d'environ 1 000 € entre deux régions n'est pas significatif.",
  biaisTitre: "Biais connus",
  biais: [
    "L'impôt retranché est celui du barème, avant réductions et crédits d'impôt : le revenu des foyers qui en bénéficient est minoré.",
    "Les revenus imposés au prélèvement forfaitaire unique, et cet impôt, sont hors du calcul : le revenu des foyers qui perçoivent surtout des revenus du capital est minoré.",
    "Les revenus exonérés (heures supplémentaires, prime de partage de la valeur, salaires d'impatriés, micro-entrepreneurs au versement libératoire) sont hors du calcul : le revenu des foyers concernés est minoré.",
    "Les revenus des micro-entrepreneurs au régime micro et des détenteurs de capital sont pris nets de leurs abattements propres : leur revenu affiché est minoré.",
  ],
  statistique: "Médiane par foyer fiscal",
  unite: "€/an",
  arrondi: "arrondi à 100 €",
  millesime: "millésime",
  millesimeInconnu: "millésime non communiqué",
  source: "Source : sortie du modèle, fiche",
  ficheNom: "FIS-001",
  // Fiche servie avec le build (vite.config.ts), chemin relatif à la page.
  ficheLien: "fiches/FIS-001.html",
  indisponible: "Données du modèle indisponibles",
  indisponibleDetail:
    "Le calque affiche uniquement des valeurs calculées par le modèle ; aucune valeur n'est inventée en leur absence.",
  raisonMoteurAbsent: "le moteur n'est pas encore branché à la carte",
  survolIndisponible: "Données du modèle indisponibles",
  foyers: "foyers synthétiques",
  medianeSansFoyer: "aucun foyer synthétique : médiane non définie",
  paysVoisin: "Pays voisin, hors du périmètre du calque",
  outreMerAgrege: "Outre-mer : valeur agrégée des cinq régions",
  legendeBas: "valeur la plus basse",
  legendeHaut: "valeur la plus haute",
  tableauTitre: "Valeurs par région",
  colRegion: "Région",
  colValeur: "Médiane (€/an)",
  colFoyers: "Foyers synthétiques",
  zoomAvant: "Zoom avant",
  zoomArriere: "Zoom arrière",
  vueEnsemble: "Vue d'ensemble",
  aideDeplacement: "Glisser pour déplacer, molette ou boutons pour zoomer ; flèches et + / − au clavier.",
} as const;
