# Relevés à faire par l'humain (sites fermés aux agents)

Liste tenue par le manager à partir de la vérification J1-VS4 (verificateur-sources, 2026-12-15). Le détail de
chaque relevé est dans la note de l'entrée correspondante de `sources/registre.yaml`. Une fois relevé, l'humain
(ou l'agent à qui il transmet les valeurs) passe l'entrée en `verifiee`.

| # | Source (id du registre) | Site | À relever | Ce que ça débloque |
| --- | --- | --- | --- | --- |
| 1 | `tresor-eco-371-tva-2025` | DG Trésor | titre, date, auteurs ; rendement d'un point du taux de 20 % **brut ou net** de la TVA des administrations ; rendement de tous les taux (brut et net) ; montants par taux ; n° de graphique et page ; ventilation 2022 (212,3 Md€) | FIS-003, contrôle RDT-TVA-NORMAL |
| 2 | `aft-bulletin-mensuel-2026-07` | AFT | n° 434 = juillet 2026 et URL ; durée de vie moyenne de la dette négociable fin 2023, 2024, 2025 ; encours fin 2025 ; date, page et tableau | FIN-001 (charge d'intérêts) |
| 3 | `css-art-l136-8` | Légifrance | versions au 1er janvier 2024 et au 1er janvier 2026 (LEGIARTI) : taux des I, II, III et liste du IV | FIS-002 (CSG) |
| 4 | `lfss-2026-art-12` | Légifrance | n° de loi, date, JORFTEXT ; vrai n° de l'article portant le taux à 10,6 % ; dates d'effet ; revenus restés à 9,2 % | FIS-002 |
| 5 | `cgi-art-278` (et 279, 278-0 bis, 281 quater) | Légifrance | versions au 1er janvier 2024 | FIS-003 |
| 6 | `cgi-art-219` (I et I-b) et 235 ter ZC | Légifrance | exercices 2024 ; contribution exceptionnelle de la LFI 2025 | FIS-004 (IS) |
| 7 | `directive-2006-112-ce` | EUR-Lex | version consolidée 2024 : art. 97, 98, annexe III | FIS-003 |
| 8 | `directive-ue-2022-2523` | EUR-Lex | article du taux de 15 % ; art. 2 (750 M€) ; date d'application en France | FIS-004 (plancher Pilier 2) |
| 9 | `labandeira-labeaga-lopez-otero-2017` | ScienceDirect | existence de la référence ; élasticités de court et long terme (toutes énergies, carburants) ; tableau et page | FIS-005 (carbone) |
| 10 | ~~`mesange-2017`~~ | DG Trésor | sans objet : fusion dans `insee-g2017-04-mesange` acceptée par econometre et faite le 2026-12-15 (J1-C1-3c) | — |

Priorité pour le chemin critique (C1-4 puis exposition des leviers) : 1, 3, 6, puis 2.
