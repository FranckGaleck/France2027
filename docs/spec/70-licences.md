## Licences et conformité

Le projet peut rester sous licence MIT pour le code et redistribuer ses données construites, à trois conditions : ne pas embarquer OpenFisca, ne pas redistribuer de microdonnées, et remplacer les limites GISCO par celles de l'IGN pour la France. Tout le reste est une affaire d'attribution, gérée par l'Almanach.

| Sujet | Règle | Responsable |
| --- | --- | --- |
| Code repris d'Europe-Civilization et de usaciv | MIT : conserver les mentions de copyright de Karpathy et d'Astruc dans `LICENSE` et `docs/licenses.md` | Conformité |
| Code du projet | MIT par défaut (dépôt privé pour l'instant) ; à revérifier si le jeu est vendu | Toi |
| Données publiques françaises | Licence Ouverte 2.0 : réutilisation libre, y compris commerciale, avec mention de la source et de la date | Pipeline (Almanach) |
| Eurostat | CC BY 4.0, comme dans le dépôt ; les limites GISCO portent un copyright EuroGeographics à vérifier pour un usage commercial | Conformité |
| Banque de France | Réutilisation commerciale ou non des données dont elle est seule source | Pipeline |
| DVF | Pas de ré-identification des personnes ni d'indexation par les moteurs de recherche : seulement des agrégats par territoire | Pipeline |
| OpenFisca et LexImpact | AGPL : utilisés comme oracle de test dans un environnement séparé, jamais liés au code du jeu | Architecte |
| Microdonnées (ERFS, Patrimoine, EU-SILC, Cevipof) | Non redistribuables ; non utilisées | Conformité |
| Rapports et articles | Citation et chiffres ; pas de reproduction de passages | Tous |
| Noms, logos, images de partis et de personnes | Aucun logo, aucune photo ; noms selon l'option choisie | Toi, conformité |
| Dépendances | Licences permissives seulement (MIT, Apache 2.0, BSD, MPL 2.0 au cas par cas) ; vérification automatique en CI (`cargo deny`, `pip-licenses`, `license-checker`) | DevOps |
| SDK Steamworks (bureau seulement) | Licence propriétaire de Valve, admise par exception à la règle des licences permissives : les seules bibliothèques redistribuables du SDK, dans le seul build de bureau, isolées derrière l'option `steam` ; jamais dans le build web ni dans le dépôt public si le code est publié (ADR 0007) | Conformité, DevOps |
| LLM | Aucun LLM dans le jeu ; les textes écrits avec l'aide de l'IA pendant le développement sont relus et assumés comme les autres | Conformité |
| Données du joueur | Sauvegardes locales : IndexedDB sur le web ; fichiers sur le bureau, synchronisés par le Steam Cloud si le joueur l'active dans Steam. Télémétrie facultative, désactivée par défaut, sur consentement explicite, sans cookie ni identifiant persistant, avec une liste fermée de champs (`schemas/telemetrie.schema.json`). Ni famille politique ni choix de leviers. Collecteur dans l'UE, sans conservation de l'adresse IP. Responsable de traitement : l'humain ; mention d'information et registre rédigés par la conformité (ADR 0007) | DevOps, conformité, toi |
| Ta situation | Devoir de réserve ; déclaration de cumul d'activités si le jeu devient une activité rémunérée | Toi |

`docs/licenses.md` liste chaque source et chaque dépendance avec sa licence et la date de vérification. Une source sans licence vérifiée ne peut pas être fusionnée.
