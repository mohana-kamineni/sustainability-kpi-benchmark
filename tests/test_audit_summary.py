"""
Automated tests for the retrospective offline data-quality audit computations.
Verifies dynamic calculations from frozen benchmark results and diagnostic
annotations without modifying protected files or executing LLM inference.
"""

from pathlib import Path
from scripts.audit_summary import (
    DEFAULT_DIAGNOSTICS_PATH,
    DEFAULT_INITIAL_PATH,
    DEFAULT_RECOVERED_PATH,
    generate_full_audit,
    load_json,
)


def test_audit_summary_runs_and_covers_all_errors():
    """All non-correct observations in both initial and recovered runs have documented diagnostics."""
    audit = generate_full_audit()
    assert audit["gold_observations_count"] == 32

    for run_key in ("initial_adjusted", "recovered_adjusted"):
        run = audit["runs"][run_key]
        assert len(run["configurations"]) == 5
        diag_per_cfg = run["error_diagnostics"]["per_configuration"]
        for method, cfg in run["configurations"].items():
            expected_bad = cfg["total_observations"] - cfg["value_correct_count"]
            assert diag_per_cfg[method]["total_non_correct"] == expected_bad
            assert cfg["extracted_count"] + cfg["abstention_count"] + cfg["technical_failure_count"] == 32


def test_recovered_evidence_vs_value_correctness_counts():
    """Verify exact evidence-status vs. value-correctness cross-tabulations on recovered run."""
    audit = generate_full_audit()
    rec = audit["runs"]["recovered_adjusted"]
    cfgs = rec["configurations"]

    # RAG 120B recovered: 26/32 value correct, 28 extracted, 3 abstentions, 1 tech fail, 0 unsupported
    rag120 = cfgs["Method_C_RAG_openai_gpt-oss-120b"]
    assert rag120["value_correct_count"] == 26
    assert rag120["extracted_count"] == 28
    assert rag120["abstention_count"] == 3
    assert rag120["technical_failure_count"] == 1
    assert rag120["evidence_extracted"]["not_found"]["total"] == 0
    assert rag120["supported_or_ambiguous_extracted"]["total"] == 28
    assert rag120["supported_or_ambiguous_extracted"]["value_incorrect"] == 2

    # Direct 120B: 26/32 value correct, 31 extracted, 1 abstention, 0 tech fail
    dir120 = cfgs["Method_B_Direct_openai_gpt-oss-120b"]
    assert dir120["value_correct_count"] == 26
    assert dir120["extracted_count"] == 31
    assert dir120["abstention_count"] == 1
    assert dir120["supported_or_ambiguous_extracted"]["total"] == 29
    assert dir120["supported_or_ambiguous_extracted"]["value_incorrect"] == 5
    assert dir120["evidence_extracted"]["not_found"]["total"] == 2
    assert dir120["evidence_extracted"]["not_found"]["value_correct"] == 2

    # Pooled descriptive counts across the 5 recovered configurations
    pooled = rec["pooled_descriptive_summary"]
    assert pooled["total_predictions"] == 160
    assert pooled["extracted_count"] == 135
    assert pooled["supported_only_extracted_total"] == 115
    assert pooled["supported_only_extracted_wrong"] == 17
    assert pooled["ambiguous_only_extracted_total"] == 15
    assert pooled["ambiguous_only_extracted_wrong"] == 11
    assert pooled["supported_or_ambiguous_extracted_total"] == 130
    assert pooled["supported_or_ambiguous_extracted_wrong"] == 28
    assert pooled["unsupported_extracted_total"] == 5
    assert pooled["unsupported_extracted_correct"] == 4


def test_abstention_vs_technical_failure_and_recovery_delta():
    """Verify separation of abstentions from API failures and exact 9-call recovery."""
    audit = generate_full_audit()
    trans = audit["recovery_transitions"]
    assert trans["Method_C_RAG_openai_gpt-oss-20b"]["calls_recovered"] == 5
    assert trans["Method_C_RAG_openai_gpt-oss-20b"]["recovered_tech_failures"] == 5
    assert trans["Method_C_RAG_openai_gpt-oss-120b"]["calls_recovered"] == 4
    assert trans["Method_C_RAG_openai_gpt-oss-120b"]["recovered_tech_failures"] == 1
    assert sum(v["calls_recovered"] for v in trans.values()) == 9


def test_n31_sensitivity_and_bootstrap_delta_distinction():
    """Verify N=31 disclosed-only metrics and distinction between observed and bootstrap delta."""
    audit = generate_full_audit()
    rec = audit["runs"]["recovered_adjusted"]
    assert rec["configurations"]["Method_B_Direct_openai_gpt-oss-120b"]["n31_disclosed_only"]["value_correct"] == 26
    assert rec["configurations"]["Method_C_RAG_openai_gpt-oss-120b"]["n31_disclosed_only"]["value_correct"] == 26
    assert rec["observed_delta_rag120b_minus_direct120b"] == 0.0
    boot_mean = rec["paired_bootstrap_comparisons"]["Method_C_RAG_120B_vs_Method_B_Direct_120B"]["delta_mean"]
    assert boot_mean != 0.0  # Resampling seed 42 yields -0.0027 vs observed 0.0


def test_diagnostic_annotations_schema_and_evidence_refs():
    """Every manual diagnostic annotation must carry a non-empty PDF/log evidence reference."""
    diag = load_json(DEFAULT_DIAGNOSTICS_PATH)
    init_data = load_json(DEFAULT_INITIAL_PATH)
    rec_data = load_json(DEFAULT_RECOVERED_PATH)
    assert len(diag["diagnostics"]) == 63
    for entry in diag["diagnostics"]:
        assert entry["diagnostic_category"] in diag["metadata"]["categories"]
        assert isinstance(entry["evidence_reference"], str) and len(entry["evidence_reference"]) > 10
    assert len(init_data["detailed_records"]) == len(rec_data["detailed_records"]) == 5
