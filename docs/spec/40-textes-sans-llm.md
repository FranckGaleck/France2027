## Textes et narration sans LLM

Le jeu n'embarque aucun LLM. Les textes (avis des centres d'études, discours, réactions des syndicats et du patronat, presse, événements, explications) sont écrits à l'avance et assemblés par règles à partir des résultats du moteur. L'IA sert à écrire ces textes pendant le développement, dans l'abonnement Claude Max, pas pendant la partie : le coût est payé une fois, pas à chaque joueur.

### Pourquoi le retrait est le bon choix, mais pas pour une raison de coût

- **Le coût par API n'était pas bloquant** : environ 0,20 $ par partie de 5 ans avec un petit modèle hébergé, d'après le chiffrage de la version précédente. C'est peu, mais il faut un serveur, une clé et une connexion.
- **Le modèle local, lui, coûtait vraiment** : 2 à 5 Go à télécharger et une carte graphique, pour une prose moyenne. Tu as raison sur ce point.
- **Les vraies raisons** : jeu entièrement hors ligne qui tourne sur n'importe quelle machine, aucun texte généré qu'il faudrait surveiller (important vu ta situation), un jalon entier économisé, et des textes relus un par un par l'agent neutralité.
- **Ce qu'on perd** : la saisie d'une loi en langage naturel. L'atelier à leviers la remplace et suffit pour jouer.

### Comment les textes restent vivants sans LLM

1. **Fragments à trous** : chaque texte est une suite de fragments avec des emplacements que le moteur remplit (`{pib_an1}`, `{segment_le_plus_perdant}`). Aucun chiffre n'est écrit à la main.
2. **Sélection par contexte** : chaque fragment a des conditions (sens et ampleur d'un effet, canal dominant, école du locuteur, popularité) et un poids ; le générateur tire les fragments compatibles avec la graine de la partie.
3. **Grilles d'école** : un centre d'études keynésien commente d'abord le canal de demande et le bas de la fourchette, un centre libéral le canal d'offre ; tous citent les mêmes chiffres.
4. **Format** : fichiers `content/textes/*.yaml` pour les fragments et, pour les événements à choix multiples, YAML sans texte, textes par langue dans les catalogues (ADR 0008, point 6).
5. **Volume visé** : 300 fragments au J1, environ 3 000 à la bêta, écrits par l'agent narration, relus par la neutralité et testés automatiquement (chaque fragment doit pouvoir apparaître, aucun emplacement ne reste vide).

Une interface `FournisseurDeTexte` reste dans le code : un moddeur pourrait y brancher un LLM plus tard. Ce n'est pas dans la roadmap.
