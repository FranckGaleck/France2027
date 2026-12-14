# Revue institutionnelle des règles de calendrier du J1 (tâche J1-IF-B2, institutions-fr)

Objet : réponses aux questions du §8 de `j1-ressources-et-calendrier.md` (et §3.3, §6, §7), contre la Constitution de 1958, la LOLF, la LOLFSS et le règlement de l'Assemblée.

## Limite de la vérification

Légifrance répond **403** aux clients automatiques (tentative du 2026-12-14 sur l'article 47). Rien n'a été contourné. **Aucun article n'a été relu sur le texte en vigueur** : les références ci-dessous viennent de la connaissance de l'agent et sont toutes à confirmer. Entrées ajoutées au registre en `a_verifier` : `constitution-1958`, `lolf-2001-692`. Aucune règle YAML n'est écrite dans `rules/institutions/` tant que le texte n'est pas relevé.

À relever par l'humain (ou `verificateur-sources` depuis un poste non bloqué) :
1. Constitution : art. 12, 28, 29, 30, 39, 45, 47 (al. 2 à 4), 47-1, 49 (al. 2 et 3), 50.
2. LOLF : art. 34 et 35 (lois rectificatives), 39 (date de dépôt), 40 (délais), 45 (loi spéciale), 13 et 14 (décrets d'avance et d'annulation). Numérotation modifiée par la loi organique n° 2021-1836 du 28 décembre 2021.
3. LOLFSS : art. LO 111-3 et suivants du code de la sécurité sociale (dépôt du PLFSS, LFSS rectificatives).
4. Loi spéciale de 2024 (référence supposée : loi n° 2024-1188 du 20 décembre 2024) et budget de 2025 (loi n° 2025-127 du 14 février 2025) : numéros et dates.
5. Décret n° 85-1148 du 24 octobre 1985 (valeur du point d'indice) ; dates des revalorisations de 2022 et 2023.
6. Décision du Conseil constitutionnel n° 79-110 DC du 24 décembre 1979 (précédent de la loi de finances non promulguée, puis loi autorisant à percevoir les impôts) : numéro à confirmer.
7. Le décompte pratique du délai de 70 jours (point de départ, suspension éventuelle) et l'application du 49.3 « un autre texte par session » à une session extraordinaire.

## Tableau des règles

| # | Règle du jeu | Verdict | Référence | Correction proposée |
| --- | --- | --- | --- | --- |
| 1a | Texte « rectificatif » = projet de loi de finances rectificative (LFR) | **Conforme** pour la nature | Const. art. 34, LOLF art. 34-35 | Nommer « loi de finances rectificative » à l'écran. Une LFR n'est pas soumise aux délais de 40, 15 et 70 jours (propres à la loi de finances de l'année) : procédure ordinaire. |
| 1b | LFR unifiée avec la rectificative de la Sécurité sociale | **Simplification acceptable** | Const. art. 47 et 47-1 ; LOLFSS | Droit : deux textes (LFR, LFSS rectificative), deux procédures. À signaler au joueur. |
| 1c | Examen en 1 mois | **Simplification acceptable** | Pratique (LFR d'été : 4 à 6 semaines) ; aucun délai constitutionnel | Ordre de grandeur défendable. Écrire « délai de jeu ». Sans lien avec l'article 47. |
| 1d | 49.3 sur le texte de juillet « comme tout texte financier » | **Conforme** | Const. art. 49 al. 3 | Le 49.3 vaut pour tout PLF, PLFSS, et un autre texte par session. Une LFR est un projet de loi de finances. Pour un texte **ordinaire**, la limite est un par session : à coder (voir §Points ouverts). |
| 1e | Crise : texte rectificatif seul | **Simplification acceptable** | LOLF art. 13 et 14 | Le droit offre aussi le décret d'avance (avis du Conseil d'État, commissions des finances) et le décret d'annulation. Les écarter est un choix de jeu. |
| 2a | Session extraordinaire limitée à juillet | **Simplification acceptable** | Const. art. 29, 30 | L'article 29 ne fixe pas de mois : convocation par décret du Président, à la demande du Premier ministre ou de la majorité des députés, sur ordre du jour déterminé. Elle peut avoir lieu en septembre, ou en dehors des mois d'été. À signaler. |
| 2b | Ordre du jour limité à l'objet du texte, « valeur modifiable » | **Conforme** | Const. art. 29 | Le décret fixe l'ordre du jour ; un décret complémentaire peut l'élargir. |
| 2c | Session ordinaire d'octobre à juin | **Conforme** | Const. art. 28 | Du premier jour ouvrable d'octobre au dernier de juin, 120 jours de séance au plus. Le plafond des 120 jours n'est pas modélisé : à signaler. |
| 2d | Navette suspendue de juillet à septembre | **Simplification acceptable** | Const. art. 28 à 30 | En droit, une navette n'est pas « suspendue » : le Parlement n'est simplement pas réuni, et le texte reprend à la session suivante. Texte en cours conservé : exact. |
| 3a | Dépôt du PLF en octobre seulement (HORS_CALENDRIER ensuite) | **Simplification acceptable, libellé à corriger** | LOLF art. 39 ; Const. art. 47 | Le droit : dépôt **au plus tard le premier mardi d'octobre**, en pratique fin septembre. Un dépôt plus tardif est possible (octobre 2024, octobre 2025) : aucune nullité. Écrire « dépôt en octobre » comme règle de jeu, pas comme règle de droit. |
| 3b | Examen en novembre, vote ou 49.3 en décembre | **Simplification acceptable** | Const. art. 47 ; LOLF art. 40 | Droit : Assemblée 40 jours en première lecture, Sénat 15 jours, Parlement 70 jours en tout ; passé 70 jours, le texte peut être mis en vigueur par **ordonnance**. Navette, CMP, lecture définitive et plusieurs 49.3 sont fondus en un vote. |
| 3c | Un seul 49.3 pour le budget | **Simplification à signaler** | Const. art. 49 al. 3 | Chaque texte financier peut être l'objet d'un 49.3 (partie recettes, partie dépenses, CMP, lecture définitive ; PLFSS à part). Un 49.3 engage donc plusieurs motions possibles. |
| 3d | PLF et PLFSS = un seul « texte budgétaire » | **Simplification à signaler** | Const. art. 47 (70 jours) et 47-1 (50 jours : 20 + 15 + CMP) | Deux textes, deux délais, deux ordonnances possibles. Voir point 7. |
| 3e | Ce qui doit vivre dans `rules/institutions/` | **Recommandation** | | Hors `params/jeu/calendrier.yaml` : la définition de la loi spéciale, les délais de l'article 47, la règle de censure, le 49.3 (financiers sans limite, autre texte une fois par session), la règle de session. `params/jeu/` ne garde que les mois de jeu (`hypothese_de_jeu`). |
| 4a | Sans budget voté en décembre : loi spéciale au 1er janvier | **Conforme** | Const. art. 47 al. 4 ; LOLF art. 45 | Droit : si la loi de finances n'est pas promulguée avant le début de l'exercice, le Gouvernement demande d'urgence l'autorisation de percevoir les impôts existants ; les crédits des services votés sont ouverts par **décret**. Précédent : décembre 2024 (loi du 20 décembre 2024, supposée). Numérotation exacte des articles à confirmer. |
| 4b | La loi spéciale reconduit la législation et n'ajoute aucune mesure nouvelle | **Conforme** | LOLF art. 45 | Elle autorise la perception des impôts existants et l'emprunt. Elle **n'indexe pas** le barème : en 2025, l'indexation de l'impôt sur le revenu est venue de la loi de finances de février. Réponse à `eco-fiscalite` : la base « à règles inchangées » ne doit pas inclure d'indexation tant que le budget n'est pas adopté. À confirmer sur le texte. |
| 4c | La loi spéciale s'applique d'office, sans vote | **Simplification** | LOLF art. 45 | En droit, c'est une **loi** : elle est déposée et votée par les deux assemblées (elle peut elle-même être contestée). À signaler ; aucune règle de vote nécessaire au J1. |
| 4d | La loi spéciale couvre l'ensemble « budget + Sécurité sociale » | **Fausse en l'état, simplification à signaler** | Const. art. 47 et 47-1 | La loi spéciale vise le budget de l'État. La Sécurité sociale n'a pas de loi spéciale : la législation sociale en vigueur se poursuit, et l'indexation des pensions se fait par le code de la sécurité sociale. Écrire dans le dialogue : « budget de l'État ». |
| 4e | Texte de reprise à partir de janvier, 2 mois, mesures au mois suivant l'adoption, sans rétroactivité | **Simplification acceptable** | Const. art. 47 ; pratique 2025 | En 2025, la reprise a pris environ 2 mois (adoption en février). Mais les lois de finances prennent effet à la date que fixent leurs articles, y compris au 1er janvier avec rétroactivité fiscale (indexation du barème de 2025). Absence de rétroactivité = choix de jeu, à signaler. |
| 4f | Ordonnances après 70 jours renvoyées au J3 | **Acceptable** | Const. art. 47 al. 3 | Jamais utilisées depuis 1959 (à confirmer). Ne pas confondre avec la loi spéciale : deux voies distinctes. |
| 5a | D2 : point d'indice par décret | **Conforme** | Const. art. 21 ; décret n° 85-1148 du 24 octobre 1985 | Décret du Premier ministre (délibéré ou non en Conseil des ministres selon la pratique ; à relever). Aucun vote. Sans décret, la valeur ne change pas : l'indexation automatique a disparu depuis les années 1980. Le gel est bien l'état de droit. |
| 5b | Décision en novembre, effet au 1er janvier | **Simplification acceptable** | Pratique | Les revalorisations réelles suivent un « rendez-vous salarial » au printemps ou en été, avec effet au 1er juillet (2022, 2023, à relever). Aucune ne prend effet au 1er janvier. À signaler sur la carte, avec la raison de jeu (lien avec le budget en examen). |
| 5c | Dépenses de l'année financées par le budget en examen | **Conforme** | LOLF art. 7 et suivants | Le décret n'a pas besoin du vote d'un crédit spécifique, mais la masse salariale est budgétée. |
| 6a | Censure : le texte tombe | **Conforme** | Const. art. 49 al. 3 | Le texte engagé en 49.3 est adopté sauf si une motion de censure, déposée dans les 24 heures, est votée à la majorité des membres de l'Assemblée. Si elle est votée, le texte est rejeté. |
| 6b | Censure : démission du Gouvernement | **Conforme** | Const. art. 49 al. 2, art. 50 | Le Premier ministre remet la démission du Gouvernement au Président. Le Gouvernement démissionnaire gère les affaires courantes jusqu'à la nomination du suivant (9 jours en décembre 2024, à confirmer). |
| 6c | Le joueur reste l'exécutif ; nouveau gouvernement ; pas une défaite | **Conforme si le joueur est le Président** | Const. art. 8, 12, 20 | Le Président n'est pas responsable devant l'Assemblée (art. 49, 50 : seul le Gouvernement l'est). Il nomme le Premier ministre (art. 8) et peut dissoudre (art. 12, pas dans l'année qui suit une dissolution). Voir ci-dessous. |
| 6d | Aucun dépôt le mois suivant une censure | **Simplification acceptable** | Const. art. 8, 50 | Aucun délai légal ; le délai représente la nomination du Premier ministre et la formation du Gouvernement (de quelques jours à plusieurs semaines). Écrire « délai de formation du Gouvernement ». |
| 6e | Capital plafonné à 20, hausse de l'instabilité | **Choix de jeu** | | Hors du droit. À traiter par `politologue` et `game-designer-equilibrage`. |
| 7 | PLFSS | **Modélisé implicitement, à signaler** | Const. art. 47-1 ; LOLFSS | Voir ci-dessous. |

## Point 6 : traduction de la censure dans le jeu

Le mot « joueur » doit désigner **le Président de la République**, pas le Premier ministre. La censure ne vise que le Gouvernement (art. 49 al. 2 et 3, art. 50) : elle fait tomber le texte et le Gouvernement, et laisse le Président en place. Elle n'entraîne donc **pas la fin de la partie**.

Traduction retenue, conforme au droit :
- le texte est rejeté ; le capital politique est réduit comme prévu par le jeu ;
- un nouveau Premier ministre est nommé (art. 8) : aucune carte à jouer, un événement de calendrier avec délai d'un mois ;
- la loi spéciale s'applique si c'est le budget qui est tombé.

Éléments à signaler ou à garder pour plus tard :
- le Président peut aussi **dissoudre** l'Assemblée (art. 12) : option réelle après une censure, non modélisée au J1, à ajouter à la feuille de route ;
- il n'est pas tenu de choisir le Premier ministre dans la majorité sortante : le jeu fixe une règle (même gouvernement, nouveau Premier ministre) qui est une simplification ;
- si le jeu veut lui donner un Premier ministre propre, c'est `politologue` qui décide du rapport de force. À signaler sinon que le « nouveau gouvernement » ne change pas les règles du jeu.

Pour les 49.3 : sur les textes financiers, sans limite ; sur un texte ordinaire, **un seul par session** (art. 49 al. 3). La règle des coûts 12 à 20 n'est pas une règle de droit : la contrainte d'un par session l'est, et manque dans l'annexe.

## Point 7 : le PLFSS

Le PLFSS **n'est pas modélisé** : `design.md` (ligne 137) le fond avec le PLF en un seul texte budgétaire, « simplification à confirmer ». Verdict : simplification acceptable pour le J1, **à signaler au joueur** (une phrase dans l'écran du texte budgétaire et dans le dialogue de la loi spéciale). Différences en droit :

- texte distinct, déposé et voté séparément, délais propres (Assemblée 20 jours, Sénat 15 jours, 50 jours en tout, art. 47-1) ; ordonnance si dépassement ;
- un 49.3 sur le PLFSS est un engagement de responsabilité séparé (décembre 2024) ;
- pas de loi spéciale pour la Sécurité sociale ;
- une LFSS rectificative existe (texte distinct de la LFR).

Si le jeu doit séparer les deux au J3, prévoir deux textes avec deux délais, et le 49.3 comme décision par texte.

## Points ouverts pour le manager

1. Fixer que le joueur est le Président de la République (point 6) ; sinon la censure met fin à la partie.
2. Ajouter à la règle du 49.3 : financiers sans limite, autre texte une fois par session. Question à trancher : une session extraordinaire compte-t-elle comme session ? À relever.
3. Écrire à l'écran « délai de jeu » pour les durées (1 mois de LFR, 2 mois de reprise), et « budget de l'État » pour la loi spéciale.
4. Fiches `INS-*` et règles YAML : non écrites ce jour, faute de texte relu. À faire après relevé humain des références.
5. Dissolution (art. 12) et ordonnance de l'article 47 : feuille de route (J3).

## Addendum du 15/12 : décision de l'humain (ADR 0004, partie 3, point 11)

Le plaisir de jeu prime sur le réalisme quand les deux divergent. Une règle n'est « fausse » que si elle trompe le joueur sur le fonctionnement des institutions. Reclassement et phrases pour l'infobulle « Simplification de jeu » :

- **Ligne 4d (loi spéciale et Sécurité sociale)** : passe de « fausse » à **simplification acceptable**. Aucun joueur n'est trompé si le dialogue dit « budget de l'État ». Phrase : « La loi spéciale reconduit les impôts et les dépenses de l'État ; la Sécurité sociale continue sous la législation en vigueur. »
- **Aucune règle du tableau n'est « fausse »** après ce reclassement. Le seul risque de tromperie serait de présenter une censure comme sans conséquence pour le Gouvernement : ce n'est pas le cas.

Phrases courtes à afficher (infobulle « Simplification de jeu ») :
| Règle | Phrase |
| --- | --- |
| LFR et rectificative de la Sécu fondues (1) | « Dans la réalité, ce sont deux textes distincts ; le jeu les vote ensemble. » |
| Examen en 1 mois (1) | « La durée est un ordre de grandeur de jeu. » |
| Session extraordinaire en juillet (2) | « Dans la réalité, elle peut être convoquée à d'autres dates ; le jeu l'ouvre en juillet. » |
| Dépôt en octobre (3) | « Dans la réalité, le budget est déposé au plus tard le premier mardi d'octobre, souvent fin septembre. » |
| Vote en décembre (3) | « Les lectures successives des deux assemblées sont résumées en un seul vote. » |
| 49.3 unique sur le budget (3) | « Dans la réalité, le 49.3 peut être utilisé plusieurs fois sur les différentes parties du budget. » |
| PLF et PLFSS fondus (3, 7) | « Budget de l'État et budget de la Sécurité sociale sont deux textes ; le jeu les réunit. » |
| Loi spéciale automatique (4) | « Dans la réalité, la loi spéciale est votée par le Parlement ; le jeu l'applique d'office. » |
| Reprise sans rétroactivité (4) | « Dans la réalité, un budget tardif peut s'appliquer à partir du 1er janvier ; le jeu l'applique au mois suivant. » |
| Point d'indice en novembre (5) | « Dans la réalité, il est revalorisé le plus souvent en juillet, après une négociation salariale. » |
| Mois sans dépôt après une remaniement/censure (6) | « Ce délai représente la formation du nouveau Gouvernement. » |

**Option jouable, honnête, pour la censure (6)** : remaniement sans fin de partie.
1. Le texte censuré est rejeté (art. 49 al. 3) et le Gouvernement démissionne (art. 50). Le joueur est le Président : il reste en place.
2. Il nomme un nouveau Premier ministre (art. 8) : événement automatique, sans carte à jouer ; le « remaniement » coûte les ressources déjà prévues (capital politique plafonné à 20, hausse de l'instabilité) et un mois sans dépôt.
3. Phrase : « Une censure fait tomber le texte et le Gouvernement, pas le Président : un nouveau gouvernement est formé, ce qui coûte du capital et un mois. »
4. Option à garder pour plus tard, sans l'imposer : dissolution (art. 12).
Cette traduction est la plus jouable qui reste honnête ; elle est aussi la plus fidèle, aucun compromis n'est nécessaire.

**Règle lourde à jouer, option jouable** : un 49.3 par texte financier. Garder un seul 49.3 par texte budgétaire (déjà le cas) avec la phrase ci-dessus ; la limite d'un 49.3 par session pour un texte ordinaire (art. 49 al. 3) reste à garder, car elle crée une vraie décision sans alourdir : à l'écran « Il reste un 49.3 pour un texte ordinaire cette session ».
