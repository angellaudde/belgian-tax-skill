#!/usr/bin/env python3
"""
vat_decision_tree.py - Arbre de décision TVA pour facturation cross-border (BE)

Détermine la TVA applicable et les mentions/obligations pour un fournisseur belge
selon le statut du client (B2B/B2C), son pays, le type de prestation, et le seuil
OSS pour les services numériques.

USAGE
-----
Mode interactif (recommandé) :
    python vat_decision_tree.py

Mode arguments :
    python vat_decision_tree.py --type service --client_status b2b \\
        --client_country FR --client_vat_valid yes

    python vat_decision_tree.py --type service --client_status b2c \\
        --client_country DE --digital yes --annual_b2c_eu_sales 12000

Module :
    from vat_decision_tree import determine_vat
    result = determine_vat(
        op_type="service",
        client_status="b2b",
        client_country="FR",
        client_vat_valid=True,
    )

LIMITES
-------
- Logique pour services principalement (focus SaaS). Biens couverts en surface.
- N'aborde pas : régime particulier antiquités/voyages/agence,
  triangulation, importations, exonérations spécifiques (médical, financier),
  TVA sur services immobiliers (lieu = situation du bien), événementiel,
  transport, restauration sur place, etc.
- N'inclut pas le calcul du montant TVA - donne la règle, pas le chiffre.

À VÉRIFIER cas par cas avec un comptable agréé ITAA pour les situations
non standard. PAS un avis fiscal.
"""

import argparse
import sys

for _stream in ("stdout", "stderr"):
    try:
        getattr(sys, _stream).reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

EU_COUNTRIES = {
    "AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR",
    "DE", "GR", "EL", "HU", "IE", "IT", "LV", "LT", "LU", "MT",
    "NL", "PL", "PT", "RO", "SK", "SI", "ES", "SE",
}

OSS_THRESHOLD_EUR = 10_000


def determine_vat(
    op_type: str,            # "service" | "good"
    client_status: str,      # "b2b" | "b2c"
    client_country: str,     # ISO 3166-1 alpha-2 code
    client_vat_valid: bool = False,
    is_digital_service: bool = True,  # for SaaS / streaming / e-learning: True
    annual_b2c_eu_sales_eur: float = 0.0,
) -> dict:
    """
    Determine VAT treatment for a Belgian supplier.

    Returns dict with: scenario, vat_to_charge, invoice_mention,
    reporting_grid, additional_obligations, notes.
    """
    if not client_country:
        raise ValueError(
            "client_country est requis (code ISO 3166-1 alpha-2, ex. FR)"
        )
    cc = client_country.upper()
    is_eu = cc in EU_COUNTRIES
    is_be = cc == "BE"

    result = {
        "scenario": "",
        "vat_to_charge": None,
        "invoice_mention": None,
        "reporting_grid": None,
        "additional_obligations": [],
        "notes": [],
    }

    # --- BIENS ---
    if op_type == "good":
        result["scenario"] = "Livraison de biens (couverte en surface ici)"
        result["notes"].append(
            "Pour les biens, les règles diffèrent (livraisons intracom, ventes à "
            "distance B2C, importations, exportations). Consulter references/tva.md "
            "ou un comptable."
        )
        if is_be:
            result["vat_to_charge"] = "21% BE (taux normal - ou 6/12% selon le bien)"
        elif is_eu and client_status == "b2b" and client_vat_valid:
            result["vat_to_charge"] = "0% - livraison intracom exonérée"
            result["invoice_mention"] = "Livraison intracommunautaire exonérée – Art. 39bis CTVA"
            result["reporting_grid"] = "Grille 46"
            result["additional_obligations"].append("Relevé intracom + preuve de transport")
        elif not is_eu:
            result["vat_to_charge"] = "0% - exportation hors UE"
            result["invoice_mention"] = "Exportation – Art. 39 CTVA"
            result["additional_obligations"].append("Conserver document douanier d'export (DAU)")
        else:
            result["notes"].append(
                "B2C intra-UE biens : régime ventes à distance + seuil OSS biens - règles spécifiques."
            )
        return result

    # --- SERVICES ---
    if op_type != "service":
        result["scenario"] = f"Type d'opération inconnu : {op_type}"
        return result

    # B2B
    if client_status == "b2b":
        if not client_vat_valid:
            result["scenario"] = "Client se prétend B2B mais n° TVA non vérifié/valide"
            result["vat_to_charge"] = "21% BE par défaut (traiter comme B2C)"
            result["notes"].append(
                "[!]Sans n° TVA valide vérifié sur VIES, NE PAS appliquer "
                "l'autoliquidation - l'administration peut refacturer la TVA belge "
                "si tu autoliquides à tort."
            )
            result["notes"].append(
                "Action : vérifier le n° TVA sur ec.europa.eu/taxation_customs/vies/ "
                "et conserver la preuve (capture/PDF datée)."
            )
            return result

        if is_be:
            result["scenario"] = "Service B2B -> client BE"
            result["vat_to_charge"] = "21% BE (taux normal)"
            result["reporting_grid"] = "Grille 03"
        elif is_eu:
            result["scenario"] = f"Service B2B intra-UE -> client {cc} (autoliquidation)"
            result["vat_to_charge"] = "0% - autoliquidation chez le client"
            result["invoice_mention"] = "Autoliquidation – Article 21, §2 du Code TVA"
            result["reporting_grid"] = "Grille 44"
            result["additional_obligations"].append(
                "Relevé intracommunautaire trimestriel obligatoire (avec n° TVA client)"
            )
            result["additional_obligations"].append(
                "Vérifier n° TVA client sur VIES + conserver la preuve"
            )
        else:
            result["scenario"] = f"Service B2B hors UE -> client {cc}"
            result["vat_to_charge"] = "0% - hors champ TVA belge (lieu = pays client)"
            result["invoice_mention"] = "Service localisé hors UE – Hors champ TVA belge"
            result["notes"].append(
                f"Vérifier si une obligation TVA/GST locale existe au {cc} (rare pour les services pros mais existe : ex. GST Australie, sales tax US par État)."
            )
        return result

    # B2C
    if client_status == "b2c":
        if is_be:
            result["scenario"] = "Service B2C -> particulier BE"
            result["vat_to_charge"] = "21% BE"
            result["reporting_grid"] = "Grille 03"
            return result

        if is_eu:
            if is_digital_service:
                if annual_b2c_eu_sales_eur < OSS_THRESHOLD_EUR:
                    result["scenario"] = (
                        f"Service numérique B2C -> particulier UE ({cc}) - sous seuil "
                        f"{OSS_THRESHOLD_EUR:,} €"
                    )
                    result["vat_to_charge"] = "21% BE (tant que sous le seuil OSS)"
                    result["reporting_grid"] = "Grille 03"
                    result["notes"].append(
                        f"Si tu dépasses {OSS_THRESHOLD_EUR:,} € cumulés UE en cours "
                        "d'année, bascule en OSS dès le franchissement."
                    )
                    result["notes"].append(
                        "Option : choisir OSS volontairement (engagement minimum 2 ans)."
                    )
                else:
                    result["scenario"] = (
                        f"Service numérique B2C -> particulier UE ({cc}) - OSS obligatoire"
                    )
                    result["vat_to_charge"] = f"Taux TVA du pays consommateur ({cc})"
                    result["reporting_grid"] = "Déclaration OSS trimestrielle (séparée d'Intervat)"
                    result["additional_obligations"].append(
                        "Inscription Intervat -> régime Union OSS"
                    )
                    result["additional_obligations"].append(
                        "Paiement consolidé en EUR au SPF Finances qui répartit"
                    )
                    result["additional_obligations"].append(
                        "Identification du pays du client (2 indices concordants : IP, "
                        "adresse facturation, BIN bancaire, etc.)"
                    )
            else:
                result["scenario"] = f"Service classique (non numérique) B2C UE -> {cc}"
                result["vat_to_charge"] = "21% BE (règle générale : lieu = prestataire)"
                result["notes"].append(
                    "Vérifier dérogations : immobilier (lieu = situation du bien), "
                    "événementiel/billetterie (lieu = événement), transport, "
                    "restauration, services personnels accessoires."
                )
        else:
            result["scenario"] = f"Service B2C hors UE -> particulier {cc}"
            if is_digital_service:
                result["vat_to_charge"] = "Hors champ TVA belge"
                result["notes"].append(
                    f"[!]Vérifier obligation TVA/GST locale au {cc} (ex. sales tax US "
                    "par État, GST Australie, GST Inde, JCT Japon, etc.) - beaucoup de "
                    "pays imposent désormais une obligation pour les services "
                    "numériques importés."
                )
            else:
                result["vat_to_charge"] = "21% BE (règle générale)"
                result["notes"].append(
                    "Vérifier exceptions selon le type de service."
                )

    return result


def print_result(r: dict) -> None:
    """Pretty-print a determination result."""
    print("=" * 64)
    print(f"SCÉNARIO : {r['scenario']}")
    print("=" * 64)
    if r["vat_to_charge"]:
        print(f"TVA à facturer       : {r['vat_to_charge']}")
    if r["invoice_mention"]:
        print(f"Mention facture      : {r['invoice_mention']}")
    if r["reporting_grid"]:
        print(f"Reporting            : {r['reporting_grid']}")
    if r["additional_obligations"]:
        print("Obligations sup.     :")
        for obligation in r["additional_obligations"]:
            print(f"   *{obligation}")
    if r["notes"]:
        print("Notes :")
        for note in r["notes"]:
            print(f"   *{note}")
    print()
    print("[!] Arbre indicatif - vérifier cas particuliers et exceptions.")
    print("[!] Estimation pédagogique, PAS un avis fiscal.")


def interactive() -> None:
    """Interactive Q&A mode."""
    print("Arbre de décision TVA - Fournisseur belge")
    print("-" * 42)
    op_type = input("Type d'opération (service/good) [service] : ").strip().lower() or "service"
    client_status = input("Statut client (b2b/b2c) [b2b] : ").strip().lower() or "b2b"
    client_country = (input("Pays client (code ISO ex. FR, DE, US) [FR] : ").strip().upper() or "FR")

    client_vat_valid = False
    if client_status == "b2b":
        ans = (input("N° TVA client vérifié sur VIES ? (y/n) [y] : ").strip().lower() or "y")
        client_vat_valid = ans.startswith("y")

    is_digital = True
    annual_sales = 0.0
    if client_status == "b2c" and client_country != "BE" and op_type == "service":
        ans = (input("Service numérique (SaaS, ebook, streaming) ? (y/n) [y] : ").strip().lower() or "y")
        is_digital = ans.startswith("y")
        if is_digital and client_country in EU_COUNTRIES:
            raw = input(f"Ventes B2C intra-UE cumulées dans l'année (€) [0] : ").strip() or "0"
            try:
                annual_sales = float(raw)
            except ValueError:
                annual_sales = 0.0

    result = determine_vat(
        op_type=op_type,
        client_status=client_status,
        client_country=client_country,
        client_vat_valid=client_vat_valid,
        is_digital_service=is_digital,
        annual_b2c_eu_sales_eur=annual_sales,
    )
    print()
    print_result(result)


def main():
    parser = argparse.ArgumentParser(description="Arbre de décision TVA cross-border")
    parser.add_argument("--type", choices=["service", "good"])
    parser.add_argument("--client_status", choices=["b2b", "b2c"])
    parser.add_argument("--client_country")
    parser.add_argument("--client_vat_valid", choices=["yes", "no"])
    parser.add_argument("--digital", choices=["yes", "no"], default="yes")
    parser.add_argument("--annual_b2c_eu_sales", type=float, default=0.0)
    args = parser.parse_args()

    if not args.type:
        interactive()
        return

    missing = [n for n in ("client_status", "client_country")
               if getattr(args, n) is None]
    if missing:
        parser.error(
            "en mode arguments, --client_status et --client_country sont "
            "requis (ou lancez sans --type pour le mode interactif). "
            "Manquant : " + ", ".join("--" + m for m in missing)
        )

    result = determine_vat(
        op_type=args.type,
        client_status=args.client_status,
        client_country=args.client_country,
        client_vat_valid=(args.client_vat_valid == "yes"),
        is_digital_service=(args.digital == "yes"),
        annual_b2c_eu_sales_eur=args.annual_b2c_eu_sales,
    )
    print_result(result)


if __name__ == "__main__":
    main()
