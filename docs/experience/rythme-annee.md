# Rythme de l'année : courbe de tension des mois 1 à 12

- Auteur : `game-designer-experience` (version du prompt 1), tâche J1-GX1, 2026-12-15. Statut : proposition, à
  valider par `directeur-jeu`.
- Base : `design.md` §2, §5, §11 et §17.5, `j1-perimetre-demo.md` §3, §4 et §11, `docs/evenements/demo.md` §3,
  `content/evenements/demo/regles.yaml`, `docs/ux/j1-parcours.md` §3.
- Le rythme ne modifie jamais le moteur. Il règle l'ordre d'affichage, les pauses, l'agenda et les mises en scène.

## 1. La courbe

Tension de 1 (respiration) à 5 (sommet), pour une partie type : budget déposé, texte de juillet déposé, sans K1.

```
5 |                  ●       ●               ●           ★ révélation
4 |                      ●       ●                    ●
3 |      ●   ●                                   ●
2 |  ●           ●                   ●   ●
1 |
  +----------------------------------------------------------
     M1  M2  M3  M4  M5  M6  M7  M8  M9 M10 M11 M12  Bilan
     juin    août    oct.    déc.    fév.    avril
```

Deux sommets : **décembre** (le vote du budget) et **avril** (le pari d'octobre jugé). Le tutoriel monte vers
décembre ; la part non guidée redescend en février, puis remonte vers avril et vers la révélation. Après chaque
sommet vient un mois court, où « Jusqu'au prochain événement » est le bouton mis en avant.

## 2. Mois par mois

Événements « possibles » : candidats du calendrier de `docs/evenements/demo.md` §3.1, avec au plus un événement à
choix par mois, hors décrets.

| Mois | Tension | Ce qui se passe | Événements possibles | Moment spectaculaire | Ce qui donne envie de passer au suivant |
| --- | --- | --- | --- | --- | --- |
| 1 juin | 2 | Lancement, brouillon du texte de juillet (`cinq-premieres-minutes.md`) | — | La carte s'allume (départ) | « Juillet : votre texte passe en session » |
| 2 juillet | 3 | Publication du 2e trimestre sans pause, dépôt du texte, ralliement ou 49.3 | E1 (certain), E7, E8 | — | Décompte prévu avec sa bande : « Août : résultat du vote » |
| 3 août | 3 puis 1 | Le vote ouvre le mois, puis rien d'obligatoire ; question des études | E2 | **Hémicycle** (premier vote) | « Septembre : la ministre présente la base du budget » ; étude lancée : « résultat en février » |
| 4 septembre | 2 | Cadrage : base de référence, premier nœud, capacité | E2, E4 | — | « Octobre : résultats du trimestre et dépôt du budget » ; nœud « prêt en ⟨mois⟩ » |
| 5 octobre | 5 | Publication du 3e trimestre, composition, hypothèse de croissance, dépôt | E2, E7, E8, E4 | **Carte qui s'allume** (écarts du trimestre) | Le pari est épinglé (« jugé en avril ») ; « Novembre : les groupes demandent leur prix » |
| 6 novembre | 4 | Demandes des groupes, D2, réaction de l'opinion à l'annonce | E5, E6, E9, E2, E4 | — | Décompte prévu proche de la majorité : « Décembre : vote ou 49.3 » |
| 7 décembre | 5 | Vote ou 49.3, censure éventuelle, Conseil constitutionnel, D1, écran « À vous » | E6, E4 (pas E2) | **Hémicycle** ; **une de journal** (budget adopté ou censure) | « Janvier : votre budget entre en vigueur » ; « Que voulez-vous avoir changé d'ici mai ? » |
| 8 janvier | 4 | Publication du 4e trimestre, entrée en vigueur, dépôt du texte ordinaire | E4, E7, E8, E10, E2 | Une de journal (entrée en vigueur ; mobilisation s'il y en a une) | « Février : votre étude rend son résultat » ou « Mars : étape du texte » |
| 9 février | 2 | Étude rendue (fourchette resserrée), décret D3 ou D8 éventuel | E2, E4, E10 | — | Compte à rebours : « Avril : votre pari d'octobre est jugé » |
| 10 mars | 2 | Étape du texte ordinaire, brouillon d'octobre possible | E2, E4, E10 | Hémicycle si vote | « Avril, dans un mois : le pari » |
| 11 avril | 5 | Publication du 1er trimestre 2028, premier trimestre sous votre budget ; pari jugé ; départ éventuel de la ministre | E3, E4, E7, E8, E10, E2 | **Carte qui s'allume** ; **une de journal** (verdict du pari) | « Mai : dernier mois, puis le bilan et ce qu'était vraiment votre monde » |
| 12 mai | 3 | Vote du texte ordinaire s'il est encore en navette, événements reportés | Reportés, E10, E4 | Hémicycle si vote | Le bilan s'ouvre au clic sur « Mois suivant » : la boucle se ferme |
| Bilan | 4 → 5 | Objectifs, l'année, écart à la France tendancielle, révélation | Aucun | **Révélation** ; carte de fin | « Rejouer ce monde » en tête de l'écran de fin |

## 3. Crises et déformation de la courbe

- **K1, tension sur la dette** (endogène, possible tout au long de l'année). Tant que dure le compte à rebours,
  chaque mois a une tension d'au moins 4. Le compte à rebours est épinglé dans l'agenda et dans « Ce qui est en jeu »,
  avec un repère de forme, sans rouge. En saison budgétaire, la décision de crise vient après l'étape budgétaire
  du mois (design §5). Une issue grave arrête la démo : même écran de fin, titre de fait `demo.fin.titre.defaite`.
  La courbe s'arrête là, et le crochet de rejeu doit tenir sans les mois manquants.
- **K3, mobilisation simplifiée, ou E4 scénarisée** : elle suit l'entrée en vigueur d'une mesure dont le rejet
  prévu dépasse le seuil commun. Pour le budget, c'est en janvier : K3 remplit alors exactement le creux de février
  et mars. **Aujourd'hui, aucune des deux formes n'est dans la partie** (capacités absentes, `regles.yaml`) : le
  creux des mois 9 et 10 repose sur l'étude rendue, l'étape du texte, D3, D8 et E10.
- **Pas d'événement fabriqué** pour lisser la courbe : un mois vide est un défaut de contenu ou de calendrier, à
  corriger par le contenu (design §11.3).

## 4. Règles de rythme pour l'interface

1. **Un sommet par mois au plus** : quand deux temps forts tombent le même mois (vote et crise, publication et
   événement), l'interface les présente l'un après l'autre, dans l'ordre de priorité de `regles.yaml`, en
   annonçant le second dans l'agenda dès l'arrivée du mois.
2. **Un crochet à chaque fin de mois** : la ligne « prochain rendez-vous » de la barre cite l'échéance la plus
   proche de l'agenda, une donnée de calendrier du moteur, jamais une phrase de remplissage.
3. **Un mois sans décision attendue** met en avant « Jusqu'au prochain événement » et dit où il atterrira
   (« jusqu'en avril : publication »).
4. **Moments spectaculaires** : chacun dure 3 s au plus, s'interrompt au clic ou au clavier, est déclenché par un
   fait du moteur (`texte.issue`, `censure.vote`, `ministre.depart`, `mobilisation`, `crise.ouverture`, publication)
   et a la même mise en scène quel que soit le sens du résultat (`retours-par-decision.md`).
5. **Le mois 12 annonce la fin dès son ouverture** (« Dernier mois : le bilan suit ») pour que le joueur ne quitte
   pas avant la révélation, qui porte P0b.

**Vérification** : P7 et P8 tels quels (`playtest/criteres.yaml`), et, pour chaque démo interne, la question de
`panel-joueurs` « quel moment racontez-vous ? ». Signal d'alerte : un mois de la part non guidée cité comme « rien
ne se passait » par deux profils ou plus.
