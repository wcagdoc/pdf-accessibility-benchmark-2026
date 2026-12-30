# Public PDF Accessibility Benchmark 2026: Structural Tagging, 240-DPI Contrast ("Fake-Green"), ZUGFeRD Dual Conformance & ADA Title II Readiness

[![Data License: CC BY 4.0](https://img.shields.io/badge/Data_License-CC_BY_4.0-lightgrey.svg)](LICENSE-DATA)
[![Code License: MIT](https://img.shields.io/badge/Code_License-MIT-blue.svg)](LICENSE-CODE)
[![Zenodo DOI](https://img.shields.io/badge/Zenodo_DOI-10.5281%2Fzenodo.25660457-informational.svg)](https://doi.org/10.5281/zenodo.25660457)

This repository and Zenodo dataset archive provide the complete **Zero-PII aggregate empirical datasets** (254 data rows across 3 UTF-8 CSV files) and a **zero-dependency Python 3 verification CLI** supporting three 2026 public-web PDF accessibility studies:

1. **`WD-RES-2026-01`** — Global Public PDF Audit (`N = 3,022` SHA-256 deduplicated public PDFs, `67,154` unique pages, `737` public domains): [2026 Global Empirical Study of 3,022 Public PDFs](https://wcagdoc.com/research/2026-pdf-accessibility-fake-green-report)
2. **`WD-RES-2026-02`** — EU BFSG & ZUGFeRD / Factur-X Dual Conformance (`580` EU Finance/BFSG commercial PDFs; `33` public ZUGFeRD/Factur-X e-invoices; dual ISO 19005-3 PDF/A-3b + ISO 14289-1 PDF/UA-1 audits): [EU BFSG & ZUGFeRD / Factur-X Dual Compliance Audit](https://wcagdoc.com/research/eu-zugferd-bfsg-einvoice-audit-2026)
3. **`WD-RES-2026-03`** — US Higher Education & ADA Title II Readiness (`422` academic & STEM PDFs; `75` compiled blind HigherEd STEM/LMS PDFs; MathML, Common Data Set tables, LMS HTML5 hygiene, RTL Arabic, and CJK TrueType preservation): [Preparing for ADA Title II (April 2027)](https://wcagdoc.com/research/us-higher-ed-ada-title-ii-pdf-benchmark)

---

## Measurement Protocol & Instrument Scope

The benchmark evaluates public real-world PDFs across a four-gate machine-verifiable protocol:

- **Gate 1 — Structural Conformance (ISO 14289-1 / PDF/UA-1):** Evaluated via unmodified open-source [`veraPDF 1.30.4`](https://verapdf.org/) (106 PDF/UA-1 rules; plus 146 ISO 19005-3 PDF/A-3b rules for hybrid e-invoices).
- **Gate 2 — Rendered-Pixel Color Contrast (WCAG 2.1 SC 1.4.3):** Composited 240-DPI raster luminance measurement against rendered backgrounds, gradients, vector fills, and cards (4.5:1 normal text / 3.0:1 large text), isolating the **"Fake-Green" gap**—documents that pass ISO 14289-1 structural validation while failing rendered-pixel WCAG contrast. Perceptual color adjustments in RGAA 4.1.2 verification were cross-checked against the Sharma–Wu–Dalal CIEDE2000 reference formula.
- **Gate 3 — Screen-Reader Structural Coverage (MCID):** Verification that visible content streams are bound to Marked Content Identifiers (`MCID`) in `/StructTreeRoot` rather than orphaned or suppressed via artifact abuse.
- **Gate 4 — Visual & HTML5 Structural Parity (SSIM + DOM):** Visual similarity (`SSIM`) between source and remediated renders alongside binary PDF-to-HTML5 structural parity (verified in Chromium via Chrome DevTools Protocol for STEM MathML, mobile reflow at 390 px, and RTL Arabic `dir="rtl"`).

In these experiments, **WCAGDoc Studio 5.0** was used as a deterministic measurement and remediation instrument alongside standalone `veraPDF 1.30.4`, Chrome DevTools Protocol (CDP), and reference CIEDE2000 scripts. The four-gate evaluation protocol and CSV schema are instrument-agnostic: any alternative PDF/UA tagging tool, validator, or contrast analyzer can be substituted and scored against the same definitions.

---

## Headline Empirical Findings (Recomputed from Raw CSV Rows)

All figures below are recomputed directly from `data/*.csv` via `scripts/recompute_benchmark_metrics.py`.

### Study 1 — Global Public PDF Corpus & Fake-Green Contrast Gap (`WD-RES-2026-01`)

| Metric | Observed Count / Ratio | Rate / Note |
| :--- | :--- | :--- |
| Unique public PDFs (SHA-256 deduplicated) | `3,022` documents (`3,045` gross entries) | `23` cross-wave SHA-256 duplicates removed; `0` synthetic docs |
| Unique pages / distinct public domains | `67,154` unique pages / `737` domains | `67,223` gross pages across 6 collection waves (`v3`–`v8`) |
| Untagged baseline (zero `/StructTreeRoot`) | `1,814 / 3,022` | `60.03%` (`59.97%` gross `1,826 / 3,045`) |
| End-to-end benchmarked / compiled / non-compiled | `2,939` / `2,579` / `360` | `106` `v8_giant` docs (>50p) excluded pending dedicated run |
| Gate 1 — ISO 14289-1 (`veraPDF`) pass (7-run agg.) | `2,563 / 2,579` | `99.38%` (`419 / 419` = `100.00%` in blind `v8_core`) |
| **Fake-Green gap** (Gate 1 pass yet WCAG 1.4.3 fail) | **`850 / 2,579`** | **`32.96%`** (`854` total pre-contrast fail docs) |
| Gate 2 — Post-contrast-rescue pass (7-run agg.) | `2,405 / 2,579` | `93.25%` (`680` documents recovered) |
| Gate 3 — Screen-reader MCID coverage (7-run agg.) | `2,542 / 2,579` | `98.57%` |
| Gate 4 — SSIM + HTML5 parity (7-run agg.) | `2,545 / 2,579` | `98.68%` |
| Effective 4/4 gate pass (7-run aggregate) | `2,349 / 2,579` | `91.08%` (`1,683` pre-contrast 4/4 pass) |
| Latest blind verification cohort (`v8_core`) | `403 / 419` (4/4) · `419 / 419` (G1) | `96.18%` effective 4/4 · `20.05%` (`84 / 419`) Fake-Green |
| Long-form >50p cohort (`v7_giant`) | `96 / 142` (4/4) · `138 / 142` (G1) | `67.61%` effective 4/4 · `61.97%` (`88 / 142`) Fake-Green |
| Standalone `veraPDF 1.30.4` spot verification (`audit57`) | `62 / 62` (`364,678` checks, `0` fails) | `100.00%` pass; `62 / 62` HTML5 parity |
| Largest non-compiled firewall class (`FW_DIGITAL_SIGNATURE_LOCK`) | `170 / 2,939` (`170 / 360` non-compiled) | `5.78%` of benchmarked docs (`47.22%` of non-compiled) |

#### Public Sector Breakdown (`01_fake_green_pdf_audit_2026.csv`)

| Sector Cohort | Untagged Rate | Fake-Green Gap | Effective 4/4 Pass |
| :--- | :--- | :--- | :--- |
| `Government_Municipal_Legal` | `178 / 243` (`73.25%`) | `25 / 213` (`11.74%`) | `211 / 213` (`99.06%`) |
| `Scanned_Archives_Wild_Legacy` | `413 / 595` (`69.41%`) | `39 / 516` (`7.56%`) | `488 / 516` (`94.57%`) |
| `EU_Finance_BFSG_Commercial` | `379 / 580` (`65.34%`) | `250 / 502` (`49.80%`) | `470 / 502` (`93.63%`) |
| `Multilingual_CJK_RTL_Torture` | `299 / 504` (`59.33%`) | `80 / 436` (`18.35%`) | `402 / 436` (`92.20%`) |
| `HigherEd_Academic_STEM` | `243 / 422` (`57.58%`) | `187 / 368` (`50.82%`) | `321 / 368` (`87.23%`) |
| `Design_Canva_Figma_InDesign` | `213 / 380` (`56.05%`) | `227 / 351` (`64.67%`) | `277 / 351` (`78.92%`) |
| `Forms_AcroForm_XFA_ERP` | `101 / 321` (`31.46%`) | `42 / 193` (`21.76%`) | `180 / 193` (`93.26%`) |

### Study 2 — EU BFSG & ZUGFeRD / Factur-X Dual Conformance (`WD-RES-2026-02`)

| Metric | Observed Count / Ratio | Rate / Note |
| :--- | :--- | :--- |
| Public ZUGFeRD / Factur-X untagged baseline (`v8_core`) | `26 / 33` (`10 / 15` hybrid; `16 / 18` ERP) | `78.79%` untagged; `13 / 33` (`39.39%`) pre-contrast fail; `33 / 33` (`100.00%`) post-4/4 |
| Pre-fix baseline PDF/A-3b survival (`audit55`) | `0 / 22` (`22 / 22` UA-1; `22 / 22` XML SHA-256) | `0.00%` PDF/A-3b survival ("compliance cannibalization" via XMP overwrite) |
| Post-fix dual PDF/A-3b + PDF/UA-1 core audit (`audit57`) | `10 / 10` (`7` live + `3` archived) | `100.00%` dual pass (`106/0` UA-1 + `146/0` PDF/A-3b; XML SHA-256 intact) |
| Expanded 13-doc `veraPDF` matrix (`audit58`) | `13 / 13` UA-1 · `10 / 11` dual on valid raw 3b | `100.00%` UA-1 (`73,525` checks) · `90.91%` dual (`117,058` 3b checks) |
| Track 2 live dual `veraPDF 1.30.4` CLI rules (`audit67`) | `252 / 252` (`106/0` UA-1 + `146/0` 3b) | `100.00%` (`9,423` checks; `12,084`-byte XML byte-identical) |
| German banking fee schedule (`U06`, 8p, PAD/BFSG) | `7 / 7` clean tables, `0` empty `<th>` | `100.00%` (`47,005` standalone `veraPDF` checks, `0` fails) |
| French mobile tariff (`U10`, 30p, RGAA 4.1.2) | `1,047 / 1,047` contrast spans remediated to `0` | `780` patched ops; `9` shifts; max `|ΔE diff| <= 0.0049` vs. Sharma–Wu–Dalal (`274,334` checks) |

### Study 3 — US HigherEd, STEM & ADA Title II Readiness (`WD-RES-2026-03`)

| Metric | Observed Count / Ratio | Rate / Note |
| :--- | :--- | :--- |
| Blind HigherEd STEM/LMS cohort (`v8_core`, 24 compiled sub-cohorts) | `71 / 75` effective 4/4 (`75 / 75` G1 & G3) | `94.67%` effective 4/4 (`1` poster firewall-blocked) |
| Course syllabi combined (`v7_core` + `v8_core`) | `34 / 34` (`28 / 28` + `6 / 6`) | `100.00%` effective 4/4 |
| US federal + municipal AcroForms (`v7_core`) | `41 / 41` (`22 / 22` + `19 / 19`) | `100.00%` effective 4/4 |
| Canva exports (`v7_core`) | `51 / 56` (`60.71%` initial contrast fail) | `91.07%` effective 4/4 (`100.00%` G1) |
| PowerPoint lecture slides / Figma decks (`v7_core`) | `11 / 17` (PPT) · `15 / 24` (Figma) | `64.71%` (PPT) · `62.50%` (Figma) effective 4/4 (`100.00%` G1) |
| STEM arXiv paper native MathML (`U03`, 24p) | `9 / 9` `<math>` + `role="math"` (`1` `<mfrac>`) | `100.00%`; `0 px` overflow at 1440 px & 390 px (`51,467` checks) |
| HigherEd Common Data Set tables (`U01`, 29p) | `299 / 299` clean `<th>` (`34` tables, `0` empty) | `100.00%` (`162,032` checks; `SSIM = 1.0`) |
| Canvas / LMS HTML5 fragment hygiene (`U02`) | `6 / 6` hygiene checks | `100.00%` (`0` `<style>`, `0` `<script>`, `0` `<h1>`, `0` inline styles, `0` base64) |
| East Asian (CJK) TrueType `glyf` retention (`audit73`) | `7,391 / 7,391` characters across `6 / 6` PDFs | `100.00%` (`83,010` `veraPDF` checks; `6 / 6` tampering probes defeated) |
| RTL Arabic binary PDF-to-HTML5 parity (`audit60`) | `100 / 100` (`dir="rtl"`, CSS logical props) | `100.00%` verified via Chrome CDP |

---

## One-Command Reproducibility & Verification

Requires **Python 3.9+** with standard library only (zero third-party packages).

```bash
# 1. Verify SHA-256 checksums, audit arithmetic across all 254 rows,
#    scan every cell for PII/secrets, and recompute Markdown summary tables:
python3 scripts/recompute_benchmark_metrics.py \
  --verify-checksums \
  --audit-math \
  --audit-pii \
  --summary-markdown

# 2. Run built-in positive and negative verification self-tests:
python3 scripts/recompute_benchmark_metrics.py --self-test

# 3. Export machine-readable verification + recomputed metrics JSON:
python3 scripts/recompute_benchmark_metrics.py \
  --verify-checksums \
  --audit-math \
  --audit-pii \
  --json-out /tmp/benchmark_verification.json
```

Standard Unix checksum verification also works directly inside `data/`:

```bash
cd data && shasum -a 256 -c SHA256SUMS.txt
```

---

## Repository Structure

```text
pdf-accessibility-benchmark-2026/
├── .zenodo.json                               # Zenodo / DataCite deposit metadata
├── CITATION.cff                               # Citation File Format v1.2.0
├── DATACARD.md                                # Dataset card, 9-column codebook & section namespaces
├── LICENSE-CODE                               # MIT License (scripts/)
├── LICENSE-DATA                               # CC-BY-4.0 License (data/ & documentation)
├── README.md                                  # Protocol, findings, verification & limitations
├── data/
│   ├── 01_fake_green_pdf_audit_2026.csv       # 147 rows (WD-RES-2026-01)
│   ├── 02_eu_zugferd_bfsg_einvoice_2026.csv   #  36 rows (WD-RES-2026-02)
│   ├── 03_us_highered_ada_title_ii_2026.csv   #  71 rows (WD-RES-2026-03)
│   └── SHA256SUMS.txt                         # SHA-256 checksums for all 3 CSVs
└── scripts/
    └── recompute_benchmark_metrics.py         # Zero-dependency stdlib verifier & recomputation CLI
```

See [DATACARD.md](DATACARD.md) for the complete 9-column codebook, exhaustive catalog of all 22 `section` namespaces, sampling dates, SHA-256 deduplication audit, and Zero-PII redaction policy.

---

## Limitations, Threats to Validity & Conflict of Interest

1. **Scanned / OCR Contrast Scope (`NOT_ASSESSED_SCANNED_OCR`):** On scanned or OCR-reconstructed pages where foreground text ink and degraded raster backgrounds cannot be reliably separated at the vector operator level, automated contrast evaluation fails closed with status `NOT_ASSESSED_SCANNED_OCR` rather than reporting a synthetic pass. Severely degraded archival scans (`11 / 2,939`) and dense STEM equation documents (`14 / 2,939`) were deliberately halted by the pre-flight safety firewall rather than hallucinating structure or notation.
2. **Non-Compiled Safety Firewall Holdbacks (`360 / 2,939`):** Of `2,939` benchmarked documents across 7 runs, `360` did not compile for gate verification. The majority were intentional safety-firewall stops (`170` `FW_DIGITAL_SIGNATURE_LOCK` to avoid invalidating cryptographic signatures, `40` `OWNER_LOCK_DEFAULT_DENY`, `39` `FW_CAD_VECTOR_DENSITY`, `14` `FW_STEM_MATH_DENSE`, `11` `FW_DEGRADED_ARCHIVAL_SCAN`, `8` `FW_ENCRYPTED_USER_PASSWORD`, `7` `FW_PAGE_QUOTA_EXCEEDED`, `7` `FW_OWNER_RESTRICTED_LOCK`, `3` `FW_DYNAMIC_XFA`), alongside `61` runtime timeouts or compiler/export errors. All `360` dispositions are itemized in `01_fake_green_pdf_audit_2026.csv`.
3. **Long-Form (>50-Page) Generalization Gap:** Documents exceeding 50 pages exhibit substantially higher contrast and embedded-raster complexity. The `v7_giant` cohort (`142` compiled / `181` total) achieved `97.18%` Gate 1 (`veraPDF`) pass but `67.61%` effective 4/4 pass (`61.97%` Fake-Green gap). An additional `106` long-form documents from `v8` are included in the `3,022` manifest inventory but excluded from the `2,939` end-to-end benchmark denominator until a dedicated long-form run is archived.
4. **Small Sub-Cohort Samples:** Several authoring-tool and raw-baseline subsets are small and should not be extrapolated as population-wide rates without wider sampling: `Apple Quartz/Keynote (n = 2)`, `Figma (n = 6)`, `ERP/Programmatic (n = 8)`, `LibreOffice/OpenOffice (n = 12)`, raw baseline `wild_corpus_50_m0_baseline (n = 16)`, and `audit25_ood_raw_xray (n = 9)`.
5. **ZUGFeRD Source-File PDF/A-3b Constraints:** In the expanded 13-document dual-conformance matrix (`audit58`), `2 / 13` source invoices already failed ISO 19005-3 PDF/A-3b prior to remediation, and `1 / 11` valid raw PDF/A-3b files failed ISO 19005-3 device-color clauses (`6.2.4.3`) after remediation while passing PDF/UA-1 (`0` failed rules).
6. **Automated Checks Are Not Legal Immunity or Human Review:** Automated 4-Gate checks verify **machine-checkable criteria only** (ISO 14289-1 / ISO 19005-3 syntax rules, 240-DPI WCAG 1.4.3 luminance ratios, MCID coverage, and structural/visual parity). They **never** replace human assistive-technology semantic evaluation (e.g., NVDA, JAWS, or VoiceOver verification of reading order, table comprehension, and complex figure alt-text meaning) and **do not** constitute legal compliance certification or legal immunity under ADA Title II, Section 504/508, EU EAA/BFSG, or French RGAA 4.1.2.
7. **Aggregate-Only Redistribution:** To respect third-party copyright and prevent redistribution of any personal data present in public filings, invoices, or syllabi, raw source PDFs and document URLs are not included in this archive.
8. **Conflict of Interest Disclosure:** Author **Shuo Yang** (ORCID: [`0009-0006-5709-4716`](https://orcid.org/0009-0006-5709-4716)) is Managing Director of **PREPFLORA LTD**, which operates WCAGDoc Studio (`wcagdoc.com`), the commercial remediation platform used as one measurement/remediation instrument in these benchmarks. To mitigate evaluation bias, structural conformance was cross-checked via unmodified standalone open-source `veraPDF 1.30.4`, perceptual color shifts were checked against the published Sharma–Wu–Dalal CIEDE2000 formula, non-compiled firewall/timeout counts and long-form failure rates are reported verbatim, and all aggregate CSVs and verification code are released openly under `CC-BY-4.0` and `MIT`.

---

## Citation

### APA (7th ed.)

Yang, S. (2026). *Public PDF Accessibility Benchmark 2026: Structural Tagging, 240-DPI Contrast ("Fake-Green"), ZUGFeRD Dual Conformance & ADA Title II Readiness* (Version 1.0.0) [Data set]. Zenodo. `https://doi.org/10.5281/zenodo.25660457` (Companion reports: `https://wcagdoc.com/research/2026-pdf-accessibility-fake-green-report`, `https://wcagdoc.com/research/eu-zugferd-bfsg-einvoice-audit-2026`, `https://wcagdoc.com/research/us-higher-ed-ada-title-ii-pdf-benchmark`)

### BibTeX

```bibtex
@dataset{yang2026pdf_accessibility_benchmark,
  author       = {Yang, Shuo},
  title        = {{Public PDF Accessibility Benchmark 2026: Structural Tagging, 240-DPI Contrast ("Fake-Green"), ZUGFeRD Dual Conformance \& ADA Title II Readiness}},
  month        = dec,
  year         = 2026,
  publisher    = {Zenodo},
  version      = {1.0.0},
  doi          = {10.5281/zenodo.25660457},
  url          = {https://doi.org/10.5281/zenodo.25660457},
  note         = {ORCID: https://orcid.org/0009-0006-5709-4716; companion reports at https://wcagdoc.com/research/2026-pdf-accessibility-fake-green-report, https://wcagdoc.com/research/eu-zugferd-bfsg-einvoice-audit-2026, and https://wcagdoc.com/research/us-higher-ed-ada-title-ii-pdf-benchmark}
}
```

---

## Licensing & Contact

- **Dataset & Documentation (`data/*.csv`, `README.md`, `DATACARD.md`, `CITATION.cff`, `.zenodo.json`):** [CC-BY-4.0](LICENSE-DATA) (`https://creativecommons.org/licenses/by/4.0/legalcode`).
- **Verification & Recomputation Code (`scripts/recompute_benchmark_metrics.py`):** [MIT License](LICENSE-CODE).
- **Author ORCID:** [`https://orcid.org/0009-0006-5709-4716`](https://orcid.org/0009-0006-5709-4716)
- **Zenodo Archival Record:** [`https://doi.org/10.5281/zenodo.25660457`](https://doi.org/10.5281/zenodo.25660457)
- **Contact:** `support@wcagdoc.com`
