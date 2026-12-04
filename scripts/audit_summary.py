"""
Retrospective Offline Data-Quality Audit Summary

Independently computes all sample counts, denominators, value-correctness
breakdowns, evidence-status vs. value-correctness cross-tabulations,
page-correctness cross-tabulations, abstention vs. technical-failure
counts, N=31 disclosed-only sensitivity metrics, and manually annotated
semantic error distributions directly from frozen benchmark artifacts.

NOTE: This module performs a retrospective diagnostic analysis of preserved
benchmark results. It does not execute LLM inference, modify frozen gold
annotations, or overwrite any historical result files.
"""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys
from typing import Any, Dict, List, Optional, Tuple

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.evaluation import wilson_score_ci

DEFAULT_RECOVERED_PATH = PROJECT_ROOT / "results" / "evaluation_results_recovered.json"
DEFAULT_INITIAL_PATH = PROJECT_ROOT / "results" / "evaluation_results.json"
DEFAULT_UNADJUSTED_PATH = PROJECT_ROOT / "results" / "evaluation_results_original_run.json"
DEFAULT_GOLD_PATH = PROJECT_ROOT / "data" / "annotations" / "gold_annotations.json"
DEFAULT_DIAGNOSTICS_PATH = PROJECT_ROOT / "data" / "diagnostics" / "error_diagnostics.json"

EXCLUDED_N31_OBS_ID = "alleima_2025_renewable_electricity_share"


def load_json(path: Path) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def is_technical_failure(record: Dict[str, Any]) -> bool:
    return ("failure_reason" in record) or (record.get("disclosure_status") == "extraction_error")


def is_extracted(record: Dict[str, Any]) -> bool:
    return (not is_technical_failure(record)) and (record.get("pred_raw_value") is not None)


def is_abstention(record: Dict[str, Any]) -> bool:
    return (not is_technical_failure(record)) and (record.get("pred_raw_value") is None)


def compute_configuration_audit(
    records: List[Dict[str, Any]],
    summary_metrics: Optional[Dict[str, Any]] = None,
    gold_by_id: Optional[Dict[str, Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Compute exact counts, cross-tabulations, and N=31 sensitivity for one configuration."""
    total_n = len(records)
    extracted_recs = [r for r in records if is_extracted(r)]
    abstained_recs = [r for r in records if is_abstention(r)]
    tech_fail_recs = [r for r in records if is_technical_failure(r)]

    value_correct_recs = [r for r in records if r.get("value_correct") is True]
    value_incorrect_recs = [r for r in records if r.get("value_correct") is not True]

    # Numeric-only KPI subset (excludes categorical sbti_target_status and year net_zero_target_year)
    numeric_recs = [
        r for r in records
        if "sbti" not in r.get("kpi_name", "").lower() and "year" not in r.get("kpi_name", "").lower()
    ]
    numeric_correct = sum(1 for r in numeric_recs if r.get("value_correct") is True)

    # Evidence-status breakdown across ALL records and among EXTRACTED (non-null) records
    evidence_all: Dict[str, Dict[str, int]] = {}
    evidence_extracted: Dict[str, Dict[str, int]] = {}
    for status in ("supported", "ambiguous", "not_found"):
        all_subset = [r for r in records if r.get("evidence_status") == status]
        ext_subset = [r for r in extracted_recs if r.get("evidence_status") == status]
        evidence_all[status] = {
            "total": len(all_subset),
            "value_correct": sum(1 for r in all_subset if r.get("value_correct") is True),
            "value_incorrect": sum(1 for r in all_subset if r.get("value_correct") is not True),
        }
        evidence_extracted[status] = {
            "total": len(ext_subset),
            "value_correct": sum(1 for r in ext_subset if r.get("value_correct") is True),
            "value_incorrect": sum(1 for r in ext_subset if r.get("value_correct") is not True),
        }

    # Combined supported-or-ambiguous (among extracted predictions and across all records)
    supp_or_amb_ext = [
        r for r in extracted_recs if r.get("evidence_status") in ("supported", "ambiguous")
    ]
    supp_or_amb_ext_correct = sum(1 for r in supp_or_amb_ext if r.get("value_correct") is True)
    supp_or_amb_ext_wrong = sum(1 for r in supp_or_amb_ext if r.get("value_correct") is not True)

    # Page-correct vs value-correct (all records and extracted non-null records)
    page_correct_all = [r for r in records if r.get("page_correct") is True]
    page_correct_ext = [r for r in extracted_recs if r.get("page_correct") is True]
    page_correct_abst = [r for r in abstained_recs if r.get("page_correct") is True]

    # N=31 disclosed-only sensitivity (excluding Alleima unprinted derived renewable share)
    n31_recs = [r for r in records if r.get("observation_id") != EXCLUDED_N31_OBS_ID]
    n31_correct = sum(1 for r in n31_recs if r.get("value_correct") is True)
    n31_extracted = sum(1 for r in n31_recs if is_extracted(r))
    n31_len = len(n31_recs)

    # Observed vs summary parity check
    val_acc = len(value_correct_recs) / total_n if total_n else 0.0
    n31_acc = n31_correct / n31_len if n31_len else 0.0
    ext_count = len(extracted_recs)
    unsupp_ext_count = evidence_extracted["not_found"]["total"]
    unsupp_rate = unsupp_ext_count / ext_count if ext_count else 0.0

    return {
        "total_observations": total_n,
        "extracted_count": ext_count,
        "abstention_count": len(abstained_recs),
        "technical_failure_count": len(tech_fail_recs),
        "value_correct_count": len(value_correct_recs),
        "value_incorrect_total_count": len(value_incorrect_recs),
        "extracted_value_incorrect_count": sum(1 for r in extracted_recs if r.get("value_correct") is not True),
        "value_accuracy": round(val_acc, 4),
        "value_accuracy_ci_95": list(wilson_score_ci(len(value_correct_recs), total_n)),
        "numeric_kpi_subset": {
            "total": len(numeric_recs),
            "correct": numeric_correct,
            "accuracy": round(numeric_correct / len(numeric_recs), 4) if numeric_recs else 0.0,
        },
        "coverage": round(ext_count / total_n, 4) if total_n else 0.0,
        "page_correct_all": {
            "total": len(page_correct_all),
            "value_correct": sum(1 for r in page_correct_all if r.get("value_correct") is True),
            "value_incorrect_extracted": sum(1 for r in page_correct_ext if r.get("value_correct") is not True),
            "abstained_on_correct_page": len(page_correct_abst),
        },
        "page_correct_extracted": {
            "total": len(page_correct_ext),
            "value_correct": sum(1 for r in page_correct_ext if r.get("value_correct") is True),
            "value_incorrect": sum(1 for r in page_correct_ext if r.get("value_correct") is not True),
        },
        "evidence_all": evidence_all,
        "evidence_extracted": evidence_extracted,
        "supported_or_ambiguous_extracted": {
            "total": len(supp_or_amb_ext),
            "value_correct": supp_or_amb_ext_correct,
            "value_incorrect": supp_or_amb_ext_wrong,
            "incorrect_rate": round(supp_or_amb_ext_wrong / len(supp_or_amb_ext), 4) if supp_or_amb_ext else 0.0,
        },
        "unsupported_extracted_rate": round(unsupp_rate, 4),
        "unsupported_extracted_ci_95": list(wilson_score_ci(unsupp_ext_count, ext_count if ext_count else 1)),
        "n31_disclosed_only": {
            "excluded_observation_id": EXCLUDED_N31_OBS_ID,
            "total": n31_len,
            "extracted_count": n31_extracted,
            "value_correct": n31_correct,
            "value_accuracy": round(n31_acc, 4),
            "value_accuracy_ci_95": list(wilson_score_ci(n31_correct, n31_len)),
        },
        "reported_cost_usd": summary_metrics.get("total_cost_usd") if summary_metrics else None,
        "reported_cost_per_correct_usd": summary_metrics.get("cost_per_correct_kpi_usd") if summary_metrics else None,
        "reported_avg_latency_ms": summary_metrics.get("avg_latency_per_kpi_ms") if summary_metrics else None,
    }


def compute_diagnostic_breakdown(
    run_data: Dict[str, Any],
    diagnostics_data: Dict[str, Any],
    run_label: str,
) -> Dict[str, Any]:
    """
    Join frozen non-correct records with separately documented manual semantic
    diagnostic annotations. Fails loudly if any non-correct record lacks a
    documented diagnostic annotation.
    """
    diag_map = {
        (d["configuration"], d["observation_id"]): d
        for d in diagnostics_data.get("diagnostics", [])
    }

    per_method: Dict[str, Any] = {}
    pooled_categories: Counter = Counter()
    missing_annotations: List[Tuple[str, str]] = []

    for method, recs in run_data["detailed_records"].items():
        cat_counts: Counter = Counter()
        outcome_counts: Counter = Counter()
        items: List[Dict[str, Any]] = []
        for r in recs:
            if r.get("value_correct") is True:
                continue
            key = (method, r["observation_id"])
            diag = diag_map.get(key)
            if diag is None:
                missing_annotations.append(key)
                continue
            cat = diag["diagnostic_category"]
            cat_counts[cat] += 1
            pooled_categories[cat] += 1
            if is_technical_failure(r):
                outcome_counts["technical_failure"] += 1
            elif is_abstention(r):
                outcome_counts["abstention"] += 1
            else:
                outcome_counts["incorrect_extraction"] += 1
            items.append({
                "observation_id": r["observation_id"],
                "pred_raw_value": r.get("pred_raw_value"),
                "gold_raw_value": r.get("gold_raw_value"),
                "evidence_status": r.get("evidence_status"),
                "page_correct": r.get("page_correct"),
                "diagnostic_category": cat,
                "actual_source_meaning": diag.get("actual_source_meaning"),
                "evidence_reference": diag.get("evidence_reference"),
            })

        per_method[method] = {
            "total_non_correct": sum(cat_counts.values()),
            "outcome_counts": dict(outcome_counts),
            "diagnostic_category_counts": dict(cat_counts),
            "items": items,
        }

    if missing_annotations:
        raise ValueError(
            f"Missing manual diagnostic annotations in {run_label} for: {missing_annotations}"
        )

    return {
        "run_label": run_label,
        "diagnostic_source": "manual_semantic_annotations (data/diagnostics/error_diagnostics.json)",
        "per_configuration": per_method,
        "pooled_descriptive_category_counts": dict(pooled_categories),
    }


def compute_run_audit(
    run_path: Path,
    gold_by_id: Dict[str, Dict[str, Any]],
    diagnostics_data: Dict[str, Any],
    run_label: str,
) -> Dict[str, Any]:
    """Compute complete audit statistics for a single preserved result artifact."""
    data = load_json(run_path)
    configs: Dict[str, Any] = {}
    pooled = Counter()

    for method, recs in data["detailed_records"].items():
        summary = data.get("methods_summary", {}).get(method)
        cfg_audit = compute_configuration_audit(recs, summary_metrics=summary, gold_by_id=gold_by_id)
        configs[method] = cfg_audit

        pooled["total_predictions"] += cfg_audit["total_observations"]
        pooled["extracted_count"] += cfg_audit["extracted_count"]
        pooled["abstention_count"] += cfg_audit["abstention_count"]
        pooled["technical_failure_count"] += cfg_audit["technical_failure_count"]
        pooled["value_correct_count"] += cfg_audit["value_correct_count"]
        pooled["supported_only_extracted_total"] += cfg_audit["evidence_extracted"]["supported"]["total"]
        pooled["supported_only_extracted_correct"] += cfg_audit["evidence_extracted"]["supported"]["value_correct"]
        pooled["supported_only_extracted_wrong"] += cfg_audit["evidence_extracted"]["supported"]["value_incorrect"]
        pooled["ambiguous_only_extracted_total"] += cfg_audit["evidence_extracted"]["ambiguous"]["total"]
        pooled["ambiguous_only_extracted_correct"] += cfg_audit["evidence_extracted"]["ambiguous"]["value_correct"]
        pooled["ambiguous_only_extracted_wrong"] += cfg_audit["evidence_extracted"]["ambiguous"]["value_incorrect"]
        pooled["supported_or_ambiguous_extracted_total"] += cfg_audit["supported_or_ambiguous_extracted"]["total"]
        pooled["supported_or_ambiguous_extracted_correct"] += cfg_audit["supported_or_ambiguous_extracted"]["value_correct"]
        pooled["supported_or_ambiguous_extracted_wrong"] += cfg_audit["supported_or_ambiguous_extracted"]["value_incorrect"]
        pooled["unsupported_extracted_total"] += cfg_audit["evidence_extracted"]["not_found"]["total"]
        pooled["unsupported_extracted_correct"] += cfg_audit["evidence_extracted"]["not_found"]["value_correct"]
        pooled["unsupported_extracted_wrong"] += cfg_audit["evidence_extracted"]["not_found"]["value_incorrect"]
        pooled["page_correct_extracted_total"] += cfg_audit["page_correct_extracted"]["total"]
        pooled["page_correct_extracted_wrong"] += cfg_audit["page_correct_extracted"]["value_incorrect"]

    s_tot = pooled["supported_only_extracted_total"]
    s_wrong = pooled["supported_only_extracted_wrong"]
    a_tot = pooled["ambiguous_only_extracted_total"]
    a_wrong = pooled["ambiguous_only_extracted_wrong"]
    sa_tot = pooled["supported_or_ambiguous_extracted_total"]
    sa_wrong = pooled["supported_or_ambiguous_extracted_wrong"]
    p_tot = pooled["page_correct_extracted_total"]
    p_wrong = pooled["page_correct_extracted_wrong"]

    pooled_summary = {
        **dict(pooled),
        "supported_only_incorrect_rate": round(s_wrong / s_tot, 4) if s_tot else 0.0,
        "ambiguous_only_incorrect_rate": round(a_wrong / a_tot, 4) if a_tot else 0.0,
        "supported_or_ambiguous_incorrect_rate": round(sa_wrong / sa_tot, 4) if sa_tot else 0.0,
        "page_correct_extracted_incorrect_rate": round(p_wrong / p_tot, 4) if p_tot else 0.0,
        "statistical_independence_note": (
            "Pooled totals aggregate 5 configurations evaluated on the same 32 observations. "
            "They are descriptive summaries only and must NOT be treated as 160 independent statistical observations."
        ),
    }

    error_breakdown = compute_diagnostic_breakdown(data, diagnostics_data, run_label=run_label)

    # Observed vs bootstrap delta check
    boot = data.get("paired_bootstrap_comparisons", {})
    observed_delta_c_vs_b = None
    if (
        "Method_C_RAG_openai_gpt-oss-120b" in configs
        and "Method_B_Direct_openai_gpt-oss-120b" in configs
    ):
        acc_c = configs["Method_C_RAG_openai_gpt-oss-120b"]["value_accuracy"]
        acc_b = configs["Method_B_Direct_openai_gpt-oss-120b"]["value_accuracy"]
        observed_delta_c_vs_b = round(acc_c - acc_b, 4)

    return {
        "run_label": run_label,
        "source_file": str(run_path.relative_to(PROJECT_ROOT)).replace("\\", "/"),
        "benchmark_metadata": data.get("benchmark_metadata", {}),
        "configurations": configs,
        "pooled_descriptive_summary": pooled_summary,
        "paired_bootstrap_comparisons": boot,
        "observed_delta_rag120b_minus_direct120b": observed_delta_c_vs_b,
        "error_diagnostics": error_breakdown,
    }


def generate_full_audit(
    recovered_path: Path = DEFAULT_RECOVERED_PATH,
    initial_path: Path = DEFAULT_INITIAL_PATH,
    unadjusted_path: Path = DEFAULT_UNADJUSTED_PATH,
    gold_path: Path = DEFAULT_GOLD_PATH,
    diagnostics_path: Path = DEFAULT_DIAGNOSTICS_PATH,
) -> Dict[str, Any]:
    """Build complete retrospective audit structure across preserved benchmark runs."""
    gold_list = load_json(gold_path)["annotations"]
    gold_by_id = {g["observation_id"]: g for g in gold_list}
    diagnostics_data = load_json(diagnostics_path)

    initial_audit = compute_run_audit(initial_path, gold_by_id, diagnostics_data, "initial_adjusted_run")
    recovered_audit = compute_run_audit(recovered_path, gold_by_id, diagnostics_data, "recovered_adjusted_run")
    unadjusted_audit = compute_run_audit(unadjusted_path, gold_by_id, diagnostics_data, "original_unadjusted_run")

    # Compute exact initial -> recovered deltas per configuration
    recovery_transitions = {}
    for method, rec_cfg in recovered_audit["configurations"].items():
        init_cfg = initial_audit["configurations"][method]
        recovery_transitions[method] = {
            "initial_tech_failures": init_cfg["technical_failure_count"],
            "recovered_tech_failures": rec_cfg["technical_failure_count"],
            "calls_recovered": init_cfg["technical_failure_count"] - rec_cfg["technical_failure_count"],
            "initial_value_correct": init_cfg["value_correct_count"],
            "recovered_value_correct": rec_cfg["value_correct_count"],
            "accuracy_gain_items": rec_cfg["value_correct_count"] - init_cfg["value_correct_count"],
        }

    return {
        "audit_scope": "Retrospective diagnostic audit of preserved Sustainability KPI Benchmark outputs",
        "gold_observations_count": len(gold_list),
        "runs": {
            "original_unadjusted": unadjusted_audit,
            "initial_adjusted": initial_audit,
            "recovered_adjusted": recovered_audit,
        },
        "recovery_transitions": recovery_transitions,
    }


def format_human_report(audit: Dict[str, Any]) -> str:
    lines: List[str] = []
    lines.append("=" * 88)
    lines.append("RETROSPECTIVE OFFLINE DATA-QUALITY AUDIT SUMMARY")
    lines.append("(Computed dynamically from preserved benchmark JSONs and manual diagnostic annotations)")
    lines.append("=" * 88)

    for run_key, title in [
        ("initial_adjusted", "INITIAL RUN (evaluation_results.json)"),
        ("recovered_adjusted", "RECOVERED RUN (evaluation_results_recovered.json)"),
    ]:
        run = audit["runs"][run_key]
        lines.append(f"\n--- {title} ---")
        for m, c in run["configurations"].items():
            n = c["total_observations"]
            ext = c["extracted_count"]
            sa = c["supported_or_ambiguous_extracted"]
            pce = c["page_correct_extracted"]
            n31 = c["n31_disclosed_only"]
            ev = c["evidence_extracted"]
            lines.append(
                f"  {m}:\n"
                f"    Value Correct: {c['value_correct_count']}/{n} ({c['value_accuracy']*100:.2f}%, "
                f"95% Wilson CI [{c['value_accuracy_ci_95'][0]*100:.1f}%, {c['value_accuracy_ci_95'][1]*100:.1f}%]) | "
                f"N=31: {n31['value_correct']}/{n31['total']} ({n31['value_accuracy']*100:.2f}%)\n"
                f"    Extracted: {ext}/{n} | Abstentions: {c['abstention_count']}/{n} | Tech Failures: {c['technical_failure_count']}/{n}\n"
                f"    Extracted Evidence Status: supported={ev['supported']['total']} (wrong={ev['supported']['value_incorrect']}), "
                f"ambiguous={ev['ambiguous']['total']} (wrong={ev['ambiguous']['value_incorrect']}), "
                f"not_found={ev['not_found']['total']} (correct={ev['not_found']['value_correct']})\n"
                f"    Combined Supported/Ambiguous Wrong: {sa['value_incorrect']}/{sa['total']} ({sa['incorrect_rate']*100:.1f}%) | "
                f"Page-Correct Extracted Wrong: {pce['value_incorrect']}/{pce['total']}"
            )
        p = run["pooled_descriptive_summary"]
        lines.append(
            f"  [Pooled Descriptive Summary across 5 configs (non-independent)]: "
            f"Extracted={p['extracted_count']}/{p['total_predictions']}, "
            f"Supported-only Wrong={p['supported_only_extracted_wrong']}/{p['supported_only_extracted_total']} "
            f"({p['supported_only_incorrect_rate']*100:.1f}%), "
            f"Ambiguous-only Wrong={p['ambiguous_only_extracted_wrong']}/{p['ambiguous_only_extracted_total']} "
            f"({p['ambiguous_only_incorrect_rate']*100:.1f}%), "
            f"Combined Supp/Ambig Wrong={p['supported_or_ambiguous_extracted_wrong']}/{p['supported_or_ambiguous_extracted_total']} "
            f"({p['supported_or_ambiguous_incorrect_rate']*100:.1f}%), "
            f"Unsupported-but-Correct={p['unsupported_extracted_correct']}/{p['unsupported_extracted_total']}"
        )

    rec_boot = audit["runs"]["recovered_adjusted"]["paired_bootstrap_comparisons"].get(
        "Method_C_RAG_120B_vs_Method_B_Direct_120B", {}
    )
    obs_delta = audit["runs"]["recovered_adjusted"]["observed_delta_rag120b_minus_direct120b"]
    lines.append(
        f"\nRecovered RAG-120B vs Direct-120B: observed delta = {obs_delta*100:+.2f} pp, "
        f"bootstrap mean delta = {rec_boot.get('delta_mean', 0.0)*100:+.2f} pp, "
        f"95% CI = [{rec_boot.get('ci_95', [0,0])[0]*100:+.2f}%, {rec_boot.get('ci_95', [0,0])[1]*100:+.2f}%]"
    )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Retrospective offline audit summary for frozen benchmark results.")
    parser.add_argument("--json", action="store_true", help="Print full structured JSON output to stdout.")
    args = parser.parse_args()

    audit = generate_full_audit()
    if args.json:
        print(json.dumps(audit, indent=2, ensure_ascii=False))
    else:
        print(format_human_report(audit))


if __name__ == "__main__":
    main()
