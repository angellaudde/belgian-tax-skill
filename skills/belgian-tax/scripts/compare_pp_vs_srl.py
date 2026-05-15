#!/usr/bin/env python3
"""
compare_pp_vs_srl.py — Comparaison statut indépendant PP vs SRL

Compare la charge fiscale + sociale entre :
- Personne physique (PP, indépendant)
- SRL avec rémunération + distribution dividende ordinaire
- SRL avec rémunération + réserve de liquidation (distribuée après 5 ans)

USAGE
-----
CLI:
    python compare_pp_vs_srl.py --benefice 100000
    python compare_pp_vs_srl.py --benefice 80000 --remuneration 45000
    python compare_pp_vs_srl.py --benefice 150000 --remuneration 50000 --region wallonia

Module:
    from compare_pp_vs_srl import simulate_pp, simulate_srl

LIMITES MAJEURES
----------------
- Indépendant principal célibataire, sans enfants, Bruxelles par défaut
- ISOC : 20% PME jusqu'à 100k SOUS condition rémunération minimale 50k€
        (sinon 25% sur tout). Rém. min indexée annuellement depuis EI 2026.
        ATN plafonnés à 20% de la rém. (max 10k€).
- Cotisations sociales indép. (barème 2026, 2 tranches + plafond) :
  - 20,5% jusqu'à 75 024,54 €
  - 14,16% entre 75 024,54 € et 110 562,42 €
  - 0% au-delà de 110 562,42 € (plafond absolu)
  - Ignore frais de caisse (~3-4%)
- Réserve de liquidation (régime depuis 29/07/2025) :
  - Nouvelles réserves (constituées >= 1/1/2026) : 10% cotis. + 3 ans d'attente + 6,5% PM
  - Anciennes réserves (pré-2026) : option entre 5 ans/5% (ancien) ou 3 ans/6,5% (nouveau)
- IGNORE : ATN/VAA, EIP, PLCI, VVPRbis, coûts comptables récurrents,
  versements anticipés, déductions spécifiques, frais réels divers,
  caisse sociale, RDT, DPI, droits d'auteur, etc.
- ⚠️ VEILLE : la loi-programme 2026 (vote attendu autour du 20/05/2026) prévoit
  un relèvement potentiel des taux (réserve liq → 9,8% PM, VVPRbis → 18%).
  À vérifier avant toute décision.

À VALIDER IMPÉRATIVEMENT avec un comptable agréé ITAA.
Cette simulation est pédagogique — PAS un avis fiscal.
"""

import argparse
import sys

for _stream in ("stdout", "stderr"):
    try:
        getattr(sys, _stream).reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

from simulate_ipp import (
    BRACKETS_2025,
    QUOTITE_EXEMPTEE_BASE,
    QUOTITE_ENFANTS,
    ADDITIONNELS,
    compute_tax_progressive,
)

# ------------------------------------------------------------------
# Cotisations sociales indépendants — barème 2026
# (cotisations dues sur les revenus de l'année — pas de décalage fiscal)
# 2025 : plafond T1 = 73 447,52 ; T2 = 108 238,40 ; min = 17 008,88
# 2026 : plafond T1 = 75 024,54 ; T2 = 110 562,42 ; min = 17 374,08
# ------------------------------------------------------------------
COTIS_SOCIAL_RATE_T1 = 0.205      # 20,5% sur première tranche
COTIS_SOCIAL_CAP_T1 = 75_024.54   # plafond intermédiaire (2026)
COTIS_SOCIAL_RATE_T2 = 0.1416     # 14,16% sur tranche intermédiaire
COTIS_SOCIAL_CAP_T2 = 110_562.42  # plafond absolu (2026)
COTIS_SOCIAL_MIN_REVENU = 17_374.08  # revenu minimum activité principale (2026)
# Au-delà de COTIS_SOCIAL_CAP_T2 : 0% (plafonnement total)

# ------------------------------------------------------------------
# ISOC — indicatif EI 2026 (loi-programme du 22/12/2023)
# ------------------------------------------------------------------
ISOC_PME_RATE = 0.20
ISOC_PME_TRANCHE = 100_000
ISOC_RATE_NORMAL = 0.25
REMUNERATION_MIN_PME = 50_000  # depuis EI 2026 (était 45 000 avant), indexé annuellement
                                # ATN plafonnés à 20% (max 10 000 €)

# ------------------------------------------------------------------
# Précompte mobilier — réforme loi-programme du 18/07/2025
# ------------------------------------------------------------------
PM_RATE_NORMAL = 0.30

# Réserve de liquidation : régime depuis 29/07/2025
# - Réserves constituées AVANT 1/1/2026 : option entre 5 ans/5% et 3 ans/6,5%
# - Réserves constituées À PARTIR 1/1/2026 : 3 ans/6,5% obligatoire
RESERVE_LIQ_COTISATION = 0.10   # immédiate, inchangée
RESERVE_LIQ_PM_LEGACY_5Y = 0.05  # pour réserves PRÉ-2026, option 5 ans
RESERVE_LIQ_PM_NEW_3Y = 0.065    # nouveau régime, après 3 ans
RESERVE_LIQ_PM_EARLY = 0.30      # rupture délai pour nouvelles réserves (était 20%)


def compute_social_contributions(net_income: float) -> float:
    """
    Cotisations sociales indépendant à titre principal (barème 2026).

    Logique à 2 tranches + plafond absolu :
    - Tranche 1 : 20,5% jusqu'à 75 024,54 €
    - Tranche 2 : 14,16% entre 75 024,54 € et 110 562,42 €
    - Au-delà de 110 562,42 € : 0% (plafond absolu)

    Note : ignore le minimum (17 374,08 €) — applicable seulement aux
    indépendants principaux établis. Pour un calcul fin, intégrer aussi
    les frais de caisse (~3-4%).
    """
    revenu = max(0, net_income)
    if revenu <= COTIS_SOCIAL_CAP_T1:
        return revenu * COTIS_SOCIAL_RATE_T1
    elif revenu <= COTIS_SOCIAL_CAP_T2:
        cotis_t1 = COTIS_SOCIAL_CAP_T1 * COTIS_SOCIAL_RATE_T1
        cotis_t2 = (revenu - COTIS_SOCIAL_CAP_T1) * COTIS_SOCIAL_RATE_T2
        return cotis_t1 + cotis_t2
    else:
        cotis_t1 = COTIS_SOCIAL_CAP_T1 * COTIS_SOCIAL_RATE_T1
        cotis_t2 = (COTIS_SOCIAL_CAP_T2 - COTIS_SOCIAL_CAP_T1) * COTIS_SOCIAL_RATE_T2
        return cotis_t1 + cotis_t2  # plafonné


def _ipp_isolated(taxable_income: float, region: str, children: int = 0) -> float:
    """Compute IPP for isolated taxpayer with no children by default."""
    raw_tax = compute_tax_progressive(taxable_income)
    enfants_clamp = min(children, max(QUOTITE_ENFANTS.keys()))
    quotite = QUOTITE_EXEMPTEE_BASE + QUOTITE_ENFANTS[enfants_clamp]
    quotite_relief = compute_tax_progressive(quotite)
    federal_tax = max(0, raw_tax - quotite_relief)
    additionnels = ADDITIONNELS.get(region.lower(), 0.07)
    return federal_tax * (1 + additionnels)


def simulate_pp(benefice_brut: float, region: str = "brussels", children: int = 0) -> dict:
    """Indépendant personne physique."""
    if benefice_brut <= 0:
        raise ValueError("benefice_brut doit être > 0")
    cotis_sociales = compute_social_contributions(benefice_brut)
    revenu_imposable = max(0, benefice_brut - cotis_sociales)

    ipp_total = _ipp_isolated(revenu_imposable, region, children)

    total_charges = ipp_total + cotis_sociales
    net_in_pocket = benefice_brut - total_charges

    return {
        "scenario": "PP (indépendant)",
        "benefice_brut": benefice_brut,
        "cotis_sociales": cotis_sociales,
        "revenu_imposable": revenu_imposable,
        "ipp_total": ipp_total,
        "total_charges": total_charges,
        "net_in_pocket": net_in_pocket,
        "effective_rate": total_charges / benefice_brut if benefice_brut > 0 else 0,
    }


def simulate_srl(
    benefice_brut: float,
    remuneration: float,
    region: str = "brussels",
    children: int = 0,
    distribution_mode: str = "reserve_liq",
) -> dict:
    """
    SRL avec rémunération dirigeant + distribution.

    distribution_mode : 'dividend_normal' | 'reserve_liq' | 'retain'
    """
    if benefice_brut <= 0:
        raise ValueError("benefice_brut doit être > 0")
    if remuneration < 0:
        raise ValueError("remuneration doit être >= 0")
    if remuneration > benefice_brut:
        raise ValueError(
            "remuneration ne peut pas dépasser benefice_brut "
            "(une SRL ne verse pas plus que son bénéfice)"
        )
    # 1. Cotis sociales du dirigeant sur sa rémunération
    cotis = compute_social_contributions(remuneration)
    revenu_imposable_dir = max(0, remuneration - cotis)
    ipp_dir = _ipp_isolated(revenu_imposable_dir, region, children)
    net_via_rem = remuneration - cotis - ipp_dir

    # 2. Bénéfice société après rémunération (la rém est une charge)
    benefice_soc = max(0, benefice_brut - remuneration)

    # 3. ISOC — conditionnel à la rém minimale
    eligible_pme = remuneration >= REMUNERATION_MIN_PME
    if eligible_pme:
        tranche_basse = min(benefice_soc, ISOC_PME_TRANCHE)
        tranche_haute = max(0, benefice_soc - ISOC_PME_TRANCHE)
        isoc = tranche_basse * ISOC_PME_RATE + tranche_haute * ISOC_RATE_NORMAL
    else:
        isoc = benefice_soc * ISOC_RATE_NORMAL

    benefice_apres_isoc = benefice_soc - isoc

    # 4. Distribution
    if distribution_mode == "dividend_normal":
        cotis_reserve = 0.0
        precompte_mob = benefice_apres_isoc * PM_RATE_NORMAL
        net_distribue = benefice_apres_isoc - precompte_mob
        note = "Dividende ordinaire (PM 30%)"
    elif distribution_mode == "reserve_liq":
        # Régime PAR DÉFAUT pour réserves constituées à partir 1/1/2026
        # 3 ans d'attente, PM 6,5%, charge totale ~15%
        cotis_reserve = benefice_apres_isoc * RESERVE_LIQ_COTISATION
        base_distribuable = benefice_apres_isoc - cotis_reserve
        precompte_mob = base_distribuable * RESERVE_LIQ_PM_NEW_3Y
        net_distribue = base_distribuable - precompte_mob
        note = "Réserve de liquidation nouveau régime (3 ans, 6,5% PM, charge ~15%)"
    elif distribution_mode == "reserve_liq_legacy":
        # Pour réserves PRÉ-2026 distribuées après 5 ans (ancien régime maintenu)
        cotis_reserve = benefice_apres_isoc * RESERVE_LIQ_COTISATION
        base_distribuable = benefice_apres_isoc - cotis_reserve
        precompte_mob = base_distribuable * RESERVE_LIQ_PM_LEGACY_5Y
        net_distribue = base_distribuable - precompte_mob
        note = "Réserve de liquidation ancien régime (5 ans, 5% PM, charge ~13,64%) — réserves pré-2026 uniquement"
    elif distribution_mode == "retain":
        cotis_reserve = 0.0
        precompte_mob = 0.0
        net_distribue = 0.0
        note = "Bénéfice retenu en société (non distribué)"
    else:
        raise ValueError(f"Unknown distribution_mode: {distribution_mode}")

    # 5. Total dans la poche
    net_in_pocket = net_via_rem + net_distribue
    total_charges = benefice_brut - net_in_pocket

    return {
        "scenario": f"SRL — {note}",
        "benefice_brut": benefice_brut,
        "remuneration_brute": remuneration,
        "cotis_sociales_dirigeant": cotis,
        "ipp_dirigeant": ipp_dir,
        "net_dirigeant_via_rem": net_via_rem,
        "benefice_societe_apres_rem": benefice_soc,
        "isoc": isoc,
        "isoc_taux_reduit_applique": eligible_pme,
        "cotis_reserve_liq": cotis_reserve,
        "precompte_mobilier": precompte_mob,
        "net_distribue": net_distribue,
        "total_charges": total_charges,
        "net_in_pocket": net_in_pocket,
        "effective_rate": total_charges / benefice_brut if benefice_brut > 0 else 0,
    }


def print_comparison(pp: dict, srl_div: dict, srl_res: dict) -> None:
    """Print side-by-side comparison."""
    benefice = pp["benefice_brut"]
    print("=" * 72)
    print(f"COMPARAISON PP vs SRL - Bénéfice brut de référence : {benefice:,.0f} €")
    print("Revenus 2025 / EI 2026 - barèmes et taux indicatifs")
    print("=" * 72)
    print()
    print(f"{'':<32} {'PP':>12} {'SRL+Div':>12} {'SRL+Rés.Liq':>14}")
    print("-" * 72)
    print(f"{'Cotis. sociales':<32} {pp['cotis_sociales']:>12,.0f} "
          f"{srl_div['cotis_sociales_dirigeant']:>12,.0f} "
          f"{srl_res['cotis_sociales_dirigeant']:>14,.0f}")
    print(f"{'IPP dirigeant':<32} {pp['ipp_total']:>12,.0f} "
          f"{srl_div['ipp_dirigeant']:>12,.0f} "
          f"{srl_res['ipp_dirigeant']:>14,.0f}")
    print(f"{'ISOC':<32} {'-':>12} "
          f"{srl_div['isoc']:>12,.0f} "
          f"{srl_res['isoc']:>14,.0f}")
    print(f"{'Cotis. réserve liq.':<32} {'-':>12} {'-':>12} "
          f"{srl_res['cotis_reserve_liq']:>14,.0f}")
    print(f"{'Précompte mobilier':<32} {'-':>12} "
          f"{srl_div['precompte_mobilier']:>12,.0f} "
          f"{srl_res['precompte_mobilier']:>14,.0f}")
    print("-" * 72)
    print(f"{'CHARGES TOTALES':<32} {pp['total_charges']:>12,.0f} "
          f"{srl_div['total_charges']:>12,.0f} "
          f"{srl_res['total_charges']:>14,.0f}")
    print(f"{'NET EN POCHE':<32} {pp['net_in_pocket']:>12,.0f} "
          f"{srl_div['net_in_pocket']:>12,.0f} "
          f"{srl_res['net_in_pocket']:>14,.0f}")
    print(f"{'Taux effectif':<32} {pp['effective_rate']*100:>11.1f}% "
          f"{srl_div['effective_rate']*100:>11.1f}% "
          f"{srl_res['effective_rate']*100:>13.1f}%")
    print()
    if not srl_div["isoc_taux_reduit_applique"]:
        print(f"[!] Rémunération < {REMUNERATION_MIN_PME:,} € -> ISOC 25% (pas taux PME 20%)")
    print("[!] Simulation ignore : ATN/VAA, EIP, PLCI, VVPRbis, RDT, DPI,")
    print("    coûts comptables (~2-5k€/an), versements anticipés, etc.")
    print("[!] À VALIDER avec un comptable agréé ITAA pour ton cas précis.")


def main():
    parser = argparse.ArgumentParser(description="Comparaison PP vs SRL")
    parser.add_argument("--benefice", type=float, required=True,
                        help="Bénéfice brut annuel (avant rémunération/charges)")
    parser.add_argument("--remuneration", type=float, default=None,
                        help=f"Rémunération dirigeant SRL (default: {REMUNERATION_MIN_PME})")
    parser.add_argument("--region", default="brussels",
                        choices=list(ADDITIONNELS.keys()))
    parser.add_argument("--children", type=int, default=0)
    args = parser.parse_args()

    rem = args.remuneration if args.remuneration is not None else REMUNERATION_MIN_PME

    if args.benefice <= 0:
        parser.error("--benefice doit être > 0 (bénéfice brut annuel)")
    if rem < 0:
        parser.error("--remuneration doit être >= 0")
    if rem > args.benefice:
        parser.error(
            f"la rémunération ({rem:,.0f} €) dépasse le bénéfice "
            f"({args.benefice:,.0f} €) — une SRL ne peut pas verser plus que "
            f"son bénéfice. Précisez --remuneration <= --benefice"
        )

    pp = simulate_pp(args.benefice, region=args.region, children=args.children)
    srl_div = simulate_srl(args.benefice, rem, region=args.region,
                            children=args.children, distribution_mode="dividend_normal")
    srl_res = simulate_srl(args.benefice, rem, region=args.region,
                            children=args.children, distribution_mode="reserve_liq")

    print_comparison(pp, srl_div, srl_res)


if __name__ == "__main__":
    main()
