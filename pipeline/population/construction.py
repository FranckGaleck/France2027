"""Tirage d'une population synthétique de foyers et calage de ses poids sur les marges d'IR-REC.

Méthode (détail : pipeline/population/README.md) :
1. Plan de sondage stratifié : cellules territoire × tranche de RFR jusqu'à 100 000 €, et, au-delà, tranches
   fines nationales réparties entre territoires ; hauts revenus sur-représentés (ADR 0002-D4).
2. Dans chaque cellule, RFR cible tiré (tirage stratifié de la fonction de répartition) dans une loi à la
   moyenne publiée ; composition du revenu, situation familiale, enfants, cases T et L, âge et partage entre
   déclarants tirés dans la structure a priori (structure_a_priori.yaml).
3. Montants déclarés reconstruits pour que le RFR recalculé par les équations de FIS-001 (fiscal.py) égale
   la cible, à l'euro près.
4. Calage logit borné des poids sur les six marges gelées (calage.py).

Un seul générateur numpy PCG64 initialisé par la graine ; aucune dépendance à l'heure. Même graine, mêmes
entrées, même environnement : mêmes octets.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .fiscal import CELIBATAIRE, DIVORCE, MARIE, VEUF, Legislation, parts_en_quarts, revenus
from .marges import Marges

NB_TRANCHES = 8
TOP = 7  # rang de la tranche « plus de 100 000 € »


# ------------------------------------------------------------------------------------------- outils


def _plus_forts_restes(total: int, poids: np.ndarray) -> np.ndarray:
    """Répartit `total` unités ∝ `poids` (méthode des plus forts restes, ex aequo par indice)."""
    poids = np.asarray(poids, dtype=np.float64)
    if total <= 0 or poids.sum() <= 0:
        return np.zeros(len(poids), dtype=np.int64)
    q = total * poids / poids.sum()
    n = np.floor(q).astype(np.int64)
    reste = total - int(n.sum())
    ordre = np.lexsort((np.arange(len(q)), -(q - n)))
    n[ordre[:reste]] += 1
    return n


def _bissection(f, lo: float, hi: float, iterations: int = 100) -> float:
    """Racine de f croissante sur [lo, hi]."""
    for _ in range(iterations):
        mi = 0.5 * (lo + hi)
        if f(mi) < 0:
            lo = mi
        else:
            hi = mi
    return 0.5 * (lo + hi)


def _sigmoide(u):
    return 1.0 / (1.0 + np.exp(-np.clip(u, -60.0, 60.0)))


def _niveau_logit(d: np.ndarray, base: np.ndarray, cible: float) -> float:
    """a tel que Σ d σ(a + base) = cible (cible en total pondéré)."""
    if len(d) == 0:
        return 0.0
    return _bissection(lambda a: float(d @ _sigmoide(a + base)) - cible, -40.0, 40.0)


def _niveau_lineaire(d: np.ndarray, facteur: np.ndarray, cible: float) -> float:
    """v tel que Σ d min(1, v·facteur) = cible ; borné à 1 / min(facteur)."""
    if len(d) == 0 or float(d @ np.ones_like(d)) <= 0:
        return 0.0
    return _bissection(lambda v: float(d @ np.minimum(1.0, v * facteur)) - cible, 0.0, 1e3)


# --------------------------------------------------------------------------- lois de RFR par cellule


def _moyenne_exp(theta: float) -> float:
    """Moyenne de la loi exponentielle tronquée à [0, 1], densité ∝ exp(θ y)."""
    if abs(theta) < 1e-6:
        return 0.5 + theta / 12.0
    return 1.0 / (-np.expm1(-theta)) - 1.0 / theta


def _quantile_exp(u: np.ndarray, theta: float) -> np.ndarray:
    if abs(theta) < 1e-6:
        return u
    if theta > 0:
        return 1.0 + np.log(u + (1.0 - u) * np.exp(-theta)) / theta
    return np.log1p(u * np.expm1(theta)) / theta


def _quantile_pareto(u: np.ndarray, a: float, c: float, moyenne: float) -> np.ndarray:
    """Loi de Pareto tronquée à [a, c] de moyenne donnée (tranche ouverte, plafond c de construction)."""

    def moy(alpha):
        rho = a / c
        if abs(alpha - 1.0) < 1e-9:
            return a * np.log(c / a) / (1.0 - rho)
        return alpha / (alpha - 1.0) * a * (1.0 - rho ** (alpha - 1.0)) / (1.0 - rho**alpha)

    # moy décroît avec alpha : on cherche alpha tel que moy(alpha) = moyenne.
    alpha = _bissection(lambda al: moyenne - moy(al), 0.05, 50.0)
    return a * (1.0 - u * (1.0 - (a / c) ** alpha)) ** (-1.0 / alpha)


def _tirer_rfr(gen: np.random.Generator, n: int, lo: int, hi: int | None, moyenne: float) -> np.ndarray:
    """n valeurs entières de RFR dans [lo, hi] (tirage stratifié de la fonction de répartition)."""
    u = (gen.permutation(n) + gen.random(n)) / n
    if hi is None:
        y = _quantile_pareto(u, float(lo), 50.0 * lo, moyenne)
        return np.clip(np.floor(y), lo, 50 * lo).astype(np.int64)
    mu = min(0.99, max(0.01, (moyenne - lo) / (hi - lo)))
    theta = _bissection(lambda t: _moyenne_exp(t) - mu, -500.0, 500.0)
    y = lo + (hi - lo + 1) * _quantile_exp(u, theta)
    return np.clip(np.floor(y), lo, hi).astype(np.int64)


# ------------------------------------------------------------------------------------- plan de sondage


@dataclass
class Strate:
    territoire: int
    tranche: int  # k, 0 à 7
    fine: int  # j, 0 à 17, ou -1
    lo: int
    hi: int | None
    moyenne: float
    effectif: int
    poids_sondage: float
    cellule_structure: object  # Cellule dont on lit la composition du revenu


def _repartition_hauts_revenus(m: Marges) -> np.ndarray:
    """Estimation N[t, j] des foyers par territoire et tranche fine (structure de construction, pas une marge).

    Graine : pour chaque territoire, loi nationale des tranches fines inclinée (facteur m_j^γ_t) pour retrouver
    son RFR moyen publié au-delà de 100 000 € ; puis ajustement proportionnel itératif aux totaux publiés par
    territoire et par tranche fine.
    """
    nj = np.array([c.nb_foyers for c in m.fines])
    mj = np.array([c.rfr / c.nb_foyers for c in m.fines])
    lm = np.log(mj / mj[0])
    lignes = np.array([m.tranches[t][TOP].nb_foyers for t in range(len(m.territoires))])
    graine = np.zeros((len(lignes), len(nj)))
    for t in range(len(lignes)):
        cible = m.tranches[t][TOP].rfr / m.tranches[t][TOP].nb_foyers

        def ecart(g, t=t, cible=cible):
            p = nj * np.exp(g * lm)
            return float(p @ mj / p.sum()) - cible

        g = _bissection(ecart, -10.0, 10.0)
        p = nj * np.exp(g * lm)
        graine[t] = lignes[t] * p / p.sum()
    for _ in range(50):
        graine *= (nj / graine.sum(axis=0))[None, :]
        graine *= (lignes / graine.sum(axis=1))[:, None]
    return graine


def plan_de_sondage(m: Marges, plan: dict) -> list[Strate]:
    nt = len(m.territoires)
    strates: list[Strate] = []
    # Au-delà de 100 000 € : effectifs fixés par tranche fine, répartis entre territoires.
    ntj_est = _repartition_hauts_revenus(m)
    eff_fines = [int(x) for x in plan["effectifs_tranches_fines"]]
    if len(eff_fines) != len(m.fines):
        raise ValueError(f"{len(m.fines)} effectifs de tranches fines attendus dans le plan")
    n_tj = np.stack([_plus_forts_restes(eff_fines[j], ntj_est[:, j]) for j in range(len(m.fines))], axis=1)
    mini = int(plan["minimum_hauts_revenus_par_territoire"])
    for t in range(nt):
        if int(n_tj[t].sum()) < mini:
            # Minimum par territoire, réparti comme ses foyers estimés (pour encadrer son RFR moyen publié).
            n_tj[t] = np.maximum(n_tj[t], _plus_forts_restes(mini, ntj_est[t]))
    for t in range(nt):
        for j, c in enumerate(m.fines):
            if n_tj[t, j] > 0:
                strates.append(
                    Strate(
                        t,
                        TOP,
                        j,
                        c.borne_basse,
                        c.borne_haute,
                        c.rfr / c.nb_foyers,
                        int(n_tj[t, j]),
                        ntj_est[t, j] / n_tj[t, j],
                        c,
                    )
                )
    # Jusqu'à 100 000 € : minimum par cellule, le reste ∝ foyers et RFR.
    reste = int(plan["foyers"]) - int(n_tj.sum())
    cellules = [(t, k) for t in range(nt) for k in range(TOP)]
    mini_c = int(plan["minimum_par_cellule"])
    nf = np.array([m.tranches[t][k].nb_foyers for t, k in cellules])
    rf = np.array([m.tranches[t][k].rfr for t, k in cellules])
    a = float(plan["poids_effectif_foyers"])
    eff = mini_c + _plus_forts_restes(reste - mini_c * len(cellules), a * nf / nf.sum() + (1 - a) * rf / rf.sum())
    for (t, k), n in zip(cellules, eff, strict=True):
        c = m.tranches[t][k]
        strates.append(Strate(t, k, -1, c.borne_basse, c.borne_haute, c.rfr / c.nb_foyers, int(n), c.nb_foyers / n, c))
    strates.sort(key=lambda s: (s.territoire, s.tranche, s.fine))
    return strates


# ------------------------------------------------------------------------------------------- tirage


@dataclass
class Tirage:
    """Population tirée avant calage (une ligne par foyer, un foyer par ménage)."""

    territoire: np.ndarray
    strate_tranche: np.ndarray
    d: np.ndarray  # poids de sondage
    sit: np.ndarray
    enfants: np.ndarray
    t: np.ndarray
    l: np.ndarray  # noqa: E741
    nb65: np.ndarray
    s1: np.ndarray
    s2: np.ndarray
    p1: np.ndarray
    p2: np.ndarray
    x: np.ndarray
    c: np.ndarray
    complement: np.ndarray
    zone: np.ndarray
    rfr_cible: np.ndarray
    rfr: np.ndarray = field(default_factory=lambda: np.zeros(0))
    quarts: np.ndarray = field(default_factory=lambda: np.zeros(0))
    resolus: dict = field(default_factory=dict)


def tirer(gen: np.random.Generator, m: Marges, strates: list[Strate], structure: dict, leg: Legislation) -> Tirage:
    h = structure["hypotheses"]
    rel = structure["releves"]
    n = sum(s.effectif for s in strates)

    terr = np.concatenate([np.full(s.effectif, s.territoire) for s in strates])
    tranche = np.concatenate([np.full(s.effectif, s.tranche) for s in strates])
    d = np.concatenate([np.full(s.effectif, s.poids_sondage) for s in strates])
    r = np.concatenate([_tirer_rfr(gen, s.effectif, s.lo, s.hi, s.moyenne) for s in strates])
    lo = np.concatenate([np.full(s.effectif, s.lo) for s in strates])
    hi = np.concatenate([np.full(s.effectif, s.hi if s.hi is not None else 50 * s.lo) for s in strates])

    # Composition du revenu (proportions et montants publiés de la cellule).
    hc = h["composition_revenu"]
    ps, pp, ss, sp, so, po = (np.zeros(n) for _ in range(6))
    i0 = 0
    for s in strates:
        c = s.cellule_structure
        sl = slice(i0, i0 + s.effectif)
        ps[sl] = min(1.0, c.nb_salaires / c.nb_foyers)
        pp[sl] = min(1.0, c.nb_pensions / c.nb_foyers)
        ss[sl] = 0.9 * c.salaires / c.rfr
        sp[sl] = 0.9 * c.pensions / c.rfr
        so[sl] = max(float(hc["part_autres_min"]), 1.0 - ss[sl][0] - sp[sl][0])
        po[sl] = float(hc["p_autres_haut"] if s.tranche == TOP else hc["p_autres"])
        i0 += s.effectif
    # Présence de salaires et de pensions : tirage couplé (antithétique, qui minimise les foyers sans l'un
    # ni l'autre) avec la probabilité κ, indépendant sinon ; les proportions de la cellule sont conservées.
    u_s, u_p, u_k = gen.random(n), gen.random(n), gen.random(n)
    couple_sp = u_k < float(hc["couplage_salaires_pensions"])
    a_sal = u_s < ps
    a_pen = np.where(couple_sp, u_s > 1.0 - pp, u_p < pp)
    a_aut = (gen.random(n) < po) | (~a_sal & ~a_pen)
    z = gen.standard_normal((3, n))

    def bruit(k, sigma):
        return np.exp(sigma * z[k] - 0.5 * sigma * sigma)

    w_s = a_sal * ss / np.maximum(ps, 1e-9) * bruit(0, float(hc["ecart_type_log_salaires"]))
    w_p = a_pen * sp / np.maximum(pp, 1e-9) * bruit(1, float(hc["ecart_type_log_pensions"]))
    p_aut_eff = np.where(a_sal | a_pen, po, 1.0)
    w_o = a_aut * so / p_aut_eff * bruit(2, float(hc["ecart_type_log_autres"]))
    # Revenus nets a priori : part × RFR cible, avec un facteur par cellule publiée ajusté (proportionnellement,
    # par itérations) pour que salaires et pensions bruts (net / 0,9) visent les montants IRCOM de la cellule
    # (structure a priori, pas une marge). Salaires et pensions nets plafonnés à `plafond` × RFR ; les autres
    # revenus sont le résidu, négatif quand frais, charges ou déficits ramènent le RFR sous les revenus nets.
    tot = w_s + w_p + w_o
    sh_s, sh_p = w_s / tot, w_p / tot
    groupe = np.concatenate([np.full(s.effectif, gi) for gi, s in enumerate(strates)])
    cle: dict[int, int] = {}
    objets = []
    for s in strates:
        if id(s.cellule_structure) not in cle:
            cle[id(s.cellule_structure)] = len(objets)
            objets.append(s.cellule_structure)
    cellule = np.array([cle[id(s.cellule_structure)] for s in strates])[groupe]
    cibles_s = np.array([c.salaires for c in objets])
    cibles_p = np.array([c.pensions for c in objets])
    plafond = float(hc["plafond_salaires_pensions_sur_rfr"])
    f_s, f_p = np.ones(len(objets)), np.ones(len(objets))

    def nets():
        ns, np_ = sh_s * r * f_s[cellule], sh_p * r * f_p[cellule]
        tn = ns + np_
        k = np.where(tn > plafond * r, plafond * r / np.maximum(tn, 1e-9), 1.0)
        return ns * k, np_ * k

    for _ in range(int(hc["iterations_ajustement"])):
        ns, np_ = nets()
        brut_s = np.bincount(cellule, d * ns / 0.9, minlength=len(objets))
        brut_p = np.bincount(cellule, d * np_ / 0.9, minlength=len(objets))
        f_s = f_s * np.where(brut_s > 0, cibles_s / np.where(brut_s > 0, brut_s, 1.0), 1.0)
        f_p = f_p * np.where(brut_p > 0, cibles_p / np.where(brut_p > 0, brut_p, 1.0), 1.0)
    net_s, net_p = nets()
    retraite = a_pen & ~a_sal

    # Situation familiale.
    situ = rel["situation"]
    n_decl = float(sum(situ.values()))
    sd = float(d.sum())
    base = float(h["couple"]["pente"]) * (np.log(np.maximum(r, 1000)) - np.log(30000.0))
    a_c = _niveau_logit(d, base, (situ["marie"] + situ["pacse"]) / n_decl * sd)
    couple = gen.random(n) < _sigmoide(a_c + base)
    seul = ~couple
    fv = np.where(retraite, float(h["veuf"]["rapport_retraite"]), 1.0)
    part_veuf = situ["veuf"] / (situ["celibataire"] + situ["divorce"] + situ["veuf"])
    v = _niveau_lineaire(d[seul], fv[seul], part_veuf * float(d[seul].sum()))
    u_sit = gen.random(n)
    veuf = seul & (u_sit < np.minimum(1.0, v * fv))
    p_div = situ["divorce"] / (situ["celibataire"] + situ["divorce"])
    divorce = seul & ~veuf & (gen.random(n) < p_div)
    sit = np.full(n, CELIBATAIRE)
    sit[couple] = MARIE
    sit[veuf] = VEUF
    sit[divorce] = DIVORCE

    # Enfants à charge.
    he = h["enfants"]
    f = rel["enfants_mineurs_case_f"]["declarations"]
    j = rel["enfants_majeurs_rattaches_case_j"]["declarations"]
    n_enf = f + float(he["recouvrement_f_j"]) * j
    n_seul_enf = rel["parent_isole_case_t"] + rel["ne_vivant_pas_seul_case_n"]
    n_veuf_enf = float(he["part_veufs_avec_enfant"]) * situ["veuf"]
    n_couple_enf = n_enf - n_seul_enf - n_veuf_enf
    p_enf = np.zeros(n)
    p_enf[veuf] = float(he["part_veufs_avec_enfant"])
    cr, cn = couple & retraite, couple & ~retraite
    p_enf[cr] = float(he["p_enfant_couple_retraite"])
    cible = n_couple_enf / n_decl * sd - float(d[cr] @ p_enf[cr])
    p_enf[cn] = min(1.0, cible / float(d[cn].sum()))
    sr, sn = seul & ~veuf & retraite, seul & ~veuf & ~retraite
    p_enf[sr] = float(he["p_enfant_seul_retraite"])
    cible = n_seul_enf / n_decl * sd - float(d[sr] @ p_enf[sr])
    p_enf[sn] = min(1.0, cible / float(d[sn].sum()))
    a_enf = gen.random(n) < p_enf
    u_nb = gen.random(n)
    loi = np.where(
        couple[:, None], np.array(he["loi_nombre_couple"])[None, :], np.array(he["loi_nombre_seul"])[None, :]
    )
    enfants = np.where(a_enf, 1 + (u_nb[:, None] > np.cumsum(loi, axis=1)).sum(axis=1), 0).astype(np.int64)

    # Cases T et L.
    p_t = rel["parent_isole_case_t"] / n_seul_enf
    case_t = (sit == CELIBATAIRE) | (sit == DIVORCE)
    case_t &= (enfants >= 1) & (gen.random(n) < p_t)
    eligible_l = seul & (enfants == 0)
    fl = np.where((sit == DIVORCE) | (sit == VEUF), float(h["case_l"]["rapport_divorce_veuf"]), 1.0)
    lv = _niveau_lineaire(d[eligible_l], fl[eligible_l], rel["ancien_parent_isole_case_l"] / n_decl * sd)
    case_l = eligible_l & (gen.random(n) < np.minimum(1.0, lv * fl))

    # Âge (65 ans ou plus) des déclarants.
    ha = h["age_65_ans"]
    p1_age = np.where(
        retraite, ha["p_pensions_seules"], np.where(a_pen, ha["p_pensions_et_salaires"], ha["p_sans_pension"])
    )
    age1 = gen.random(n) < p1_age
    age2 = couple & (gen.random(n) < np.where(age1, ha["p_conjoint_si_declarant1"], ha["p_conjoint_sinon"]))
    nb65 = age1.astype(np.int64) + age2.astype(np.int64)

    # Partage entre déclarants d'un couple.
    hp = h["partage_couple"]
    cs, cp = couple & a_sal, couple & a_pen
    q_s = min(1.0, rel["salaires_declarant2_case_1bj"] / n_decl * sd / max(float(d[cs].sum()), 1e-9))
    q_p = min(1.0, rel["pensions_declarant2_case_1bs"] / n_decl * sd / max(float(d[cp].sum()), 1e-9))
    deux_s = cs & (gen.random(n) < q_s)
    deux_p = cp & (gen.random(n) < q_p)
    part_s = np.clip(float(hp["part_moyenne"]) + float(hp["ecart_type"]) * gen.standard_normal(n), 0.05, 0.95)
    part_p = np.clip(float(hp["part_moyenne"]) + float(hp["ecart_type"]) * gen.standard_normal(n), 0.05, 0.95)

    # Zone de réfaction outre-mer (département tiré selon les foyers publiés de la tranche).
    zone = np.zeros(n, dtype=np.int64)
    u_z = gen.random(n)
    for i in np.flatnonzero(np.array(m.outre_mer)[terr]):
        poids_z = np.array(m.zone_dom[int(tranche[i])])
        zone[i] = 1 if u_z[i] < poids_z[1] / (poids_z[1] + poids_z[2]) else 2

    # Montants bruts (net / 0,9, partagés entre déclarants), en euros entiers.
    def entier(v):
        return np.floor(v + 0.5).astype(np.int64)

    brut_s, brut_p = net_s / 0.9, net_p / 0.9
    s1 = entier(brut_s * np.where(deux_s, 1.0 - part_s, 1.0))
    s2 = entier(brut_s * np.where(deux_s, part_s, 0.0))
    p1 = entier(brut_p * np.where(deux_p, 1.0 - part_p, 1.0))
    p2 = entier(brut_p * np.where(deux_p, part_p, 0.0))
    # Foyer à RFR cible nul : salaire ou pension sous l'abattement minimal, pour garder sa présence.
    nul = r == 0
    s1 = np.where(nul & a_sal, 300, s1)
    p1 = np.where(nul & a_pen & ~a_sal, 300, p1)
    s2 = np.where(nul, 0, s2)
    p2 = np.where(nul, 0, p2)

    # Autres revenus positifs : partage entre barème et complément de RFR (part croissante avec le RFR).
    o_pos = np.where(nul, 0.0, np.maximum(r - net_s - net_p, 0.0))
    hcomp = h["complement_rfr"]
    base_phi = float(hcomp["pente"]) * (np.log(np.maximum(r, 1)) - np.log(1e6))
    cible_c = rel["complement_rfr_euros"] / n_decl * sd
    a_phi = _bissection(lambda a: float((d * o_pos) @ _sigmoide(a + base_phi)) - cible_c, -40.0, 40.0)
    c_rfr = np.minimum(entier(o_pos * _sigmoide(a_phi + base_phi)), r)
    zero = np.zeros(n, dtype=np.int64)

    # Autres revenus au barème : résidu entier tel que le RFR recalculé (FIS-001) atteigne la cible.
    def rfr_de(x_):
        return revenus(s1, s2, p1, p2, x_, zero, nb65, c_rfr, leg)[1]

    bas = -(s1 + s2 + p1 + p2) - 1  # RFR(bas) = complément ≤ cible
    haut = r + 2 * leg.m1 + 1  # RFR(haut) ≥ cible
    for _ in range(64):
        mi = (bas + haut) // 2
        ok = rfr_de(mi) >= r
        haut = np.where(ok, mi, haut)
        bas = np.where(ok, bas, mi)
    # haut : plus petit x de RFR ≥ cible ; bas = haut − 1 : RFR < cible (marche de l'abattement d'âge).
    r_haut, r_bas = rfr_de(haut), rfr_de(bas)
    prend_bas = (r_haut > hi) & (r_bas >= lo)
    x = np.where(nul, 0, np.where(prend_bas, bas, haut))
    rfr = np.where(nul, rfr_de(zero), np.where(prend_bas, r_bas, r_haut))

    t = Tirage(
        territoire=terr,
        strate_tranche=tranche,
        d=d,
        sit=sit,
        enfants=enfants,
        t=case_t,
        l=case_l,
        nb65=nb65,
        s1=s1,
        s2=s2,
        p1=p1,
        p2=p2,
        x=x,
        c=zero.copy(),
        complement=c_rfr,
        zone=zone,
        rfr_cible=r,
    )
    t.rfr = rfr
    t.quarts = parts_en_quarts(sit, enfants, case_t, case_l, leg)
    t.resolus = {
        "niveau_couple": a_c,
        "niveau_veuf": v,
        "p_enfant_couple_non_retraite": float(p_enf[cn][0]) if cn.any() else None,
        "p_enfant_seul_non_retraite": float(p_enf[sn][0]) if sn.any() else None,
        "niveau_case_l": lv,
        "p_declarant2_salaires": q_s,
        "p_declarant2_pensions": q_p,
        "niveau_complement": a_phi,
    }
    return t


# --------------------------------------------------------------------------------------------- calage


@dataclass
class Contrainte:
    marge: int  # 1 à 6
    libelle: str
    cible: float
    colonne: np.ndarray
    tolerance: float
    reference: float  # dénominateur de l'écart relatif
    indicatrice: np.ndarray | None = None  # marge 6 : foyers du dixième


@dataclass
class Fusion:
    territoire: str
    tranches: list[int]
    effectif: int


def _tranche_de(rfr: np.ndarray, cellules) -> np.ndarray:
    k = np.full(len(rfr), -1, dtype=np.int64)
    for i, c in enumerate(cellules):
        dedans = (rfr >= c.borne_basse) & ((rfr <= c.borne_haute) if c.borne_haute is not None else True)
        k[dedans] = i
    return k


def contraintes(m: Marges, tir: Tirage, tolerances: dict, seuil_fusion: int) -> tuple[list[Contrainte], list[Fusion]]:
    n = len(tir.rfr)
    rfr = tir.rfr.astype(np.float64)
    res: list[Contrainte] = []
    fusions: list[Fusion] = []
    # Marges 1 et 2 : territoire × tranche, fusion des cellules de moins de `seuil_fusion` foyers synthétiques.
    for ti, tid in enumerate(m.territoires):
        cells = m.tranches[ti]
        dans_t = tir.territoire == ti
        k = np.where(dans_t, _tranche_de(tir.rfr, cells), -1)
        if np.any(dans_t & (k < 0)):
            raise ValueError(f"{tid} : RFR hors des tranches publiées")
        groupes = [[kk] for kk in range(NB_TRANCHES)]
        changement = True
        while changement and len(groupes) > 1:
            changement = False
            for gi, g in enumerate(groupes):
                eff = int(np.count_nonzero(np.isin(k, g)))
                if eff < seuil_fusion:
                    cible = gi - 1 if gi > 0 else gi + 1
                    groupes[cible] = sorted(groupes[cible] + g)
                    del groupes[gi]
                    changement = True
                    break
        for g in groupes:
            dedans = np.isin(k, g).astype(np.float64)
            if len(g) > 1:
                fusions.append(Fusion(tid, [x + 1 for x in g], int(dedans.sum())))
            nom = f"{tid}, tranche{'s' if len(g) > 1 else ''} {'+'.join(str(x + 1) for x in g)}"
            nb = sum(cells[x].nb_foyers for x in g)
            rf = sum(cells[x].rfr for x in g)
            res.append(Contrainte(1, nom, nb, dedans, tolerances[1], nb))
            res.append(Contrainte(2, nom, rf, dedans * rfr, tolerances[2], rf))
    # Marge 3 : tranches fines nationales.
    j = _tranche_de(tir.rfr, m.fines)
    for jj, c in enumerate(m.fines):
        dedans = (j == jj).astype(np.float64)
        bas, haut = f"{c.borne_basse:,}".replace(",", "\u202f"), f"{c.borne_haute or 0:,}".replace(",", "\u202f")
        nom = f"{bas} € et plus" if c.borne_haute is None else f"{bas} à {haut} €"
        res.append(Contrainte(3, f"foyers {nom}", c.nb_foyers, dedans, tolerances[3], c.nb_foyers))
        res.append(Contrainte(3, f"RFR {nom}", c.rfr, dedans * rfr, tolerances[3], c.rfr))
    # Marges 4 et 5 : salaires et pensions par territoire.
    sal = (tir.s1 + tir.s2).astype(np.float64)
    pen = (tir.p1 + tir.p2).astype(np.float64)
    for ti, tid in enumerate(m.territoires):
        dans_t = (tir.territoire == ti).astype(np.float64)
        tot = m.totaux[ti]
        res.append(
            Contrainte(4, f"{tid} foyers salariés", tot.nb_salaires, dans_t * (sal > 0), tolerances[4], tot.nb_salaires)
        )
        res.append(Contrainte(4, f"{tid} salaires", tot.salaires, dans_t * sal, tolerances[4], tot.salaires))
        res.append(
            Contrainte(
                5, f"{tid} foyers pensionnés", tot.nb_pensions, dans_t * (pen > 0), tolerances[5], tot.nb_pensions
            )
        )
        res.append(Contrainte(5, f"{tid} pensions", tot.pensions, dans_t * pen, tolerances[5], tot.pensions))
    # Marge 6 : parts moyennes par dixième de RFR par part (dixièmes 2 à 10).
    parts = tir.quarts / 4.0
    dix = dixiemes(tir.rfr, tir.quarts, m.bornes_parts)
    for dd, pbar in sorted(m.parts_moyennes.items()):
        dedans = (dix == dd).astype(np.float64)
        res.append(Contrainte(6, f"dixième {dd}", 0.0, dedans * (parts - pbar), tolerances[6], pbar, dedans))
    assert all(len(c.colonne) == n for c in res)
    return res, fusions


def dixiemes(rfr: np.ndarray, quarts: np.ndarray, bornes: list[int]) -> np.ndarray:
    """Dixième national de RFR par part (1 à 10) selon les bornes publiées : RFR / parts ≥ borne → au-dessus."""
    rpp = 4.0 * np.asarray(rfr, dtype=np.float64) / np.asarray(quarts, dtype=np.float64)
    return 1 + np.searchsorted(np.array(bornes, dtype=np.float64), rpp, side="right")


def ecarts(contr: list[Contrainte], w: np.ndarray) -> list[tuple[Contrainte, float, float]]:
    """(contrainte, valeur obtenue, écart relatif) ; pour la marge 6, écart relatif de la moyenne des parts."""
    sortie = []
    for c in contr:
        v = float(c.colonne @ w)
        if c.indicatrice is not None:
            # Marge de rapport : écart relatif des parts moyennes du dixième à la valeur publiée.
            nb = float(c.indicatrice @ w)
            sortie.append(
                (c, c.reference + v / nb if nb > 0 else float("nan"), v / nb / c.reference if nb > 0 else float("inf"))
            )
        else:
            sortie.append((c, v, (v - c.cible) / c.reference))
    return sortie
