#!/usr/bin/env python3
"""
Pre-Writing Action 3a & 3b:
  3a: Raw Input (D) vs. Compiled Output (D') Gate-2 Contrast Invariance Audit on n=60
      stratified SSIM < 1.0 documents (using saved compiled artifacts on disk, read-only).
  3b: Gate-2 Hotspot Extraction & Visual Inspection Contact Sheets on n=60 stratified
      Gate-2-flagged Fake-Green documents:
        - 20 Rescued FG docs (post_g2_pass == True)
        - 20 Unrescued FG docs with worst_ratio > 1.05
        - 20 Unrescued FG docs with worst_ratio <= 1.05 (physical occlusion / Type-3 band)
      Saves 240-DPI annotated + unannotated side-by-side PNG contact sheets for direct
      sighted visual inspection, plus exact pixel-difference diagnostics.
  Strictly writes ALL outputs under /Users/wrwrwdbbgmail.com/Desktop/lunwei/04_paper/experiments/action3_gate2_audit/
"""
from __future__ import annotations
import json, math, os, pathlib, random, sys
from typing import Any, Dict, List
import numpy as np
from PIL import Image, ImageDraw
import pypdfium2 as pdfium

REPO_ROOT = pathlib.Path("/Users/wrwrwdbbgmail.com/Desktop/search/project_4a_studio")
PERC_ROOT = REPO_ROOT / "services" / "perception-py"
TESTS_ROOT = REPO_ROOT / "tests"
OUT_ROOT = pathlib.Path("/Users/wrwrwdbbgmail.com/Desktop/lunwei/04_paper/experiments/action3_gate2_audit")
CROP_DIR = OUT_ROOT / "contact_sheets"

sys.path.insert(0, str(PERC_ROOT))
from app.qa.pixel_contrast_gate import audit_pdf_contrast

REPORTS = [
    ("v4", TESTS_ROOT/"random_wild_blind_v4/random_wild_v4_benchmark_report.json", TESTS_ROOT/"random_wild_blind_v4/corpus_manifest_v4.json", TESTS_ROOT/"random_wild_blind_v4"),
    ("v6", TESTS_ROOT/"customer_reality_blind_v6/customer_reality_v6_benchmark_report.json", TESTS_ROOT/"customer_reality_blind_v6/corpus_manifest_v6.json", TESTS_ROOT/"customer_reality_blind_v6"),
    ("v7", TESTS_ROOT/"pain_point_blind_v7/pain_point_v7_benchmark_report.json", TESTS_ROOT/"pain_point_blind_v7/corpus_manifest_v7.json", TESTS_ROOT/"pain_point_blind_v7"),
    ("v8", TESTS_ROOT/"real_world_blind_v8/blind_v8_e210_benchmark_report.json", TESTS_ROOT/"real_world_blind_v8/corpus_manifest_v8.json", TESTS_ROOT/"real_world_blind_v8"),
]

def resolve_raw_pdf(root: pathlib.Path, m: Dict[str, Any], r: Dict[str, Any]) -> pathlib.Path | None:
    for key in ("rel_path", "local_path", "path"):
        v = m.get(key) or r.get(key)
        if v:
            p = pathlib.Path(v)
            if p.is_file(): return p
            p2 = root / v
            if p2.is_file(): return p2
    grp = r.get("group") or m.get("group") or ""
    fn = r.get("filename") or m.get("filename") or ""
    if grp and fn:
        p3 = root / grp / fn
        if p3.is_file(): return p3
    if fn:
        for cand in root.rglob(fn):
            if "audit_artifacts" not in str(cand):
                return cand
    return None

def render_hotspot_crop(pdf_path: pathlib.Path, page_idx_0: int, bbox: List[float], dpi: int = 240) -> tuple[Image.Image, Dict[str, Any]]:
    doc = pdfium.PdfDocument(str(pdf_path))
    try:
        pg = doc[page_idx_0]
        scale = dpi / 72.0
        bmp = pg.render(scale=scale)
        img = bmp.to_pil().convert("RGB")
        W, H = img.size
        x0, top, x1, bottom = [float(v) * scale for v in bbox]
        # Pad 40px around bbox for visual context
        pad = 45
        cx0 = max(0, int(math.floor(x0)) - pad)
        cy0 = max(0, int(math.floor(top)) - pad)
        cx1 = min(W, int(math.ceil(x1)) + pad)
        cy1 = min(H, int(math.ceil(bottom)) + pad)
        if cx1 - cx0 < 20 or cy1 - cy0 < 20:
            cx0, cy0, cx1, cy1 = 0, 0, min(W, 300), min(H, 120)
        clean_crop = img.crop((cx0, cy0, cx1, cy1))
        annot_crop = clean_crop.copy()
        draw = ImageDraw.Draw(annot_crop)
        bx0, by0, bx1, by1 = int(x0 - cx0), int(top - cy0), int(x1 - cx0), int(bottom - cy0)
        draw.rectangle([max(0, bx0-2), max(0, by0-2), min(annot_crop.width-1, bx1+2), min(annot_crop.height-1, by1+2)], outline=(220, 20, 20), width=2)
        # Pixel variance inside exact bbox
        in_x0, in_y0 = max(0, int(x0)), max(0, int(top))
        in_x1, in_y1 = min(W, max(in_x0+1, int(x1))), min(H, max(in_y0+1, int(bottom)))
        arr = np.asarray(img.crop((in_x0, in_y0, in_x1, in_y1)), dtype=np.float32)
        rgb_range = float(arr.max() - arr.min()) if arr.size else 0.0
        rgb_std = float(arr.std()) if arr.size else 0.0
        # Compose side-by-side (clean | annotated), resized to uniform tile 520x150
        tile_w, tile_h = 260, 130
        c_res = clean_crop.copy(); c_res.thumbnail((tile_w-4, tile_h-4))
        a_res = annot_crop.copy(); a_res.thumbnail((tile_w-4, tile_h-4))
        canvas = Image.new("RGB", (tile_w*2, tile_h), (245, 245, 245))
        canvas.paste(c_res, (2, 2))
        canvas.paste(a_res, (tile_w + 2, 2))
        return canvas, {"bbox_rgb_range": round(rgb_range, 2), "bbox_rgb_std": round(rgb_std, 2)}
    finally:
        doc.close()

def make_contact_sheet(tiles: List[tuple[str, Image.Image]], out_path: pathlib.Path, cols: int = 2):
    if not tiles: return
    tw, th = 520, 158
    rows = math.ceil(len(tiles) / cols)
    sheet = Image.new("RGB", (cols * tw + 20, rows * th + 20), (255, 255, 255))
    draw = ImageDraw.Draw(sheet)
    for idx, (label, im) in enumerate(tiles):
        r, c = divmod(idx, cols)
        x = 10 + c * tw
        y = 10 + r * th
        draw.rectangle([x, y, x + tw - 8, y + th - 6], outline=(180, 180, 180), width=1)
        draw.text((x + 6, y + 4), label[:84], fill=(10, 10, 10))
        sheet.paste(im, (x + 2, y + 22))
    sheet.save(out_path)

def main():
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    CROP_DIR.mkdir(parents=True, exist_ok=True)
    rng = random.Random(2027)

    ssim_pairs = []
    pool_rescued, pool_unresc_hi, pool_unresc_lo = [], [], []

    for w, rpath, mpath, root in REPORTS:
        rep = json.load(open(rpath))
        man = json.load(open(mpath))
        by_id = {d.get("id"): d for d in man.get("documents", man.get("files", []))}
        for r in rep.get("results", []):
            qa = r.get("qa") or {}
            if qa.get("g2_status") not in ("PASS", "FAIL"): continue
            did = r.get("id")
            m = by_id.get(did, {})
            raw_p = resolve_raw_pdf(root, m, r)
            if raw_p is None: continue
            ad = r.get("saved_artifact_dir") or r.get("artifact_dir")
            comp_p = (root / ad / "remediated_pdfua.pdf") if ad else None
            if comp_p is not None and not comp_p.is_file(): comp_p = None
            pages = int(r.get("pages") or m.get("pages") or 1)
            ssim = qa.get("g4_ssim_off")
            if ssim is not None and ssim < 1.0 and comp_p is not None and pages <= 40:
                ssim_pairs.append({"wave": w, "id": did, "pages": pages, "ssim": ssim, "raw": raw_p, "comp": comp_p, "logged_g2_status": qa.get("g2_status")})
            if w in ("v7", "v8") and qa.get("g1_pass") and qa.get("g2_status") == "FAIL" and pages <= 35:
                pqa = r.get("post_contrast_qa") or {}
                pp = pqa.get("g2_pass")
                wr = float(qa.get("g2_worst_ratio") or 99.0)
                item = {"wave": w, "id": did, "pages": pages, "raw": raw_p, "comp": comp_p, "worst_ratio": wr, "post_pass": pp, "failed_spans": int(qa.get("g2_failed_spans") or 0)}
                if pp is True: pool_rescued.append(item)
                elif pp is False:
                    if wr <= 1.05: pool_unresc_lo.append(item)
                    else: pool_unresc_hi.append(item)

    # ---- PART 3a: Raw-D vs Compiled-D' on n=60 SSIM < 1.0 ----
    rng.shuffle(ssim_pairs)
    sel_3a = ssim_pairs[:60]
    res_3a = []
    for item in sel_3a:
        try:
            raw_res = audit_pdf_contrast(item["raw"], dpi=240, max_pages=15)
            cmp_res = audit_pdf_contrast(item["comp"], dpi=240, max_pages=15)
            rs = raw_res.get("status", "PASS" if raw_res.get("pass") else "FAIL")
            cs = cmp_res.get("status", "PASS" if cmp_res.get("pass") else "FAIL")
            res_3a.append({
                "wave": item["wave"], "id": item["id"], "pages": item["pages"], "ssim": item["ssim"],
                "raw_status": rs, "comp_status": cs,
                "raw_fail": rs == "FAIL", "comp_fail": cs == "FAIL",
                "raw_failed_spans": int(raw_res.get("failed_spans", 0)),
                "comp_failed_spans": int(cmp_res.get("failed_spans", 0)),
                "raw_worst": raw_res.get("worst_ratio"), "comp_worst": cmp_res.get("worst_ratio"),
            })
        except Exception as e:
            res_3a.append({"wave": item["wave"], "id": item["id"], "error": str(e)[:120]})

    valid_3a = [x for x in res_3a if "error" not in x and x["raw_status"] in ("PASS","FAIL") and x["comp_status"] in ("PASS","FAIL")]
    both_fail = sum(1 for x in valid_3a if x["raw_fail"] and x["comp_fail"])
    both_pass = sum(1 for x in valid_3a if (not x["raw_fail"]) and (not x["comp_fail"]))
    raw_pass_comp_fail = sum(1 for x in valid_3a if (not x["raw_fail"]) and x["comp_fail"])
    raw_fail_comp_pass = sum(1 for x in valid_3a if x["raw_fail"] and (not x["comp_fail"]))

    # ---- PART 3b: n=60 Stratified Gate-2 Hotspot Precision Audit ----
    rng.shuffle(pool_rescued); rng.shuffle(pool_unresc_hi); rng.shuffle(pool_unresc_lo)
    strata = [
        ("rescued", pool_rescued[:20]),
        ("unrescued_gt105", pool_unresc_hi[:20]),
        ("unrescued_le105", pool_unresc_lo[:20]),
    ]
    res_3b = []
    for sname, slist in strata:
        tiles = []
        for idx, item in enumerate(slist, 1):
            target_pdf = item["comp"] if (item["comp"] is not None) else item["raw"]
            try:
                au = audit_pdf_contrast(target_pdf, dpi=240, max_pages=15, max_hotspots=10)
                hs_list = au.get("hotspots") or []
                if not hs_list:
                    res_3b.append({"stratum": sname, "id": item["id"], "status": au.get("status"), "no_hotspot": True})
                    continue
                # Pick worst-ratio hotspot
                hs = min(hs_list, key=lambda h: float(h.get("ratio", h.get("contrast_ratio", 99.0))))
                pg0 = int(hs.get("page", 1)) - 1
                bbox = hs.get("bbox_topdown") or hs.get("bbox") or [hs.get("x0",0), hs.get("top",0), hs.get("x1",100), hs.get("bottom",20)]
                ratio = float(hs.get("ratio", hs.get("contrast_ratio", 0.0)))
                txt = str(hs.get("text", ""))[:24].replace("\n", " ")
                fg_rgb = hs.get("fg_rgb", hs.get("fg"))
                bg_rgb = hs.get("bg_rgb", hs.get("bg"))
                tile, diag = render_hotspot_crop(target_pdf, max(0, pg0), bbox, dpi=240)
                lbl = f"#{idx:02d} {item['id']} p{pg0+1} CR={ratio:.2f} std={diag['bbox_rgb_std']:.1f} '{txt}'"
                tiles.append((lbl, tile))
                res_3b.append({
                    "stratum": sname, "idx": idx, "id": item["id"], "page": pg0+1,
                    "ratio": round(ratio, 3), "fg_rgb": fg_rgb, "bg_rgb": bg_rgb,
                    "text": txt, "bbox": [round(float(v),1) for v in bbox],
                    "bbox_rgb_range": diag["bbox_rgb_range"], "bbox_rgb_std": diag["bbox_rgb_std"],
                    "zero_pixel_variance": diag["bbox_rgb_range"] < 6.0,
                    "skipped_occluded": int(au.get("skipped_occluded", 0)),
                    "skipped_tr3": int(au.get("skipped_tr3", 0)),
                })
            except Exception as e:
                res_3b.append({"stratum": sname, "id": item["id"], "error": str(e)[:120]})
        # Save 2 sheets of 10 tiles each per stratum (high-res readable for vision inspection!)
        make_contact_sheet(tiles[:10], CROP_DIR / f"sheet_{sname}_01_10.png", cols=2)
        make_contact_sheet(tiles[10:20], CROP_DIR / f"sheet_{sname}_11_20.png", cols=2)

    out = {
        "action3a_raw_vs_compiled_ssim_lt1": {
            "sampled_n": len(sel_3a), "valid_both_assessed_n": len(valid_3a),
            "both_fail": both_fail, "both_pass": both_pass,
            "raw_pass_comp_fail_drift": raw_pass_comp_fail,
            "raw_fail_comp_pass": raw_fail_comp_pass,
            "raw_fail_rate_pct": round((both_fail + raw_fail_comp_pass)/max(1,len(valid_3a))*100, 2),
            "comp_fail_rate_pct": round((both_fail + raw_pass_comp_fail)/max(1,len(valid_3a))*100, 2),
            "agreement_pct": round((both_fail + both_pass)/max(1,len(valid_3a))*100, 2),
            "records": res_3a,
        },
        "action3b_hotspot_diagnostics": {
            "total_extracted": len([x for x in res_3b if "ratio" in x]),
            "by_stratum_zero_pixel_var": {
                sn: {
                    "n": len([x for x in res_3b if x.get("stratum")==sn and "ratio" in x]),
                    "zero_pixel_var_lt6": len([x for x in res_3b if x.get("stratum")==sn and x.get("zero_pixel_variance") is True]),
                    "visible_pixel_var_ge6": len([x for x in res_3b if x.get("stratum")==sn and x.get("zero_pixel_variance") is False]),
                }
                for sn in ("rescued", "unrescued_gt105", "unrescued_le105")
            },
            "records": res_3b,
        },
    }
    (OUT_ROOT / "action3_gate2_results.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("=== ACTION 3a SUMMARY (Raw D vs Compiled D' on SSIM < 1.0) ===")
    print(json.dumps({k: v for k, v in out["action3a_raw_vs_compiled_ssim_lt1"].items() if k != "records"}, indent=2))
    print("=== ACTION 3b DIAGNOSTIC SUMMARY ===")
    print(json.dumps(out["action3b_hotspot_diagnostics"]["by_stratum_zero_pixel_var"], indent=2))

if __name__ == "__main__":
    main()