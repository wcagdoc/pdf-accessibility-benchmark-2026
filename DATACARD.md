# Dataset Card: Public PDF Accessibility Benchmark 2026

## 1. Dataset Overview

| Field | Value |
| :--- | :--- |
| **Dataset Name** | Public PDF Accessibility Benchmark 2026: Structural Tagging, 240-DPI Contrast ("Fake-Green"), ZUGFeRD Dual Conformance & ADA Title II Readiness |
| **Version** | `1.0.0` |
| **Release Date** | `2026-12-26` (Companion reports published `2026-12-18`, updated `2026-12-25`) |
| **Curator / Maintainer** | Yang, Shuo — PREPFLORA LTD (WCAGDoc Research) |
| **Contact** | `support@wcagdoc.com` |
| **Files & Row Counts** | 3 UTF-8 CSV files (`254` data rows total: `147` + `36` + `71`) |
| **Companion Reports** | `WD-RES-2026-01`, `WD-RES-2026-02`, `WD-RES-2026-03` (`https://wcagdoc.com/research/*`) |
| **Data License** | Creative Commons Attribution 4.0 International (`CC-BY-4.0`, see `LICENSE-DATA`) |
| **Code License** | MIT License (`MIT`, see `LICENSE-CODE`) |
| **Privacy Classification** | Zero-PII Aggregate Statistics Only |

### File Inventory & Cryptographic Integrity

| Filename | Report ID | Data Rows | Size (Bytes) | SHA-256 (`data/SHA256SUMS.txt`) |
| :--- | :--- | ---: | ---: | :--- |
| `data/01_fake_green_pdf_audit_2026.csv` | `WD-RES-2026-01` | 147 | 31,117 | `13884f1d7377db0881489a895065a689ed769eb843fa0dddfd948d190b759dec` |
| `data/02_eu_zugferd_bfsg_einvoice_2026.csv` | `WD-RES-2026-02` | 36 | 9,528 | `5c14606762ea5990567c6e271b6ea22cb077ffc5787b105a3414efa22921c8c2` |
| `data/03_us_highered_ada_title_ii_2026.csv` | `WD-RES-2026-03` | 71 | 20,379 | `070502d14a588f76460f2c8f0bb8abbc83b94a4e1f708431334842e227c0bd05` |

All three CSV files are UTF-8 encoded with RFC 4180 CRLF line endings and are byte-identical to the canonical CSVs published under `https://wcagdoc.com/research/`.

---

## 2. Schema & 9-Column Codebook

All three CSV files share an identical 9-column tabular schema:

| # | Column Name | Data Type | Nullable | Description & Semantics |
| :-: | :--- | :--- | :-: | :--- |
| 1 | `section` | `string` (snake_case) | No | Logical grouping namespace partitioning rows within each CSV (22 distinct namespaces across the 3 files; see Section 3). |
| 2 | `cohort` | `string` | No | Document wave, public sector, authoring-tool family, institutional archetype, or specimen identifier (e.g., `v3_to_v8_unique_sha256`, `EU_Finance_BFSG_Commercial`, `U03_stem_arxiv_24p_mathml`). |
| 3 | `metric_name` | `string` | No | Exact metric, gate pass rate, ISO clause identifier, safety-firewall code, or forensic verification check being quantified. |
| 4 | `numerator` | `integer` | No | Count of documents, pages, spans, characters, table headers, rules, or occurrences satisfying `metric_name`. |
| 5 | `denominator` | `integer` (`> 0`) | No | Exact population size for the metric (e.g., unique manifest documents, compiled documents, total benchmarked documents, total ISO failing docs, or total checked spans/characters). |
| 6 | `rate_pct` | `float` (0.0–100.0) | Conditional | Percentage computed as `round((numerator / denominator) * 100, 2)` within `±0.02` percentage-point tolerance across all `249` ratio rows. Intentionally blank (`""`) for `5` count-only occurrence rows in `pre_remediation_fake_green_traps` (`01_fake_green_pdf_audit_2026.csv`), where `numerator` counts total trap occurrences across 9 raw PDFs rather than a bounded `[0, 100]` document proportion. |
| 7 | `secondary_value` | `number` (`int` or `float`) | Yes | Auxiliary scalar metric contextualizing the row: total pages, total docs in wave run, rescued document count, total `veraPDF` passed/failed rule checks, initial pre-contrast 4/4 pass count, maximum `CIEDE2000` `ΔE` discrepancy (`0.0049`), or mean voice-of-customer score (`96.8`). Blank when no auxiliary scalar applies. |
| 8 | `unit_or_note` | `string` | No | Semicolon-delimited key-value annotations, denominator clarifications, ISO clause descriptions, or forensic breakdown details (e.g., `pages; domains=76; acroform=75; xfa=5; encrypted=15`). |
| 9 | `source_file` | `string` | No | Relative internal manifest or archived audit JSON/CSV provenance path from which the aggregate row was programmatically compiled (contains no URLs, hostnames, or user paths). |

---

## 3. Complete Section Namespace Catalog (22 Sections · 254 Rows)

### 3.1 `01_fake_green_pdf_audit_2026.csv` (`147` rows · `10` sections)

| Section Namespace | Rows | Contents & Denominator Scope |
| :--- | ---: | :--- |
| `corpus_wave_inventory` | 8 | Wave-by-wave (`v3_wild`..`v8_realworld`), gross (`3,045`), and SHA-256 deduplicated (`3,022`) untagged rates, page counts, domain counts, AcroForm/XFA/encryption counts, and cross-wave duplicate counts. |
| `wave_benchmark_gates` | 48 | 6 gate metrics (`gate1_verapdf_ua1`, `fake_green_gap`, `gate2_post_contrast_rescue`, `gate3_screen_reader_mcid`, `gate4_ssim_html5_parity`, `effective_4of4`) across 7 archived runs (`v3_wild`, `v4_blind`, `v5_holdout`, `v6_customer`, `v7_core`, `v7_giant`, `v8_core`) plus `all_7_wave_runs_aggregate` (`2,579` compiled / `2,939` benchmarked). |
| `domain_category_breakdown` | 21 | 3 metrics (untagged rate, Fake-Green gap, effective 4/4 pass) across 7 public-web sectors (`Government_Municipal_Legal`, `Scanned_Archives_Wild_Legacy`, `EU_Finance_BFSG_Commercial`, `Multilingual_CJK_RTL_Torture`, `HigherEd_Academic_STEM`, `Design_Canva_Figma_InDesign`, `Forms_AcroForm_XFA_ERP`). |
| `generator_family_breakdown` | 11 | Fake-Green contrast gap and Gate 1 / 4-of-4 notes across 11 PDF authoring-tool families identified via PDF producer/creator metadata across waves `v6`–`v8`. |
| `pre_remediation_raw_audits` | 4 | Raw un-remediated public input baseline checks (`wild_corpus_50_m0_baseline`, `n = 16`, including `10 / 10` pre-tagged docs failing PDF/UA-1; `audit25_ood_raw_xray`, `n = 9`). |
| `pre_remediation_fake_green_traps` | 5 | Count-only occurrence totals across `9` raw out-of-domain PDFs (`rate_pct` intentionally blank): `PAC_PARITY_DEFECT` (40), `ISO_PDFUA_NON_COMPLIANT` (9), `EVAPORATED_OR_UNTAGGED_TEXT` (9), `UNTAGGED_INTERACTIVE_ELEMENTS` (1), `VACUOUS_FAKE_GREEN` (1). |
| `top_raw_input_verapdf_clauses` | 12 | Most frequent ISO 14289-1 clauses failing on raw public PDFs (`audit25_ood_raw_xray`, `denominator = 9`). |
| `top_historical_baseline_verapdf_clauses` | 15 | Top ISO 14289-1 failure clauses across `104` pre-fix Gate-1-failing documents from 6 historical baseline runs (`2,493` compiled baseline documents). |
| `safety_firewall_and_non_compiled` | 16 | Exhaustive accounting of all `360` non-compiled documents out of `2,939` benchmarked runs (firewall stops + timeouts + HTTP/compiler failures). |
| `independent_audit_verification` | 7 | Standalone `veraPDF 1.30.4` CLI spot verifications (`62/62`, `4/4` giant, `13/13` precision suite), Type 3/Figma red-team contrast probes (`11/11`), artifact-abuse gate (`5/5`), CJK `glyf` retention (`7,391/7,391`), and Sharma–Wu–Dalal CIEDE2000 agreement (`9/9`). |

### 3.2 `02_eu_zugferd_bfsg_einvoice_2026.csv` (`36` rows · `6` sections)

| Section Namespace | Rows | Contents & Denominator Scope |
| :--- | ---: | :--- |
| `zugferd_dual_conformance_audits` | 7 | Pre-fix compliance cannibalization baseline (`audit55`, `0/22` PDF/A-3b survived), post-fix dual-XMP preservation (`audit57`, `10/10`), expanded 13-doc matrix (`audit58`, `13/13` UA-1 & `10/11` dual on valid raw 3b), and live Track 2 `veraPDF` CLI verification (`audit67`, `252/252` rules). |
| `zugferd_wild_corpus_v8` | 3 | Untagged rates, pre-contrast failure rates, and post-remediation 4/4 rates for public ZUGFeRD/Factur-X invoices (`15` hybrid, `18` ERP, `33` combined). |
| `eu_bfsg_rgaa_corpus_v6` | 5 | Wave `v6` European public-sector and commercial BFSG/RGAA/PSBAR cohorts (`de_govdata`, `fr_eu_public`, `uk_nhs_council`, `bfsg_finance`, `bfsg_manuals`). |
| `eu_bfsg_subarchetypes_v7_core` | 9 | Wave `v7_core` EU BFSG commercial sub-archetypes (`appliance_manual`, `bank_plv_agb`, `health_insurer_form`, `insurance_ipid`, `pharma_smpc_leaflet`, `priips_kid_factsheet`, `rail_transit_guide`, `telecom_utility_tariff`, `eu_cerfa_antrag_form`). |
| `eu_bfsg_subarchetypes_v8_core` | 9 | Wave `v8_core` EU BFSG sub-archetypes including `digital_signature_pades_owner_lock` (`9/9` firewall-blocked), `banking_priips_kid_multicurrency`, `erp_sap_jasper_crystal_batch`, `utility_energy_water_billing`, and `zugferd_facturx_hybrid_invoice`. |
| `eu_bfsg_rgaa_precision_audits` | 3 | Specimen-level standalone `veraPDF 1.30.4` and color/table forensic audits (`U06` 8p German bank fee schedule, `U10` 30p French mobile tariff CIEDE2000 audit, `U19` 4p EU UCITS ETF factsheet). |

### 3.3 `03_us_highered_ada_title_ii_2026.csv` (`71` rows · `6` sections)

| Section Namespace | Rows | Contents & Denominator Scope |
| :--- | ---: | :--- |
| `us_highered_ada_corpus_v6` | 3 | Wave `v6` North American ADA/HigherEd/form cohorts (`04_ca_us_gov_bilingual_ada`, `05_higher_ed_slides_syllabi`, `08_wild_forms_permits_hr`). |
| `highered_design_forms_v7_core` | 24 | Wave `v7_core` sub-archetypes across US HigherEd/municipal (8), design tools Canva/Figma/InDesign (8), and forms/XFA/ERP/tables (8). |
| `highered_design_forms_v8_core` | 27 | Wave `v8_core` blind verification sub-archetypes across `01_highered_stem_lms:*` (24 compiled cohorts totaling `71 / 75` = `94.67%` effective 4/4 plus `1` firewall-blocked `stem_academic_poster`) and `03_design_legal_health_municipal:*` (2 design cohorts). |
| `campus_generator_families` | 8 | Pre-remediation WCAG 1.4.3 contrast failure rates and Gate 1 / 4-of-4 pass rates across 8 campus PDF generator families (`Figma`, `Adobe InDesign/Illustrator`, `Canva`, `HTML-to-PDF`, `LaTeX/TeX`, `Microsoft Office`, `LibreOffice/OpenOffice`, `Adobe Acrobat/PDF Library`). |
| `stem_mathml_lms_html5_audits` | 8 | Deep forensic verification of STEM MathML (`U03`), HigherEd Common Data Set tables (`U01`), Canvas/LMS clean HTML5 fragments (`U02`), Figma presentation (`U12`), judicial AcroForm (`U28`), `62/62` binary PDF-to-HTML5 parity (`audit57`), RTL Arabic CDP parity (`audit60`), and `7,391/7,391` CJK TrueType `glyf` retention (`audit73`). |
| `voice_of_customer_benchmarks` | 1 | Blind rubric evaluation across 56 institutional user scenarios (`audit58`: `47 / 56` = `83.93%` scoring 95+, mean `89.36 -> 96.80`, scenarios below 80 reduced from `7` to `0`). |

---

## 4. Sampling, Provenance & SHA-256 Deduplication Methodology

1. **Collection Phases (`v3_wild`–`v8_realworld`):** Publicly hosted PDFs were collected across six progressive multi-sector phases spanning 737 public web domains (governments, municipalities, universities, financial institutions, utilities, scientific repositories, and public form portals). Zero synthetic documents were included in the manifest (`synthetic_docs=0`).
2. **Strict Denominator Hygiene:**
   - Early development seed corpora (`50` initial stress documents and `61` calibration documents across `318` pages) were excluded from the `3,022` headline inventory.
   - Across the 6 collection manifests, `3,045` gross entries (`67,223` gross pages) were hashed with SHA-256. Exactly `23` cross-wave binary duplicates were identified and removed (`19` in `v7_painpoint`, `4` in `v8_realworld`), leaving **`3,022` unique public PDFs** spanning **`67,154` unique pages**.
   - Seven archived end-to-end benchmark runs executed **`2,939`** documents (`v3_wild`, `v4_blind`, `v5_holdout`, `v6_customer`, `v7_core`, `v7_giant`, `v8_core`). The `106` long-form (>50-page) documents from `v8` are tracked in the `3,022` inventory but excluded from the `2,939` benchmark denominator pending a dedicated long-form run.
3. **Timeline:**
   - Research reports `WD-RES-2026-01`, `WD-RES-2026-02`, and `WD-RES-2026-03` published `2026-12-18` and updated `2026-12-25`.
   - Open-source benchmark archive and Zenodo release package `v1.0.0` frozen `2026-12-26`.

---

## 5. Zero-PII & Redaction Policy

- **Aggregate Counts Only:** No raw PDF binaries, extracted text snippets, embedded XML invoice payloads, source URLs, institutional names, personal names, email addresses, phone numbers, IBANs, IP addresses, or credentials are stored in this repository.
- **Automated Verification:** Every cell (`2,286` cells across `254` data rows) is verified before release with `python3 scripts/recompute_benchmark_metrics.py --audit-pii`, checking for emails, phone numbers, real IPv4 addresses (explicitly distinguishing ISO 19005-3 / ISO 14289-1 clause numbers such as `6.2.4.3` and `7.21.4.1-1`), API keys/tokens (while distinguishing metric identifier `pre_remediation`), and credential assignments. Release requires `0` PII/secret hits.

---

## 6. Licensing

- **Data & Documentation (`data/*.csv`, `README.md`, `DATACARD.md`, `CITATION.cff`, `.zenodo.json`):** Licensed under **Creative Commons Attribution 4.0 International (`CC-BY-4.0`)** — see [LICENSE-DATA](LICENSE-DATA) and `https://creativecommons.org/licenses/by/4.0/legalcode`.
- **Code (`scripts/recompute_benchmark_metrics.py`):** Licensed under the **MIT License** — see [LICENSE-CODE](LICENSE-CODE).
