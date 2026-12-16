# J1-B6b : deux jeux de noms de partis parodiques

Date : 2026-12-14. Auteur : narrative-designer. Statut : **jeu 1 retenu par l'humain (2026-12-14), avec les
corrections N16 à N19 et N24 de la revue de neutralité J1-N6** ; **jeu 2 non retenu** (archivé, section 4).
Le jeu 1 corrigé est inscrit dans `content/i18n/fr/entites.yaml` (section `partis`). `content/partis.yaml` garde
`id` et `famille` seulement. Reste à faire : contrôle d'homonymie et de sigle des deux noms remplacés par `conformite`.

Les jeux A, B et C (versions J1-B6a) sont abandonnés (ADR 0006, point 15) ; leurs réserves N1 à N8 tombent avec eux.
Les phrases de présentation communes sont conservées et corrigées (section 2, N9 à N12).

## 1. Règles communes aux deux jeux

**Règle du jeu retenu (N18).** Le mot voisin est **un cran plus ordinaire** que le mot de marque, **sans mot
péjoratif et sans mot de vertu ni de compétence**. Un mot flatteur ne rend pas un nom plus neutre : il exempte une
famille de la parodie. Les huit noms du jeu 1 sont relus avec cette règle.

- Un nom, un sigle et une traduction par famille, plus un nom pour le bloc `divers`.
- **Le nom évoque un parti réel sans le copier.** La colonne « Parti réel évoqué » sert à la relecture seulement :
  elle n'entre jamais dans le jeu (ni dans `partis.yaml`, ni dans `entites.yaml`, ni dans un texte affiché).
- **Chaque jeu applique un seul procédé, de la même façon à toutes les familles.** Aucune famille n'a de procédé
  particulier.
- **Le ressort vise le nom ou l'image de marque du parti**, jamais les électeurs, un programme ou une valeur. Aucun
  mot péjoratif, aucun adjectif d'insulte, aucune allusion à un scandale, à une personne ou à un chiffre.
- **Aucun jeu de mots sur une personne réelle** (ADR 0006, point 16). Les dirigeants sont des personnages fictifs, dans
  `content/personnages/`.
- **Échelle d'intensité** (1 à 5), appliquée à la forme du ressort et non à l'effet ressenti :
  1. écho de structure seul ;
  2. un seul mot remplacé par un voisin de sens, sans calembour ;
  3. un mot d'ordre ou un mot de marque conservé, avec un complément fixe qui le prend à la lettre ;
  4. retournement ou antiphrase du nom ;
  5. moquerie directe, insulte ou trivialité.
  Chaque jeu est tenu **exactement à un niveau** : 2 pour le jeu 1, 3 pour le jeu 2. Les niveaux 4 et 5 sont exclus.
- **Sigles** : trois lettres tirées du nom, dans l'ordre, choisies pour être distinctes entre elles. Chacun est contrôlé
  (section 5) contre la liste des pièges de la revue `docs/neutralite/revue-noms-ministre-j1.md` (PINE, MSEX, FLIC,
  CON, SEX...), contre les sigles réels des partis français, et contre les abréviations courantes. Aucun sigle réel
  n'est repris.
- **Aucune couleur ni aucun symbole** : ils relèvent de `directeur-artistique`, qui évitera ceux des partis réels.
- **Accompagnement à l'écran** : le libellé de famille et la phrase de présentation (section 2) accompagnent toujours
  le nom. Le joueur ne doit jamais avoir à deviner la famille.
- **Homonymie** : recherche web du 2026-12-14, nom exact entre guillemets. Elle ne remplace pas le contrôle de
  `conformite` (répertoire des partis du ministère de l'Intérieur, INPI, Journal officiel) : « rien trouvé » veut dire
  « rien dans les premiers résultats ».

## 2. Phrases de présentation (communes aux deux jeux, corrigées N9 à N12)

Elles décrivent le programme par ses axes, de même forme (« Place ... au centre ; propose ... »), sans verbe de
valeur. Les verbes de mesure sont **descriptifs et sans valeur** (N24). Ils ne sont pas les mêmes pour toutes les familles,
parce que les mesures diffèrent : « réduire », « baisser », « étendre », « financer », « réserver », « orienter »,
« renégocier » ou « quitter ». Ce qui est identique : la construction (« propose de » + infinitif en français,
« proposes » + forme en -ing en anglais), et le fait qu'un même verbe sert à une hausse comme à une baisse. La mesure
la plus forte de chaque famille est nommée avec la même précision.

| id | Phrase (fr) | Phrase (en) |
| --- | --- | --- |
| gauche_radicale | Place la redistribution et la propriété publique au centre ; propose de réduire les écarts de revenus et de patrimoine par l'impôt et la dépense. | Puts redistribution and public ownership first; proposes narrowing income and wealth gaps through tax and spending. |
| sociale_democratie | Place la protection sociale et la négociation avec les partenaires sociaux au centre ; propose de financer la protection sociale par les cotisations et l'impôt et d'étendre la négociation collective. | Puts social protection and bargaining with unions and employers first; proposes funding social protection through contributions and taxes and extending collective bargaining. |
| ecologistes | Place la réduction des émissions et la préservation des milieux au centre ; propose d'orienter l'impôt et l'investissement vers la transition énergétique. | Puts emission cuts and the protection of natural habitats first; proposes steering tax and investment towards the energy transition. |
| centre_liberal | Place l'initiative privée, la concurrence et l'ouverture des marchés au centre ; propose de baisser les prélèvements sur les entreprises et de réduire la réglementation. | Puts private initiative, competition and open markets first; proposes lowering taxes on firms and reducing regulation. |
| droite | Place l'équilibre des comptes publics et la continuité des institutions au centre ; propose de réduire la dépense publique et de baisser les prélèvements. | Puts balanced public accounts and institutional continuity first; proposes cutting public spending and lowering taxes. |
| droite_nationale | Place l'identité nationale, le contrôle de l'immigration et la préférence nationale au centre ; propose de réserver certaines prestations aux nationaux et de réduire l'immigration. | Puts national identity, immigration control and national preference first; proposes reserving some benefits for nationals and reducing immigration. |
| souverainistes | Place la décision nationale sur les règles économiques et monétaires au centre ; propose de renégocier ou de quitter certains engagements européens. | Puts national decision-making over economic and monetary rules first; proposes renegotiating or leaving some European commitments. |
| divers | Regroupe les listes et candidatures sans étiquette nationale commune. | Groups lists and candidacies with no common national label. |

Corrections de forme appliquées (revue de neutralité, section 7) :
- **N9** : `sociale_democratie` reçoit une mesure, au lieu d'une méthode (« par étapes »). Formulation à faire valider
  par `politologue`.
- **N10** : « alléger » devient « baisser » ; « simplifier les règles » devient « réduire la réglementation » ;
  « maîtriser la dépense » devient « réduire la dépense publique ».
- **N11** : « maîtrise des frontières » devient « contrôle de l'immigration » ; la mesure de `droite_nationale` est
  nommée (« réserver certaines prestations aux nationaux et réduire l'immigration »). « Préférence nationale » est
  conservée : elle a la même précision que « propriété publique ».
- **N12** : anglais mis à jour (« lowering taxes on firms », « cutting public spending », « reserving some benefits
  for nationals »).
- **N24** (J1-N7) : la phrase « verbes identiques » est corrigée (voir en tête de section) ; les constructions
  anglaises sont harmonisées sur « proposes » + forme en -ing partout.

## 3. Jeu 1 : « le mot voisin » (RETENU, corrigé N16, N17, N19)

**Procédé unique.** On prend le nom courant du parti réel. **Un seul mot de contenu est remplacé par un voisin de
sens** (même catégorie grammaticale, même registre), **un cran plus ordinaire que le mot de marque, sans mot péjoratif et
sans mot de vertu ni de compétence** (N18). Les articles, l'ordre et le nombre de mots
restent ceux du nom réel. **Intensité 2 pour tous** : un mot change, il n'y a pas de calembour.

| id | Nom | Sigle | Parti réel évoqué (relecture seulement) | Ressort comique | Int. | Anglais (gloss) | Homonymie (2026-12-14) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gauche_radicale | La France Indignée | FRI | La France insoumise | « insoumise » devient « indignée », son voisin de sens ; le reste est inchangé. | 2 | Indignant France | Aucun parti. Le mot renvoie au mouvement citoyen des « Indignés » (2011), qui n'était pas un parti. Exemple de ton donné par l'humain. |
| sociale_democratie | Parti Sociétaire | PSO | Parti socialiste | « socialiste » devient « sociétaire », mot voisin tiré de la même racine. | 2 | Member-Owner Party | Aucun parti. « Sociétaire » désigne un adhérent de mutuelle : aucune ressemblance de marque trouvée. |
| ecologistes | Les Écologiques | ÉCQ | Les Écologistes | « écologistes » devient « écologiques » : la marque devient une étiquette de produit (N16 : « écologues » flattait par la compétence). | 2 | The Ecologicals | Aucun parti trouvé. À contrôler par `conformite` (homonymie, sigle). |
| centre_liberal | Le Renouvellement | RNL | Renaissance | « Renaissance » devient « Renouvellement », mot voisin de sens. | 2 | The Renewal | Aucun parti. **« Le Renouveau » est écarté** : « Renouveau français » est un ancien parti d'extrême droite (dissous en 2017). |
| droite | Les Constitutionnels | CST | Les Républicains | « républicains » devient « constitutionnels » : le régime devient un texte juridique (N17 : « civiques » flattait par la vertu). | 2 | The Constitutionals | Aucun parti actuel trouvé ; « constitutionnels » est un terme historique (révolutionnaires, presse du XIXe siècle). À contrôler par `conformite`. |
| droite_nationale | Rassemblement Hexagonal | RHX | Rassemblement National | « national » devient « hexagonal », surnom courant du pays, avec un léger sens figuré (« franco-français »), du même poids que « indignée » ; le reste est inchangé. | 2 | Hexagonal Rally | Aucun parti. « Rassemblement Wallonie France » (Belgique) existe : nom différent. |
| souverainistes | Debout le Pays | DLP | Debout la France | « France » devient « Pays », mot voisin de même catégorie. | 2 | Rise Up, Country | Aucun parti. **À signaler à `conformite`** : « Debout ! » (mouvement réel, 2017) commence par le même mot. |
| divers | Listes Variées | LVR | « Listes diverses » (nuance administrative) | « diverses » devient « variées ». | 2 | Assorted Lists | Aucun parti. Libellé administratif voisin, non protégé. |

Justification de l'intensité 2 : les huit noms suivent la même opération (un mot remplacé, aucun mot ajouté), et le
mot remplacé est un mot courant, d'un cran plus ordinaire que le mot de marque. Aucun ne provoque par lui-même un
rire plus fort qu'un autre. **Deux mots portent un léger sens figuré, de même poids** : « hexagonal » (« très
hexagonal » : franco-français) à la droite nationale et « indignée » (un sentiment plutôt qu'une action) à la gauche
radicale. La paire est symétrique ; je ne prétends pas que « hexagonal » soit sans pique (N19). Si `conformite`
demande plus de distance avec les noms réels, la règle s'applique **aux huit noms à la fois**, jamais à un seul.
La différence de longueur (12 à 23 caractères) vient du nom réel, pas du ressort.

Réserves :
- **La droite nationale est le nom le plus long** (Rassemblement Hexagonal, 23 caractères), parce que le parti réel
  a le nom le plus long de la liste. À l'écran, le sigle sert de repli.
- **Le ressort dépend de la connaissance du parti réel** ; sans elle, le nom se lit comme un nom ordinaire. C'est
  voulu : le jeu n'en dépend pas.
- **L'anglais ne rend pas le calembour** : le gloss est un sens, pas un nom. Recommandation : garder le nom français
  dans la version anglaise (un nom de parti est un nom propre). Revue anglaise au J4.

## 4. Jeu 2 : « le mot de marque pris à la lettre » (NON RETENU, archivé)

**Non retenu par l'humain (2026-12-14).** La revue J1-N6 relevait trois réserves bloquantes (N21) : le procédé
flatte les mots de valeur (« Écologie », « République », « Souveraineté ») et pique les mots d'action. Section
conservée pour mémoire, sans correction ; elle ne vit dans aucun fichier livré.

**Procédé unique.** On garde **le mot porteur de la marque** du parti réel (celui qui le désigne dans l'usage), mis
au nom commun, et on lui ajoute **toujours le même complément : « Perpétuel »**, accordé. Le même mot pour toutes
les familles et le bloc `divers`. **Intensité 3 pour tous** : le mot de marque est pris à la lettre, comme une
promesse sans date de fin.

| id | Nom | Sigle | Parti réel évoqué (relecture seulement) | Ressort comique | Int. | Anglais (gloss) | Homonymie (2026-12-14) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gauche_radicale | Insoumission Perpétuelle | INP | La France insoumise | Le mot de marque « insoumise », mis au nom commun, devient durable. | 3 | Perpetual Defiance | Aucun parti. |
| sociale_democratie | Socialisme Perpétuel | SCP | Parti socialiste | Le mot de marque « socialiste » devient durable. | 3 | Perpetual Socialism | Aucun parti. |
| ecologistes | Écologie Perpétuelle | ÉCP | Les Écologistes | Le mot de marque « écologistes » devient durable. | 3 | Perpetual Ecology | Aucun parti. |
| centre_liberal | Renaissance Perpétuelle | RNP | Renaissance | Le mot de marque « renaissance » devient durable : la naissance ne s'arrête pas. | 3 | Perpetual Renaissance | Aucun parti. Voir la remarque sur « Renouveau Perpétuel » ci-dessous. |
| droite | République Perpétuelle | RPP | Les Républicains | Le mot de marque « républicains » devient durable. | 3 | Perpetual Republic | Aucun parti. |
| droite_nationale | Rassemblement Perpétuel | RSP | Rassemblement National | Le mot de marque « rassemblement » devient durable. | 3 | Perpetual Rally | Aucun parti. « Perpetual Rally » évoque l'anglais « National Rally », voulu. |
| souverainistes | Souveraineté Perpétuelle | SOP | Debout la France, Les Patriotes | Le mot de marque « souveraineté » (nom commun du mot d'ordre) devient durable. | 3 | Perpetual Sovereignty | Aucun parti. |
| divers | Divers Perpétuels | DVP | « Divers » (nuance administrative) | Le libellé « divers » devient durable. | 3 | Perpetual Miscellany | Aucun parti. |

Justification de l'intensité 3 : le procédé est identique pour les huit noms : un mot de marque, plus
« Perpétuel(le) ». La seule variable est le mot de marque, tiré du nom réel de chaque parti. Le mot ajouté ne porte
aucune valeur : il ne dit rien du programme.

Remarques :
- **Exemple de l'humain** : « Renouveau Perpétuel ». Je propose « Renaissance Perpétuelle » : le procédé garde le mot
  de marque réel, comme pour les sept autres noms. « Renouveau » est un synonyme, et il rapproche le nom de « Renouveau
  français », un ancien parti d'extrême droite. L'humain peut reprendre « Renouveau Perpétuel » : le sigle (RNP) ne
  change pas.
- **Souverainistes** : le mot réel « Debout » est écarté, parce que « Debout ! » est aussi un mouvement d'une autre
  famille. Le mot de marque est donc le nom commun du mot d'ordre (« souveraineté »). Cette exception est la seule du
  jeu ; `neutralite` peut la contester.
- **Limite honnête** : à procédé identique, l'effet dépend du mot. « Insoumission Perpétuelle » sonne comme une
  contradiction, « Écologie Perpétuelle » comme un éloge. Je n'ai pas pu rendre l'effet strictement égal : je ne le
  prétends pas. Le test de lecture (section 6) mesure l'écart.

## 5. Contrôles

### Sigles

| Sigle | Jeu | Contrôle |
| --- | --- | --- |
| FRI | 1 | Abréviation de « friday » : sans gêne. Hors liste de pièges. |
| PSO | 1 | Hors liste de pièges. Aucun sigle de parti français. |
| ÉCQ | 1 | Hors liste de pièges (PINE, MSEX, FLIC, CON, SEX, FCON, PCON) ; aucun sigle de parti réel. À confirmer par `conformite`. |
| RNL | 1 | Hors liste de pièges. |
| CST | 1 | Abréviation courante de « Central Standard Time » : sans gêne ; hors liste de pièges ; aucun sigle de parti réel. À confirmer par `conformite`. |
| RHX | 1 | Hors liste de pièges. |
| DLP | 1 | Hors liste de pièges. Distinct de DLF (Debout la France). |
| LVR | 1 | Hors liste de pièges. |
| INP | 2 | Institut national polytechnique : sans gêne. |
| SCP | 2 | Société civile professionnelle : sans gêne. |
| ÉCP | 2 | Hors liste de pièges. |
| RNP | 2 | Hors liste de pièges. |
| RPP | 2 | Hors liste de pièges. |
| RSP | 2 | Hors liste de pièges. |
| SOP | 2 | Hors liste de pièges. En anglais, mot courant (« sop ») sans sens gênant. |
| DVP | 2 | Hors liste de pièges. |

Sigles écartés :
- **« LFI »** : la lecture des initiales de « La France Indignée » donne **le sigle exact du parti réel**. C'est un
  piège de l'exemple de l'humain. Le sigle retenu, FRI, ne reprend ni les initiales ni l'article.
- **« SVP »** (Souveraineté Perpétuelle) : gag et parti suisse réel. **« SNP »** : parti écossais réel. **« SRP »** :
  ancien parti allemand d'extrême droite. **« DPE »** (Divers Perpétuels) : sigle du diagnostic de performance
  énergétique, connu dans un jeu sur le logement. **« FIN »** (France Indignée) : lecture « la fin ».
- Pièges de la revue (PINE, MSEX, FLIC, CON, SEX, FCON, PCON) : aucun n'apparaît ni ne se lit en filigrane, en
  français comme en anglais.
- Sigles de partis réels (LFI, PS, EELV, LR, RN, RE, UDI, LP, DLF, REC, UPR, PCF, NPA) : aucune reprise.

### Même intensité

| Contrôle | Jeu 1 | Jeu 2 |
| --- | --- | --- |
| Opérations par nom | une seule : un mot remplacé | une seule : « Perpétuel » ajouté |
| Mots ajoutés | aucun | le même : « Perpétuel(le/s) » |
| Mot péjoratif ou de valeur introduit | aucun | aucun |
| Familles traitées différemment | aucune | une exception, signalée (souverainistes, voir section 4) |

### Symétrie droite nationale et gauche radicale

| | gauche_radicale | droite_nationale |
| --- | --- | --- |
| Jeu 1 | « insoumise » devient « indignée » : un mot, un voisin de sens | « national » devient « hexagonal » : un mot, un voisin de sens |
| Mot remplacé | adjectif de la marque | adjectif de la marque |
| Mot ajouté | aucun | aucun |
| Jeu 2 | « Insoumission » + « Perpétuelle » | « Rassemblement » + « Perpétuel » |
| Mot ajouté | le même | le même |
| Ce que le ressort touche | le mot de marque | le mot de marque |
| Ce qu'il ne touche pas | le programme, les électeurs | le programme, les électeurs |

La phrase de présentation de chaque famille nomme sa mesure la plus forte avec la même précision (section 2) : c'est
elle qui dit le programme, jamais le nom.

### Aucune moquerie des électeurs ni d'une valeur

Aucun nom ne contient de mot qui qualifie les électeurs (« naïfs », « aveugles »...). Aucun nom ne retourne un mot
de valeur (« perpétuel » n'est ni positif ni négatif). Le jeu 1 ne change aucun mot en mot de sens opposé ; le jeu 2
n'ajoute à la marque qu'une durée.

## 6. À faire relire

- **Jeu 1 retenu, reste à relire** : `conformite` pour « Les Écologiques » (ÉCQ) et « Les Constitutionnels » (CST) ;
  `neutralite` pour confirmer N16 à N19 et N24. Le reste de cette section vaut pour les deux jeux, le jeu 2 étant
  archivé.
- **`neutralite`** :
  - test de lecture à l'aveugle : retirer la colonne « parti réel » et vérifier que les huit noms d'un jeu se
    lisent au même niveau ;
  - l'exception « souverainistes » du jeu 2 ;
  - « hexagonal » (jeu 1) : léger sens figuré (« franco-français »), du même poids que « indignée » (N19).
- **`conformite`** : homonymies (répertoire des partis, INPI, Journal officiel), « Debout ! », « Perpetual Rally »
  en anglais, accords de marque.
- **`politologue`** : confirmer que le mot de marque de chaque parti réel est bien celui de l'usage (jeu 2) et la
  formulation N9.
- **`directeur-artistique`** : aucune couleur ni aucun symbole proche d'un parti réel.

## 7. Formes pour `entites.yaml` (ADR 0008, point 4.1)

| id | Nom jeu 1 : genre, nombre, élision | Nom jeu 2 : genre, nombre, élision |
| --- | --- | --- |
| gauche_radicale | f, s, non | f, s, oui |
| sociale_democratie | m, s, non | m, s, non |
| ecologistes | m, p, non (« Les Écologiques ») | f, s, oui |
| centre_liberal | m, s, non | f, s, non |
| droite | m, p, non (« Les Constitutionnels ») | f, s, non |
| droite_nationale | m, s, non | m, s, non |
| souverainistes | m, s, non | f, s, non |
| divers | f, p, non | m, p, non |

Pluriels : l'article défini pluriel ne s'élide pas, d'où « non ». « Debout le Pays » est traité comme un nom
masculin singulier (« de Debout le Pays » : forme `de` écrite à la main dans `formes`).

## 8. Aucune personne réelle

Les dirigeants de chaque parti sont des personnages fictifs, écrits dans `content/personnages/` (vide à ce jour).
Aucun nom ne joue sur une personne réelle : les noms de partis réels ne sont cités que dans la colonne de
relecture. Mention des crédits (ADR 0006, point 19, confirmée par l'humain le 2026-12-14) : « personnages et partis fictifs ;
toute ressemblance est fortuite ». La colonne « Parti réel évoqué » reste hors de tout fichier livré.
