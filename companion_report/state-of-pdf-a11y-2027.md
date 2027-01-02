# The State of Public PDF Accessibility & Remediation Economics (2027)

**Empirical Benchmarks, Dual-Standard Compliance & Institutional TCO**

- **Author:** Shuo Yang ([ORCID: 0009-0006-5709-4716](https://orcid.org/0009-0006-5709-4716)) · PREPFLORA LTD (London, UK)
- **Date:** January 2027 (Corpus & statutory verification through January 2, 2027)
- **Companion Academic Preprint:** *The Fake-Green Compliance Gap: Rendered-Contrast Failure and Dual-Standard Collision Across 3,022 Public PDFs* (`arXiv` preprint — `cs.SE` primary; `cs.HC`, `cs.DL` cross-lists)
- **Open Dataset & Reproducibility Pack:** `Zenodo v2.0.0` · DOI [`10.5281/zenodo.25660457`](https://doi.org/10.5281/zenodo.25660457) (zero-PII audit tables, `B=2,000` cluster-bootstrap scripts, standalone 4-gate verifier, and `N=60` copyright-free Public-Domain Reproducibility Pack)
- **For Agents:** Structured chart, statutory, landscape, and TCO data live at [`state-of-pdf-a11y-2027.json`](./state-of-pdf-a11y-2027.json); concise reading guide and citation index at [`llms.txt`](./llms.txt).

### Citation Box

```bibtex
@techreport{yang2027statepdfa11y,
  title       = {The State of Public PDF Accessibility \& Remediation Economics (2027):
                 Empirical Benchmarks, Dual-Standard Compliance \& Institutional TCO},
  author      = {Yang, Shuo},
  institution = {PREPFLORA LTD},
  address     = {London, United Kingdom},
  year        = {2027},
  month       = jan,
  note        = {Companion to arXiv Preprint v2.0; dataset Zenodo v2.0.0: doi:10.5281/zenodo.25660457}
}
```

- **APA:** Yang, S. (2027, January). *The State of Public PDF Accessibility & Remediation Economics (2027): Empirical Benchmarks, Dual-Standard Compliance & Institutional TCO*. PREPFLORA LTD. Open dataset: https://doi.org/10.5281/zenodo.25660457
- **IEEE:** S. Yang, "The State of Public PDF Accessibility & Remediation Economics (2027): Empirical Benchmarks, Dual-Standard Compliance & Institutional TCO," PREPFLORA LTD, London, U.K., Jan. 2027. Data archive: doi:10.5281/zenodo.25660457.

### Conflict-of-Interest & Methodology Disclosure

- **Commercial Affiliation:** The author is founder and managing director of **PREPFLORA LTD** (London, UK), developer of the `WCAGDoc` reference compiler evaluated in our companion arXiv paper. Commercial pricing, market taxonomy, institutional TCO, and policy playbooks are isolated strictly in this companion report to keep the academic manuscript vendor-neutral.
- **Independent Oracles & Public Pricing:** Structural validation relies on open-source `veraPDF 1.30.4` (`MPL-2.0`/`GPLv3+`), rendered contrast uses W3C WCAG 2.1/2.2 SC 1.4.3 at 240 DPI (`PDFium`), and visual fidelity uses `SSIM`. Comparative benchmarks in Sections 3–4 come exclusively from public procurement contracts, published vendor rate cards, and explicit internal Track 2 QA budgets.
- **Sampling & Epistemic Limits:** The `3,022`-PDF corpus (`737` domains) is a stratified, non-probability diagnostic benchmark—not a random web crawl—partitioned cleanly into real-world Open-Web documents vs. open-source validator/parser fixtures with `B=2,000` domain-clustered bootstrap CIs (`seed=2027`). Per the PDF Association's *Matterhorn Protocol 1.1*, software can verify at most **87 of 136 conditions (`64.0%`)**, leaving **47 (`34.6%`)** to human semantic judgment and **2 (`1.5%`)** untestable. **No human blind or low-vision (BLV) screen-reader subjects participated in this phase**; automated four-gate passes establish machine-verifiable Track 1 readiness, not Track 2 human usability attestation.

---

## Section 1: Executive Empirical Findings

Synchronized statutory mandates across the U.S., EU, UK, and Canada are forcing institutions to remediate legacy PDF backlogs at scale. Yet compliance governance still treats a passing `ISO 14289-1` (`PDF/UA-1`) structural check (`veraPDF` or PAC) as sufficient proof of accessibility.

Our six-wave audit (`v3–v8`) of **`3,022` SHA-256-unique public PDFs** (`67,159` positive pages, `737` domains; `2,939` benchmarked; `2,579` raw compiled covering `36,410` pages, `192,317,124` `veraPDF` assertions, `10,790,604` 240-DPI text spans, and `19.59` single-worker compute-hours) exposes two widespread failure modes invisible to structural-only audits: **rendered-pixel contrast failure ("Fake-Green")** and **archival compliance cannibalization on European hybrid e-invoices**.

Deduplicating `15` cross-wave files yields **`2,564` unique compiled PDFs** (`36,358` pages, `191,932,575` passed assertions, `10,774,698` spans). Excluding `459` unassessed scanned-OCR or zero-text files from the contrast denominator leaves **`2,105` contrast-assessed vector PDFs**: **`1,750` Open-Web real-world documents** (`632` domains) and **`355` OSS validator/parser regression fixtures** (`13` domains).

### Fig. 1.1: `46.91%` of Open-Web vector PDFs fail WCAG 1.4.3 contrast after passing `PDF/UA-1`—a `6.4×` blind spot versus OSS test suites (`7.32%`)

**46.91%** (`821 / 1,750`; **95% domain-clustered CI `40.31%–54.71%`**, `632` domains) of real-world Open-Web vector PDFs fail 240-DPI WCAG 2.1/2.2 SC 1.4.3 contrast (`4.5:1` normal, `3.0:1` large) even after passing `100%` of `veraPDF` `PDF/UA-1` structural checks. Under the conservative all-compiled lower bound counting unassessed scans as passing (`821 / 2,119`), `38.74%` still fail. Stratified by sampling wave, prevalence spans **`37.98%` (`324 / 853`; CI `23.58%–52.42%`)** across Broad Multi-Sector Waves (`v3–v6, v8`, `85` domains) and **`55.41%` (`497 / 897`; CI `50.72%–59.84%`)** across the Targeted Stress Wave (`v7_core + v7_giant`, `561` domains).

Open-source validator and parser suites (`veraPDF-corpus`, `mozilla/pdf.js`, `PAC/NVDA` reproducers, `taggedpdf.com`, and parser fixtures) fail at only **`7.32%` (`26 / 355`; CI `2.63%–12.17%`, `13` domains)**—and **`0.0%` (`0 / 73`)** in `veraPDF-corpus`. That **`6.4×` test-suite blind spot** carries non-overlapping cluster CIs: testing accessibility tools solely on conformance unit suites misses over `84%` of real-world contrast failures.

|Deduplicated Cohort (`Zenodo v2.0.0`)|Compiled|Assessed|FG|Vector FG %|95% Cluster CI|Domains|All-Comp LB|
|:---|---:|---:|---:|---:|:---:|---:|---:|
|**Open-Web Real-World (Total)**|**2,119**|**1,750**|**821**|**46.91%**|`[40.31%, 54.71%]`|**632**|**38.74%**|
|↳ *Broad Waves (`v3–v6, v8`)*|1,116|853|324|**37.98%**|`[23.58%, 52.42%]`|85|29.03%|
|↳ *Stress Wave (`v7`)*|1,003|897|497|**55.41%**|`[50.72%, 59.84%]`|561|49.55%|
|**OSS Validator/Parser Fixtures**|**445**|**355**|**26**|**7.32%**|`[2.63%, 12.17%]`|**13**|**5.84%**|
|**Pooled Deduplicated Total**|**2,564**|**2,105**|**847**|**40.24%**|`[33.18%, 48.66%]`|**643**|**33.03%**|

Pixel-invariance controls rule out compiler pixel drift as the root cause: across **`1,553` pixel-identical outputs (`SSIM == 1.0000`)**, **`37.41%` (`581 / 1,553`)** still fail WCAG 1.4.3 contrast (versus `48.19%` [`266 / 552`] for `SSIM < 1.0000`).

### Fig. 1.2: Pre-tagging is necessary but insufficient—`41.37%` of pre-tagged Open-Web vector PDFs still fail contrast

Pre-existing `/StructTreeRoot` tagging lowers document-level contrast-failure odds on Open-Web vector PDFs—**`41.37%` (`302 / 730`)** pre-tagged vs. **`50.88%` (`519 / 1,020`)** untagged (`Δ = -9.51 pp`; doc-level Fisher $\text{OR} = 0.681, p = 1.01 \times 10^{-4}$; sector CMH $\text{OR}_{\text{MH}} = 0.656, p = 7.15 \times 10^{-5}$)—yet attenuates to borderline significance under `632`-domain clustering (**95% CI `[-20.96, +0.70] pp`**, cluster **OR `0.68 [0.43, 1.03]`**). Over two in five pre-tagged Open-Web vector PDFs—including **`66.89%`** in `Design_Marketing_Brochures` (`101 / 151`), `45.45%` in `Academic_STEM_Standards`, `44.29%` in `HigherEd_ADA_Public`, and `39.72%` in `Finance_Commerce_EAA`—still violate SC 1.4.3.

|Sector (`Zenodo v2.0.0` Assessed)|$n$|FG %|95% Cluster CI|Pre-Tagged FG %|Untagged FG %|Doc OR|
|:---|---:|---:|:---:|---:|---:|---:|
|`Design_Marketing_Brochures`|311|**72.67%**|`[65.63%, 80.94%]`|**66.89%** (`101/151`)|78.12% (`125/160`)|0.566|
|`Finance_Commerce_EAA`|392|**58.67%**|`[42.02%, 73.06%]`|**39.72%** (`56/141`)|69.32% (`174/251`)|0.292|
|`Academic_STEM_Standards`|153|**52.29%**|`[17.92%, 82.43%]`|**45.45%** (`10/22`)|53.44% (`70/131`)|0.726|
|`HigherEd_ADA_Public`|268|**47.01%**|`[38.70%, 54.96%]`|**44.29%** (`62/140`)|50.00% (`64/128`)|0.795|
|`General_Web_Archival_I18n`|289|**31.83%**|`[26.00%, 45.22%]`|**29.09%** (`32/110`)|33.52% (`60/179`)|0.814|
|`Forms_Tables_Enterprise`|175|**24.00%**|`[14.29%, 38.24%]`|**22.86%** (`24/105`)|25.71% (`18/70`)|0.856|
|`Government_Municipal_Legal`*|162|**15.43%**|`[6.47%, 31.00%]`|**27.87%** (`17/61`)|7.92% (`8/101`)|4.491*|
|`Validator_Parser_Fixtures`|355|**7.32%**|`[2.63%, 12.17%]`|**5.70%** (`11/193`)|9.26% (`15/162`)|0.592|

> **Government Simpson's Paradox Note:** Aggregate `Government_Municipal_Legal` shows an illusory inversion (`27.87%` pre-tagged vs. `7.92%` untagged, $\text{OR}=4.491, p=0.00127$) solely because `56` monochrome German statutory dumps (`gesetze-im-internet.de`, `0` pre-tagged, `0/56 = 0.0%` FG; after moving `23` monochrome ASCII IETF RFCs to `Academic_STEM_Standards`) are pooled with full-color UK NHS/Council (`45.0%` PT vs. `41.7%` Unt), French RGAA, and US/CA agency reports. Stratifying by sub-genre removes the reversal completely (**CMH $\text{OR}_{\text{MH}} = 0.885, p = 0.835$**).

### Fig. 1.3: Failure climbs to a `72.97%` cliff at `51–100` pages before `>100p` timeout survivorship sets in

Fake-Green escalates monotonically from **`23.68%`** (`31.17%` Open-Web) on `1–5p` files to **`57.56%`** (`6–20p`), **`63.77%`** (`21–50p`), and peaks at **`72.97%` (`54 / 74`)** on **`51–100p` reports** (`3.08×` pooled / `2.34×` Open-Web above `1–5p`). The apparent drop on `101–200p` (`62.22%`, `28/45`) and `>200p` (`40.00%`, `6/15`) coincides with compilation timeouts surging from `0.06%` (`1–5p`) and `1.18%` (`51–100p`) to **`12.07%` (`7/58`)** and **`39.47%` (`15/38`)**, censoring visually dense giant reports while simpler text-heavy volumes survive.

### Fig. 1.4: Metadata-verified generators (`n >= 15`) diverge sharply in failure (`23.5%–89.5%`) and rescue (`57.6%–100.0%`)

Authoring attribution uses PDF `Producer`/`Creator` metadata strictly across `v7+v8` deduplicated vector-assessed PDFs with **`n >= 15`** (excluding low-$n$ exploratory tools like `Figma n=7` and `Ghostscript/Cairo/Quartz n=7` from headlines; recorded as exploratory in `state-of-pdf-a11y-2027.json`). Rates reflect **visual-genre confounding** (photo-rich layouts vs. text memos) rather than pure tool causality.

|Metadata-Verified Generator (`v7+v8`, `n >= 15`)|$n$|Fake-Green %|95% Wilson CI|Auto Rescue %|
|:---|---:|---:|:---:|---:|
|**Adobe Illustrator**|38|**89.47%**|`[75.87%, 95.83%]`|57.58% (`19/33`)|
|**PowerPoint / Slides**|29|**86.21%**|`[69.44%, 94.50%]`|68.00% (`17/25`)|
|**Adobe InDesign**|272|**66.91%**|`[61.12%, 72.23%]`|67.04% (`120/179`)|
|**Canva**|63|**65.08%**|`[52.75%, 75.67%]`|**87.80%** (`36/41`)|
|**Chromium / HTML-to-PDF**|29|**44.83%**|`[28.41%, 62.45%]`|**100.00%** (`13/13`)|
|**Other / Unknown**|299|**44.82%**|`[39.28%, 50.48%]`|79.55% (`105/132`)|
|**LaTeX / TeX**|129|**43.41%**|`[35.17%, 52.03%]`|**89.29%** (`50/56`)|
|**Adobe Acrobat / PDF Lib**|84|**32.14%**|`[23.13%, 42.72%]`|70.83% (`17/24`)|
|**Excel / Spreadsheets**|17|**29.41%**|`[13.28%, 53.13%]`|**100.00%** (`5/5`)|
|**Programmatic SDK**|16|**25.00%**|`[10.18%, 49.50%]`|75.00% (`3/4`)|
|**Word / Office**|277|**23.47%**|`[18.86%, 28.80%]`|**83.08%** (`54/65`)|

### Fig. 1.5: Failing spans concentrate sharply (`Gini = 0.9210`), and polar sRGB bisection removes `92.70%` of patched spans (`81.31%` ITT)

Failing spans across `2,105` assessed PDFs follow an extreme Pareto curve (**`Gini = 0.9210`**): the top **`1%` of documents account for `43.96%` of all failing spans**, the top **`5%` for `75.54%`**, and the top **`10%` for `87.79%`** (`top 15% = 93.50%`). Polar sRGB bisection contrast surgery (audited via `CIEDE2000`) with inline color save/restore anti-bleed isolation (obeying ISO 32000-1 §8.2) removes **`92.70%`** of failing spans across `843` patched PDFs (**`180,718 → 13,197`**, rescuing **`680 / 843 = 80.66%`**; intent-to-treat across all `854` pre-fail files including `9` Wave v7 timeouts and `2` early Wave v4 OCR flags: **`81.31%`**, `206,028 → 38,507`, `680 / 854 = 79.63%`) with **`0 / 843` (`0.00%`)** Gate-1/Gate-3 regressions, **`1 / 843` (`0.12%`)** Gate-4 local tile-SSIM regression (`V7_FRM128`, global SSIM `0.9686 → 0.9651`), and median **`ΔSSIM = 0.00000`** (`p05 = -0.00016`, `p01 = -0.00079`, worst `ΔSSIM = -0.00349`; post-surgery min `SSIM = 0.9605` among pre-passing files). Single-rater sighted visual inspection across `n = 53` stratified 240-DPI hotspot crops yields **`85.87%`** corpus-weighted visible-text precision (`100.0%` [`43/43`] above `CR = 1.05`; `0/10` at `CR = 1.00`; **`85.25%`** conservative sensitivity retaining `2` dropped `≤ 1.05` files as FPs), adjusting Open-Web visible-text Fake-Green to **`40.3%`** (`40.0%` sensitivity) and effective visible rescue to **`84.0%`** (`84.7%` sensitivity).

Four additional systems metrics define operational reliability: (1) once automated tagging clears raw missing-tree and catalog errors (**`60.47%`** of `387` rule-document hits across `59` failing raw PD-60 PDFs vs. `12.66%` Clause `7.21` and `26.87%` Clauses `7.2–7.20`), residual post-tagging ISO 14289-1 failures invert **`6.2×`** into **Clause `7.21` font/`ToUnicode` (`78.23%` [`97/124`] historical vs. `17.74%` Clauses `6.2/7.1` and `4.03%` other)**; (2) **`88.06%` (`317 / 360`)** of non-compiled benchmark files are intentional fail-closed holds (`170` `PAdES` signatures + `58` HTTP 422 owner-locked + `89` policy/complexity/lock holds with **`0`** decompression bombs triggered; `37` timeouts; only **`6 / 2,939 = 0.20%`** true crashes), and opt-in overrides pass `4/4` gates at **`91.15%` (`175 / 192`)**; (3) on the `N = 60` copyright-free Public-Domain Pack, an external Headless Chromium HTML-to-PDF reflow control scores `0/60` on strict `PDF/UA-1`, `SSIM >= 0.96` (median `0.1663`), and ZUGFeRD dual compliance (`44/50` [`88.0%`] on reflow contrast), Structural-Only tagging passes `60/60` `PDF/UA-1` and `10/10` ZUGFeRD dual but leaves `11/58` (`19.0%`) Fake-Green, and Full 4-Gate closes to `57/58` (`98.3%`) assessed (`57/60` [`95.0%`] strict fail-closed; exact paired McNemar $p = 1.95 \times 10^{-3}$; `59/60` `SSIM >= 0.96`); and (4) deterministic IRS AcroForm `/TU` semantic accuracy decays monotonically—**`21/23 (91.3%, 95% Wilson CI [73.2%, 97.6%])` (W-9) → `33/48 (68.8%, [54.7%, 80.1%])` (W-4) → `27/45 (60.0%, [45.5%, 73.0%])` (Form 8821)**—quantifying the irreducible Track 2 human-review boundary.

### Fig. 1.6: Matched ZUGFeRD / Factur-X audit recovers `20 / 20` (`100%`) dual `PDF/UA-1 ∩ PDF/A-3b` conformance with `21 / 21` bit-exact XML SHA-256

On a matched corpus of **`N = 22` European ZUGFeRD / Factur-X hybrid invoices** (`14` EU reference + `8` wild `V8_WLD*`, comprising **`20` valid raw `PDF/A-3b`** files plus `2` upstream-invalid raw files `V8_EU005`/`V8_EU013`), naive `PDF/UA-1` tagging caused **`100%` (`0 / 20`) archival cannibalization** via single-profile XMP overwrite and uncalibrated `/DeviceRGB` writes. XXE-hardened dual-XMP reconciliation plus `GTS_PDFA1` sRGB `OutputIntent` enforcement recovered **`20 / 20` (`100.0%`)** valid raw invoices (**`12 / 12` EU** + **`8 / 8` wild `V8_WLD*`**; `22 / 22` `PDF/UA-1`; exact paired McNemar `b = 20, c = 0`, **$p = 1.91 \times 10^{-6}$**) verified by standalone `veraPDF 1.30.4 CLI` (`-f ua1`, `-f 3b`), while maintaining **`21 / 21` (`100.0%`)** bit-exact embedded XML SHA-256 integrity across every file carrying upstream XML (`V8_EU008` held zero XML streams upstream and downstream).

---

## Section 2: Global Regulatory Enforcement Calendar (2026–2028)

Two legal shifts define the 2026–2028 window: **both U.S. federal rules received one-year Interim Final Rule (IFR) extensions in Spring 2026**, while **European accessibility laws and mandatory B2B e-invoicing are already colliding in live enforcement**.

|Jurisdiction & Statute|Legal Citation|Verified Deadlines (Jan 2027)|Technical Standard|PDF Scope & Verified Landmarks|
|:---|:---|:---|:---|:---|
|**U.S. DOJ — ADA Title II** (State/Local, HigherEd, K-12)|`28 CFR Part 35, Subpart H`; `89 FR 31320`; **IFR `91 FR 20902`** (`2026-07663`, Apr 20, 2026)|**Apr 26, 2027** (`≥50k` pop.)<br>**Apr 26, 2028** (`<50k` & special districts)|**WCAG 2.1 AA**|`§ 35.201(b)` exempts preexisting PDFs **only if NOT** actively used for services/programs. `§ 35.204` governs undue burden.|
|**U.S. HHS — Section 504** (Healthcare, Hospitals, Plans)|`45 CFR Part 84`; `89 FR 40066`; **IFR `91 FR 25496`** (eff. May 7, pub. May 11, 2026)|**May 11, 2027** (`≥15` emp.)<br>**May 10, 2028** (`<15` emp.)|**WCAG 2.1 AA**|`§ 84.85(b)` keeps active patient intake, IRS 501(r), formulary, and benefit PDFs non-exempt; `§ 84.84` burden test.|
|**U.S. — New York State**|`State Tech. Law § 103-d`; `Exec. Law § 170-f`; `NYS-P08-005`|**Jan 1, 2027** *(active)*|**WCAG 2.2 AA**|Covers NY state agencies (incl. public university systems) and state contractors/vendors.|
|**EU — EAA & WAD**|`Directive (EU) 2019/882` (EAA); `Directive (EU) 2016/2102` (WAD)|**WAD:** Active<br>**EAA:** Active **Jun 28, 2025**|**`EN 301 549 v3.2.1`** *(active OJEU, WCAG 2.1 AA)*; **`v4.1.1`** *(**Sept 2, 2026**, WCAG 2.2 AA + Annex ZB, **pending OJEU**)*|Clause 10 covers PDFs, invoices, contracts, and manuals. `EAA Art. 14 / Annex VI` bars *"lack of priority, time, or knowledge"* as disproportionate burden.|
|**Germany — BFSG & E-Rechnung**|`BFSG` (`BGBl. 2021 I S. 2970`, `§ 37`); `§ 14 UStG` (`BGBl. 2024 I Nr. 108`)|**BFSG:** Active **Jun 28, 2025**<br>**E-Rechnung (`>€800k`):** **Jan 1, 2027**<br>**All B2B:** **Jan 1, 2028**|`EN 301 549` + `EN 16931` (`XRechnung` / `ZUGFeRD`)|`§ 37 BFSG` fines up to **€100,000** (MLBF) + UWG injunctions. Plain PDFs lose domestic B2B e-invoice validity for `>€800k` issuers on Jan 1, 2027.|
|**France — RGAA, ARCOM & Factur-X**|`Loi n° 2005-102` Art. 47; `Ord. n° 2023-859`; `RGAA 4.1.2` Crit. 13.3|**RGAA/ARCOM:** Active<br>**Factur-X:** **Sept 1, 2026** (Large/ETI) / **Sept 1, 2027** (SMEs)|`RGAA 4.1.2` + `EN 16931` / `Factur-X`|*Tribunal judiciaire de Caen* (*apiDV et Droit Pluriel c/ Carrefour France*, *Ordonnance de référé*, **Jun 4, 2026**): rejected ~71% partial RGAA on e-commerce web/mobile services under *obligation de résultat*, **`€500/day`** *astreinte*. **ARCOM `Décision n° 2026-358`** (**Jun 24, 2026**): *mise en demeure* to DGFiP (`impots.gouv.fr`) over PDF tax notices.|
|**UK — PSBAR 2018**|`SI 2018/952` (Reg. 7 DBA)|**Active** (WCAG 2.2 AA GDS benchmark since **Oct 2024**)|**WCAG 2.2 AA**|Active administrative PDFs in scope regardless of date. GDS `2022–2024` report (Dec 17, 2024; 1,203 sites) flagged improper Reg. 7 waivers.|
|**Canada — ACA & Ontario AODA**|Federal `SOR/2025-255` (Dec 2025); Ontario `O. Reg. 191/11`|**AODA:** Active<br>**ACA ICT:** **Dec 2027 – 2028**|`CAN/ASC-EN 301 549` (Federal); WCAG 2.0 AA (AODA)|`SOR/2025-255` places federally regulated digital documents under binding statutory AMPs.|

### Endogenous Erosion of "Undue / Disproportionate Burden" Shields

Parallel U.S. enforcement reinforced buyer rigor: the **FTC's April 2025 `$1,000,000` consent order against accessiBe** (refund claims open **Dec 17, 2026 – Mar 17, 2027**) ended credible claims that JavaScript overlays deliver compliance (`0%` PDF coverage), while the **March 2026 `$150M` DOJ/FTC ROSCA settlement with Adobe** loosened per-seat desktop lock-in.

Crucially, legal hardship shields (`28 CFR § 35.204`, `45 CFR § 84.84`, UK `SI 2018/952 Reg. 7`, EU `EAA Art. 14 / Annex VI`) weigh remediation cost against total institutional budget. Legacy `$3.50–$60.50/page` bureau pricing (DOJ 2024 FRIA: `$21B–$34B` 10-year PV across ~91,489 U.S. public entities; UK university DBAs citing `>£1.4M` for 8,500 PDFs at `~£10/page`) made burden exemptions routine. Once deterministic Track 1 compilation compresses mechanical tagging and contrast cost by `96%–99%`, legacy cost-based disproportionate-burden defenses erode endogenously for non-micro organizations.

---

## Section 3: Six-Archetype Remediation Ecosystem Landscape

No single architecture covers every PDF workflow. Client-side JavaScript overlays (`accessiBe`, `UserWay`) are excluded entirely because browser DOM scripts cannot tag or repair binary PDF downloads (`0%` PDF/UA coverage). The genuine PDF ecosystem spans **six archetypes**:

|Archetype|Exemplars|Licensing & Deployment|`PDF/UA-1`, `PDF/UA-2` & `PDF/A-3b`|Genuine Strengths|Structural Trade-Offs|
|:---|:---|:---|:---|:---|:---|
|**1. Manual Desktop Suites**|Adobe Acrobat Pro; CommonLook PDF; `axes4` (`axesPDF`/`axesWord`)|Desktop (Windows-heavy). `$240–$1,150+/seat/yr` (commercial agency plugins up to five figures).|**UA-1:** High (skilled operator)<br>**UA-2:** **Strong** (`axesPDF 2.5+`)<br>**3b XML:** Manual|Gold standard for low-level tag surgery, AcroForm/JS authoring, redaction, PKI signatures, and Word-to-PDF/UA (`axesWord`).|`5–15 min/pg` labor; Windows lock-in (`CommonLook`/`axesPDF`); Acrobat's built-in checker does not cover all 87 machine-checkable Matterhorn 1.1 rules and drops tags on re-export.|
|**2. Cloud Visual SaaS & Managed Bureaus**|Equidox; Continual Engine (`PREP`); Allyant & AbleDocs|Cloud SaaS (`$1k/acct` to `$166k/yr` county deals) OR human queues (`$1.25–$60.50/pg`).|**UA-1:** Strong (bureaus cover **Track 1 + Track 2**)<br>**UA-2:** Evolving<br>**3b XML:** None|Best when institutions lack internal Track 2 QA staff (handwritten scans, STEM equations in `PREP`, turnkey human-attested forms).|Linear per-page cost breaks on 10k–100k+ backlogs; 3–20 business-day queues; seat rationing; persistent cloud complicates FERPA/HIPAA/MAR.|
|**3. Web Governance Scanners & LMS Add-Ons**|Siteimprove; Silktide; Anthology Ally; YuJa Panorama; DocAccess|SaaS crawlers (`£5k–£44k+/yr`), FTE LMS suites (`$8k–$110k+/yr`), or per-file HTML rent.|**UA-1:** Partial / probabilistic (`DocAccess` wraps HTML without tagging PDF)<br>**UA-2 / 3b:** No|Indispensable for whole-site HTML/DOM monitoring (`Siteimprove`/`Silktide`) and in-LMS student alternative formats (`Ally`/`Panorama`).|LMS tools stop at login walls (exposing public `.edu` PDFs); probabilistic AI risks fake-green drift; rented HTML wrappers vanish on cancellation.|
|**4. Developer SDKs, Cloud APIs & OSS**|Commercial: `iText 9`, `Apryse`, `PDFix`, `Nutrient`, Adobe Auto-Tag API. OSS: `WeasyPrint`, `Puppeteer`, `pdfmake`.|OEM SDK (`$15k–$45k+/yr`), metered cloud (`$0.50/pg` Adobe), or **GNU AGPLv3** (`iText Core`).|**UA-1:** High (commercial); mixed (OSS)<br>**UA-2:** **Native Emission Leaders (`iText 9`, `Apryse`, `PDFix`)**<br>**3b XML:** Commercial `iText`/`PDFix`|**Best-in-class for greenfield programmatic generation** and **native `ISO 14289-2 (PDF/UA-2)` emission**, broad CAD/DOCX ops, and offline SDKs (`PDFix`).|Viral `GNU AGPLv3` copyleft risk (`iText Core`); OSS HTML engines frequently fail `veraPDF`; Adobe API caps at 200 non-scanned / 100 scanned pages with 24h retention.|
|**5. Standalone OSS & Free Validators**|`veraPDF` (`MPL-2.0`/`GPLv3+`); `PAC 2024/2026`; `PAVE`|Local CLI/desktop (`PAC` Windows-only) or web (`PAVE`). Free / OSS.|**UA-1, UA-2 & 3b:** **Authoritative ground-truth oracles**|Essential independent verification layer for CI/CD gates, procurement audits, and research benchmarking.|Verification only (no batch remediation); `PAC 2026` is Windows-only; `PAVE` forbids confidential/personal files.|
|**6. Deterministic Multi-Gate Compilers & MCP Gateways**|**WCAGDoc** (`PDFBox` + embedded `veraPDF` + 4-Gate QA + MCP)|US-West `tmpfs` ZDR cloud + Cloudflare Edge OR air-gapped Customer-VPC Docker. Unlimited-seat passes (`$1,690–$3,990/yr`), API (`€0.032–€0.050/pg`), VPC OEM; **Zero AGPL**.|**UA-1:** Deterministic 4-Gate<br>**UA-2:** Validated via `veraPDF` *(native emission conceded as future work)*<br>**3b XML + HTML5:** Dual `UA-1 ∩ 3b` + bit-exact XML + WCAG 2.2 AA HTML5|Optimal for high-volume legacy PDF remediation across mixed Mac/Win teams, AI agent/CI pipelines (MCP), dual ZUGFeRD billing, and pixel-locked contrast surgery.|**Conceded limits:** Does not replace Track 2 human attestation (`47/136` checkpoints); does **not yet emit native `PDF/UA-2`** (commercial SDKs lead); not a visual PDF/AcroForm editor; hosted cloud lacks `SOC 2 Type II` / `ISO 27001` as of Jan 2027 (use VPC Docker for ePHI/EU residency).|

---

## Section 4: Four-Archetype Institutional All-In TCO Model & Parametric Sensitivity

> **Vendor-Affiliation & Track 2 Sampling Disclosure:** The Deterministic Track 1 column uses published **`WCAGDoc v3.0.0`** list pricing paired with budgeted **internal Track 2 human semantic QA hours** (`60–200h/yr`, modeling risk-stratified human QA sampling on high-impact public forms and templates rather than 100% page-by-page bureau review) to prevent the "free-labor fallacy." All incumbent rates derive strictly from public contracts and published storefronts verified in January 2027.

### 4.1 Verified Public Contract & Rate-Card Sources

- **Managed Bureaus:** Harvard University schedule (`$4.00–$5.50/pg` simple, `$8.00–$13.20/pg` complex, `$11.50–$60.50/pg` forms/STEM/scans, `+25%–50%` rush); WA State DES Contract `02024` (Allyant, May 18, 2026: `$3.50–$8.80/pg` std, `+$20–$30.90/pg` forms, `+$25/pg` 4-hr rush); Virginia Higher Ed `VHEAP` (Allyant `$5/$8/$40+/pg`; Continual Engine `$1.25–$4.00/pg`); Syracuse Univ. (`$5–$8/pg` + `50%` rush).
- **Desktop Seats:** Adobe Acrobat Pro (`$239.88` Ind., `$287.88/user/yr` Teams; UW Mar 2025 campus estimate `$800k–$1.3M/yr`); CommonLook (MinnState `MNSCU-2026-058892` `$322.53–$703.57/seat/yr`; VHEAP `$1,199/seat/yr` + Acrobat Pro; commercial agency quotes reported up to `CAD $15,000/seat/yr`); `axes4` (`€549/$650` `axesPDF Team` to `€949/$1,150` Full); `PDFix` (`€350/$599` Pro no batch; `€1,000/seat/yr` Enterprise).
- **Cloud SaaS, LMS & APIs:** Equidox (NYU `~$1k/acct`; Alameda County `#29776` `$500k / 3 yrs`); UK G-Cloud 14/15 (Siteimprove `£8k–£28.7k/yr` + `£6.3k` onboarding; Silktide `£5k–£44k+/yr`); Anthology Ally (GSA `GS-35F-0554M`: `$8k–$110k+/yr`); YuJa Panorama (`$30k–$31.5k/yr`, Oakton/McHenry board packets); Adobe Auto-Tag API (`10 tx/pg` ≈ `$0.50/pg`); `iText`/`Apryse` OEM (`$15k–$45k+/yr`); `WCAGDoc v3.0.0` (`$1,690/yr` 15k cr, `$3,990/yr` 40k cr unlimited seats; `€249/mo` 5k cr / `€799/mo` 25k cr = `€0.032/pg`; `€12k–€36k/yr` flat VPC Docker; `1 cr/pg` native, `2 cr/pg` OCR/deep, `0 cr` unchanged-page carry-over / contrast / HTML5).

### 4.2 Four-Archetype All-In Year-1 TCO Matrix

Deterministic Track 1 compilation plus budgeted internal Track 2 QA reduces all-in Year-1 TCO by **`1.4×–27.3×`** across all modeled pairs—and **`2.4×–27.3×`** across standard commercial desktop and managed workflows (narrowing to `1.8×` only against non-commercial academic CommonLook seating on 5k pages, and `1.4×` against low-tier metered SDKs on 300k invoices).

|Archetype, Volume & QA Rate|Incumbent All-In Year-1 TCO|Deterministic Track 1 + Track 2 QA (All-In Yr 1)|Compression|
|:---|:---|:---|---:|
|**A. U.S. 20k-FTE Public Univ.**<br>`40k pgs/yr` (75% native / 25% OCR); `$40/hr` QA|Allyant Bureau `$144k–$374k`; Acrobat Manual (50 seats) `$281,061`; Adobe API+Teams `$141,061`; Anthology Ally+overflow `$126k`; Equidox/CommonLook `$95k–$110k`; Continual Engine `$73,500`|**`$13,680 / yr`** (`$0.34/pg`)<br>*`$5,680` SW (`50k` OCR-weighted cr, unlimited seats) + `$8,000` (`200h` Track 2 QA)*|**`5.4× – 27.3×`**|
|**B. 15-Person Web Agency (50 Clients)**<br>`12k pgs/yr`; 10 Mac / 5 Win; `$85/hr` QA|CommonLook Comm. (3 seats) `$121,714`; `axesPDF` (5 seats+VMs) `$106,500`; Bureau (`$6/pg`) `$74,550`; `PDFix` Ent. `$64,900` *(JS overlays `$24.5k–$74.5k`: `0%` PDF)*|**`$6,790 / yr`** (`$2.82/client/mo` SW)<br>*`$1,690` SW (`15k cr`, unlimited seats + resale) + `$5,100` (`60h` Track 2 QA)*|**`9.6× – 17.9×`**|
|**C. IR / ESG / AEC Consultancy**<br>`25×200p` (`5k pgs/yr`, 50% deep); 8 Mac; `$110/hr` QA|Acrobat Manual+Re-Export `$139,803`; Bureau+48h Rush `$62,750–$134,750`; CommonLook (4 seats, non-comm to comm) `$17,948–$60,352`; `axesPDF` (8 Mac+VMs) `$23,700`|**`$9,940 / yr`** (`$398/rpt`)<br>*`$1,690` SW (`15k cr`, 0-cr unchanged-page carry-over) + `$8,250` (`75h` senior Track 2 QA)*|**`1.8× – 14.1×`**<br>*(`2.4×–14.1×` std)*|
|**D. German ZUGFeRD Billing ISV**<br>`300k inv/yr` (`25k/mo`); dual `UA-1 ∩ 3b`; Zero AGPL; `€2,500/dev-wk`|Adobe API (`3M tx`, no XML guarantee) `~€143k+`; DIY OSS `€45k–€75k` (+`€15k/yr`); `iText` OEM `€25k–€65k+`; `PDFix` SDK `€17.5k–€35k`|**`€12,088` Yr 1 / `€9,588` Yr 2+** (`€0.032/inv` API + `€2.5k` setup; air-gapped VPC OEM `€14.5k–€38.5k` Yr 1)|**`1.4× – 11.8×`**|

### 4.3 Parametric Global Demand & Software-Deflation Sensitivity (`±40%`)

Separated strictly from empirical corpus telemetry, a 20-segment bottom-up model anchored to official institutional registries (`NCES IPEDS`, `Census COG/SUSB`, `HHS RIA`, `FDIC/NCUA`, `Destatis`, `INSEE`, `GOV.UK/HESA/NHS`, `Eurostat`, `ECB`, `AgID`, `StatCan/ALGA`) identifies **`595,462` in-scope organizations**—of which **`531,288` (`89.2%`)** hold unremediated backlogs producing **`~8.76B` pages/year** centrally:

|Parametric Scenario|Annual Pages|Manual Ceiling (`$4–$6/pg`)|Software TAM|SAM (`182,972` Orgs)|
|:---|---:|:---:|---:|---:|
|**Low (`-40%`)**|`5.26B pgs/yr`|`$21.0B – $31.5B/yr`|**`$0.63B / yr`**|**`$212.3M / yr`**|
|**Central Estimate**|**`8.76B pgs/yr`**|**`$35.0B – $52.6B/yr`**|**`$1.05B / yr`**|**`$353.9M / yr`**|
|**High (`+40%`)**|`12.26B pgs/yr`|`$49.0B – $73.6B/yr`|**`$1.47B / yr`**|**`$495.5M / yr`**|

---

## Section 5: Practitioner "What It Means" Playbooks

### 1. Municipal & Higher-Ed ADA Title II Teams (Apr 26, 2027 / 2028)

**What it means:** The DOJ one-year extension (`91 FR 20902`) buys triage time, not immunity. Public higher-ed PDFs exhibit **`47.01%`** Open-Web Fake-Green (`44.29%` even when pre-tagged), and `51–100p` catalogs hit the **`72.97%`** failure cliff.

- Prioritize active `28 CFR § 35.201(b)` service PDFs (admissions, aid, permits, board packets)—publication date does not exempt active forms.
- Pair `veraPDF` with a mandatory 240-DPI WCAG 1.4.3 contrast gate; never rely on LMS tools that stop at login walls.
- Refresh `§ 35.204` / UK `Reg. 7` undue-burden memos using modern Track 1 economics, and allocate human CPACC hours to complex forms (`91.3% → 60.0%` `/TU` decay) and charts.

### 2. EU E-Invoicing, ZUGFeRD / Factur-X & BFSG / RGAA Teams

**What it means:** Germany's `>€800k` B2B e-invoicing deadline (**Jan 1, 2027**), France's Factur-X rollout (**Sept 1, 2026 / 2027**), `BFSG` (`€100k` fines), and France's *Carrefour* (`€500/day`) and ARCOM `2026-358` PDF actions mean **naive `PDF/UA-1` tagging silently invalidates `100%` (`0/20`) of `PDF/A-3b` invoices**.

- Enforce CI regression checks on **both** `veraPDF -f ua1` and `-f 3b` plus bit-exact XML SHA-256 verification.
- Audit legally against active OJEU baseline `EN 301 549 v3.2.1` (WCAG 2.1 AA) while engineering templates for `v4.1.1` (WCAG 2.2 AA, published Sept 2, 2026, pending OJEU citation).
- Gate transitive builds via SPDX to avoid viral `GNU AGPLv3` exposure; where greenfield contracts strictly require native `ISO 14289-2 (PDF/UA-2)`, adopt commercial `iText 9`, `Apryse`, or `PDFix` SDKs.

### 3. Design Studios, Creative Agencies & IR / ESG Teams

**What it means:** Graphic-heavy exports drive the highest Fake-Green rates (`Illustrator` `89.47%`, `PowerPoint` `86.21%`, `InDesign` `66.91%`, `Canva` `65.08%`), and **`1%` of PDFs generate `43.96%` of all failing spans (`Gini = 0.9210`)**.

- Lint contrast inside design tools before export—text over photo gradients caps post-hoc automated rescue at `57.6%–68.0%`.
- Eliminate the "last-minute CFO typo re-export tax" by using deterministic recompilation with unchanged-page carry-over rather than fragile manual Acrobat tag trees.
- Adopt cross-platform `veraPDF` + 240-DPI contrast checks so macOS designers stop relying on Windows VMs for pre-flight QA.

### 4. Regulated Healthcare (HHS §504: May 11, 2027 / 2028) & Strict-Residency VPC Teams

**What it means:** HHS Section 504 (`91 FR 25496`) keeps active intake forms, charity-care notices, and formularies in mandatory WCAG 2.1 AA scope—while HIPAA ePHI, EU residency, and cryptographic signatures (`PAdES`) prohibit careless cloud uploads.

- Enforce raw-object fail-closed `PAdES` signature firewalls (`170` signature holds, `0` decompression bombs triggered in our corpus) so automated jobs never silently break signed legal or clinical PDFs.
- Split public brochures from regulated records: route ePHI, MAR-embargoed, or EU-domestic (`§ 80 SGB X` / GDPR) files strictly to air-gapped Customer-VPC containers.

> ### Deployment Architecture & Compliance Reality Check (January 2027)
> - **Hosted Cloud Architecture:** Hosted `WCAGDoc` cloud compute executes on **US-West volatile RAM (`tmpfs`) zero-disk-retention nodes behind Cloudflare Edge** (zero persistent file storage on disk; **no EU-hosted multi-tenant cloud region**).
> - **EU / HIPAA Data Residency:** Strict EU-domestic, `§ 80 SGB X`, HIPAA ePHI, and embargoed workloads MUST run via **Self-Hosted Customer-VPC Docker** inside customer-controlled infrastructure.
> - **Security Certifications:** **`SOC 2 Type II`** and **`ISO 27001`** are **Not Yet Obtained** as of January 2027.
> - **Standards & Automation Boundary:** Reference compiler emits **`PDF/UA-1` + `PDF/A-3b` + WCAG 2.2 AA HTML5** (validates `PDF/UA-2` via `veraPDF`; native `PDF/UA-2` emission not yet supported) and automates **Track 1 (`87/136` Matterhorn conditions + 240-DPI WCAG 1.4.3 contrast)**, leaving **Track 2 (`47/136` human-judgment checkpoints)** to qualified human accessibility review.
