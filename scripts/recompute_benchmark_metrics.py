#!/usr/bin/env python3
"""Zero-dependency verification and metric recomputation CLI for the
Public PDF Accessibility Benchmark 2026 dataset (WD-RES-2026-01..03).

Uses Python 3 standard library only.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

EXPECTED_CSV_FILES = (
    "01_fake_green_pdf_audit_2026.csv",
    "02_eu_zugferd_bfsg_einvoice_2026.csv",
    "03_us_highered_ada_title_ii_2026.csv",
)

EXPECTED_COLUMNS = [
    "section",
    "cohort",
    "metric_name",
    "numerator",
    "denominator",
    "rate_pct",
    "secondary_value",
    "unit_or_note",
    "source_file",
]

MATH_TOLERANCE = 0.02

# PII & secret detection patterns
EMAIL_RE = re.compile(r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}(?![A-Za-z0-9.-])")
PHONE_RE = re.compile(
    r"(?<!\d)(?:\+\d{1,3}[\s.-])?(?:\(\d{2,4}\)[\s.-]?|\d{3}[\s.-])\d{3}[\s.-]\d{4}(?!\d)"
)
IPV4_CANDIDATE_RE = re.compile(r"(?<![0-9.])(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})(?![0-9.])")
ISO_CLAUSE_CONTEXT_RE = re.compile(
    r"(?:clause[_\s]+|iso[\s_-]*\d+[\s_-]*\d*[\s,:-]*|device-color\s+|rule[s]?\s+|pdf/a-?3b\s+|pdf/ua-?1\s+)$",
    re.IGNORECASE,
)
API_TOKEN_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("api_key_sk", re.compile(r"(?<![A-Za-z0-9_])sk_(?:live_|test_|proj_)?[A-Za-z0-9]{12,}\b")),
    ("api_key_re", re.compile(r"(?<![A-Za-z0-9_])re_[A-Za-z0-9]{12,}\b")),
    ("api_key_pk", re.compile(r"(?<![A-Za-z0-9_])pk_(?:live_|test_)[A-Za-z0-9]{12,}\b")),
    ("github_token", re.compile(r"(?<![A-Za-z0-9_])(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b")),
    ("aws_access_key", re.compile(r"(?<![A-Za-z0-9])AKIA[0-9A-Z]{16}(?![A-Za-z0-9])")),
    ("google_api_key", re.compile(r"(?<![A-Za-z0-9])AIza[0-9A-Za-z_-]{35}(?![A-Za-z0-9_-])")),
    ("slack_token", re.compile(r"(?<![A-Za-z0-9])xox[baprs]-[0-9A-Za-z-]{10,}\b")),
    ("jwt_token", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
)
CREDENTIAL_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "credential_assignment",
        re.compile(
            r"\b(?:password|passwd|pwd|client_secret|api_secret|api_key|access_token|refresh_token|private_key)\s*[:=]\s*['\"]?[^\s'\";,]{4,}",
            re.IGNORECASE,
        ),
    ),
    ("bearer_header", re.compile(r"\bAuthorization\s*:\s*Bearer\s+[A-Za-z0-9._~+/=-]{8,}", re.IGNORECASE)),
    ("private_key_block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
)
PRE_REMEDIATION_RE = re.compile(r"pre_remediation", re.IGNORECASE)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_checksums_file(checksum_path: Path) -> list[tuple[str, str]]:
    entries: list[tuple[str, str]] = []
    for line_no, raw_line in enumerate(checksum_path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"^([0-9a-fA-F]{64})\s+\*?(.+)$", line)
        if not m:
            raise ValueError(f"Malformed checksum line {line_no} in {checksum_path}: {raw_line!r}")
        entries.append((m.group(1).lower(), m.group(2).strip()))
    return entries


def verify_checksums(data_dir: Path, expected_files: tuple[str, ...] = EXPECTED_CSV_FILES) -> dict[str, Any]:
    checksum_path = data_dir / "SHA256SUMS.txt"
    result: dict[str, Any] = {
        "passed": False,
        "checksum_file": str(checksum_path),
        "files_checked": 0,
        "results": [],
        "errors": [],
    }
    if not checksum_path.is_file():
        result["errors"].append(f"Missing checksum manifest: {checksum_path}")
        return result

    try:
        entries = parse_checksums_file(checksum_path)
    except ValueError as exc:
        result["errors"].append(str(exc))
        return result

    listed_names = [name for _, name in entries]
    for required in expected_files:
        if required not in listed_names:
            result["errors"].append(f"Expected CSV missing from SHA256SUMS.txt: {required}")

    for expected_hash, filename in entries:
        target = data_dir / filename
        if not target.is_file():
            result["results"].append(
                {
                    "file": filename,
                    "expected_sha256": expected_hash,
                    "actual_sha256": None,
                    "match": False,
                    "error": "file_not_found",
                }
            )
            result["errors"].append(f"Missing file referenced in SHA256SUMS.txt: {filename}")
            continue

        actual_hash = sha256_file(target)
        match = actual_hash == expected_hash
        result["files_checked"] += 1
        result["results"].append(
            {
                "file": filename,
                "size_bytes": target.stat().st_size,
                "expected_sha256": expected_hash,
                "actual_sha256": actual_hash,
                "match": match,
            }
        )
        if not match:
            result["errors"].append(
                f"SHA-256 mismatch for {filename}: expected {expected_hash}, got {actual_hash}"
            )

    result["passed"] = len(result["errors"]) == 0 and result["files_checked"] >= len(expected_files)
    return result


def load_csv_rows(csv_path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = list(reader.fieldnames or [])
        rows = list(reader)
    return fieldnames, rows


def audit_math(data_dir: Path, csv_files: tuple[str, ...] = EXPECTED_CSV_FILES) -> dict[str, Any]:
    total_rows = 0
    rows_ratio_verified = 0
    rows_count_only = 0
    per_file: list[dict[str, Any]] = []
    failures: list[dict[str, Any]] = []

    for filename in csv_files:
        path = data_dir / filename
        if not path.is_file():
            failures.append({"file": filename, "line": 0, "reason": "file_not_found"})
            continue

        fieldnames, rows = load_csv_rows(path)
        file_ratio_verified = 0
        file_count_only = 0
        file_failures = 0

        if fieldnames != EXPECTED_COLUMNS:
            failures.append(
                {
                    "file": filename,
                    "line": 1,
                    "reason": f"unexpected_header: got {fieldnames}, expected {EXPECTED_COLUMNS}",
                }
            )
            file_failures += 1

        for line_no, row in enumerate(rows, start=2):
            total_rows += 1
            num_s = (row.get("numerator") or "").strip()
            den_s = (row.get("denominator") or "").strip()
            rate_s = (row.get("rate_pct") or "").strip()

            if num_s and den_s and rate_s:
                try:
                    num = float(num_s)
                    den = float(den_s)
                    rate = float(rate_s)
                except ValueError as exc:
                    failures.append(
                        {
                            "file": filename,
                            "line": line_no,
                            "cohort": row.get("cohort", ""),
                            "metric_name": row.get("metric_name", ""),
                            "reason": f"non_numeric_value: {exc}",
                        }
                    )
                    file_failures += 1
                    continue

                if den <= 0:
                    failures.append(
                        {
                            "file": filename,
                            "line": line_no,
                            "cohort": row.get("cohort", ""),
                            "metric_name": row.get("metric_name", ""),
                            "reason": f"non_positive_denominator: {den}",
                        }
                    )
                    file_failures += 1
                    continue

                expected_rate = round((num / den) * 100.0, 2)
                diff = round(abs(expected_rate - rate), 6)
                if diff > MATH_TOLERANCE:
                    failures.append(
                        {
                            "file": filename,
                            "line": line_no,
                            "section": row.get("section", ""),
                            "cohort": row.get("cohort", ""),
                            "metric_name": row.get("metric_name", ""),
                            "numerator": num,
                            "denominator": den,
                            "reported_rate_pct": rate,
                            "recomputed_rate_pct": expected_rate,
                            "abs_diff": diff,
                            "tolerance": MATH_TOLERANCE,
                            "reason": "rate_pct_mismatch",
                        }
                    )
                    file_failures += 1
                else:
                    rows_ratio_verified += 1
                    file_ratio_verified += 1
            else:
                # Count-only row (e.g., occurrence traps with blank rate_pct)
                if num_s:
                    try:
                        float(num_s)
                    except ValueError as exc:
                        failures.append(
                            {
                                "file": filename,
                                "line": line_no,
                                "reason": f"non_numeric_numerator_in_count_row: {exc}",
                            }
                        )
                        file_failures += 1
                        continue
                rows_count_only += 1
                file_count_only += 1

        per_file.append(
            {
                "file": filename,
                "data_rows": len(rows),
                "ratio_verified_rows": file_ratio_verified,
                "count_only_rows": file_count_only,
                "failed_rows": file_failures,
            }
        )

    return {
        "passed": len(failures) == 0 and total_rows > 0,
        "tolerance": MATH_TOLERANCE,
        "total_rows": total_rows,
        "passed_rows": total_rows - len(failures),
        "ratio_verified_rows": rows_ratio_verified,
        "count_only_rows": rows_count_only,
        "failure_count": len(failures),
        "per_file": per_file,
        "failures": failures,
    }


def _is_valid_ipv4(text: str) -> bool:
    parts = text.split(".")
    if len(parts) != 4:
        return False
    for part in parts:
        if len(part) > 1 and part.startswith("0"):
            return False
        try:
            val = int(part)
        except ValueError:
            return False
        if not (0 <= val <= 255):
            return False
    return True


def _is_iso_pdf_clause_pattern(
    column: str,
    section: str,
    full_text: str,
    match_start: int,
    match_end: int,
) -> bool:
    """Return True when a 4-part dotted number is an ISO 14289-1 / ISO 19005-3 clause reference."""
    prefix = full_text[max(0, match_start - 32) : match_start]
    suffix = full_text[match_end : match_end + 8]

    # Pattern like clause_7.21.4.1-1 or 6.2.4.3-2
    if re.match(r"^-\d+", suffix):
        return True
    if ISO_CLAUSE_CONTEXT_RE.search(prefix):
        return True
    if "clause" in section.lower() and column == "metric_name":
        return True
    return False


def scan_cell_for_pii(
    filename: str,
    line_no: int,
    section: str,
    column: str,
    value: str,
) -> list[dict[str, Any]]:
    hits: list[dict[str, Any]] = []
    if not value:
        return hits

    for m in EMAIL_RE.finditer(value):
        hits.append(
            {
                "file": filename,
                "line": line_no,
                "column": column,
                "category": "email",
                "match": m.group(0),
            }
        )

    for m in PHONE_RE.finditer(value):
        hits.append(
            {
                "file": filename,
                "line": line_no,
                "column": column,
                "category": "phone_number",
                "match": m.group(0),
            }
        )

    for m in IPV4_CANDIDATE_RE.finditer(value):
        candidate = m.group(1)
        if not _is_valid_ipv4(candidate):
            continue
        if _is_iso_pdf_clause_pattern(column, section, value, m.start(1), m.end(1)):
            continue
        hits.append(
            {
                "file": filename,
                "line": line_no,
                "column": column,
                "category": "ipv4_address",
                "match": candidate,
            }
        )

    sanitized_for_tokens = PRE_REMEDIATION_RE.sub("PRE_REM", value)
    for category, pattern in API_TOKEN_PATTERNS:
        for m in pattern.finditer(sanitized_for_tokens):
            hits.append(
                {
                    "file": filename,
                    "line": line_no,
                    "column": column,
                    "category": category,
                    "match": m.group(0),
                }
            )

    for category, pattern in CREDENTIAL_PATTERNS:
        for m in pattern.finditer(value):
            hits.append(
                {
                    "file": filename,
                    "line": line_no,
                    "column": column,
                    "category": category,
                    "match": m.group(0),
                }
            )

    return hits


def audit_pii(data_dir: Path, csv_files: tuple[str, ...] = EXPECTED_CSV_FILES) -> dict[str, Any]:
    cells_scanned = 0
    rows_scanned = 0
    hits: list[dict[str, Any]] = []

    for filename in csv_files:
        path = data_dir / filename
        if not path.is_file():
            hits.append({"file": filename, "line": 0, "column": "", "category": "file_not_found", "match": filename})
            continue
        _, rows = load_csv_rows(path)
        for line_no, row in enumerate(rows, start=2):
            rows_scanned += 1
            section = row.get("section", "")
            for col, val in row.items():
                cells_scanned += 1
                hits.extend(scan_cell_for_pii(filename, line_no, section, col, val or ""))

    return {
        "passed": len(hits) == 0 and rows_scanned > 0,
        "rows_scanned": rows_scanned,
        "cells_scanned": cells_scanned,
        "hit_count": len(hits),
        "hits": hits,
    }


def _find_row(
    rows: list[dict[str, str]],
    *,
    section: str,
    cohort: str,
    metric_name: str,
) -> dict[str, str]:
    for row in rows:
        if (
            row["section"] == section
            and row["cohort"] == cohort
            and row["metric_name"] == metric_name
        ):
            return row
    raise KeyError(f"Row not found: section={section!r}, cohort={cohort!r}, metric_name={metric_name!r}")


def _row_ratio(row: dict[str, str]) -> dict[str, Any]:
    num = int(row["numerator"])
    den = int(row["denominator"])
    recomputed_pct = round((num / den) * 100.0, 2) if den > 0 else None
    return {
        "numerator": num,
        "denominator": den,
        "rate_pct": recomputed_pct,
        "secondary_value": row.get("secondary_value", ""),
        "unit_or_note": row.get("unit_or_note", ""),
    }


def recompute_metrics(data_dir: Path) -> dict[str, Any]:
    _, rows_01 = load_csv_rows(data_dir / EXPECTED_CSV_FILES[0])
    _, rows_02 = load_csv_rows(data_dir / EXPECTED_CSV_FILES[1])
    _, rows_03 = load_csv_rows(data_dir / EXPECTED_CSV_FILES[2])

    # Study 1: Global Fake-Green Audit (WD-RES-2026-01)
    unique_inv = _row_ratio(
        _find_row(
            rows_01,
            section="corpus_wave_inventory",
            cohort="v3_to_v8_unique_sha256",
            metric_name="untagged_no_struct_tree_rate",
        )
    )
    gross_inv = _row_ratio(
        _find_row(
            rows_01,
            section="corpus_wave_inventory",
            cohort="v3_to_v8_gross_entries",
            metric_name="untagged_no_struct_tree_rate",
        )
    )
    domains_match = re.search(r"unique_domains=(\d+)", unique_inv["unit_or_note"])
    unique_domains = int(domains_match.group(1)) if domains_match else 0

    agg_g1 = _row_ratio(
        _find_row(rows_01, section="wave_benchmark_gates", cohort="all_7_wave_runs_aggregate", metric_name="gate1_verapdf_ua1_pass_rate")
    )
    agg_fg = _row_ratio(
        _find_row(rows_01, section="wave_benchmark_gates", cohort="all_7_wave_runs_aggregate", metric_name="fake_green_gap_verapdf_pass_yet_wcag_contrast_fail")
    )
    agg_g2 = _row_ratio(
        _find_row(rows_01, section="wave_benchmark_gates", cohort="all_7_wave_runs_aggregate", metric_name="gate2_post_contrast_rescue_pass_rate")
    )
    agg_g3 = _row_ratio(
        _find_row(rows_01, section="wave_benchmark_gates", cohort="all_7_wave_runs_aggregate", metric_name="gate3_screen_reader_mcid_pass_rate")
    )
    agg_g4 = _row_ratio(
        _find_row(rows_01, section="wave_benchmark_gates", cohort="all_7_wave_runs_aggregate", metric_name="gate4_ssim_html5_parity_pass_rate")
    )
    agg_4of4 = _row_ratio(
        _find_row(rows_01, section="wave_benchmark_gates", cohort="all_7_wave_runs_aggregate", metric_name="effective_4of4_gate_pass_rate")
    )

    v8_g1 = _row_ratio(
        _find_row(rows_01, section="wave_benchmark_gates", cohort="v8_core", metric_name="gate1_verapdf_ua1_pass_rate")
    )
    v8_fg = _row_ratio(
        _find_row(rows_01, section="wave_benchmark_gates", cohort="v8_core", metric_name="fake_green_gap_verapdf_pass_yet_wcag_contrast_fail")
    )
    v8_4of4 = _row_ratio(
        _find_row(rows_01, section="wave_benchmark_gates", cohort="v8_core", metric_name="effective_4of4_gate_pass_rate")
    )

    v7_giant_g1 = _row_ratio(
        _find_row(rows_01, section="wave_benchmark_gates", cohort="v7_giant", metric_name="gate1_verapdf_ua1_pass_rate")
    )
    v7_giant_4of4 = _row_ratio(
        _find_row(rows_01, section="wave_benchmark_gates", cohort="v7_giant", metric_name="effective_4of4_gate_pass_rate")
    )

    firewall_rows = [r for r in rows_01 if r["section"] == "safety_firewall_and_non_compiled"]
    firewall_total = sum(int(r["numerator"]) for r in firewall_rows)
    firewall_sig = _row_ratio(
        _find_row(
            rows_01,
            section="safety_firewall_and_non_compiled",
            cohort="all_7_wave_runs_aggregate",
            metric_name="FW_DIGITAL_SIGNATURE_LOCK",
        )
    )

    # Sector summary directly from domain_category_breakdown
    sectors: dict[str, dict[str, Any]] = {}
    for r in rows_01:
        if r["section"] != "domain_category_breakdown":
            continue
        sec_entry = sectors.setdefault(r["cohort"], {"cohort": r["cohort"]})
        sec_entry[r["metric_name"]] = _row_ratio(r)

    # Generator family breakdown sorted by Fake-Green rate descending
    generators = sorted(
        [
            {"generator": r["cohort"], **_row_ratio(r)}
            for r in rows_01
            if r["section"] == "generator_family_breakdown"
        ],
        key=lambda x: (-float(x["rate_pct"]), -int(x["denominator"])),
    )

    # Study 2: EU ZUGFeRD & BFSG (WD-RES-2026-02)
    zf_raw_3b = _row_ratio(
        _find_row(rows_02, section="zugferd_dual_conformance_audits", cohort="audit55_pre_fix_baseline_e29", metric_name="raw_input_pdfa3b_compliant_rate")
    )
    zf_pre_3b = _row_ratio(
        _find_row(rows_02, section="zugferd_dual_conformance_audits", cohort="audit55_pre_fix_baseline_e29", metric_name="remediated_pdfa3b_preserved_rate_pre_fix")
    )
    zf_post_core = _row_ratio(
        _find_row(rows_02, section="zugferd_dual_conformance_audits", cohort="audit57_post_fix_e210", metric_name="dual_pdfa3b_and_pdfua1_pass_rate")
    )
    zf_matrix_ua1 = _row_ratio(
        _find_row(rows_02, section="zugferd_dual_conformance_audits", cohort="audit58_13doc_verapdf_matrix", metric_name="remediated_pdfua1_pass_rate_all_13")
    )
    zf_matrix_dual = _row_ratio(
        _find_row(rows_02, section="zugferd_dual_conformance_audits", cohort="audit58_13doc_verapdf_matrix", metric_name="dual_pdfa3b_and_pdfua1_pass_on_valid_raw_3b")
    )
    zf_track2 = _row_ratio(
        _find_row(rows_02, section="zugferd_dual_conformance_audits", cohort="audit67_live_track2_attestation", metric_name="dual_verapdf_cli_ua1_and_3b_checks")
    )
    zf_wild_combined = _row_ratio(
        _find_row(rows_02, section="zugferd_wild_corpus_v8", cohort="zugferd_facturx_combined_v8_core", metric_name="untagged_rate_pre_remediation")
    )
    eu_u06 = _row_ratio(
        _find_row(rows_02, section="eu_bfsg_rgaa_precision_audits", cohort="U06_german_bank_fee_schedule_8p", metric_name="table_structure_clean_zero_empty_th")
    )
    eu_u10 = _row_ratio(
        _find_row(rows_02, section="eu_bfsg_rgaa_precision_audits", cohort="U10_french_rgaa_mobile_tariff_30p", metric_name="wcag_contrast_spans_remediated_to_zero")
    )
    eu_u19 = _row_ratio(
        _find_row(rows_02, section="eu_bfsg_rgaa_precision_audits", cohort="U19_eu_ucits_etf_factsheet_4p", metric_name="standalone_verapdf_1_30_4_pass_rate")
    )

    # Study 3: US HigherEd & ADA Title II (WD-RES-2026-03)
    v8_highered_compiled_rows = [
        r
        for r in rows_03
        if r["section"] == "highered_design_forms_v8_core"
        and r["cohort"].startswith("01_highered_stem_lms:")
        and r["metric_name"] == "effective_4of4_gate_pass_rate"
    ]
    v8_he_num = sum(int(r["numerator"]) for r in v8_highered_compiled_rows)
    v8_he_den = sum(int(r["denominator"]) for r in v8_highered_compiled_rows)
    v8_he_rate = round((v8_he_num / v8_he_den) * 100.0, 2) if v8_he_den > 0 else 0.0

    canva_v7 = _row_ratio(
        _find_row(rows_03, section="highered_design_forms_v7_core", cohort="03_design_canva_figma_indesign:canva_export", metric_name="effective_4of4_gate_pass_rate")
    )
    figma_v7 = _row_ratio(
        _find_row(rows_03, section="highered_design_forms_v7_core", cohort="03_design_canva_figma_indesign:figma_deck", metric_name="effective_4of4_gate_pass_rate")
    )
    ppt_v7 = _row_ratio(
        _find_row(rows_03, section="highered_design_forms_v7_core", cohort="01_us_ada_highered_municipal:ppt_lecture_slides", metric_name="effective_4of4_gate_pass_rate")
    )
    syllabi_v7 = _row_ratio(
        _find_row(rows_03, section="highered_design_forms_v7_core", cohort="01_us_ada_highered_municipal:messy_syllabus", metric_name="effective_4of4_gate_pass_rate")
    )
    syllabi_v8 = _row_ratio(
        _find_row(rows_03, section="highered_design_forms_v8_core", cohort="01_highered_stem_lms:university_syllabus", metric_name="effective_4of4_gate_pass_rate")
    )
    syllabi_combined_num = syllabi_v7["numerator"] + syllabi_v8["numerator"]
    syllabi_combined_den = syllabi_v7["denominator"] + syllabi_v8["denominator"]

    acro_fed = _row_ratio(
        _find_row(rows_03, section="highered_design_forms_v7_core", cohort="04_forms_xfa_erp_tables:us_gov_acroform", metric_name="effective_4of4_gate_pass_rate")
    )
    acro_muni = _row_ratio(
        _find_row(rows_03, section="highered_design_forms_v7_core", cohort="01_us_ada_highered_municipal:muni_form", metric_name="effective_4of4_gate_pass_rate")
    )

    stem_mathml = _row_ratio(
        _find_row(rows_03, section="stem_mathml_lms_html5_audits", cohort="U03_stem_arxiv_24p_mathml", metric_name="native_mathml_role_math_parity")
    )
    stem_cds = _row_ratio(
        _find_row(rows_03, section="stem_mathml_lms_html5_audits", cohort="U01_highered_common_data_set_29p", metric_name="table_headers_clean_zero_empty_th")
    )
    stem_lms = _row_ratio(
        _find_row(rows_03, section="stem_mathml_lms_html5_audits", cohort="U02_lms_clean_html_fragment", metric_name="lms_paste_safe_hygiene_checks")
    )
    stem_cjk = _row_ratio(
        _find_row(rows_03, section="stem_mathml_lms_html5_audits", cohort="audit73_r08_cjk_glyf_retention", metric_name="cjk_character_retention_with_truetype_glyf")
    )
    stem_rtl = _row_ratio(
        _find_row(rows_03, section="stem_mathml_lms_html5_audits", cohort="audit60_rtl_arabic_chrome_cdp", metric_name="rtl_binary_pdf_to_html5_parity")
    )
    stem_acro = _row_ratio(
        _find_row(rows_03, section="stem_mathml_lms_html5_audits", cohort="U28_acroform_judicial_4p", metric_name="acroform_4gate_and_contrast_pass")
    )
    voc_95 = _row_ratio(
        _find_row(rows_03, section="voice_of_customer_benchmarks", cohort="audit58_56_social_scenarios", metric_name="scenarios_scoring_95_plus_e2101")
    )

    return {
        "dataset_row_counts": {
            EXPECTED_CSV_FILES[0]: len(rows_01),
            EXPECTED_CSV_FILES[1]: len(rows_02),
            EXPECTED_CSV_FILES[2]: len(rows_03),
            "total": len(rows_01) + len(rows_02) + len(rows_03),
        },
        "study_01_global_fake_green": {
            "report_id": "WD-RES-2026-01",
            "unique_pdfs": unique_inv["denominator"],
            "unique_pages": int(unique_inv["secondary_value"]),
            "unique_domains": unique_domains,
            "gross_entries": gross_inv["denominator"],
            "gross_pages": int(gross_inv["secondary_value"]),
            "cross_wave_sha256_duplicates_removed": gross_inv["denominator"] - unique_inv["denominator"],
            "untagged_unique": unique_inv,
            "benchmarked_docs": int(agg_g1["secondary_value"]),
            "compiled_docs": agg_g1["denominator"],
            "non_compiled_firewall_total": firewall_total,
            "firewall_digital_signature_lock": firewall_sig,
            "aggregate_7_runs": {
                "gate1_verapdf_ua1": agg_g1,
                "fake_green_gap": agg_fg,
                "gate2_post_contrast_rescue": agg_g2,
                "gate3_screen_reader_mcid": agg_g3,
                "gate4_ssim_html5_parity": agg_g4,
                "effective_4of4_pass": agg_4of4,
            },
            "latest_blind_v8_core": {
                "total_docs": int(v8_g1["secondary_value"]),
                "gate1_verapdf_ua1": v8_g1,
                "fake_green_gap": v8_fg,
                "effective_4of4_pass": v8_4of4,
            },
            "long_form_v7_giant": {
                "total_docs": int(v7_giant_g1["secondary_value"]),
                "gate1_verapdf_ua1": v7_giant_g1,
                "effective_4of4_pass": v7_giant_4of4,
            },
            "sectors": list(sectors.values()),
            "generators": generators,
        },
        "study_02_eu_zugferd_bfsg": {
            "report_id": "WD-RES-2026-02",
            "eu_finance_bfsg_sector": sectors.get("EU_Finance_BFSG_Commercial", {}),
            "raw_input_pdfa3b_compliant": zf_raw_3b,
            "pre_fix_pdfa3b_preserved": zf_pre_3b,
            "post_fix_core_dual_pass": zf_post_core,
            "matrix_13doc_ua1_pass": zf_matrix_ua1,
            "matrix_13doc_dual_valid_raw_3b": zf_matrix_dual,
            "track2_dual_verapdf_rules": zf_track2,
            "wild_zugferd_v8_combined": zf_wild_combined,
            "precision_audits": {
                "U06_german_bank_fee_schedule_8p": eu_u06,
                "U10_french_rgaa_mobile_tariff_30p": eu_u10,
                "U19_eu_ucits_etf_factsheet_4p": eu_u19,
            },
        },
        "study_03_us_highered_ada_title_ii": {
            "report_id": "WD-RES-2026-03",
            "highered_sector": sectors.get("HigherEd_Academic_STEM", {}),
            "v8_core_highered_stem_lms_4of4": {
                "numerator": v8_he_num,
                "denominator": v8_he_den,
                "rate_pct": v8_he_rate,
                "sub_cohorts_compiled": len(v8_highered_compiled_rows),
            },
            "course_syllabi_combined_4of4": {
                "numerator": syllabi_combined_num,
                "denominator": syllabi_combined_den,
                "rate_pct": round((syllabi_combined_num / syllabi_combined_den) * 100.0, 2),
            },
            "us_fed_muni_acroforms_4of4": {
                "numerator": acro_fed["numerator"] + acro_muni["numerator"],
                "denominator": acro_fed["denominator"] + acro_muni["denominator"],
                "rate_pct": round(
                    ((acro_fed["numerator"] + acro_muni["numerator"]) / (acro_fed["denominator"] + acro_muni["denominator"]))
                    * 100.0,
                    2,
                ),
            },
            "canva_exports_v7_4of4": canva_v7,
            "ppt_lecture_slides_v7_4of4": ppt_v7,
            "figma_decks_v7_4of4": figma_v7,
            "precision_audits": {
                "U03_stem_arxiv_24p_mathml": stem_mathml,
                "U01_highered_common_data_set_29p": stem_cds,
                "U02_lms_clean_html_fragment": stem_lms,
                "U28_acroform_judicial_4p": stem_acro,
                "audit60_rtl_arabic_chrome_cdp": stem_rtl,
                "audit73_r08_cjk_glyf_retention": stem_cjk,
                "audit58_56_social_scenarios": voc_95,
            },
        },
    }


def _fmt_ratio(entry: dict[str, Any]) -> str:
    return f"{entry['numerator']:,} / {entry['denominator']:,} ({entry['rate_pct']:.2f}%)"


def render_summary_markdown(metrics: dict[str, Any]) -> str:
    s1 = metrics["study_01_global_fake_green"]
    s2 = metrics["study_02_eu_zugferd_bfsg"]
    s3 = metrics["study_03_us_highered_ada_title_ii"]
    counts = metrics["dataset_row_counts"]

    lines: list[str] = [
        "# Recomputed Empirical Benchmark Summary (2026)",
        "",
        f"_Recomputed directly from raw CSV rows ({counts['total']} total rows across 3 Zero-PII CSVs: "
        f"{counts[EXPECTED_CSV_FILES[0]]} + {counts[EXPECTED_CSV_FILES[1]]} + {counts[EXPECTED_CSV_FILES[2]]})._",
        "",
        "## 1. Global Public PDF Audit (`WD-RES-2026-01` — `01_fake_green_pdf_audit_2026.csv`)",
        "",
        "| Metric | Recomputed Value |",
        "| :--- | :--- |",
        f"| Unique Public PDFs (SHA-256 deduplicated) | {s1['unique_pdfs']:,} ({s1['gross_entries']:,} gross entries; {s1['cross_wave_sha256_duplicates_removed']} cross-wave dupes removed) |",
        f"| Unique Pages / Distinct Public Domains | {s1['unique_pages']:,} pages / {s1['unique_domains']:,} domains |",
        f"| Untagged Rate (Zero `/StructTreeRoot`, unique) | {_fmt_ratio(s1['untagged_unique'])} |",
        f"| Benchmarked / Compiled / Non-Compiled (7 runs) | {s1['benchmarked_docs']:,} / {s1['compiled_docs']:,} / {s1['non_compiled_firewall_total']:,} |",
        f"| Gate 1 — ISO 14289-1 (`veraPDF`) Pass (7-run agg.) | {_fmt_ratio(s1['aggregate_7_runs']['gate1_verapdf_ua1'])} |",
        f"| Fake-Green Gap (Gate 1 Pass yet WCAG 1.4.3 Fail) | {_fmt_ratio(s1['aggregate_7_runs']['fake_green_gap'])} |",
        f"| Gate 2 — Post-Contrast-Rescue Pass (7-run agg.) | {_fmt_ratio(s1['aggregate_7_runs']['gate2_post_contrast_rescue'])} ({int(s1['aggregate_7_runs']['gate2_post_contrast_rescue']['secondary_value']):,} rescued) |",
        f"| Gate 3 — Screen-Reader MCID Coverage (7-run agg.) | {_fmt_ratio(s1['aggregate_7_runs']['gate3_screen_reader_mcid'])} |",
        f"| Gate 4 — SSIM + HTML5 Parity (7-run agg.) | {_fmt_ratio(s1['aggregate_7_runs']['gate4_ssim_html5_parity'])} |",
        f"| Effective 4/4 Gate Pass (7-run aggregate) | {_fmt_ratio(s1['aggregate_7_runs']['effective_4of4_pass'])} |",
        f"| Latest Blind Verification Cohort (`v8_core`, G1 / 4-of-4) | G1 {_fmt_ratio(s1['latest_blind_v8_core']['gate1_verapdf_ua1'])} · 4/4 {_fmt_ratio(s1['latest_blind_v8_core']['effective_4of4_pass'])} |",
        f"| Long-Form Cohort (`v7_giant`, >50p, G1 / 4-of-4) | G1 {_fmt_ratio(s1['long_form_v7_giant']['gate1_verapdf_ua1'])} · 4/4 {_fmt_ratio(s1['long_form_v7_giant']['effective_4of4_pass'])} |",
        f"| Top Safety Firewall Stop (`FW_DIGITAL_SIGNATURE_LOCK`) | {_fmt_ratio(s1['firewall_digital_signature_lock'])} |",
        "",
        "### Public Sector Breakdown (`domain_category_breakdown`)",
        "",
        "| Sector Cohort | Untagged Rate | Fake-Green Gap | Effective 4/4 Pass |",
        "| :--- | :--- | :--- | :--- |",
    ]

    for sec in sorted(
        s1["sectors"],
        key=lambda item: -float(item["untagged_no_struct_tree_rate"]["rate_pct"]),
    ):
        lines.append(
            f"| `{sec['cohort']}` | {_fmt_ratio(sec['untagged_no_struct_tree_rate'])} | "
            f"{_fmt_ratio(sec['fake_green_gap_verapdf_pass_yet_wcag_contrast_fail'])} | "
            f"{_fmt_ratio(sec['effective_4of4_gate_pass_rate'])} |"
        )

    lines.extend(
        [
            "",
            "### PDF Generator Fake-Green Breakdown (`generator_family_breakdown`)",
            "",
            "| Generator Family | Fake-Green Gap (Gate 1 Pass & WCAG 1.4.3 Fail) |",
            "| :--- | :--- |",
        ]
    )
    for gen in s1["generators"]:
        lines.append(f"| {gen['generator']} | {_fmt_ratio(gen)} |")

    lines.extend(
        [
            "",
            "## 2. EU BFSG & ZUGFeRD / Factur-X Dual Conformance (`WD-RES-2026-02` — `02_eu_zugferd_bfsg_einvoice_2026.csv`)",
            "",
            "| Metric | Recomputed Value |",
            "| :--- | :--- |",
            f"| EU Finance / BFSG Sector Untagged Rate | {_fmt_ratio(s2['eu_finance_bfsg_sector']['untagged_no_struct_tree_rate'])} |",
            f"| EU Finance / BFSG Sector Fake-Green Gap | {_fmt_ratio(s2['eu_finance_bfsg_sector']['fake_green_gap_verapdf_pass_yet_wcag_contrast_fail'])} |",
            f"| Public ZUGFeRD / Factur-X Untagged Rate (`v8_core`) | {_fmt_ratio(s2['wild_zugferd_v8_combined'])} |",
            f"| Baseline Pre-Fix PDF/A-3b Preserved (Compliance Cannibalization) | {_fmt_ratio(s2['pre_fix_pdfa3b_preserved'])} |",
            f"| Post-Fix Dual PDF/A-3b + PDF/UA-1 Pass (Core Benchmark) | {_fmt_ratio(s2['post_fix_core_dual_pass'])} |",
            f"| Expanded 13-Doc Matrix — PDF/UA-1 Pass / Dual on Valid Raw 3b | UA-1 {_fmt_ratio(s2['matrix_13doc_ua1_pass'])} · Dual {_fmt_ratio(s2['matrix_13doc_dual_valid_raw_3b'])} |",
            f"| Track 2 Live Dual `veraPDF` Rules (106 UA-1 + 146 PDF/A-3b) | {_fmt_ratio(s2['track2_dual_verapdf_rules'])} ({int(s2['track2_dual_verapdf_rules']['secondary_value']):,} total checks) |",
            f"| German Bank Fee Schedule (`U06`, 8p) Clean Tables | {_fmt_ratio(s2['precision_audits']['U06_german_bank_fee_schedule_8p'])} ({int(s2['precision_audits']['U06_german_bank_fee_schedule_8p']['secondary_value']):,} veraPDF checks) |",
            f"| French RGAA Tariff (`U10`, 30p) Contrast Spans Remediated | {_fmt_ratio(s2['precision_audits']['U10_french_rgaa_mobile_tariff_30p'])} ({int(s2['precision_audits']['U10_french_rgaa_mobile_tariff_30p']['secondary_value']):,} veraPDF checks) |",
            "",
            "## 3. US HigherEd & ADA Title II Readiness (`WD-RES-2026-03` — `03_us_highered_ada_title_ii_2026.csv`)",
            "",
            "| Metric | Recomputed Value |",
            "| :--- | :--- |",
            f"| HigherEd / Academic / STEM Untagged Rate | {_fmt_ratio(s3['highered_sector']['untagged_no_struct_tree_rate'])} |",
            f"| HigherEd / Academic / STEM Fake-Green Gap | {_fmt_ratio(s3['highered_sector']['fake_green_gap_verapdf_pass_yet_wcag_contrast_fail'])} |",
            f"| Blind HigherEd STEM/LMS Cohort (`v8_core`, 24 compiled sub-cohorts) 4/4 Pass | {_fmt_ratio(s3['v8_core_highered_stem_lms_4of4'])} |",
            f"| Course Syllabi Combined (`v7_core` + `v8_core`) 4/4 Pass | {_fmt_ratio(s3['course_syllabi_combined_4of4'])} |",
            f"| US Federal + Municipal AcroForms (`v7_core`) 4/4 Pass | {_fmt_ratio(s3['us_fed_muni_acroforms_4of4'])} |",
            f"| Canva Exports (`v7_core`) 4/4 Pass | {_fmt_ratio(s3['canva_exports_v7_4of4'])} |",
            f"| PowerPoint Lecture Slides / Figma Decks (`v7_core`) 4/4 Pass | PPT {_fmt_ratio(s3['ppt_lecture_slides_v7_4of4'])} · Figma {_fmt_ratio(s3['figma_decks_v7_4of4'])} |",
            f"| Native STEM MathML Parity (`U03`, 24p arXiv) | {_fmt_ratio(s3['precision_audits']['U03_stem_arxiv_24p_mathml'])} |",
            f"| HigherEd Common Data Set Clean `<th>` (`U01`, 29p) | {_fmt_ratio(s3['precision_audits']['U01_highered_common_data_set_29p'])} |",
            f"| Canvas / LMS Clean HTML5 Hygiene (`U02`) | {_fmt_ratio(s3['precision_audits']['U02_lms_clean_html_fragment'])} |",
            f"| CJK TrueType `glyf` Character Retention (`audit73`) | {_fmt_ratio(s3['precision_audits']['audit73_r08_cjk_glyf_retention'])} |",
            f"| RTL Arabic Binary PDF-to-HTML5 Parity (`audit60`) | {_fmt_ratio(s3['precision_audits']['audit60_rtl_arabic_chrome_cdp'])} |",
            f"| Voice-of-Customer Scenarios Scoring 95+ (`audit58`) | {_fmt_ratio(s3['precision_audits']['audit58_56_social_scenarios'])} |",
        ]
    )
    return "\n".join(lines)


class BenchmarkVerifierSelfTest(unittest.TestCase):
    """Built-in positive and negative unit tests for checksum, math, and PII audits."""

    def _make_clean_fixture(self, tmp: Path) -> Path:
        for idx, fname in enumerate(EXPECTED_CSV_FILES):
            csv_path = tmp / fname
            with csv_path.open("w", encoding="utf-8", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(EXPECTED_COLUMNS)
                writer.writerow(
                    [
                        "test_section",
                        "cohort_a",
                        "pre_remediation_rate",
                        "25",
                        "100",
                        "25.0",
                        "100",
                        "failed device-color 6.2.4.3 on 3b; clause_7.21.4.1-1 verified",
                        f"tests/fixture_{idx}.json",
                    ]
                )
                writer.writerow(
                    [
                        "pre_remediation_fake_green_traps",
                        "cohort_b",
                        "trap_count_only",
                        "40",
                        "9",
                        "",
                        "",
                        "count_only_occurrence_row",
                        f"tests/fixture_{idx}.json",
                    ]
                )
        lines = [f"{sha256_file(tmp / fname)}  {fname}" for fname in EXPECTED_CSV_FILES]
        (tmp / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        return tmp

    def test_clean_fixture_passes_all_audits(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = self._make_clean_fixture(Path(td))
            self.assertTrue(verify_checksums(d)["passed"])
            math_res = audit_math(d)
            self.assertTrue(math_res["passed"])
            self.assertEqual(math_res["total_rows"], 6)
            self.assertEqual(math_res["ratio_verified_rows"], 3)
            self.assertEqual(math_res["count_only_rows"], 3)
            pii_res = audit_pii(d)
            self.assertTrue(pii_res["passed"], f"Unexpected PII hits on clean fixture: {pii_res['hits']}")
            self.assertEqual(pii_res["hit_count"], 0)

    def test_negative_corrupted_checksum_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = self._make_clean_fixture(Path(td))
            target = d / EXPECTED_CSV_FILES[0]
            target.write_text(target.read_text(encoding="utf-8") + " ", encoding="utf-8")
            res = verify_checksums(d)
            self.assertFalse(res["passed"])
            self.assertTrue(any("SHA-256 mismatch" in err for err in res["errors"]))

    def test_negative_arithmetic_error_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = self._make_clean_fixture(Path(td))
            target = d / EXPECTED_CSV_FILES[1]
            text = target.read_text(encoding="utf-8").replace(",25,100,25.0,", ",25,100,31.5,")
            target.write_text(text, encoding="utf-8")
            res = audit_math(d)
            self.assertFalse(res["passed"])
            self.assertEqual(res["failure_count"], 1)
            self.assertEqual(res["failures"][0]["reason"], "rate_pct_mismatch")

    def test_negative_synthetic_email_pii_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = self._make_clean_fixture(Path(td))
            target = d / EXPECTED_CSV_FILES[2]
            text = target.read_text(encoding="utf-8").replace("count_only_occurrence_row", "contact alice.smith@example.edu")
            target.write_text(text, encoding="utf-8")
            res = audit_pii(d)
            self.assertFalse(res["passed"])
            self.assertEqual(res["hit_count"], 1)
            self.assertEqual(res["hits"][0]["category"], "email")

    def test_negative_synthetic_ipv4_phone_token_and_credential_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = self._make_clean_fixture(Path(td))
            target = d / EXPECTED_CSV_FILES[0]
            synth_sk = "sk_" + "live_" + "AbCdEfGhIjKlMnOpQrSt1234"
            synth_re = "re_" + "XyZaBcDeFgHiJkLmNoPq5678"
            payload = (
                f"host 192.168.42.17 phone +1-415-555-0199 "
                f"{synth_sk} {synth_re} "
                "password=Sup3rSecretValue"
            )
            text = target.read_text(encoding="utf-8").replace("count_only_occurrence_row", payload)
            target.write_text(text, encoding="utf-8")
            res = audit_pii(d)
            self.assertFalse(res["passed"])
            categories = {h["category"] for h in res["hits"]}
            self.assertIn("ipv4_address", categories)
            self.assertIn("phone_number", categories)
            self.assertIn("api_key_sk", categories)
            self.assertIn("api_key_re", categories)
            self.assertIn("credential_assignment", categories)


def run_self_tests() -> int:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(BenchmarkVerifierSelfTest)
    runner = unittest.TextTestRunner(verbosity=2)
    outcome = runner.run(suite)
    return 0 if outcome.wasSuccessful() else 1


def build_parser() -> argparse.ArgumentParser:
    default_data_dir = Path(__file__).resolve().parent.parent / "data"
    parser = argparse.ArgumentParser(
        description=(
            "Verify SHA-256 checksums, arithmetic consistency, Zero-PII compliance, "
            "and recompute headline metrics for the Public PDF Accessibility Benchmark 2026."
        )
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=default_data_dir,
        help=f"Directory containing the 3 benchmark CSVs and SHA256SUMS.txt (default: {default_data_dir})",
    )
    parser.add_argument("--verify-checksums", action="store_true", help="Verify SHA-256 checksums against SHA256SUMS.txt.")
    parser.add_argument("--audit-math", action="store_true", help="Verify numerator/denominator/rate_pct math across all rows.")
    parser.add_argument("--audit-pii", action="store_true", help="Scan all cells for emails, phones, IPv4s, API keys, and credentials.")
    parser.add_argument("--summary-markdown", action="store_true", help="Print recomputed Markdown summary tables from raw CSV rows.")
    parser.add_argument("--json-out", type=Path, default=None, help="Write machine-readable verification and recomputed metrics JSON to path.")
    parser.add_argument("--self-test", action="store_true", help="Run built-in positive and negative verification self-tests and exit.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.self_test:
        return run_self_tests()

    # If no explicit mode flags are set, default to full verification + summary.
    explicit_actions = any(
        [args.verify_checksums, args.audit_math, args.audit_pii, args.summary_markdown, args.json_out is not None]
    )
    do_checksums = args.verify_checksums or not explicit_actions
    do_math = args.audit_math or not explicit_actions
    do_pii = args.audit_pii or not explicit_actions
    do_summary = args.summary_markdown or not explicit_actions

    # When writing JSON output without individual audit flags, run all three audits for completeness.
    if args.json_out is not None and not any([args.verify_checksums, args.audit_math, args.audit_pii]):
        do_checksums = do_math = do_pii = True

    data_dir = args.data_dir.resolve()
    report: dict[str, Any] = {"data_dir": str(data_dir)}
    exit_code = 0

    if do_checksums:
        chk = verify_checksums(data_dir)
        report["checksums"] = chk
        status = "PASS" if chk["passed"] else "FAIL"
        print(f"[CHECKSUMS] {status}: {chk['files_checked']}/{len(EXPECTED_CSV_FILES)} CSV files verified against SHA256SUMS.txt")
        for err in chk["errors"]:
            print(f"  ERROR: {err}", file=sys.stderr)
        if not chk["passed"]:
            exit_code = 1

    if do_math:
        m = audit_math(data_dir)
        report["math_audit"] = m
        status = "PASS" if m["passed"] else "FAIL"
        print(
            f"[MATH AUDIT] {status}: {m['passed_rows']}/{m['total_rows']} rows passed "
            f"({m['ratio_verified_rows']} ratio-verified <= {m['tolerance']}pp, "
            f"{m['count_only_rows']} count-only rows, {m['failure_count']} failures)"
        )
        for fail in m["failures"]:
            print(f"  ERROR: {fail}", file=sys.stderr)
        if not m["passed"]:
            exit_code = 1

    if do_pii:
        p = audit_pii(data_dir)
        report["pii_audit"] = p
        status = "PASS" if p["passed"] else "FAIL"
        print(
            f"[PII AUDIT] {status}: {p['hit_count']} PII/secret hits across "
            f"{p['rows_scanned']} rows ({p['cells_scanned']} cells scanned)"
        )
        for hit in p["hits"]:
            print(f"  PII HIT: {hit}", file=sys.stderr)
        if not p["passed"]:
            exit_code = 1

    metrics: dict[str, Any] | None = None
    if do_summary or args.json_out is not None:
        metrics = recompute_metrics(data_dir)
        report["recomputed_metrics"] = metrics

    if do_summary and metrics is not None:
        print()
        print(render_summary_markdown(metrics))

    if args.json_out is not None:
        out_path = args.json_out.resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"\n[JSON OUT] Wrote verification and recomputed metrics to {out_path}")

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
