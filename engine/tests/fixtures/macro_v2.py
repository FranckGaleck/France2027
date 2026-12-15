"""Fixture de test `macro_v2.json` (J1-C1-4, `dev-moteur`) : forme du contrat `macro.json` version 2
(`docs/DATA_CONTRACTS.md`), construite depuis `data/jeu/macro.json` version 1.

Ce n'est PAS le fichier du jeu : `data-engineer` construit le vrai `macro.json` v2 (pipeline). Les grandeurs que la
v1 ne porte pas sont des **valeurs de fixture** (marquées FIXTURE ci-dessous), sans valeur économique : elles servent
seulement à faire tourner le cœur de bout en bout dans les tests du moteur.

Usage : python3 engine/tests/fixtures/macro_v2.py (depuis la racine du dépôt).
"""

import json
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
v1 = json.loads((RACINE / "data/jeu/macro.json").read_text())
menages = json.loads((RACINE / "data/jeu/menages.json").read_text())

e = v1["etat_depart"]
c = v1["comptes_depart"]
sec = c["secteurs"]
op = {k: sec[k]["operations"] for k in sec}
d = c["demande"]

# FIXTURE : grandeurs absentes de la v1.
MU_P = 0.2
TAUX_EPARGNE_REFERENCE = 0.1592
TAUX_SALARIE_MARCHAND = 0.22
TAUX_SALARIE_PUBLIC = 0.20

pib = float(e["pib_valeur"][3])
n_pub = float(e["emploi_public"])
rem = float(op["administrations"]["D1_E"])
w_pub0 = rem / n_pub
g_ach = float(c["administrations"]["depenses"]["consommations_intermediaires"]) + float(
    c["administrations"]["depenses"]["transferts_sociaux_en_nature_marchands"]
)
g_inv = float(d["investissement_apu"])
e_cons = float(d["consommation_apu"]) - rem - g_ach
somme = (
    float(d["consommation_menages"])
    + float(d["investissement_menages"])
    + float(d["investissement_entreprises"])
    + float(d["consommation_apu"])
    + float(d["investissement_apu"])
    + float(d["exportations"])
    - float(d["importations"])
)
rho_cal = 1.0 - somme / pib
w = float(e["salaire_moyen"])
n_m = float(e["emploi_salarie_marchand"])
tau_pub = (float(op["entreprises"]["D121_E"]) + float(op["entreprises"]["D122_E"])) / float(
    op["entreprises"]["D11_E"]
)
d2 = float(c["administrations"]["recettes"]["impots_sur_la_production"])
d3 = float(c["administrations"]["depenses"]["subventions"])
ebe = float(op["entreprises"]["B2_SO"]) + float(v1["coefficients"]["part_revenus_distribues"]["ebe_revenu_mixte_entrepreneurs_individuels"])
ecart_ebe = ebe - (pib - (rem + e_cons) - w * n_m * (1.0 + tau_pub) - (d2 - d3))
mu = v1["coefficients"]["contenus_importations"]
dep = e["depenses"]
pensions = sum(dep["pensions"].values()) / 4.0
transferts = sum(dep["transferts_actifs"].values()) / 4.0
tva = float(c["administrations"]["recettes"]["tva"])
cons = float(d["consommation_menages"])
accises = float(e["recettes_observees"]["accises_energetiques"]["valeur"]) / 4.0
pc = e["prix_consommation"]
segments_menages = next(col for col in menages["colonnes_foyers"] if col["nom"] == "segment")["valeurs"]
nb_segments = len(segments_menages)

coeur = {
    "etat": {
        "pib_volume": e["pib_volume"],
        "pib_valeur": e["pib_valeur"],
        "consommation": d["consommation_menages"],
        "investissement_menages": d["investissement_menages"],
        "investissement_entreprises": d["investissement_entreprises"],
        "exportations": d["exportations"],
        "importations": d["importations"],
        "prix_hors_taxes": e["prix_hors_taxes"],
        "prix_consommation": pc,
        "prix_etrangers": e["prix_etrangers"],
        "salaire_moyen": [w * pc[2], w],
        "chomage_taux": [e["chomage_taux"], e["chomage_taux"]],
        "emploi_salarie_marchand": e["emploi_salarie_marchand"],
        "emploi_non_salarie": e["emploi_non_salarie"],
        "emploi_public": [n_pub, n_pub],
        "population_active": [e["population_active"], e["population_active"]],
        "achats_publics_volume": g_ach,
        "investissement_public_volume": g_inv,
        "excedent_brut_exploitation": ebe,
        "patrimoine_financier_net": e["patrimoine_financier_net"],
        "dette_apu": e["dette_apu"],
        "solde_apu": e["solde_4_trimestres"],
        "prime_de_risque": e["prime_de_risque"],
    },
    "ebe_precedent": ebe * e["pib_valeur"][2] / pib,
    "contenus": {
        "mu_c": mu["mu_C"]["valeur"],
        "mu_h": mu["mu_H"]["valeur"],
        "mu_i": mu["mu_I"]["valeur"],
        "mu_g": mu["mu_G"]["valeur"] * float(d["consommation_apu"]) / g_ach,
        "mu_gi": mu["mu_GI"]["valeur"],
        "mu_x": mu["mu_X"]["valeur"],
    },
    "mu_p": MU_P,
    "part_revenus_distribues": v1["coefficients"]["part_revenus_distribues"]["valeur"],
    "rho_cal": rho_cal,
    "taux_epargne_depart": c["taux_epargne_menages"],
    "taux_epargne_reference": TAUX_EPARGNE_REFERENCE,
    "calage": {
        "ecart_consommation_apu": e_cons,
        "ecart_investissement_apu": 0.0,
        "ecart_ebe": ecart_ebe,
        "delta_cal": None,
        "taux_employeur_publie": tau_pub,
        "remuneration_publique_par_tete": w_pub0,
        "part_salaire_brut_public": float(op["administrations"]["D11_E"]) / rem,
    },
    "finances": {
        "taux_salarie_marchand": TAUX_SALARIE_MARCHAND,
        "taux_salarie_public": TAUX_SALARIE_PUBLIC,
        "taux_tva": tva / (cons - tva),
        "taux_accises": accises / (cons - tva - accises),
        "impots_production": d2,
        "subventions": d3,
        "pensions": pensions,
        "transferts": transferts,
        "taux_apparent": e["taux_apparent"],
        "parts_detention": v1["coefficients"]["parts_detention_dette"]["parts"],
        "capacite_financement_apu": c["capacites_financement"]["administrations"],
    },
}

segments = []
for s in v1["segments"]:
    segments.append(
        {
            "segment": s["segment"],
            "parts_cinquiemes": s["parts_cinquiemes"],
            "part_transferts": 1.0 / nb_segments,  # FIXTURE
        }
    )

# FIXTURE : parts de la v1 (arrondies à 1e-6) renormalisées à une somme de 1.
tranches = [dict(t) for t in v1["tranches_salaires"]["tranches"]]
for cle in ("part_emploi", "part_masse_salariale"):
    total = sum(t[cle] for t in tranches)
    for t in tranches:
        t[cle] = t[cle] / total

sortie = {
    "format": "france2027.macro",
    "version_format": 2,
    "millesime": v1["millesime"],
    "trimestre_depart": v1["trimestre_depart"],
    "historique_initial": v1["historique_initial"],
    "scenario_exogene": v1["scenario_exogene"],
    "branches": [{"id": b["id"], "valeur_ajoutee_euros": b["valeur_ajoutee_euros"], "emploi": b["emploi"]} for b in v1["branches"]],
    "segments": segments,
    "tranches_salaires": {"tranches": tranches},
    "coeur": coeur,
}
(Path(__file__).parent / "macro_v2.json").write_text(json.dumps(sortie, ensure_ascii=False) + "\n")
