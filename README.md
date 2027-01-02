# Public PDF Accessibility Benchmark (`v2.0.0` · January 2027)

[![Zenodo Concept DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25660456.svg)](https://doi.org/10.5281/zenodo.25660456)
[![Academic Paper DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25894885.svg)](https://doi.org/10.5281/zenodo.25894885)
[![Companion Report DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25894887.svg)](https://doi.org/10.5281/zenodo.25894887)

Audit-hardened, zero-PII empirical benchmark, replication scripts, and `N = 60` copyright-free Public-Domain Reproducibility Pack accompanying:

- **Flagship Academic Paper (25 pp., two-column):** *The Fake-Green Compliance Gap: Rendered-Contrast Failure and Dual-Standard Collision Across 3,022 Public PDFs* — [`papers/Fake_Green_Compliance_Gap_arXiv.pdf`](./papers/Fake_Green_Compliance_Gap_arXiv.pdf) · Zenodo Preprint DOI [`10.5281/zenodo.25894885`](https://doi.org/10.5281/zenodo.25894885)
- **Companion Industry, Policy & TCO Report (24 pp., Swiss Editorial Edition):** *The 2027 State of Public PDF Accessibility & Remediation Economics* — [`papers/State-of-Public-PDF-Accessibility-2027.pdf`](./papers/State-of-Public-PDF-Accessibility-2027.pdf) · Zenodo Report DOI [`10.5281/zenodo.25894887`](https://doi.org/10.5281/zenodo.25894887) · Machine-readable mirrors in [`companion_report/`](./companion_report/)
- **Permanent Dataset Archive (Zenodo v2.0.0):** Concept DOI [`10.5281/zenodo.25660456`](https://doi.org/10.5281/zenodo.25660456) · Version v2.0.0 DOI [`10.5281/zenodo.25894874`](https://doi.org/10.5281/zenodo.25894874) (includes full 124 MB `N = 60` Public-Domain Pack ZIP)
- **Figshare Mirror:** [`10.6084/m9.figshare.35496040`](https://doi.org/10.6084/m9.figshare.35496040)
- **Author:** Shuo Yang ([ORCID: 0009-0006-5709-4716](https://orcid.org/0009-0006-5709-4716)), PREPFLORA LTD (London, UK) · Web portal: [wcagdoc.com/research](https://wcagdoc.com/research/2026-pdf-accessibility-fake-green-report)

---

## Key Verified Empirical Findings (`v2.0.0`)

1. **46.91% Open-Web Fake-Green & `6.4×` Test-Suite Blind Spot:** Across `3,022` SHA-256-unique public PDFs (`737` domains; `2,564` deduplicated compiled; `2,105` contrast-assessed vector PDFs), **`46.91%` (`821/1,750`; domain-clustered 95% CI `[40.31%, 54.71%]`)** of real-world open-web vector PDFs fail 240-DPI WCAG 2.1/2.2 SC 1.4.3 color contrast even after passing 100% of `veraPDF` PDF/UA-1 structural checks (`37.98%` in broad waves; `55.41%` in a layout stress wave). Open-source validator/parser test suites fail at only **`7.32%` (`26/355`; `0.0%` in `veraPDF-corpus`)** — a **`6.4×` test-suite blind spot**.
2. **Pre-Tagging Insufficiency & Simpson's Paradox:** `41.37%` (`302/730`) of already pre-tagged open-web vector PDFs (`66.89%` in Design/Marketing) still fail contrast. Pooling 56 monochrome German statutes (`0.0%` fail) with color agency reports creates a spurious `4.49×` government reversal that vanishes under sub-genre stratification (`CMH OR = 0.885, p = 0.835`).
3. **100% ZUGFeRD / Factur-X Archival Cannibalization & Full Recovery:** On `N = 22` matched European hybrid invoices (`20` valid raw PDF/A-3b), naive single-profile PDF/UA-1 tagging breaks **`0/20` (`100%` loss)** of PDF/A-3b containers. XXE-hardened dual-XMP + `GTS_PDFA1` ICC reconciliation restores **`20/20` (`100.0%`, exact paired McNemar `p = 1.91e-6`)** simultaneous `PDF/UA-1 ∩ PDF/A-3b` conformance with **`21/21` (`100%`)** bit-exact embedded XML SHA-256 preservation.
4. **Collateral-Safe Polar sRGB Bisection Surgery & Calibration:** Cuts failing spans by **`92.70%`** across `843` patched files (`180,718 → 13,197`; `680/843 = 80.66%` rescued; `81.31%` ITT across `854` pre-fail files) with `0/843` Gate-1/Gate-3 regressions (`1/843` Gate-4 local tile-SSIM dip) and median `ΔSSIM = 0.00000`. Single-rater 240-DPI inspection (`n = 53`; `n = 55` sensitivity) yields **`85.87%` (`85.25%`)** corpus-weighted precision (`40.3%` / `40.0%` visible Open-Web FG).
5. **Fail-Closed Firewall & Human Semantic Boundary:** `88.06%` (`317/360`) of non-compiled benchmark files are intentional cryptographic/policy holds (`170` PAdES signatures, `58` HTTP 422 owner-locked, `89` policy/complexity, `0` decompression bombs; `0.20%` crashes). Deterministic IRS AcroForm `/TU` semantic accuracy decays **`21/23 (91.3%)` (W-9) → `33/48 (68.8%)` (W-4) → `27/45 (60.0%)` (Form 8821)** despite 100% green `veraPDF` widget checks.

---

## Repository Structure

- `papers/`: Camera-ready 25-page Academic Paper PDF & 24-page Swiss Editorial Companion Report PDF.
- `data/`: `01_fake_green_pdf_audit_v2.csv`, `zenodo_v2_summary.json`, `v3_closure_verified_stats.json` (plus v1.0.0 baseline CSVs preserved for longitudinal auditability).
- `scripts/`: `build_zenodo_v2_dataset.py`, `recompute_v3_closure_stats.py`, and `scripts/experiments/` verification suite.
- `companion_report/`: `state-of-pdf-a11y-2027.md`, `state-of-pdf-a11y-2027.json`, and `llms.txt`.
- **Full `N = 60` Copyright-Free Public-Domain Pack (`124 MB`):** Attached to GitHub Release [`v2.0.0`](https://github.com/wcagdoc/pdf-accessibility-benchmark-2026/releases/tag/v2.0.0) and permanently archived on Zenodo [`10.5281/zenodo.25894874`](https://doi.org/10.5281/zenodo.25894874).

## License

Data compilation & documentation: **CC BY 4.0** (`LICENSE-DATA`). Scripts & analysis code: **MIT License** (`LICENSE-CODE`). Public-Domain Pack inputs retain their upstream public-domain / statutory / Apache-2.0 notices.
