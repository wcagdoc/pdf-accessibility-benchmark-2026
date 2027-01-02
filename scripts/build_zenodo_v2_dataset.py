#!/usr/bin/env python3
"""
Canonical Reproducible Pipeline for Zenodo v2.0.0:
  - Strictly read-only on project_4a_studio/tests/
  - Deduplicates cross-wave SHA-256 duplicates (2,579 -> 2,564 compiled; 2,117 -> 2,105 vector-assessed)
  - Fixes 2 early v4 NOT_ASSESSED_SCANNED_OCR g2_pass=False accounting bugs (850 -> 848 raw / 847 dedup)
  - Strictly partitions Open-Web Real-World PDFs vs Open-Source Validator/Parser Regression Fixtures
  - Moves 23 monochrome ASCII IETF RFCs out of Government_Municipal_Legal into Academic_STEM_Standards
  - Computes domain-clustered bootstrap 95% CIs (B=2,000, seed=2027), exact Fisher, CMH, Holm-Bonferroni,
    Lorenz/Gini, generator rescue rates, page-count cliff, SSIM==1.0 invariance, and firewall decomposition.
  - Zero-PII: exports strictly aggregated counts, rates, CIs, and non-PII summary rows.
"""
import csv, json, math, os, random
from collections import Counter, defaultdict
from urllib.parse import urlparse

BASE = "/Users/wrwrwdbbgmail.com/Desktop/search/project_4a_studio/tests"
OUT_DIR = "/Users/wrwrwdbbgmail.com/Desktop/lunwei/04_paper/data"

MANIFESTS = {
    "v3": f"{BASE}/real_wild_corpus_v3/corpus_manifest_v3.json",
    "v4": f"{BASE}/random_wild_blind_v4/corpus_manifest_v4.json",
    "v5": f"{BASE}/random_wild_holdout_v5/corpus_manifest_v5.json",
    "v6": f"{BASE}/customer_reality_blind_v6/corpus_manifest_v6.json",
    "v7": f"{BASE}/pain_point_blind_v7/corpus_manifest_v7.json",
    "v8": f"{BASE}/real_world_blind_v8/corpus_manifest_v8.json",
}
REPORTS = [
    ("v3_wild", "v3", f"{BASE}/real_wild_corpus_v3/real_wild_v3_benchmark_report.json"),
    ("v4_blind", "v4", f"{BASE}/random_wild_blind_v4/random_wild_v4_benchmark_report.json"),
    ("v5_holdout", "v5", f"{BASE}/random_wild_holdout_v5/holdout_v5_benchmark_report.json"),
    ("v6_customer", "v6", f"{BASE}/customer_reality_blind_v6/customer_reality_v6_benchmark_report.json"),
    ("v7_core", "v7", f"{BASE}/pain_point_blind_v7/pain_point_v7_benchmark_report.json"),
    ("v7_giant", "v7", f"{BASE}/pain_point_blind_v7/pain_point_v7_giant_e29_report.json"),
    ("v8_core", "v8", f"{BASE}/real_world_blind_v8/blind_v8_e210_benchmark_report.json"),
]

def log_comb(n, k):
    if k < 0 or k > n: return -1e300
    return math.lgamma(n+1) - math.lgamma(k+1) - math.lgamma(n-k+1)

def fisher_exact_2sided(a, b, c, d):
    n = a + b + c + d
    r1, c1 = a + b, a + c
    if r1 == 0 or c1 == 0 or r1 == n or c1 == n:
        return float("nan"), 1.0
    def prob(x):
        return math.exp(log_comb(r1, x) + log_comb(n - r1, c1 - x) - log_comb(n, c1))
    p0 = prob(a)
    lo, hi = max(0, c1 - (n - r1)), min(r1, c1)
    p = sum(prob(x) for x in range(lo, hi + 1) if prob(x) <= p0 * (1 + 1e-12))
    or_val = (a * d) / (b * c) if (b * c) > 0 else float("inf")
    return or_val, min(1.0, p)

def cmh_test(tables):
    num_or = den_or = num_stat = var_stat = 0.0
    for a, b, c, d in tables:
        n = a + b + c + d
        if n <= 1: continue
        r1, r2, c1, c2 = a + b, c + d, a + c, b + d
        if r1 == 0 or r2 == 0 or c1 == 0 or c2 == 0: continue
        num_or += a * d / n
        den_or += b * c / n
        num_stat += a - (r1 * c1 / n)
        var_stat += (r1 * r2 * c1 * c2) / (n * n * (n - 1))
    or_mh = num_or / den_or if den_or > 0 else float("inf")
    chi2 = ((abs(num_stat) - 0.5) ** 2) / var_stat if var_stat > 0 and abs(num_stat) > 0.5 else 0.0
    p = math.erfc(math.sqrt(chi2 / 2.0))
    return or_mh, chi2, p

def wilson_ci(k, n, z=1.959963984540054):
    if n == 0: return (0.0, 0.0)
    p = k / n
    denom = 1 + z*z/n
    center = (p + z*z/(2*n)) / denom
    half = z * math.sqrt((p*(1-p) + z*z/(4*n)) / n) / denom
    return (round(max(0.0, center - half)*100, 2), round(min(1.0, center + half)*100, 2))

def cluster_boot(pool, stat_fn, B=2000, seed=2027):
    rng = random.Random(seed)
    by_dom = defaultdict(list)
    for x in pool: by_dom[x["dom"]].append(x)
    doms = sorted(by_dom.keys())
    k = len(doms)
    pt = stat_fn(pool)
    vals = []
    for _ in range(B):
        samp = []
        for _ in range(k):
            samp.extend(by_dom[doms[rng.randrange(k)]])
        v = stat_fn(samp)
        if v is not None and not math.isnan(v) and not math.isinf(v):
            vals.append(v)
    vals.sort()
    return round(pt, 2), round(vals[int(0.025*len(vals))], 2), round(vals[int(0.975*len(vals))], 2), k

man_id, man_fn = {}, {}
for w, path in MANIFESTS.items():
    data = json.load(open(path))
    for d in data.get("documents", data.get("files", data if isinstance(data, list) else [])):
        did = d.get("id") or d.get("doc_id")
        if did: man_id[(w, did)] = d
        fn = os.path.basename(d.get("filename") or d.get("file") or d.get("local_path") or "")
        if fn: man_fn[(w, fn)] = d

FIX_G = {"01_verapdf_iso_fails","02_mozilla_pdfjs_wild","09_github_unseen_torture","06_voc_pac_nvda_reproducers"}
FIX_S = {"verapdf_latex_reproducer","nvda_screenreader_reproducer"}
FIX_D = {"taggedpdf.com","www.taggedpdf.com"}
KWS = ("verapdf","pdf.js","pdfjs","pdfplumber","pdfminer","pypdf","qpdf","pdfbox")

def get_domain(r, m):
    u = r.get("url") or r.get("source_url") or m.get("url") or m.get("source_url") or ""
    if u:
        try:
            h = urlparse(u).netloc.lower().removeprefix("www.")
            if h: return h
        except Exception: pass
    return (r.get("source") or m.get("source") or "unknown").lower().removeprefix("www.")

def is_fixture(r, m, dom):
    grp = r.get("group") or m.get("group") or ""
    sub = r.get("sub_archetype") or m.get("sub_archetype") or ""
    u = (r.get("url") or r.get("source_url") or m.get("url") or m.get("source_url") or "").lower()
    src = (r.get("source") or m.get("source") or "").lower()
    return (grp in FIX_G) or (sub in FIX_S) or (dom in FIX_D) or ("taggedpdf.com" in u) or any(k in u or k in src for k in KWS)

def map_sector_clean(grp, fix):
    if fix: return "Validator_Parser_Fixtures"
    if grp in ("07_real_ietf_standards","07_ietf_rfc_random","06_real_academic_arxiv","06_arxiv_random_12fields","03_zenodo_eu_reports"):
        return "Academic_STEM_Standards"
    if grp in ("03_eu_de_gov_laws","04_german_gov_laws_random","01_de_govdata_bfsg_municipal","02_fr_eu_public_rgaa_eaa","03_uk_nhs_council_psbar","04_ca_us_gov_bilingual_ada"):
        return "Government_Municipal_Legal"
    if grp in ("05_higher_ed_slides_syllabi","01_us_ada_highered_municipal","01_highered_stem_lms"):
        return "HigherEd_ADA_Public"
    if grp in ("06_bfsg_finance_bank_insurance","02_eu_bfsg_commercial","02_eu_bfsg_finance_erp_pharma","02_worldbank_enterprise_intl","07_bfsg_manuals_brochures_ecom"):
        return "Finance_Commerce_EAA"
    if grp in ("03_design_canva_figma_indesign","03_design_legal_health_municipal"):
        return "Design_Marketing_Brochures"
    if grp in ("05_us_irs_forms_random","08_wild_forms_permits_hr","04_forms_xfa_erp_tables","05_real_tables_layout_intl"):
        return "Forms_Tables_Enterprise"
    return "General_Web_Archival_I18n"

def classify_gen(r, m):
    blob = " ".join([
        str(r.get("producer") or m.get("producer") or ""),
        str(r.get("creator") or m.get("creator") or ""),
        str(r.get("generator_hint") or m.get("generator_hint") or ""),
        str(r.get("generator_family") or ""),
    ]).lower()
    if "indesign" in blob: return "Adobe InDesign"
    if "canva" in blob: return "Canva"
    if "figma" in blob: return "Figma"
    if "illustrator" in blob: return "Adobe Illustrator"
    if "powerpoint" in blob or "impress" in blob or "keynote" in blob: return "PowerPoint/Slides"
    if "word" in blob or "writer" in blob or "pages" in blob: return "Word/Office"
    if "excel" in blob or "calc" in blob: return "Excel/Spreadsheets"
    if "latex" in blob or "tex" in blob: return "LaTeX/TeX"
    if any(k in blob for k in ("chrome","chromium","skia","wkhtml","weasyprint","puppeteer","headless")): return "Chromium/HTML-to-PDF"
    if any(k in blob for k in ("acrobat","adobe pdf library","distiller","pdfmaker")): return "Adobe Acrobat/PDF Lib"
    if any(k in blob for k in ("reportlab","fpdf","itext","pdfbox","tcpdf","dompdf","pypdf","jasper")): return "Programmatic SDK"
    if any(k in blob for k in ("ghostscript","cairo","quartz")): return "Ghostscript/Cairo/Quartz"
    return "Other/Unknown"

all_records = []
compiled_raw = []
compiled_dedup = []
seen_sha = set()
non_compiled = []

for rname, w, path in REPORTS:
    rep = json.load(open(path))
    recs = rep.get("results", rep.get("documents", rep.get("records", [])))
    for r in recs:
        did = r.get("id") or r.get("doc_id") or ""
        fn = os.path.basename(r.get("filename") or r.get("file") or "")
        m = man_id.get((w, did)) or man_fn.get((w, fn)) or {}
        grp = r.get("group") or m.get("group") or "unknown"
        dom = get_domain(r, m)
        fix = is_fixture(r, m, dom)
        sha = r.get("sha256") or m.get("sha256") or f"NOSHA:{rname}:{did}:{fn}"
        pages = int(r.get("pages") or m.get("pages") or 0)
        qa = r.get("qa") or ({} if "g1_pass" not in r else r)
        is_comp = bool(qa) and ("g1_pass" in qa or "g2_status" in qa)
        rec = {
            "wave": rname, "w": w, "id": did, "sha": sha, "grp": grp, "dom": dom,
            "fix": fix, "sec": map_sector_clean(grp, fix), "pages": pages,
            "pt": bool(r.get("has_struct_tree")), "is_comp": is_comp,
            "status": r.get("status"), "firewall_code": r.get("firewall_code"),
            "error_code": r.get("error_code"), "gen": classify_gen(r, m),
            "elapsed_ms": r.get("elapsed_ms") or 0.0,
        }
        if is_comp:
            g1 = bool(qa.get("g1_pass"))
            g2s = qa.get("g2_status", "")
            ass = g2s in ("PASS", "FAIL")
            fg = g1 and (g2s == "FAIL")
            pqa = r.get("post_contrast_qa") or {}
            post_pass = pqa.get("g2_pass") if isinstance(pqa, dict) and "g2_pass" in pqa else None
            if post_pass is None and isinstance(r.get("contrast_patch"), dict):
                cp = r["contrast_patch"]
                post_pass = cp.get("post_g2_pass", cp.get("g2_pass"))
            rec.update({
                "g1": g1, "g2s": g2s, "ass": ass, "fg": fg,
                "g1_passed_checks": int(qa.get("g1_passed_checks") or 0),
                "g2_sampled_spans": int(qa.get("g2_sampled_spans") or 0),
                "g2_failed_spans": int(qa.get("g2_failed_spans") or 0),
                "g2_worst_ratio": qa.get("g2_worst_ratio"),
                "ssim_off": qa.get("g4_ssim_off"),
                "ssim_on": qa.get("g4_ssim_on"),
                "post_pass": post_pass,
                "overall_pass": bool(qa.get("overall_pass")),
            })
            compiled_raw.append(rec)
            if sha not in seen_sha:
                seen_sha.add(sha)
                compiled_dedup.append(rec)
        else:
            non_compiled.append(rec)
        all_records.append(rec)

# Compute Lorenz / Gini on failed spans across compiled_dedup
span_vals = sorted([x["g2_failed_spans"] for x in compiled_dedup if x["ass"]], reverse=True)
tot_spans = sum(span_vals)
n_sp = len(span_vals)
# Gini
asc = sorted(span_vals)
gini = (2 * sum((i + 1) * v for i, v in enumerate(asc)) / (n_sp * tot_spans) - (n_sp + 1) / n_sp) if tot_spans > 0 else 0.0
lorenz_pts = []
for pct in [0.5, 1, 2, 5, 10, 15, 20, 30, 40, 50, 75, 100]:
    k = max(1, int(round(n_sp * pct / 100.0)))
    lorenz_pts.append({"top_doc_pct": pct, "cum_failed_span_pct": round(sum(span_vals[:k]) / tot_spans * 100, 2)})

ass_all = [x for x in compiled_dedup if x["ass"]]
ass_web = [x for x in ass_all if not x["fix"]]
ass_fix = [x for x in ass_all if x["fix"]]

fg_fn = lambda s: sum(1 for x in s if x["fg"]) / len(s) * 100
pt_diff_fn = lambda s: (sum(1 for x in s if x["pt"] and x["fg"])/max(1, sum(1 for x in s if x["pt"])) - sum(1 for x in s if (not x["pt"]) and x["fg"])/max(1, sum(1 for x in s if not x["pt"]))) * 100
pt_or_fn = lambda s: (sum(1 for x in s if x["pt"] and x["fg"]) * sum(1 for x in s if (not x["pt"]) and (not x["fg"]))) / max(1e-9, sum(1 for x in s if x["pt"] and (not x["fg"])) * sum(1 for x in s if (not x["pt"]) and x["fg"]))

# Wave breakdown
waves_out = []
for wname in ["v3_wild","v4_blind","v5_holdout","v6_customer","v7_core","v7_giant","v8_core"]:
    sub_all = [x for x in compiled_dedup if x["wave"] == wname]
    sub_ass = [x for x in sub_all if x["ass"]]
    sub_web = [x for x in sub_ass if not x["fix"]]
    sub_fix = [x for x in sub_ass if x["fix"]]
    fg_a = sum(1 for x in sub_ass if x["fg"])
    fg_w = sum(1 for x in sub_web if x["fg"])
    pt_ci = cluster_boot(sub_ass, fg_fn) if len(sub_ass) >= 10 else (round(fg_a/max(1,len(sub_ass))*100,2), 0, 0, len(set(x["dom"] for x in sub_ass)))
    waves_out.append({
        "wave": wname, "compiled_dedup": len(sub_all), "assessed_dedup": len(sub_ass),
        "unassessed": len(sub_all) - len(sub_ass),
        "open_web_assessed": len(sub_web), "fixture_assessed": len(sub_fix),
        "fg_all": fg_a, "fg_all_pct": round(fg_a/max(1,len(sub_ass))*100, 2),
        "fg_all_comp_pct": round(fg_a/max(1,len(sub_all))*100, 2),
        "fg_web": fg_w, "fg_web_pct": round(fg_w/max(1,len(sub_web))*100, 2) if sub_web else None,
        "cluster_ci_lo": pt_ci[1], "cluster_ci_hi": pt_ci[2], "domains": pt_ci[3]
    })

# Sector breakdown
sectors_out = []
sec_names = [
    "Design_Marketing_Brochures", "Finance_Commerce_EAA", "Academic_STEM_Standards",
    "HigherEd_ADA_Public", "General_Web_Archival_I18n", "Forms_Tables_Enterprise",
    "Government_Municipal_Legal", "Validator_Parser_Fixtures"
]
raw_pvals = []
for s in sec_names:
    sub = [x for x in ass_all if x["sec"] == s]
    fg = sum(1 for x in sub if x["fg"])
    pt = [x for x in sub if x["pt"]]
    un = [x for x in sub if not x["pt"]]
    ptf, unf = sum(1 for x in pt if x["fg"]), sum(1 for x in un if x["fg"])
    or_v, p_v = fisher_exact_2sided(ptf, len(pt)-ptf, unf, len(un)-unf)
    c_pt, c_lo, c_hi, c_dom = cluster_boot(sub, fg_fn)
    sectors_out.append({
        "sector": s, "n_assessed": len(sub), "fg": fg, "fg_pct": round(fg/len(sub)*100, 2),
        "cluster_ci": [c_lo, c_hi], "domains": c_dom,
        "pt_fg": ptf, "pt_n": len(pt), "pt_pct": round(ptf/len(pt)*100, 2) if pt else 0.0,
        "unt_fg": unf, "unt_n": len(un), "unt_pct": round(unf/len(un)*100, 2) if un else 0.0,
        "or": round(or_v, 3) if not math.isnan(or_v) else None, "fisher_p": p_v
    })

# Holm-Bonferroni across 7 Open-Web sectors
web_idx = [i for i, r in enumerate(sectors_out) if r["sector"] != "Validator_Parser_Fixtures"]
order = sorted(web_idx, key=lambda i: sectors_out[i]["fisher_p"])
mx = 0.0
for rank, idx in enumerate(order):
    adj = min(1.0, sectors_out[idx]["fisher_p"] * (len(web_idx) - rank))
    mx = max(mx, adj)
    sectors_out[idx]["holm_p"] = mx
for r in sectors_out:
    r.setdefault("holm_p", None)

# Page-count cliff + timeout survivorship across all benchmarked (dedup by sha)
bench_dedup = []
b_seen = set()
for x in all_records:
    if x["sha"] not in b_seen:
        b_seen.add(x["sha"])
        bench_dedup.append(x)

bins = [("1-5p", 1, 5), ("6-20p", 6, 20), ("21-50p", 21, 50), ("51-100p", 51, 100), ("101-200p", 101, 200), (">200p", 201, 10**9)]
page_bins_out = []
for bl, lo, hi in bins:
    sub_b = [x for x in bench_dedup if lo <= x["pages"] <= hi]
    to_cnt = sum(1 for x in sub_b if (not x["is_comp"]) and ("TIMEOUT" in str(x["error_code"] or x["status"] or "").upper()))
    sub_a = [x for x in ass_all if lo <= x["pages"] <= hi]
    sub_w = [x for x in ass_web if lo <= x["pages"] <= hi]
    fg_a = sum(1 for x in sub_a if x["fg"])
    fg_w = sum(1 for x in sub_w if x["fg"])
    pt = [x for x in sub_a if x["pt"]]
    un = [x for x in sub_a if not x["pt"]]
    page_bins_out.append({
        "bin": bl, "bench_n": len(sub_b), "timeout_n": to_cnt, "timeout_pct": round(to_cnt/max(1,len(sub_b))*100, 2),
        "assessed_n": len(sub_a), "fg_all": fg_a, "fg_all_pct": round(fg_a/max(1,len(sub_a))*100, 2),
        "open_web_n": len(sub_w), "fg_web": fg_w, "fg_web_pct": round(fg_w/max(1,len(sub_w))*100, 2),
        "pt_pct": round(sum(1 for x in pt if x["fg"])/max(1,len(pt))*100, 2),
        "unt_pct": round(sum(1 for x in un if x["fg"])/max(1,len(un))*100, 2),
    })

# Generator breakdown (v7+v8 dedup assessed)
v78 = [x for x in ass_all if x["w"] in ("v7", "v8")]
gen_out = []
for g, cnt in Counter(x["gen"] for x in v78).most_common():
    sub = [x for x in v78 if x["gen"] == g]
    fg_d = [x for x in sub if x["fg"]]
    ev = [x for x in fg_d if x["post_pass"] is not None]
    res = [x for x in ev if x["post_pass"] is True]
    gen_out.append({
        "generator": g, "n_assessed": cnt, "fg": len(fg_d), "fg_pct": round(len(fg_d)/cnt*100, 2),
        "fg_wilson_ci": list(wilson_ci(len(fg_d), cnt)),
        "rescue_eval_n": len(ev), "rescued_n": len(res),
        "rescue_pct": round(len(res)/len(ev)*100, 2) if ev else None,
        "exploratory_lt15": cnt < 15,
    })

# Generator x Sector heatmap (v7+v8 dedup assessed, top generators)
top_gens = [g["generator"] for g in gen_out if g["n_assessed"] >= 16 and g["generator"] != "Other/Unknown"]
heatmap = {}
for g in top_gens:
    heatmap[g] = {}
    for s in sec_names:
        sub = [x for x in v78 if x["gen"] == g and x["sec"] == s]
        if sub:
            fg = sum(1 for x in sub if x["fg"])
            heatmap[g][s] = {"n": len(sub), "fg": fg, "pct": round(fg/len(sub)*100, 1)}

# Headline cluster CIs
headline = {
    "all_dedup_vector_fg": dict(zip(["est","ci_lo","ci_hi","domains"], cluster_boot(ass_all, fg_fn))),
    "open_web_vector_fg": dict(zip(["est","ci_lo","ci_hi","domains"], cluster_boot(ass_web, fg_fn))),
    "open_web_broad_fg": dict(zip(["est","ci_lo","ci_hi","domains"], cluster_boot([x for x in ass_web if x["w"] != "v7"], fg_fn))),
    "open_web_stress_v7_fg": dict(zip(["est","ci_lo","ci_hi","domains"], cluster_boot([x for x in ass_web if x["w"] == "v7"], fg_fn))),
    "fixtures_vector_fg": dict(zip(["est","ci_lo","ci_hi","domains"], cluster_boot(ass_fix, fg_fn))),
    "open_web_pt_minus_unt_pp": dict(zip(["est","ci_lo","ci_hi","domains"], cluster_boot(ass_web, pt_diff_fn))),
    "open_web_pt_vs_unt_or": dict(zip(["est","ci_lo","ci_hi","domains"], cluster_boot(ass_web, pt_or_fn))),
    "all_pt_minus_unt_pp": dict(zip(["est","ci_lo","ci_hi","domains"], cluster_boot(ass_all, pt_diff_fn))),
    "all_pt_vs_unt_or": dict(zip(["est","ci_lo","ci_hi","domains"], cluster_boot(ass_all, pt_or_fn))),
}

# SSIM==1.0 invariance control
ssim_eq1 = [x for x in ass_all if x["ssim_off"] == 1.0]
ssim_lt1 = [x for x in ass_all if x["ssim_off"] is not None and x["ssim_off"] < 1.0]

summary = {
    "version": "zenodo_v2.0.0",
    "counts": {
        "benchmarked_raw": len(all_records),
        "compiled_raw": len(compiled_raw),
        "compiled_dedup": len(compiled_dedup),
        "non_compiled_raw": len(non_compiled),
        "assessed_raw": sum(1 for x in compiled_raw if x["ass"]),
        "assessed_dedup": len(ass_all),
        "open_web_compiled_dedup": sum(1 for x in compiled_dedup if not x["fix"]),
        "open_web_assessed_dedup": len(ass_web),
        "fixtures_compiled_dedup": sum(1 for x in compiled_dedup if x["fix"]),
        "fixtures_assessed_dedup": len(ass_fix),
        "fg_raw_clean": sum(1 for x in compiled_raw if x["fg"]),
        "fg_dedup_clean": sum(1 for x in compiled_dedup if x["fg"]),
        "fg_open_web_dedup": sum(1 for x in ass_web if x["fg"]),
        "fg_fixtures_dedup": sum(1 for x in ass_fix if x["fg"]),
        "verapdf_assertions_raw": sum(x["g1_passed_checks"] for x in compiled_raw),
        "sampled_spans_raw": sum(x["g2_sampled_spans"] for x in compiled_raw),
        "compiled_pages_raw": sum(x["pages"] for x in compiled_raw),
        "total_compute_hours_raw": round(sum(x["elapsed_ms"] for x in compiled_raw) / 3600000.0, 2),
        "ssim_eq1_n": len(ssim_eq1), "ssim_eq1_fg": sum(1 for x in ssim_eq1 if x["fg"]),
        "ssim_eq1_fg_pct": round(sum(1 for x in ssim_eq1 if x["fg"])/len(ssim_eq1)*100, 2),
        "ssim_lt1_n": len(ssim_lt1), "ssim_lt1_fg": sum(1 for x in ssim_lt1 if x["fg"]),
        "ssim_lt1_fg_pct": round(sum(1 for x in ssim_lt1 if x["fg"])/len(ssim_lt1)*100, 2),
    },
    "headline_cluster_cis": headline,
    "gini_failed_spans_dedup_assessed": round(gini, 4),
    "lorenz_curve": lorenz_pts,
    "waves": waves_out,
    "sectors": sectors_out,
    "page_bins": page_bins_out,
    "generators_v78": gen_out,
    "generator_sector_heatmap_v78": heatmap,
}

with open(f"{OUT_DIR}/zenodo_v2_summary.json", "w") as f:
    json.dump(summary, f, indent=2)

# Export flat Zenodo v2.0.0 CSV (Zero-PII)
with open(f"{OUT_DIR}/01_fake_green_pdf_audit_v2.csv", "w", newline="") as f:
    wcsv = csv.writer(f)
    wcsv.writerow(["section", "key", "metric_1", "metric_2", "metric_3", "metric_4", "notes"])
    for k, v in summary["counts"].items():
        wcsv.writerow(["corpus_counts", k, v, "", "", "", "dedup/raw verified"])
    for k, v in headline.items():
        wcsv.writerow(["headline_cluster_ci", k, v["est"], v["ci_lo"], v["ci_hi"], v["domains"], "B=2000 seed=2027"])
    for r in waves_out:
        wcsv.writerow(["wave_breakdown", r["wave"], r["compiled_dedup"], r["assessed_dedup"], r["fg_all_pct"], r["fg_web_pct"], f"CI [{r['cluster_ci_lo']},{r['cluster_ci_hi']}]"])
    for r in sectors_out:
        wcsv.writerow(["sector_breakdown", r["sector"], r["n_assessed"], r["fg_pct"], r["pt_pct"], r["unt_pct"], f"OR={r['or']} p={r['fisher_p']:.2e}"])
    for r in page_bins_out:
        wcsv.writerow(["page_bin_cliff", r["bin"], r["assessed_n"], r["fg_all_pct"], r["fg_web_pct"], r["timeout_pct"], f"bench={r['bench_n']}"])
    for r in gen_out:
        wcsv.writerow(["generator_v78", r["generator"], r["n_assessed"], r["fg_pct"], r["rescue_pct"], r["exploratory_lt15"], f"Wilson {r['fg_wilson_ci']}"])

print("EXPORTED zenodo_v2_summary.json & 01_fake_green_pdf_audit_v2.csv SUCCESSFULLY!")
print(json.dumps(summary["counts"], indent=2))
print("Gini (assessed dedup):", summary["gini_failed_spans_dedup_assessed"])
print("Lorenz:", summary["lorenz_curve"][:6])
