# Pré-enregistrement C1 : recalage de λ_P sur le moteur assemblé, tirage conditionné des élasticités de TRA-001, contrôle de l'agrégat, population 2012 du CICE

- Auteur : econometre (tâche J1-C1-R1, revue des fiches du cœur macro et des leviers fiscaux)
- Date : 2026-12-15
- Statut : écrit **avant tout calcul**. Aucun moteur assemblé (MAC-001, TRA-001, FIN-001) n'existe à cette date
  (C1-4 non commencé) ; aucune variante, aucun épisode et aucune réponse impulsionnelle du moteur n'a été produite
  ni lue. Ce que je savais en écrivant : les fiches MAC-001, TRA-001 (après la revue d'eco-travail, aef972d),
  FIN-001, FIS-002 à FIS-005 ; le tableau « Calage des vitesses » de MAC-001, que j'ai refait équation par équation
  (mêmes valeurs à 0,01 près : consommation 0,46 ; 0,89 ; 1,00 ; emploi 0,40 ; 0,83 ; 0,99 ; investissement 1,77 ;
  2,00 ; 1,35 ; exportations 0,79 ; 0,89 ; 0,98) ; les valeurs publiées de Mésange citées par MAC-001.
- Après le commit, rien n'y change sans décision écrite dans `validation/decisions.yaml`.

## 1. Recalage de λ_P (`macro.prix.vitesse_ajustement`) sur le moteur assemblé

eco-macro a calé chaque équation seule. λ_P a été calé « hors modèle assemblé » sur la ligne des prix de la
variante « cotisations employeurs » de Mésange. Une seule vitesse est recalée sur le moteur assemblé : λ_P. Les
autres coefficients dérivés restent ceux de la fiche ; leur tenue dans le moteur assemblé est jugée par
MULT-VARIANTES (validation), jamais recalée sur lui.

### 1.1 Cible

| Grandeur | 1 an | 2 ans | 3 ans | Source |
| --- | --- | --- | --- | --- |
| Écart du prix de la consommation des ménages au compte central, en % (moyenne annuelle) | −0,36 | −0,70 | −0,87 | `insee-g2017-04-mesange`, p. 107 (page imprimée), variante « baisse des cotisations employeurs » : baisse uniforme du taux employeur, 1 point de PIB ex ante |

Préalable : `verificateur-sources` confirme ces trois valeurs, la page et la définition (prix de la consommation,
écart en %, moyenne annuelle) avant le calcul. Une valeur corrigée remplace celle-ci par la voie du gel, la règle
restant celle-ci.

### 1.2 Moteur et choc

- Moteur assemblé de C1-4 (MAC-001 + TRA-001 + FIN-001), paquet du jeu (millésime 2024), **monde central** :
  tous les paramètres de `P` à leur centrale, chocs nuls (`σ` sans effet), indice d'instabilité nul.
- Contexte avec programme contre contexte sans programme, chemin d'A4b point 24 (`contexte_programme`, écart en
  niveaux). Horizon : 12 trimestres ; moyennes annuelles des trimestres 1-4, 5-8, 9-12.
- Choc : baisse **uniforme** du taux employeur de toutes les tranches de TRA-001, au 1er trimestre, permanente,
  non financée, sans règle budgétaire, de taille telle que le coût ex ante (taux × masse salariale brute marchande du
  trimestre de base, annualisé) égale **1 % du PIB en valeur** de l'année de base. La baisse en points qui en résulte
  est écrite dans le rapport (Mésange : 3,7 points). Taux d'intérêt et change : ceux du scénario (aucune réaction ;
  la prime de risque n'entre pas dans la demande au J1, MAC-001).
- Stabilisateurs de FIN-001 actifs (Mésange garde les recettes et transferts endogènes dans ses variantes).

### 1.3 Critère et grille

- Grille : λ_P de 0,05 à 0,40 par pas de 0,005 (71 valeurs). Tous les autres paramètres fixes à leur centrale.
- Critère : somme des carrés des écarts aux trois valeurs (poids égaux), en points de %. Égalité : la plus petite
  valeur de λ_P.
- **Une seule passe.** Aucun autre paramètre n'est touché, ni `δ_D`, ni `φ`, ni les élasticités de TRA-001.

### 1.4 Règle de décision (fixée avant calcul)

| Résultat | Décision |
| --- | --- |
| λ_P* dans [0,10 ; 0,25] et erreur quadratique moyenne ≤ 0,15 point | Centrale = λ_P* (arrondie à 0,005). Bornes inchangées (0,10 et 0,25) ; si λ_P* est à moins de 0,02 d'une borne, la borne est écartée de 0,05 pour garder une loi triangulaire non dégénérée. Statut `hypothese_de_jeu` (calée) conservé ; note du registre : « recalée sur le moteur assemblé, protocole C1-recalage-et-tirages § 1, rapport <sha> » |
| λ_P* hors de [0,10 ; 0,25] | Pas d'inscription : la centrale reste 0,15, diagnostic écrit à eco-macro (le profil des prix dépend alors d'un autre bloc, salaires ou commerce extérieur) ; nouvelle valeur seulement par décision écrite |
| Erreur quadratique moyenne > 0,15 point quel que soit λ_P | Même chose : la forme réduite ne reproduit pas le profil ; aucune valeur n'est forcée |

- Le profil à 1 an dépend surtout de λ_P, celui à 3 ans aussi de l'indexation des salaires (`a_W`, `b_W`, `λ_W`) :
  un ajustement qui ne tient que sur un horizon est rapporté tel quel.
- **Ordre** : ce recalage est fait **avant** toute évaluation de CICE et de MULT-VARIANTES, et n'utilise aucune
  de leurs cibles. La variante « cotisations employeurs » sort de MULT-VARIANTES (ses lignes PIB et emploi ne sont
  pas non plus des témoins : même tableau que la cible de calage).
- Si eco-travail ou eco-macro changent ensuite une centrale de `travail.cout.*` ou une vitesse de MAC-001, le
  recalage est refait **une fois**, par ce protocole, sans autre réglage.

## 2. Contrôle de l'agrégat des élasticités de TRA-001 (R2 d'eco-travail)

Fait dès que `data-engineer` livre la table des tranches de `macro.json` (paquet du jeu, puis paquet 2012), avant
le recalage du § 1 et avant toute évaluation du CICE, au monde central (ε_bas = 0,68, ε_haut = 0,33) :

1. Part d'emploi « bas salaires » au sens de TRA-001 (R2) : `n_bas = Σ_k n_k (1 − s_k)`, où
   `s_k = min(1, max(0, (r_k − ρ_bas)/(ρ_haut − ρ_bas)))` est le poids d'interpolation de l'équation 3, avec les
   seuils du registre (1,6 et 2,5 SMIC).
2. Si `n_bas` est dans [26 % ; 36 %] (31 % ± 5 points, part de l'emploi non qualifié de Mésange, p. 46-47) : seuils
   inchangés.
3. Sinon, règle de TRA-001 (R2), appliquée une fois : `ρ_bas` et `ρ_haut` sont translatés ensemble (écart de 0,9
   conservé), par pas de 0,05 SMIC, jusqu'à la plus petite translation qui ramène `n_bas` dans [26 % ; 36 %]. Les
   nouveaux seuils sont inscrits au registre (statut `hypothese_de_jeu`, note citant ce paragraphe et le rapport).
   C'est un calage sur une part d'emploi publiée, jamais sur la cible d'un épisode.
4. Puis `ε̄ = Σ_k n_k ε_k`, rapporté. **Tenu** si `ε̄` est dans [0,40 ; 0,48] (0,44 de Mésange, p. 40, ± 10 %).
   Non tenu : aucune élasticité n'est réglée ; le résultat (`n_bas`, `ε̄`, la table utilisée) va à eco-travail et
   eco-macro, qui amendent la fiche. La table de données n'est pas retouchée pour l'occasion.

## 3. Tirage conditionné ε_bas ≥ ε_haut (R1 d'eco-travail)

- Règle : dans le monde caché et dans chaque membre de l'ensemble, la paire
  (`travail.cout.elasticite_emploi_bas_salaires`, `travail.cout.elasticite_emploi_hauts_salaires`) est tirée dans
  ses lois triangulaires du registre ; si ε_bas < ε_haut, la paire est rejetée et retirée.
- Déterminisme : les tirages de la paire viennent d'un sous-flux propre à la paire, dérivé de la graine, pour que le
  nombre de rejets ne décale aucun autre tirage de `P`. Au plus 64 essais ; au-delà (probabilité < 1e-100), la paire
  prend ses centrales et le moteur le consigne. Les mêmes règles valent pour le réel et pour les membres.
- Effet mesuré hors moteur (400 000 tirages, scratchpad, aucun calcul du modèle) : 1,7 % des paires rejetées ;
  moyennes 0,665 (ε_bas) et 0,325 (ε_haut) contre 0,660 et 0,327 sans condition. La condition ne déplace donc pas
  la loi vers une école.
- Inscription : le schéma `parametre.schema.json` n'a pas de champ de contrainte entre paramètres. La règle est
  écrite dans les notes des deux paramètres du registre. Besoin envers `devops` et `architecte`, relayé par le
  manager : un champ `contraintes_tirage: [{a, b, relation: "a >= b", methode: rejet}]` dans `params/ecoles/` ou dans
  le schéma, lu par le moteur (C1-4). Sans ce champ, dev-moteur code la règle de ce paragraphe pour cette seule
  paire, et un test vérifie qu'aucun membre n'a ε_bas < ε_haut.

## 4. Population de 2012 pour l'épisode CICE (A4b, point 15)

`validation/paquets/2012/population_ir.json` propose deux indices pour ramener la population de 2020 aux revenus de
2012 : agrégé (masse de chaque source) ou, pour les salaires, par salarié (salaire moyen).

**Choix : indice agrégé** pour les trois sources (salaires 0,894 ; pensions 0,848 ; autres 1,146).

Raisons :
- MAC-001 et FIN-001 bouclent sur les masses des comptes de 2012 (`macro.json` du paquet) : masse salariale nette,
  pensions, revenus `AUT`, prélèvements par segment. L'indice agrégé fait correspondre la population à ces masses ;
  l'indice par salarié garde le nombre de salariés de 2020 au salaire moyen de 2012, donc une masse salariale de la
  population supérieure d'environ 4 % (0,931 / 0,894) à celle des comptes, que le calage `κ` de FIS-002 et les parts
  `ω_s` de MAC-001 répercuteraient.
- Dans l'épisode, la population n'intervient que par l'IR (FIS-001) et les parts de revenu par segment ; la cible est
  un écart d'emploi entre variante et référence. L'IR n'entre dans cet écart que par la variation des revenus (taux
  marginaux), au second ordre.

**Écart de verdict qui exigerait une population de 2012** (fixé avant tout calcul) :
1. L'épisode est évalué deux fois, indice agrégé (verdict de l'épisode) et indice par salarié (sensibilité).
   `S = |médiane(agrégé) − médiane(par salarié)|`, en emplois salariés marchands en 2015.
2. Une population de 2012 (data-scientist, procédure d'ADR 0005) est exigée avant que le verdict compte si l'une des
   conditions suivantes est remplie :
   - les deux verdicts diffèrent ;
   - `S` ≥ 17 000 emplois (10 % de la largeur de la cible, 281 000 − 111 000) ;
   - la médiane de l'indice agrégé est à moins de `2 S` d'une borne de la cible (111 000 ou 281 000).
3. Sinon le verdict de l'indice agrégé est retenu, avec `S` et le biais déclaré (structure des revenus de 2020,
   année de crise ; nombre de foyers de 2020) écrits dans le rapport.

## Historique

- 2026-12-15 : création (econometre, J1-C1-R1), avant tout calcul.
- 2026-12-15 : § 3, la phrase du « sous-flux propre à la paire » est remplacée par la règle de l'ADR 0003-A6, point 1
  (retrait du vecteur entier, clés indexées par essai) ; décision écrite `TIRAGE-CONDITIONNE` de
  `validation/decisions.yaml`, avec la raison pour laquelle la mesure (1,7 % de rejets, moyennes 0,665 et 0,325) reste
  valable. Le texte du § 3 n'est pas réécrit (econometre, J1-C1-V1).
