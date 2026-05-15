#!/usr/bin/env python3
"""
simulate_ipp.py — Estimation IPP belge

Calcule l'impôt des personnes physiques (IPP) belge sur base d'un revenu brut.
Barèmes indicatifs revenus 2025 / exercice d'imposition 2026.

USAGE
-----
CLI:
    python simulate_ipp.py --income 75000 --region brussels
    python simulate_ipp.py --income 50000 --region wallonia --children 2
    python simulate_ipp.py --income 100000 --frais-reels 12000

Module:
    from simulate_ipp import simulate_ipp
    result = simulate_ipp(gross_income=75000, region="brussels", children=0)

LIMITES
-------
- Barèmes indicatifs revenus 2025 / EI 2026 — à VÉRIFIER sur finances.belgium.be
  avant tout usage décisionnel
- Salarié isolé par défaut — pas de quotient conjugal automatique
- Forfait pro simplifié (calcul réel = dégressif par tranches, ce script
  approxime avec 30% jusqu'au plafond)
- Ignore : épargne pension, dons, titres-services, prêts hypothécaires,
  réductions régionales spécifiques, revenus immobiliers / mobiliers,
  revenus de remplacement, plus-values

ESTIMATION PÉDAGOGIQUE, PAS UN AVIS FISCAL.
"""

import argparse
import sys

# Make stdout UTF-8 where the platform allows it (Windows consoles default to
# cp1252 and would otherwise crash on accented output). errors="replace" keeps
# the script from ever aborting on an unencodable character.
for _stream in ("stdout", "stderr"):
    try:
        getattr(sys, _stream).reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

# ------------------------------------------------------------------
# Barèmes indicatifs revenus 2025 / EI 2026 — A VERIFIER
# ------------------------------------------------------------------

# Tranches d'imposition (seuil supérieur, taux)
BRACKETS_2025 = [
    (16_320, 0.25),     # 0 → 16 320 : 25%
    (28_800, 0.40),     # 16 320 → 28 800 : 40%
    (49_840, 0.45),     # 28 800 → 49 840 : 45%
    (float("inf"), 0.50),  # > 49 840 : 50%
]

QUOTITE_EXEMPTEE_BASE = 10_910

# Majoration quotité exemptée par enfants à charge (cumulatif)
# Revenus 2025 / EI 2026 — source Securex Fiscoliste 2026
QUOTITE_ENFANTS = {
    0: 0,
    1: 1_980,
    2: 5_110,
    3: 11_420,
    4: 18_470,
    # >4 : ajouter ~7050 € par enfant supplémentaire
}

# Forfait professionnel salarié — plafond (revenus 2025 / EI 2026)
FORFAIT_PRO_CAP = 5_930
FORFAIT_PRO_RATE_SIMPLIFIED = 0.30

# Centimes additionnels communaux — taux moyens indicatifs
ADDITIONNELS = {
    "brussels": 0.06,
    "bruxelles": 0.06,
    "wallonia": 0.08,
    "wallonie": 0.08,
    "flanders": 0.07,
    "flandre": 0.07,
}


def compute_tax_progressive(amount: float, brackets=BRACKETS_2025) -> float:
    """Apply progressive bracket tax to an amount."""
    if amount <= 0:
        return 0.0
    tax = 0.0
    previous_threshold = 0.0
    for threshold, rate in brackets:
        if amount <= previous_threshold:
            break
        amount_in_bracket = min(amount, threshold) - previous_threshold
        tax += amount_in_bracket * rate
        previous_threshold = threshold
        if amount <= threshold:
            break
    return tax


def _marginal_at(amount: float) -> float:
    """Get marginal rate at given amount."""
    for threshold, rate in BRACKETS_2025:
        if amount <= threshold:
            return rate
    return BRACKETS_2025[-1][1]


def simulate_ipp(
    gross_income: float,
    region: str = "brussels",
    children: int = 0,
    use_forfait: bool = True,
    professional_costs_real: float = 0,
) -> dict:
    """
    Estimate Belgian personal income tax (IPP).

    Returns dict with detailed breakdown.
    """
    additionnels_rate = ADDITIONNELS.get(region.lower(), 0.07)

    # Step 1: professional costs (forfait or real)
    if use_forfait:
        forfait = min(gross_income * FORFAIT_PRO_RATE_SIMPLIFIED, FORFAIT_PRO_CAP)
        professional_costs = forfait
    else:
        professional_costs = professional_costs_real

    # Step 2: taxable income
    taxable_income = max(0, gross_income - professional_costs)

    # Step 3: raw tax by bracket
    raw_tax = compute_tax_progressive(taxable_income)

    # Step 4: quotité exemptée (tax-free allowance, removed at low brackets)
    enfants_clamp = min(children, max(QUOTITE_ENFANTS.keys()))
    quotite = QUOTITE_EXEMPTEE_BASE + QUOTITE_ENFANTS[enfants_clamp]
    quotite_relief = compute_tax_progressive(quotite)

    # Step 5: federal net tax
    federal_tax = max(0, raw_tax - quotite_relief)

    # Step 6: communal additionnels
    communal_tax = federal_tax * additionnels_rate

    total_tax = federal_tax + communal_tax
    effective_rate = total_tax / gross_income if gross_income > 0 else 0

    return {
        "gross_income": gross_income,
        "region": region,
        "children": children,
        "professional_costs": professional_costs,
        "taxable_income": taxable_income,
        "raw_tax": raw_tax,
        "quotite_relief": quotite_relief,
        "federal_tax": federal_tax,
        "communal_additionnels_rate": additionnels_rate,
        "communal_tax": communal_tax,
        "total_tax": total_tax,
        "net_income": gross_income - total_tax,
        "effective_rate": effective_rate,
        "marginal_rate_top": _marginal_at(taxable_income),
    }


def print_result(r: dict) -> None:
    """Pretty-print a simulation result."""
    print("=" * 60)
    print("ESTIMATION IPP - revenus 2025 (EI 2026)")
    print("=" * 60)
    print(f"Région                           : {r['region']}")
    print(f"Enfants à charge                 : {r['children']}")
    print(f"Revenu brut                      : {r['gross_income']:>12,.2f} €")
    print(f"Frais professionnels (déduits)   : {r['professional_costs']:>12,.2f} €")
    print(f"Revenu imposable                 : {r['taxable_income']:>12,.2f} €")
    print()
    print(f"Impôt brut par tranches          : {r['raw_tax']:>12,.2f} €")
    print(f"- Réduction quotité exemptée     : {r['quotite_relief']:>12,.2f} €")
    print(f"= Impôt fédéral net              : {r['federal_tax']:>12,.2f} €")
    print(f"+ Add. communaux ({r['communal_additionnels_rate']*100:.1f}%)         : {r['communal_tax']:>12,.2f} €")
    print(f"= IMPÔT TOTAL ESTIMÉ             : {r['total_tax']:>12,.2f} €")
    print()
    print(f"Revenu net après IPP             : {r['net_income']:>12,.2f} €")
    print(f"Taux effectif                    : {r['effective_rate']*100:>11.2f} %")
    print(f"Taux marginal au sommet          : {r['marginal_rate_top']*100:>11.0f} %")
    print()
    print("[!] Barèmes indicatifs - vérifier sur finances.belgium.be")
    print("[!] Ignore cotis. sociales (indépendants), épargne pension,")
    print("    revenus immo/mobiliers, optimisations, etc.")
    print("[!] Estimation pédagogique, PAS un avis fiscal.")


def main():
    parser = argparse.ArgumentParser(description="Estimation IPP belge")
    parser.add_argument("--income", type=float, required=True,
                        help="Revenu brut annuel")
    parser.add_argument("--region", default="brussels",
                        choices=list(ADDITIONNELS.keys()))
    parser.add_argument("--children", type=int, default=0)
    parser.add_argument("--frais-reels", type=float, default=None,
                        help="Frais professionnels réels (sinon forfait)")
    args = parser.parse_args()

    if args.income < 0:
        parser.error("--income doit être >= 0 (revenu brut annuel)")
    if args.children < 0:
        parser.error("--children doit être >= 0")
    if args.frais_reels is not None and args.frais_reels < 0:
        parser.error("--frais-reels doit être >= 0")

    use_forfait = args.frais_reels is None
    result = simulate_ipp(
        gross_income=args.income,
        region=args.region,
        children=args.children,
        use_forfait=use_forfait,
        professional_costs_real=args.frais_reels or 0,
    )
    print_result(result)


if __name__ == "__main__":
    main()
