#!/usr/bin/env python3
"""
Pre-Writing Action 2 (Matched N=22 ZUGFeRD/Factur-X Paired Ablation):
  - Strictly read-only on project_4a_studio (inputs & jars).
  - Writes ALL outputs exclusively under /Users/wrwrwdbbgmail.com/Desktop/lunwei/04_paper/experiments/action2_zugferd22/
  - Runs perception + Java PdfUaCompiler (Engine 2.10 + Rev-1 ensurePdfAOutputIntent) on ALL 22 exact
    audit55 invoices (14 V8_EU* + all 8 wild V8_WLD*).
  - Verifies raw & compiled outputs with standalone veraPDF 1.30.4 CLI (-f ua1 and -f 3b) AND exact
    embedded XML (factur-x.xml / zugferd-invoice.xml) SHA-256 byte preservation.
  - Also computes exact paired McNemar p-value against audit55 Engine 2.9 baseline (0/22).
"""
from __future__ import annotations
import hashlib, json, math, os, pathlib, re, subprocess, sys
from typing import Any, Dict, List
import pikepdf

REPO_ROOT = pathlib.Path("/Users/wrwrwdbbgmail.com/Desktop/search/project_4a_studio")
PERC_ROOT = REPO_ROOT / "services" / "perception-py"
JAVA_DIR = REPO_ROOT / "services" / "pdf-compiler-java"
JDK_HOME = REPO_ROOT / ".tools" / "jdk21"
VERAPDF_BIN = REPO_ROOT / ".tools" / "verapdf" / "verapdf"
V8_ROOT = REPO_ROOT / "tests" / "real_world_blind_v8"
AUDIT55_JSON = REPO_ROOT / "audits" / "55_evidence_pi_hydrogen" / "obj3_zugferd_facturx_forensic.json"

OUT_ROOT = pathlib.Path("/Users/wrwrwdbbgmail.com/Desktop/lunwei/04_paper/experiments/action2_zugferd22")
WORK_DIR = OUT_ROOT / "compiled_pdfs"
OUT_JSON = OUT_ROOT / "matched_22_zugferd_results.json"

sys.path.insert(0, str(PERC_ROOT))
from app.pipeline.orchestrator import run_perception_pipeline


def extract_xml_hashes(pdf_path: pathlib.Path) -> List[Dict[str, Any]]:
    res = []
    with pikepdf.open(pdf_path) as pk:
        root = pk.Root
        names = root.get("/Names")
        ef_tree = names.get("/EmbeddedFiles") if isinstance(names, pikepdf.Dictionary) else None
        def walk(node):
            if not isinstance(node, pikepdf.Dictionary): return
            arr = node.get("/Names")
            if isinstance(arr, pikepdf.Array):
                for i in range(0, len(arr) - 1, 2):
                    kname = str(arr[i])
                    fs = arr[i + 1]
                    if isinstance(fs, pikepdf.Dictionary):
                        ef = fs.get("/EF")
                        st = (ef.get("/UF") or ef.get("/F")) if isinstance(ef, pikepdf.Dictionary) else None
                        raw = bytes(st.read_bytes()) if st is not None else b""
                        res.append({
                            "name": kname,
                            "f": str(fs.get("/F", "")),
                            "uf": str(fs.get("/UF", "")),
                            "af_rel": str(fs.get("/AFRelationship", "")),
                            "size": len(raw),
                            "sha256": hashlib.sha256(raw).hexdigest() if raw else "",
                        })
            kids = node.get("/Kids")
            if isinstance(kids, pikepdf.Array):
                for kid in kids: walk(kid)
        if ef_tree is not None: walk(ef_tree)
    return res


def run_verapdf(pdf_paths: List[pathlib.Path], flavour: str) -> Dict[str, Dict[str, Any]]:
    env = os.environ.copy()
    env["JAVA_HOME"] = str(JDK_HOME)
    env["PATH"] = f"{JDK_HOME / 'bin'}:{env.get('PATH', '')}"
    p = subprocess.run(
        [str(VERAPDF_BIN), "-f", flavour, "--format", "json", *[str(x) for x in pdf_paths]],
        env=env, capture_output=True, text=True,
    )
    data = json.loads(p.stdout)
    out = {}
    for job in data["report"]["jobs"]:
        name = str(pathlib.Path(job["itemDetails"]["name"]).resolve())
        vr_raw = job.get("validationResult")
        vr = vr_raw[0] if isinstance(vr_raw, list) else vr_raw
        ds = vr["details"]
        failed = [
            f"{rs['clause']}-{rs['testNumber']}({rs['failedChecks']}): {rs.get('description','')[:100]}"
            for rs in ds.get("ruleSummaries", []) if rs.get("failedChecks", 0) > 0
        ]
        out[name] = {
            "compliant": bool(vr["compliant"]),
            "failedRules": int(ds["failedRules"]),
            "failedChecks": int(ds["failedChecks"]),
            "passedRules": int(ds["passedRules"]),
            "passedChecks": int(ds["passedChecks"]),
            "failed_summary": failed[:6],
        }
    return out


def compile_batch(jobs: List[tuple[pathlib.Path, pathlib.Path, pathlib.Path]]) -> Dict[str, List[str]]:
    driver = WORK_DIR / "BatchZugferd22.java"
    driver.write_text('''
import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import io.p4a.core.PdfUaCompiler;
import io.p4a.model.SemanticIrV2;
import io.p4a.model.SemanticIrValidator;
import java.io.File;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;

public class BatchZugferd22 {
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
                System.out.println(outPdf.getName() + "|OK|" + sum.compileMode() + "|" + sum.fallbackReason());
            } catch (Exception e) {
                System.out.println(outPdf.getName() + "|ERR|" + e.getClass().getSimpleName() + "|" + e.getMessage());
            }
        }
    }
}
''', encoding="utf-8")
    cp_file = JAVA_DIR / "target" / "runtime.cp"
    cp = f"{JAVA_DIR / 'target' / 'classes'}:{cp_file.read_text(encoding='utf-8').strip()}"
    javac = str(JDK_HOME / "bin" / "javac")
    java_bin = str(JDK_HOME / "bin" / "java")
    subprocess.run([javac, "-cp", cp, str(driver)], check=True, capture_output=True, text=True)
    cmd = [java_bin, "-cp", f"{WORK_DIR}:{cp}", "BatchZugferd22"]
    for a, b, c in jobs:
        cmd.extend([str(a), str(b), str(c)])
    p = subprocess.run(cmd, check=True, capture_output=True, text=True)
    status = {}
    for ln in p.stdout.strip().splitlines():
        parts = ln.split("|", 3)
        if len(parts) >= 2:
            status[parts[0]] = parts[1:]
    return status


def mcnemar_exact_2sided(b: int, c: int) -> float:
    n = b + c
    if n == 0: return 1.0
    k = min(b, c)
    p = 2.0 * sum(math.comb(n, i) * (0.5 ** n) for i in range(k + 1))
    return min(1.0, p)


def main():
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    d55 = json.loads(AUDIT55_JSON.read_text(encoding="utf-8"))
    manifest = json.loads((V8_ROOT / "corpus_manifest_v8.json").read_text(encoding="utf-8"))
    by_id = {d["id"]: d for d in manifest.get("documents", [])}

    ids = [r["id"] for r in d55["records"]]
    baseline_by_id = {r["id"]: r for r in d55["records"]}

    jobs = []
    meta = []
    for cid in ids:
        raw_p = (V8_ROOT / by_id[cid]["rel_path"]).resolve()
        ir_p = WORK_DIR / f"{cid}.ir.json"
        out_p = WORK_DIR / f"{cid}_compiled.pdf"
        perc = run_perception_pipeline(raw_p)
        ir_p.write_text(perc.ir.model_dump_json(), encoding="utf-8")
        jobs.append((raw_p, ir_p, out_p))
        meta.append((cid, raw_p, out_p))

    compile_status = compile_batch(jobs)
    raw_paths = [m[1] for m in meta]
    out_paths = [m[2] for m in meta if m[2].is_file()]

    vp_raw_3b = run_verapdf(raw_paths, "3b")
    vp_raw_ua1 = run_verapdf(raw_paths, "ua1")
    vp_out_3b = run_verapdf(out_paths, "3b")
    vp_out_ua1 = run_verapdf(out_paths, "ua1")

    records = []
    for cid, raw_p, out_p in meta:
        rk = str(raw_p.resolve())
        ok = str(out_p.resolve())
        raw_xml = extract_xml_hashes(raw_p)
        out_xml = extract_xml_hashes(out_p) if out_p.is_file() else []
        raw_hashes = sorted(x["sha256"] for x in raw_xml if x["sha256"])
        out_hashes = sorted(x["sha256"] for x in out_xml if x["sha256"])
        xml_bit_exact = bool(raw_hashes) and (raw_hashes == out_hashes)
        b_rec = baseline_by_id[cid]
        r3b = vp_raw_3b.get(rk, {})
        c3b = vp_out_3b.get(ok, {})
        cua = vp_out_ua1.get(ok, {})
        records.append({
            "id": cid,
            "is_wild_wld": cid.startswith("V8_WLD"),
            "compile_status": compile_status.get(out_p.name, ["MISSING"]),
            "raw_3b_compliant": r3b.get("compliant", False),
            "raw_ua1_compliant": vp_raw_ua1.get(rk, {}).get("compliant", False),
            "e29_prefixed_3b_compliant": bool(b_rec.get("verapdf_3b_compiled", {}).get("compliant", False)),
            "e210_rev1_ua1_compliant": cua.get("compliant", False),
            "e210_rev1_3b_compliant": c3b.get("compliant", False),
            "e210_rev1_dual_compliant": bool(cua.get("compliant", False) and c3b.get("compliant", False)),
            "xml_bit_exact": xml_bit_exact,
            "raw_xml_count": len(raw_hashes),
            "out_xml_count": len(out_hashes),
            "c3b_failed": c3b.get("failed_summary", []),
            "cua_failed": cua.get("failed_summary", []),
        })

    valid_raw = [r for r in records if r["raw_3b_compliant"]]
    wild_valid = [r for r in valid_raw if r["is_wild_wld"]]
    eu_valid = [r for r in valid_raw if not r["is_wild_wld"]]

    pre_pass = sum(1 for r in valid_raw if r["e29_prefixed_3b_compliant"])
    post_dual = sum(1 for r in valid_raw if r["e210_rev1_dual_compliant"])
    post_ua1 = sum(1 for r in records if r["e210_rev1_ua1_compliant"])
    post_3b_all = sum(1 for r in records if r["e210_rev1_3b_compliant"])
    xml_ok = sum(1 for r in records if r["xml_bit_exact"])
    # Paired McNemar on valid_raw (pre vs post_dual)
    b_cnt = sum(1 for r in valid_raw if (not r["e29_prefixed_3b_compliant"]) and r["e210_rev1_dual_compliant"])
    c_cnt = sum(1 for r in valid_raw if r["e29_prefixed_3b_compliant"] and (not r["e210_rev1_dual_compliant"]))

    raw_with_xml = [r for r in records if r["raw_xml_count"] > 0]
    xml_ok_of_present = sum(1 for r in raw_with_xml if r["xml_bit_exact"])
    summary = {
        "total_matched_audit55": len(records),
        "valid_raw_3b_n": len(valid_raw),
        "eu_valid_raw_3b_n": len(eu_valid),
        "wild_wld_valid_raw_3b_n": len(wild_valid),
        "prefixed_e29_dual_pass": pre_pass,
        "post_e210_rev1_ua1_pass_all22": post_ua1,
        "post_e210_rev1_3b_pass_all22": post_3b_all,
        "post_e210_rev1_dual_pass_valid_raw": post_dual,
        "post_e210_rev1_dual_pass_eu_valid": sum(1 for r in eu_valid if r["e210_rev1_dual_compliant"]),
        "post_e210_rev1_dual_pass_wild_valid": sum(1 for r in wild_valid if r["e210_rev1_dual_compliant"]),
        "xml_bit_exact_all22": xml_ok,
        "raw_with_xml_n": len(raw_with_xml),
        "xml_bit_exact_of_present": xml_ok_of_present,
        "xml_bit_exact_pct_of_present": round(xml_ok_of_present / max(1, len(raw_with_xml)) * 100.0, 2),
        "mcnemar_b_0to1": b_cnt,
        "mcnemar_c_1to0": c_cnt,
        "mcnemar_exact_p": mcnemar_exact_2sided(b_cnt, c_cnt),
        "records": records,
    }
    OUT_JSON.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("=== MATCHED N=22 ZUGFERD SUMMARY ===")
    for k, v in summary.items():
        if k != "records":
            print(f"  {k}: {v}")
    print("\n=== PER-INVOICE RESULTS ===")
    for r in records:
        print(f"  {r['id']:10s} | raw3b={str(r['raw_3b_compliant']):5s} | ua1={str(r['e210_rev1_ua1_compliant']):5s} | 3b={str(r['e210_rev1_3b_compliant']):5s} | xml={str(r['xml_bit_exact']):5s} | fails3b={r['c3b_failed'][:2]}")

if __name__ == "__main__":
    main()