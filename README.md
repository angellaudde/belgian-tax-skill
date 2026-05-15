# belgian-tax — Claude skill for Belgian taxation 🇧🇪

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Skill version](https://img.shields.io/badge/skill-v1.0.0-blue.svg)](CHANGELOG.md)
[![Status](https://img.shields.io/badge/⚠️-not%20tax%20advice-red.svg)](DISCLAIMER.md)
[![Lang](https://img.shields.io/badge/lang-FR%20%7C%20NL%20%7C%20EN-success.svg)](#scope)

A practical [Claude](https://claude.com/claude-code) **Agent Skill** for Belgian
tax questions — personal income tax (IPP/PB), corporate tax (ISOC/VenB), VAT
(TVA/BTW), self-employed social contributions (INASTI/RSVZ), the 2025–2026
reforms, plus three Python calculators. It answers in the user's language
(French, Dutch, or English), is assumption-first, and routes to the right
reference doc on demand. Built for founders/independents and their day-to-day
Belgian tax setup, with a focus on cross-border EU SaaS.

> ## ⚠️ This is not tax advice
> Educational, **indicative** estimates only — **not** tax, legal or accounting
> advice and **not** a substitute for a chartered Belgian accountant/tax adviser
> (**ITAA**). Bundled figures target **income year 2025 / assessment year 2026**
> and **will become outdated**. Several **2026 program-law** measures were still
> **draft, not voted, not published in the Moniteur belge** as of 2026-05-15 and
> are flagged as such. Always confirm current law on
> [finances.belgium.be](https://finances.belgium.be) and validate material
> decisions with a professional. Full text: [DISCLAIMER.md](DISCLAIMER.md).

---

## Scope

**Covered:** IPP/PB (barèmes, frais pro, quotient conjugal, précompte pro),
ISOC/VenB (taux PME, rémunération min. dirigeant, réserve de liquidation,
VVPRbis, DPI, RDT), TVA/BTW (territorialité B2B/B2C, OSS/IOSS, franchise,
Peppol), cotisations indépendants INASTI/RSVZ (principal/complémentaire, PLCI/
EIP), précomptes mobilier/immobilier, droits d'enregistrement/succession/
donation (régionalisés), the fiscal calendar, the 2025–2026 reforms, and a
full FR↔NL glossary. Trilingual (FR default, NL with official terms, EN).

**Out of scope** (the skill says so and redirects): bookkeeping/accounting
entries, full payroll gross-to-net, labour/company law drafting, GDPR/IP/
commercial contracts, and foreign tax internals (it flags foreign exposure but
defers to a local adviser). It refuses fraud/evasion and never files anything.

## Install

### A. As a Claude Code plugin (recommended)

```text
/plugin marketplace add angellaudde/belgian-tax-skill
/plugin install belgian-tax
```

Then just ask a Belgian tax question (see [Usage](#usage)). Update later with
`/plugin marketplace update belgian-tax-marketplace`.

### B. Manual local install (personal skill)

Copy the skill folder into your personal skills directory — Claude Code
auto-discovers it, no settings change needed:

```bash
# macOS / Linux
cp -r skills/belgian-tax ~/.claude/skills/belgian-tax

# Windows (PowerShell)
Copy-Item -Recurse skills\belgian-tax "$env:USERPROFILE\.claude\skills\belgian-tax"
```

### C. claude.ai (Agent Skills upload)

Download the `belgian-tax.skill` asset from the
[latest release](https://github.com/angellaudde/belgian-tax-skill/releases) and
upload it in claude.ai → Settings → Capabilities → Skills. (The `.skill` zip is
the claude.ai format; Claude Code uses options A or B.)

## Usage

Once installed the skill triggers automatically on Belgian tax wording in any
of the three languages, e.g.:

- *"Je facture une société française depuis Bruxelles, TVA ?"*
- *"PP ou SRL pour 120k de bénéfice ?"*
- *"btw op intracommunautaire diensten?"*
- *"How much IPP on 75k as an employee in Brussels (income 2025)?"*

It can also run the bundled calculators. All three are stdlib-only Python 3
(no dependencies), safe on a default Windows console, and print a
"pedagogical estimate, not tax advice" notice.

### `scripts/simulate_ipp.py` — personal income tax estimate

```bash
python scripts/simulate_ipp.py --income 75000 --region brussels
```
```text
============================================================
ESTIMATION IPP - revenus 2025 (EI 2026)
============================================================
Revenu brut                      :    75,000.00 €
Revenu imposable                 :    69,070.00 €
Impôt brut par tranches          :    28,155.00 €
- Réduction quotité exemptée     :     2,727.50 €
= Impôt fédéral net              :    25,427.50 €
+ Add. communaux (6.0%)          :     1,525.65 €
= IMPÔT TOTAL ESTIMÉ             :    26,953.15 €
Taux effectif                    :       35.94 %
```
Options: `--region {brussels|bruxelles|wallonia|wallonie|flanders|flandre}`,
`--children N`, `--frais-reels AMOUNT`.

### `scripts/compare_pp_vs_srl.py` — sole-trader vs company arbitrage

```bash
python scripts/compare_pp_vs_srl.py --benefice 100000
python scripts/compare_pp_vs_srl.py --benefice 150000 --remuneration 50000 --region wallonia
```
Side-by-side PP vs SRL+dividend vs SRL+réserve-de-liquidation. Rejects
impossible inputs (e.g. `--remuneration` > `--benefice`) with a clear message.

### `scripts/vat_decision_tree.py` — cross-border VAT decision

```bash
python scripts/vat_decision_tree.py --type service --client_status b2b \
    --client_country FR --client_vat_valid yes
python scripts/vat_decision_tree.py            # interactive mode
```
Returns the rate to charge, the mandatory invoice mention, the reporting grid
and the annexe obligations (intracom listing, OSS, VIES).

## Repository structure

```text
belgian-tax-skill/
├── .claude-plugin/
│   ├── plugin.json            # plugin manifest (name, version, author, license)
│   └── marketplace.json       # marketplace manifest (one plugin: belgian-tax)
├── skills/
│   └── belgian-tax/
│       ├── SKILL.md           # entrypoint: triggers, behaviour, routing, disclaimers
│       ├── references/
│       │   ├── ipp.md         # personal income tax
│       │   ├── isoc.md        # corporate tax
│       │   ├── tva.md         # VAT (incl. Peppol, OSS)
│       │   ├── indep-social.md# INASTI/RSVZ social contributions
│       │   ├── other-taxes.md # succession, donation, registration, PM/PrI, TOB
│       │   ├── calendrier.md  # fiscal calendar / deadlines
│       │   ├── reformes-2026.md # 2025–2026 reforms + pending program-law watch
│       │   └── lexique-fr-nl.md # FR↔NL terminology
│       └── scripts/
│           ├── simulate_ipp.py
│           ├── compare_pp_vs_srl.py
│           └── vat_decision_tree.py
├── README.md  ·  DISCLAIMER.md  ·  CHANGELOG.md  ·  LICENSE  ·  .gitignore
```

## Tax year & maintenance

Bundled figures are for **income year 2025 / assessment year 2026** and are
**indexed/amended every year** — they need an annual review. Hardcoded values
live in a small number of places:

| What | Where |
|---|---|
| IPP brackets, quotité, child supplements, forfait, communal add. | `scripts/simulate_ipp.py` (constants) + mirrored prose in `references/ipp.md` |
| INASTI caps/rates, ISOC PME rate, min. director pay, réserve-liq/VVPRbis rates | `scripts/compare_pp_vs_srl.py` (constants) + `references/isoc.md`, `references/indep-social.md` |
| OSS threshold, EU country list, grids/mentions | `scripts/vat_decision_tree.py` + `references/tva.md` |
| Pending program-law watch (status as of 2026-05-15) | `SKILL.md` and `references/reformes-2026.md` |

**Annual update checklist:** (1) refresh the script constants from official
sources; (2) keep the matching reference `.md` figures identical to the scripts;
(3) update the "Last verified" block in `SKILL.md`; (4) re-confirm program-law
items against the Moniteur belge; (5) bump `version` in
`.claude-plugin/plugin.json` + `marketplace.json` and add a `CHANGELOG.md`
entry; (6) cut a new release.

## Contributing

- Scripts must run on a **default Windows console (cp1252)** with no env vars —
  stdout/stderr are reconfigured to UTF-8 with a safe fallback; **don't print
  exotic glyphs** (`−`, `→`, `⚠️`, em-dash, bullet) — use ASCII (`-`, `->`,
  `[!]`, `*`).
- Keep numeric figures **identical** between a script and its reference `.md`.
- Validate CLI inputs (no tracebacks, no economically impossible output).
- Stdlib only; no runtime dependencies.
- Run all three scripts + edge cases before opening a PR.

## License & disclaimer

[MIT](LICENSE). Educational tool, **not tax advice**, no warranty, no
liability — see [DISCLAIMER.md](DISCLAIMER.md). "Claude" and "Claude Code" are
products of Anthropic; this is an independent community skill.
