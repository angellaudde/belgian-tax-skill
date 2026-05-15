# Changelog

All notable changes to this project are documented here.
Format loosely follows [Keep a Changelog](https://keepachangelog.com/).

## [1.0.0] — 2026-05-15

Initial public release. Hardened from an internal draft after a full audit
(verified by reproduction + web-checked against SPF Finances / INASTI sources).

### Fixed (launch blockers)
- **Encoding:** all 3 scripts crashed on the default Windows console
  (`UnicodeEncodeError` on `−`, `→`, `⚠️`). Now reconfigure stdout/stderr to
  UTF-8 with a safe fallback, and emit ASCII-safe glyphs.
- **`compare_pp_vs_srl.py`:** rejected economically impossible inputs
  (remuneration > profit, non-positive/negative profit) that previously
  produced silently nonsensical "net in pocket" figures.
- **`simulate_ipp.py`:** rejects negative income / children / real expenses
  with a friendly CLI error instead of silent zero output.
- **`vat_decision_tree.py`:** no longer crashes with `AttributeError` when
  `--type` is passed without `--client_status`/`--client_country`; gives a
  friendly error and guards the module function.

### Changed (content correctness / consistency)
- `references/ipp.md`: replaced approximate IPP brackets / tax-free allowance
  with the exact income-2025 / EI-2026 figures (16 320 / 28 800 / 49 840 €,
  quotité 10 910 €) — now consistent with the scripts.
- `SKILL.md` & `references/lexique-fr-nl.md`: corrected wage-slip fiche codes
  (281.10 salariés, 281.20 dirigeants; removed the spurious "282.10").
- `references/other-taxes.md`: aligned the précompte-mobilier table with the
  current VVPRbis / réserve-de-liquidation regime (VVPRbis 20% abolished
  08/08/2025; new 6,5%/3-yr vs legacy 5%/5-yr réserve de liquidation).
- `references/reformes-2026.md`: removed an unexplained, contradictory quotité
  figure; **scrubbed a hardcoded personal name** from an example.
- `SKILL.md`: softened an optional external-skill dependency; added
  `allowed-tools` so the bundled calculators run without per-call prompts;
  minor cleanup.

### Notes
- Figures target **income year 2025 / assessment year 2026**.
- Several **2026 program-law** measures (VVPRbis 15→18%, réserve de
  liquidation 6,5→9,8%, …) were **draft / not yet published in the Moniteur
  belge** as of 2026-05-15 and are flagged as such throughout. See
  `DISCLAIMER.md`.
