#!/usr/bin/env python3
"""
Pre-Writing Action 4:
  Assembles an N=60 100% Copyright-Free Public-Domain Reproducibility Pack:
    - 40 U.S. Federal Government works (17 U.S.C. § 105; incl. all 7 Federal Fake-Green docs)
    - 10 German statutory works (§ 5 UrhG, gesetze-im-internet.de)
    - 10 Apache-2.0 Mustangproject ZUGFeRD/Factur-X PDF/A-3b invoices
  Copies ONLY these 60 copyright-free PDFs into lunwei/04_paper/zenodo_v2_pack/public_domain_60/inputs/
  and runs a 4-way head-to-head benchmark under the IDENTICAL open 4-Gate + PDF/A-3b oracle:
    (0) Raw Unremediated Input
    (1) External Third-Party Baseline A: Headless Chromium (Google Chrome Skia) HTML5->Tagged PDF Export
    (2) Baseline B: Structural-Only PDF/UA-1 Compiler (Dual-XMP ON, Contrast Surgery OFF)
    (3) Full Zero-AGPL 4-Gate Compiler (Structural + Dual-XMP + Hue-Locked CIEDE2000 Contrast Surgery)
  Strictly read-only on project_4a_studio; writes ALL outputs under lunwei/04_paper/.
"""
from __future__ import annotations
import json, math, os, pathlib, random, shutil, subprocess, sys
from typing import Any, Dict, List
from urllib.parse import urlparse
import numpy as np
import pypdfium2 as pdfium
from skimage.metrics import structural_similarity as ssim_fn

REPO_ROOT = pathlib.Path("/Users/wrwrwdbbgmail.com/Desktop/search/project_4a_studio")
PERC_ROOT = REPO_ROOT / "services" / "perception-py"
JAVA_DIR = REPO_ROOT / "services" / "pdf-compiler-java"
JDK_HOME = REPO_ROOT / ".tools" / "jdk21"
VERAPDF_BIN = REPO_ROOT / ".tools" / "verapdf" / "verapdf"
TESTS_ROOT = REPO_ROOT / "tests"
CHROME_BIN = pathlib.Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")

PACK_ROOT = pathlib.Path("/Users/wrwrwdbbgmail.com/Desktop/lunwei/04_paper/zenodo_v2_pack/public_domain_60")
IN_DIR = PACK_ROOT / "inputs"
OUT_CHROMIUM = PACK_ROOT / "outputs_chromium_baseline"
OUT_STRUCT = PACK_ROOT / "outputs_structural_only"
OUT_FULL = PACK_ROOT / "outputs_4gate_full"
WORK_DIR = PACK_ROOT / "work"
OUT_JSON = pathlib.Path("/Users/wrwrwdbbgmail.com/Desktop/lunwei/04_paper/experiments/action4_public_domain_baseline.json")

sys.path.insert(0, str(PERC_ROOT))
from app.pipeline.orchestrator import run_perception_pipeline
from app.emitters.html5_wcag_emitter import emit_wcag_html5_from_compiled_pdf
from app.qa.pixel_contrast_gate import audit_pdf_contrast
from app.pipeline.strategies.contrast_remediator import remediate_low_contrast_pdf

FED_DOMS = {
    "irs.gov","usgs.gov","pubs.usgs.gov","federalreserve.gov","govinfo.gov","bls.gov",
    "nasa.gov","ntrs.nasa.gov","nist.gov","nvlpubs.nist.gov","cdc.gov","epa.gov",
    "census.gov","sec.gov","supremecourt.gov","congress.gov","nih.gov","noaa.gov",
    "dol.gov","ed.gov","files.eric.ed.gov","hhs.gov","fda.gov","ftc.gov","fcc.gov",
    "transition.fcc.gov","publicfiles.fcc.gov","fema.gov","gao.gov","cbo.gov",
    "uspto.gov","justice.gov","ada.gov","cms.gov","ssa.gov","va.gov","vba.va.gov",
    "dot.gov","energy.gov","nps.gov","hud.gov","archives.hud.gov","state.gov",
    "eforms.state.gov","uscis.gov","treasury.gov","sba.gov","opm.gov","nsf.gov",
    "usda.gov","fs.usda.gov","fws.gov","whitehouse.gov","archives.gov","loc.gov"
}

def resolve_raw(root: pathlib.Path, m: Dict[str, Any], r: Dict[str, Any]) -> pathlib.Path | None:
    for k in ("rel_path", "local_path", "path"):
        v = m.get(k) or r.get(k)
        if v:
            p = pathlib.Path(v)
            if p.is_file(): return p
            p2 = root / v
            if p2.is_file(): return p2
    grp = r.get("group") or m.get("group") or ""
    fn = r.get("filename") or m.get("filename") or ""
    if grp and fn and (root / grp / fn).is_file():
        return root / grp / fn
    return None

def run_verapdf(paths: List[pathlib.Path], flavour: str) -> Dict[str, Dict[str, Any]]:
    if not paths: return {}
    env = os.environ.copy()
    env["JAVA_HOME"] = str(JDK_HOME)
    env["PATH"] = f"{JDK_HOME / 'bin'}:{env.get('PATH', '')}"
    p = subprocess.run(
        [str(VERAPDF_BIN), "-f", flavour, "--format", "json", *[str(x) for x in paths]],
        env=env, capture_output=True, text=True,
    )
    data = json.loads(p.stdout)
    out = {}
    for job in data["report"]["jobs"]:
        name = str(pathlib.Path(job["itemDetails"]["name"]).resolve())
        vr_raw = job.get("validationResult")
        vr = vr_raw[0] if isinstance(vr_raw, list) else vr_raw
        ds = vr["details"]
        out[name] = {
            "compliant": bool(vr["compliant"]),
            "failedRules": int(ds["failedRules"]),
            "failedChecks": int(ds["failedChecks"]),
        }
    return out

def fast_ssim(pdf_a: pathlib.Path, pdf_b: pathlib.Path, max_pages: int = 5) -> float:
    da = pdfium.PdfDocument(str(pdf_a))
    db = pdfium.PdfDocument(str(pdf_b))
    try:
        na, nb = len(da), len(db)
        n = min(na, nb, max_pages)
        if n == 0: return 0.0
        scores = []
        for i in range(n):
            ia = da[i].render(scale=1.5).to_pil().convert("L")
            ib = db[i].render(scale=1.5).to_pil().convert("L")
            if ib.size != ia.size:
                ib = ib.resize(ia.size)
            scores.append(float(ssim_fn(np.asarray(ia), np.asarray(ib), data_range=255)))
        # Penalize page-count mismatch linearly if reflow changed pagination
        pg_pen = min(na, nb) / max(na, nb)
        return round(min(scores) * pg_pen, 4)
    finally:
        da.close(); db.close()

def compile_batch(jobs: List[tuple[pathlib.Path, pathlib.Path, pathlib.Path]]) -> Dict[str, str]:
    driver = WORK_DIR / "BatchPD60.java"
    driver.write_text('''
import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import io.p4a.core.PdfUaCompiler;
import io.p4a.model.SemanticIrV2;
import io.p4a.model.SemanticIrValidator;
import java.io.File;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;

public class BatchPD60 {
    public static void main(String[] args) throws Exception {
        Gson gson = new GsonBuilder().serializeNulls().create();
        for (int i = 0; i + 2 < args.length; i += 3) {
            File inPdf = new File(args[i]);
            File irFile = new File(args[i + 1]);
            File outPdf = new File(args[i + 2]);
            try {
                String irText = Files.readString(irFile.toPath(), StandardCharsets.UTF_8);
                SemanticIrV2 ir = SemanticIrValidator.parseAndValidate(irText, gson);
                var sum = PdfUaCompiler.compile(inPdf, ir, outPdf, false, true);
                System.out.println(outPdf.getName() + "|OK|" + sum.compileMode());
            } catch (Exception e) {
                System.out.println(outPdf.getName() + "|ERR|" + e.getClass().getSimpleName() + ":" + e.getMessage());
            }
        }
    }
}
''', encoding="utf-8")
    cp_file = JAVA_DIR / "target" / "runtime.cp"
    cp = f"{JAVA_DIR / 'target' / 'classes'}:{cp_file.read_text(encoding='utf-8').strip()}"
    subprocess.run([str(JDK_HOME / "bin" / "javac"), "-cp", cp, str(driver)], check=True, capture_output=True, text=True)
    cmd = [str(JDK_HOME / "bin" / "java"), "-cp", f"{WORK_DIR}:{cp}", "BatchPD60"]
    for a, b, c in jobs:
        cmd.extend([str(a), str(b), str(c)])
    p = subprocess.run(cmd, check=True, capture_output=True, text=True)
    out = {}
    for ln in p.stdout.strip().splitlines():
        pts = ln.split("|", 2)
        if len(pts) >= 2: out[pts[0]] = pts[1]
    return out

def main():
    for d in (IN_DIR, OUT_CHROMIUM, OUT_STRUCT, OUT_FULL, WORK_DIR):
        d.mkdir(parents=True, exist_ok=True)
    rng = random.Random(2027)

    # 1. Select 40 US Federal (all 7 FG + 33 non-FG) + 10 German 5 UrhG + 10 Apache-2.0 Mustangproject ZUGFeRD
    fed_fg, fed_ok, de_ok = [], [], []
    seen_sha = set()
    for w, dname, repf in [
        ("v4","random_wild_blind_v4","random_wild_v4_benchmark_report.json"),
        ("v6","customer_reality_blind_v6","customer_reality_v6_benchmark_report.json"),
        ("v7","pain_point_blind_v7","pain_point_v7_benchmark_report.json"),
        ("v8","real_world_blind_v8","blind_v8_e210_benchmark_report.json"),
    ]:
        root = TESTS_ROOT / dname
        man = json.load(open(root / f"corpus_manifest_{w}.json"))
        by_id = {x.get("id"): x for x in man.get("documents", man.get("files", []))}
        rep = json.load(open(root / repf))
        for r in rep.get("results", []):
            qa = r.get("qa") or {}
            if qa.get("g2_status") not in ("PASS","FAIL"): continue
            did = r.get("id")
            m = by_id.get(did, {})
            sha = r.get("sha256") or m.get("sha256") or did
            if sha in seen_sha: continue
            u = (r.get("url") or r.get("source_url") or m.get("url") or m.get("source_url") or "")
            dom = urlparse(u.lower()).netloc.removeprefix("www.") if u else ""
            pages = int(r.get("pages") or m.get("pages") or 0)
            if not (1 <= pages <= 25): continue
            raw_p = resolve_raw(root, m, r)
            if raw_p is None: continue
            fg = bool(qa.get("g1_pass")) and qa.get("g2_status") == "FAIL"
            item = {"id": did, "wave": w, "domain": dom, "pages": pages, "raw_src": raw_p, "expected_fg": fg, "url": u}
            if dom in FED_DOMS or any(dom.endswith("." + fd) for fd in FED_DOMS):
                seen_sha.add(sha)
                item["license"] = "Public Domain (17 U.S.C. 105, US Federal Government)"
                item["category"] = "US_Federal"
                (fed_fg if fg else fed_ok).append(item)
            elif dom == "gesetze-im-internet.de":
                seen_sha.add(sha)
                item["license"] = "Public Domain (§ 5 UrhG, German Federal Law)"
                item["category"] = "DE_Statutory"
                de_ok.append(item)

    rng.shuffle(fed_ok); rng.shuffle(de_ok)
    # 10 Apache-2.0 Mustangproject valid PDF/A-3b ZUGFeRD invoices
    v8_root = TESTS_ROOT / "real_world_blind_v8"
    m8 = json.load(open(v8_root / "corpus_manifest_v8.json"))
    by_id8 = {x["id"]: x for x in m8["documents"]}
    zf_ids = ["V8_EU003","V8_EU004","V8_EU006","V8_EU008","V8_EU009","V8_EU010","V8_EU011","V8_EU012","V8_EU015","V8_EU016"]
    zf_items = []
    for zid in zf_ids:
        m = by_id8[zid]
        p = v8_root / m["rel_path"]
        if p.is_file():
            zf_items.append({
                "id": zid, "wave": "v8", "domain": "github.com/ZUGFeRD/mustangproject",
                "pages": int(m.get("pages") or 1), "raw_src": p, "expected_fg": False,
                "url": m.get("source_url", m.get("url", "")),
                "license": "Apache-2.0 (ZUGFeRD Mustangproject Open Samples)",
                "category": "ZUGFeRD_Apache2"
            })

    selected = fed_fg + fed_ok[:(40 - len(fed_fg))] + de_ok[:10] + zf_items[:10]
    print(f"Selected Public-Domain Pack N={len(selected)} (US_Fed={len([x for x in selected if x['category']=='US_Federal'])} [FG={len(fed_fg)}], DE_Law={len([x for x in selected if x['category']=='DE_Statutory'])}, ZUGFeRD={len([x for x in selected if x['category']=='ZUGFeRD_Apache2'])})")

    # Copy copyright-free inputs & run perception
    jobs = []
    irs = {}
    for item in selected:
        dst_in = IN_DIR / f"{item['id']}.pdf"
        shutil.copy2(item["raw_src"], dst_in)
        item["input_pdf"] = dst_in
        perc = run_perception_pipeline(dst_in)
        irs[item["id"]] = perc.ir
        ir_p = WORK_DIR / f"{item['id']}.ir.json"
        ir_p.write_text(perc.ir.model_dump_json(), encoding="utf-8")
        out_s = OUT_STRUCT / f"{item['id']}_struct.pdf"
        item["struct_pdf"] = out_s
        jobs.append((dst_in, ir_p, out_s))

    # Compile Baseline B (Structural-Only)
    cstatus = compile_batch(jobs)

    # Produce Baseline A (Headless Chromium HTML5->Tagged PDF) AND Full 4-Gate (with contrast surgery)
    for item in selected:
        cid = item["id"]
        sp = item["struct_pdf"]
        fp = OUT_FULL / f"{cid}_4gate.pdf"
        cp = OUT_CHROMIUM / f"{cid}_chromium.pdf"
        item["full_pdf"] = fp
        item["chromium_pdf"] = cp
        if not sp.is_file():
            continue
        # 1. Headless Chromium HTML-reflow tagged PDF
        try:
            html_str = emit_wcag_html5_from_compiled_pdf(sp, irs[cid])
            html_p = WORK_DIR / f"{cid}.html"
            html_p.write_text(html_str, encoding="utf-8")
            subprocess.run(
                [str(CHROME_BIN), "--headless=new", "--disable-gpu", "--no-sandbox",
                 f"--print-to-pdf={cp}", "--no-pdf-header-footer", f"file://{html_p.resolve()}"],
                check=True, capture_output=True, text=True, timeout=30,
            )
        except Exception as e:
            item["chromium_err"] = str(e)[:120]

        # 2. Full 4-Gate: audit contrast on Structural-Only; if FAIL, run CIEDE2000 contrast surgery -> fp; else copy sp -> fp
        g2_s = audit_pdf_contrast(sp, dpi=240, max_pages=15)
        item["g2_struct"] = {"status": g2_s.get("status"), "pass": bool(g2_s.get("pass")), "failed_spans": int(g2_s.get("failed_spans", 0))}
        if g2_s.get("status") == "FAIL":
            try:
                remediate_low_contrast_pdf(sp, fp)
                g2_f = audit_pdf_contrast(fp, dpi=240, max_pages=15)
                item["g2_full"] = {"status": g2_f.get("status"), "pass": bool(g2_f.get("pass")), "failed_spans": int(g2_f.get("failed_spans", 0)), "remediated": True}
            except Exception as e:
                shutil.copy2(sp, fp)
                item["g2_full"] = dict(item["g2_struct"], remediated=False, err=str(e)[:100])
        else:
            shutil.copy2(sp, fp)
            item["g2_full"] = dict(item["g2_struct"], remediated=False)

        # Audit Raw & Chromium Gate-2 + SSIM
        g2_r = audit_pdf_contrast(item["input_pdf"], dpi=240, max_pages=15)
        item["g2_raw"] = {"status": g2_r.get("status"), "pass": bool(g2_r.get("pass")), "failed_spans": int(g2_r.get("failed_spans", 0))}
        if cp.is_file():
            g2_c = audit_pdf_contrast(cp, dpi=240, max_pages=15)
            item["g2_chromium"] = {"status": g2_c.get("status"), "pass": bool(g2_c.get("pass")), "failed_spans": int(g2_c.get("failed_spans", 0))}
            item["ssim_chromium"] = fast_ssim(item["input_pdf"], cp)
        else:
            item["g2_chromium"] = {"status": "ERROR", "pass": False, "failed_spans": 0}
            item["ssim_chromium"] = 0.0
        item["ssim_struct"] = fast_ssim(item["input_pdf"], sp)
        item["ssim_full"] = fast_ssim(item["input_pdf"], fp)

    # Batch veraPDF -f ua1 on all 4 versions + -f 3b on the 10 ZUGFeRD invoices
    raw_ps = [x["input_pdf"] for x in selected]
    chr_ps = [x["chromium_pdf"] for x in selected if x["chromium_pdf"].is_file()]
    str_ps = [x["struct_pdf"] for x in selected if x["struct_pdf"].is_file()]
    ful_ps = [x["full_pdf"] for x in selected if x["full_pdf"].is_file()]

    vp_ua1_raw = run_verapdf(raw_ps, "ua1")
    vp_ua1_chr = run_verapdf(chr_ps, "ua1")
    vp_ua1_str = run_verapdf(str_ps, "ua1")
    vp_ua1_ful = run_verapdf(ful_ps, "ua1")

    zf_sel = [x for x in selected if x["category"] == "ZUGFeRD_Apache2"]
    vp_3b_raw = run_verapdf([x["input_pdf"] for x in zf_sel], "3b")
    vp_3b_chr = run_verapdf([x["chromium_pdf"] for x in zf_sel if x["chromium_pdf"].is_file()], "3b")
    vp_3b_str = run_verapdf([x["struct_pdf"] for x in zf_sel if x["struct_pdf"].is_file()], "3b")
    vp_3b_ful = run_verapdf([x["full_pdf"] for x in zf_sel if x["full_pdf"].is_file()], "3b")

    # Aggregate 4-way table
    def summarize_system(key_p, vp_ua1, vp_3b, g2_key, ssim_key):
        n = len(selected)
        ua1_ok = sum(1 for x in selected if vp_ua1.get(str(x[key_p].resolve()), {}).get("compliant", False))
        g2_ass = [x for x in selected if x.get(g2_key, {}).get("status") in ("PASS", "FAIL")]
        g2_ok = sum(1 for x in g2_ass if x[g2_key]["status"] == "PASS")
        g2_fail = sum(1 for x in g2_ass if x[g2_key]["status"] == "FAIL")
        fg = sum(1 for x in g2_ass if vp_ua1.get(str(x[key_p].resolve()), {}).get("compliant", False) and x[g2_key]["status"] == "FAIL")
        both_g1_g2 = sum(1 for x in selected if vp_ua1.get(str(x[key_p].resolve()), {}).get("compliant", False) and x.get(g2_key, {}).get("status") == "PASS")
        both_g1_g2_ass = sum(1 for x in g2_ass if vp_ua1.get(str(x[key_p].resolve()), {}).get("compliant", False) and x[g2_key]["status"] == "PASS")
        ssim_vals = [x[ssim_key] for x in selected if ssim_key and x.get(ssim_key) is not None]
        ssim_ge96 = sum(1 for v in ssim_vals if v >= 0.96) if ssim_vals else (n if ssim_key is None else 0)
        zf_valid = [x for x in zf_sel if vp_3b_raw.get(str(x["input_pdf"].resolve()), {}).get("compliant", False)]
        zf_3b_ok = sum(1 for x in zf_valid if vp_3b.get(str(x[key_p].resolve()), {}).get("compliant", False))
        zf_dual = sum(1 for x in zf_valid if vp_3b.get(str(x[key_p].resolve()), {}).get("compliant", False) and vp_ua1.get(str(x[key_p].resolve()), {}).get("compliant", False))
        return {
            "n": n, "ua1_pass": ua1_ok, "ua1_pct": round(ua1_ok/n*100, 1),
            "g2_assessed": len(g2_ass), "g2_pass": g2_ok, "g2_fail": g2_fail,
            "g2_pass_pct": round(g2_ok/max(1,len(g2_ass))*100, 1),
            "fake_green_n": fg, "fake_green_pct": round(fg/max(1,len(g2_ass))*100, 1),
            "g1_and_g2_pass_strict_60": both_g1_g2, "g1_and_g2_pct_strict_60": round(both_g1_g2/n*100, 1),
            "g1_and_g2_pass_assessed": both_g1_g2_ass, "g1_and_g2_pct_assessed": round(both_g1_g2_ass/max(1,len(g2_ass))*100, 1),
            "median_ssim": round(float(np.median(ssim_vals)), 4) if ssim_vals else 1.0,
            "ssim_ge_096": ssim_ge96,
            "zugferd_valid_raw_n": len(zf_valid), "zugferd_3b_pass": zf_3b_ok, "zugferd_dual_ua1_3b": zf_dual,
        }

    systems = {
        "0_raw_unremediated": summarize_system("input_pdf", vp_ua1_raw, vp_3b_raw, "g2_raw", None),
        "1_chromium_html_reflow": summarize_system("chromium_pdf", vp_ua1_chr, vp_3b_chr, "g2_chromium", "ssim_chromium"),
        "2_structural_only_no_contrast": summarize_system("struct_pdf", vp_ua1_str, vp_3b_str, "g2_struct", "ssim_struct"),
        "3_full_4gate_compiler": summarize_system("full_pdf", vp_ua1_ful, vp_3b_ful, "g2_full", "ssim_full"),
    }

    manifest_out = [
        {
            "id": x["id"], "category": x["category"], "license": x["license"],
            "domain": x["domain"], "pages": x["pages"], "source_url": x["url"],
            "ua1_raw": vp_ua1_raw.get(str(x["input_pdf"].resolve()), {}).get("compliant", False),
            "ua1_chromium": vp_ua1_chr.get(str(x["chromium_pdf"].resolve()), {}).get("compliant", False),
            "ua1_struct": vp_ua1_str.get(str(x["struct_pdf"].resolve()), {}).get("compliant", False),
            "ua1_full": vp_ua1_ful.get(str(x["full_pdf"].resolve()), {}).get("compliant", False),
            "g2_raw": x.get("g2_raw"), "g2_chromium": x.get("g2_chromium"),
            "g2_struct": x.get("g2_struct"), "g2_full": x.get("g2_full"),
            "ssim_chromium": x.get("ssim_chromium"), "ssim_struct": x.get("ssim_struct"), "ssim_full": x.get("ssim_full"),
        }
        for x in selected
    ]
    res = {"n_total": len(selected), "systems": systems, "manifest": manifest_out}
    OUT_JSON.write_text(json.dumps(res, indent=2), encoding="utf-8")
    (PACK_ROOT / "public_domain_60_manifest.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print("=== ACTION 4: N=60 PUBLIC-DOMAIN 4-WAY BENCHMARK ===")
    print(json.dumps(systems, indent=2))

if __name__ == "__main__":
    main()