# Evaluation Report: Sustainability KPI Extraction Benchmark

**Project Title:** *Benchmarking LLM-Based Sustainability KPI Extraction from Industrial Reports*<br>
**Author:** Mohana Kamineni<br>
**Evaluation Date:** 25 October 2026 (Updated with Self-Audit, Recovered Runs, and Retrospective Audit Reconciliation)<br>
**Status:** Benchmark Pipeline, Self-Audit, and Retrospective Data-Quality Audit Completed

---

## 1. Repository Inspected

- **Actual Inspected Repository:** `llm-routing-study` (Sibling repository)
- **Inspected Files and Infrastructure:**
  - `scripts/run_phase2_candidate_inference.py`: Groq API execution harness, exponential backoff, retry-after header parsing, TPD (tokens-per-day) rate-limit detection, published accounting cost calculation.
  - `scripts/run_phase4_statistical_analysis.py`: Wilson score confidence interval calculation (`wilson_score_ci`), non-parametric bootstrap resampling (1,000 replicates), token cost formulas, McNemar exact tests.
  - `scripts/test_phase4_regression.py`: Standalone regression test harness verifying SHA-256 integrity, observation counts, denominator balance, and determinism.
  - `scratch/generate_public_manifest.py` & `data/public_benchmark_manifest.json`: SHA-256-hashed frozen benchmark pattern.
- **Verification Execution:** Executed `python scripts/test_phase4_regression.py` on the existing codebase; all 7 regression tests passed cleanly with zero errors.

---

## 2. Reuse Assessment

| Component | Source File / Function in `llm-routing-study` | Existing Contract | Changes Made for Sustainability Benchmark | Status |
| :--- | :--- | :--- | :--- | :--- |
| **1. Groq Inference Runner** | `scripts/run_phase2_candidate_inference.py` (`get_groq_client`, `call_groq_with_retry`) | Expects user prompt text, temperature=0.0, max_tokens=4096; returns status, tokens, latency, cost. | Modularized into `src/inference.py`; added JSON schema output enforcement (`response_format={"type": "json_object"}`); implemented offline `MockInferenceRunner` for deterministic CI unit testing without paid API costs. | Reused & Extended |
| **2. Model Cost Calculation** | `scripts/run_phase4_statistical_analysis.py` (`compute_token_cost`, `RATES`) | Rates: 20B ($0.075 / $0.300 per 1M tokens), 120B ($0.150 / $0.600 per 1M tokens). | Integrated exact token rate card into `src/inference.py`; added cost-per-correctly-extracted-KPI metric. | Reused & Extended |
| **3. Paired Bootstrap & Wilson CI** | `scripts/run_phase4_statistical_analysis.py` (`wilson_score_ci`, `run_bootstrap_analysis`) | Wilson score interval formula for binomial proportions; bootstrap percentile intervals for paired differences. | Adopted `wilson_score_ci` in `src/evaluation.py` for accuracy, coverage, and unsupported-value rates; adapted paired bootstrap (1,000 iterations, seed 42) to calculate paired delta accuracy across identical company-KPI observations. | Reused & Extended |
| **4. Hashing & Manifest Pattern** | `scripts/test_phase4_regression.py` (`compute_sha256`) & `generate_public_manifest.py` | SHA-256 byte stream hashing; manifest with artifact inventory and SHA-256 table. | Implemented `src/manifest.py` creating `data/benchmark_manifest.json` freezing all gold annotations, source metadata, and configs prior to evaluation. | Reused & Extended |
| **5. Regression-Test Setup** | `scripts/test_phase4_regression.py` (`run_tests`) | Assertions checking input hashes, exact denominators, metric values, and exit code 0. | Built `tests/test_regression.py` and `tests/test_audit_invariants.py` with 31 unit and invariant tests passing cleanly in `pytest`. | Reused & Extended |

---

## 3. Implementation Status

- [x] **Repository Inspection & Reuse Assessment:** Complete. Confirmed live Groq access for candidate models `openai/gpt-oss-20b` and `openai/gpt-oss-120b`.
- [x] **Official Report Corpus:** 4 reports retrieved from official investor relations portals (Sandvik 180 pages, Epiroc 241 pages, Alleima 144 pages, Boliden 196 pages = 761 total pages).
- [x] **Gold-Standard Annotations:** Complete (32 observations across 8 KPIs, verified against original PDF pages with exact quotes, page indexes, boundaries, and normalisation rules).
- [x] **PDF Parser (`src/pdf_parser.py`):** Complete (PyMuPDF-based text and folio extraction, preserving page-level provenance).
- [x] **Normalisation Engine (`src/normalisation.py`):** Complete (handles comma/space formatting, unit conversions for emissions and energy, tolerance matching).
- [x] **Lexical Evidence Checker (`src/evidence_check.py`):** Complete (verifies candidate value strings on cited PDF pages with windowed and folio-aware checking, retaining explicit lexical-only scope).
- [x] **Lexical Page Retriever (`src/retrieval.py`):** Complete (BM25 lexical scoring for page chunk retrieval).
- [x] **Extraction Pipeline (`src/extraction.py`):**
  - Method A (Rule-based baseline): Complete.
  - Method B (Direct LLM extraction): Complete.
  - Method C (Retrieval-augmented extraction - RAG): Complete.
- [x] **Evaluation Module (`src/evaluation.py`):** Complete (accuracy, page accuracy with folio tolerance, coverage, unsupported-value rate, cost, latency, Wilson CIs, paired bootstrap).
- [x] **Unit & Regression Test Suite (`tests/`):** Complete (31 original benchmark tests + 5 retrospective audit tests = 36 tests).
- [x] **Benchmark Freezing Manifest (`src/manifest.py`):** Complete (`data/benchmark_manifest.json` hashes the 4 JSON/JSONL specification files; raw PDF SHA-256s are recorded retrospectively in `docs/source_registry.md`).
- [x] **Master Evaluation Pipeline (`run_benchmark_evaluation.py`):** Complete (live experiments completed with `max_tokens=2048`; recovered Method C calls executed with `max_tokens=4096`).
- [x] **Benchmark Self-Audit (`audit_report.md`) & Retrospective Data-Quality Audit (`docs/data_quality_and_comparability.md`):** Complete.

---

## 4. Corpus Status

All reports represent FY2025 reporting periods published in spring 2026 under European CSRD / ESRS standards:

1. **Sandvik AB (FY2025 Annual Report)**
   - Official URL: `https://www.annualreport.sandvik/en/2025/_assets/downloads/entire-en-svk-ar25.pdf`
   - Publication: March 2026 | Total Pages: 180 | Verified Key Sections: idx 14–15 (Executive Strategy), idx 68–72 (pp. 68–72, ESRS E1 Climate & Energy), idx 88 & 90 (pp. 87 & 89, ESRS S1 Health & Safety). *(Note: frozen `source_manifest.json` lists pp. 89–91).*
2. **Epiroc AB (FY2025 Annual and Sustainability Report)**
   - Official URL: `https://reports.epirocgroup.com/media/ld4los1m/annual-and-sustainability-report-2025.pdf`
   - Publication: March 2026 | Total Pages: 241 | Verified Key Sections: idx 16–17 (pp. 16–17, TRIFR & 2030 Goals), idx 96–108 (ESRS E1 Statement), idx 126–128 (ESRS S1 Health & Safety).
3. **Alleima AB (FY2025 Annual Report)**
   - Official URL: `https://www.alleima.com/siteassets/documents/ir/2025-ar/alleima-annual-report-2025.pdf`
   - Publication: March 2026 | Total Pages: 144 | Verified Key Sections: idx 14–15 (pp. 13–14, Safety & Highlights), idx 108–114 (ESRS E1 Statement), idx 116 & 125 (ESRS S1 Safety & Index). *(Note: frozen `gold_annotations.json` notes "PDF page 15" using 1-based counting for `pdf_page_index=14` and cites "page 126" for ESRS S1).*
4. **Boliden AB (FY2025 Annual and Sustainability Report)**
   - Official URL: `https://investors.boliden.com/sites/boliden-ir/files/pr/Boliden_AR_2025_ENG_Print.pdf`
   - Publication: March 2026 | Total Pages: 196 | Verified Key Sections: idx 13 (p. 12, Strategic LTIF), idx 75–83 (ESRS E1 Statement), idx 107–108 (pp. 106–107, ESRS S1-14 Safety & Reporting Principles). *(Note: frozen `source_manifest.json` lists pp. 14 and 108).*

---

## 5. Experiment Status

- **Evaluated Methods:**
  - Method A: Rule-Based Baseline (Full corpus, N=32)
  - Method B: Direct LLM Extraction with `openai/gpt-oss-20b` and `openai/gpt-oss-120b` (Full corpus, N=32 per model)
  - Method C: Retrieval-Augmented Extraction (RAG) with `openai/gpt-oss-20b` and `openai/gpt-oss-120b` (Full corpus, N=32 per model)
- **Total Evaluated Observations:** 32 paired observations per method/model configuration (160 total evaluated predictions).
- **Execution Mode:** Live Groq API calls executed across all models with temperature=0.0.

---

## 6. Empirical Results & Performance Comparison

Following a comprehensive benchmark self-audit, the evidence checker was updated to evaluate a ±1 page window and handle folio-to-index offsets (e.g. $+1$ in Boliden and Alleima). Below are the empirical evaluation metrics across all 5 extraction configurations on the frozen test set ($N=32$ company-KPI observations).

Both the original evaluation run (with initial Groq rate-limit technical failures) and the recovered run (re-running failed calls with `max_tokens=4096` and backoff) are reported below:

### Table 1: Original Benchmark Run
*Recomputed with the fixed evidence checker and folio-aware page accuracy:*

| Extraction Method & Model | Evaluated $N$ | Extracted $N$ | Tech Failures | Value Accuracy (95% Wilson CI) | Evidence-Page Accuracy* | Coverage (95% Wilson CI) | Unsupported-Value Rate* | Published Total Cost | Cost / Correct KPI | Avg Latency / KPI |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Method A: Rule-Based Baseline** | 32 | 19 | 0 (0.0%) | **28.1%** (9/32) [15.6%, 45.4%] | 15.6% (5/32) [6.9%, 31.8%] | 59.4% (19/32) [42.3%, 74.5%] | 5.3% (1/19) [0.9%, 24.6%] | **$0.00** | **$0.0000** | **1.6 ms** |
| **Method B: Direct (`gpt-oss-20b`)** | 32 | 32 | 0 (0.0%) | **75.0%** (24/32) [57.9%, 86.8%] | **100.0%** (32/32) [89.3%, 100.0%]* | 100.0% (32/32) [89.3%, 100.0%] | **3.1%** (1/32) [0.5%, 15.7%]* | $0.0130 | $0.0005 | 25.6 s |
| **Method B: Direct (`gpt-oss-120b`)** | 32 | 31 | 0 (0.0%) | **81.2%** (26/32) [64.7%, 91.1%] | **96.9%** (31/32) [84.3%, 99.5%]* | 96.9% (31/32) [84.3%, 99.5%] | **6.5%** (2/31) [1.8%, 20.7%]* | $0.0255 | $0.0010 | 22.2 s |
| **Method C: RAG (`gpt-oss-20b`)** | 32 | 20 | 10 (31.2%) | **50.0%** (16/32) [33.6%, 66.4%] | 53.1% (17/32) [36.4%, 69.1%] | 62.5% (20/32) [45.3%, 77.1%] | 5.0% (1/20) [0.9%, 23.6%] | $0.0090 | $0.0006 | 16.4 s |
| **Method C: RAG (`gpt-oss-120b`)** | 32 | 24 | 5 (15.6%) | **68.8%** (22/32) [51.4%, 82.0%] | 71.9% (23/32) | 75.0% (24/32) [57.9%, 86.8%] | **0.0%** (0/24) [0.0%, 13.8%] | $0.0212 | $0.0010 | 19.6 s |

*\*Methodological Caveat on Method B: Method B was provided pre-sliced 3-page windows (`gold-1` to `gold+1`). Because the adjusted evidence checker accepts citations in a ±1 page window, almost any citation within the provided slice is accepted. Method B's 100% page accuracy and low unsupported rate reflect this pre-slicing window rather than autonomous document navigation.*

### Table 2: Recovered Run (Targeted Re-Run of Failures with `max_tokens=4096`)
*Original run plus targeted re-run of failed calls with `max_tokens=4096` (9 calls recovered: 4 for 120B, 5 for 20B; remaining 5 calls for 20B and 1 for 120B unrecovered due to TPD quota exhaustion):*

| Extraction Method & Model | Evaluated $N$ | Extracted $N$ | Tech Failures | Value Accuracy (95% Wilson CI) | Evidence-Page Accuracy* | Coverage (95% Wilson CI) | Unsupported-Value Rate (95% Wilson CI) | Published Total Cost | Cost / Correct KPI | Avg Latency / KPI |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Method A: Rule-Based Baseline** | 32 | 19 | 0 (0.0%) | **28.1%** (9/32) [15.6%, 45.4%] | 15.6% (5/32) [6.9%, 31.8%] | 59.4% (19/32) [42.3%, 74.5%] | 5.3% (1/19) [0.9%, 24.6%] | **$0.00** | **$0.0000** | **1.6 ms** |
| **Method B: Direct (`gpt-oss-20b`)** | 32 | 32 | 0 (0.0%) | **75.0%** (24/32) [57.9%, 86.8%] | 100.0%* (32/32) [89.3%, 100.0%] | 100.0% (32/32) [89.3%, 100.0%] | 3.1%* (1/32) [0.5%, 15.7%] | $0.0130 | $0.0005 | 25.6 s |
| **Method B: Direct (`gpt-oss-120b`)** | 32 | 31 | 0 (0.0%) | **81.2%** (26/32) [64.7%, 91.1%] | 96.9%* (31/32) [84.3%, 99.5%] | 96.9% (31/32) [84.3%, 99.5%] | 6.5%* (2/31) [1.8%, 20.7%] | $0.0255 | $0.0010 | 22.2 s |
| **Method C: RAG (`gpt-oss-20b`)** | 32 | 25 | 5 (15.6%) | **65.6%** (21/32) [48.3%, 79.6%] | 65.6% (21/32) [48.3%, 79.6%] | 78.1% (25/32) [61.2%, 89.0%] | 4.0% (1/25) [0.7%, 19.5%] | $0.0114 | $0.0005 | 19.0 s |
| **Method C: RAG (`gpt-oss-120b`)** | 32 | 28 | 1 (3.1%) | **81.2%** (26/32) [64.7%, 91.1%] | 84.4% (27/32) [68.2%, 93.1%] | 87.5% (28/32) [71.9%, 95.0%] | **0.0%** (0/28) [0.0%, 12.1%] | $0.0243 | $0.0009 | 20.6 s |

### Paired Bootstrap Resampling Analysis (1,000 Iterations, Seed 42)
- **Direct 120B vs. Rule-Based Baseline:**
  Observed ΔAccuracy = +53.1 pp; Bootstrap Mean Δ = +53.3 pp [95% CI: +37.5 to +71.9 pp].
  *Finding:* Direct LLM extraction substantially outperforms rule-based extraction across industrial reports with non-overlapping confidence intervals.
- **RAG 120B vs. Direct 120B (Recovered Run):**
  Observed ΔAccuracy = 0.0 pp; Paired Bootstrap Mean Δ = −0.27 pp [95% CI: −15.6 to +15.6 pp].
  *Finding:* Both Direct Prompting and RAG achieved the same observed accuracy on this benchmark (26/32, 81.25%). The paired bootstrap confidence interval for their accuracy difference included zero (95% CI: −15.6 to +15.6 pp); this small experiment neither establishes a performance difference nor proves statistical equivalence between the methods. Direct prompting achieved higher coverage (96.9% vs 87.5%) without retrieval misses, while RAG operated autonomously over the full 761-page report corpus. Note that unsupported-value rates and page accuracy are not cross-method comparable due to Method B's 3-page pre-sliced input windows and the ±1 checker tolerance.
- **Model Scaling under RAG (120B vs. 20B Recovered):**
  ΔAccuracy = +15.6 pp [95% CI: 0.0 to +31.2 pp].
  *Finding:* The 120B model demonstrated higher parsing reliability on retrieved text, though the lower bound touches zero, indicating that a larger corporate corpus is required for definitive scaling claims.

---

## 7. Tests and Verification

All tests run offline without requiring network or paid API calls using deterministic mocks:
- **Test Command:**
  `python -m pytest tests/`
- **Coverage Breakdown (36 tests total: 31 benchmark + 5 retrospective audit tests):**
  1. `test_audit_invariants.py`: 8 tests (exact denominators, alignment, unrounded costs, Wilson CI bounds, semantic limits of lexical matching, derived annotations, initial & recovered run invariants).
  2. `test_evidence_check.py`: 5 tests (numeric variant generation, exact/spaced match, not-found, ambiguous small numbers, missing unit state).
  3. `test_inference_and_cost.py`: 6 tests (token rate formulas, mock inference runner, Wilson CI limits, paired bootstrap, explicit error without API key, offline `--mock` verification).
  4. `test_normalisation.py`: 7 tests (numeric strings, comma/space cleanup, target years, emissions conversions, energy conversions, SBTi negation safety, tolerance logic).
  5. `test_pdf_parser.py`: 1 test (page parsing, folio detection, character counts).
  6. `test_regression.py`: 4 tests (frozen manifest SHA-256 verification, denominator counts, conversion invariants, Wilson interval bounds).
  7. `test_audit_summary.py`: 5 tests (retrospective audit coverage across all errors, evidence-vs-correctness cross-tabs, recovery deltas, N=31 sensitivity, diagnostic annotation schema).

---

## 8. Reproduction Instructions

To reproduce the benchmark results from scratch:

```bash
# 1. Clone or navigate to the benchmark repository
cd sustainability-kpi-benchmark

# 2. Run the offline test suite (instantaneous, 0 cost)
python -m pytest tests/

# 3. Run the evaluation in mock mode (writes to results/evaluation_results_mock.json)
python run_benchmark_evaluation.py --mock

# 4. Run the live benchmark evaluation (writes to results/evaluation_results_latest.json)
# Ensure GROQ_API_KEY is present in environment or Windows registry
python run_benchmark_evaluation.py
```

Mock runs write to `results/evaluation_results_mock.json` and live runs write to `results/evaluation_results_latest.json`, leaving published reference artifacts unmodified.

---

## 9. Known Limitations & Error Taxonomy

1. **Sample Size ($N=32$):** Four major corporations and eight standard KPIs provide 32 distinct observations. While effective for initial method validation, confidence intervals span 15–20 percentage points.
2. **Error Taxonomy Identified in Audit:**
   Among the examined Direct-120B errors, values were grounded in the report text rather than arbitrarily fabricated. The largest single category was base-year vs. reporting-year confusion (accounting for half of Direct-120B's 6 errors), followed by metric-definition mismatches:
   - **Base-Year vs. Reporting-Year Confusion (Largest Category, 50% of Direct-120B errors):** Multi-year comparative tables in ESRS disclosures frequently confuse LLMs without temporal anchoring: Boliden Scope 1 extracted as 2021 baseline `649,087` instead of 2025 `685,577` (Direct-120B); Boliden Scope 2 extracted as 2021 baseline `824,756` instead of 2025 `1,853,894` (Direct-120B); Epiroc Scope 1 extracted as 2019 baseline `41` instead of 2025 `32` (Direct-120B); Epiroc Scope 2 extracted as 2019 baseline `56` instead of 2025 `23` (RAG-120B).
   - **Metric-Definition and Scope Mismatches:** Extraction of related but narrower energy scopes: Epiroc renewable electricity share extracted as `55%` instead of total renewable energy mix `36%` (Direct-120B); Alleima purchased fossil-free electricity extracted as `98%` instead of total renewable share (Direct-120B, Direct-20B).
   - **Metric Sub-Type Mix-ups:** Extraction of related sub-metrics rather than the target KPI: Sandvik safety extracted as LTIFR `0.9` instead of TRIFR `2.3` (RAG-120B).
   - **Abstained on Disclosed Values:** Model returned `null` despite explicit disclosure in the retrieved/sliced report text: Sandvik renewable share returned `null` despite `14.9%` being printed on PDF index 70 / printed p. 70 (Direct-120B, RAG-120B), and Epiroc renewable share returned `null` despite `36%` being printed on PDF index 105 / printed p. 104 (RAG-20B, RAG-120B).
   - **Lexical Grounding Without Semantic Accuracy:** Across all 5 configurations in the recovered run (descriptive pooled totals across shared observations), `17/115` (`14.8%`) `supported`-only predictions, `11/15` (`73.3%`) `ambiguous`-only predictions, and `28/130` (`21.5%`) combined `supported`-or-`ambiguous` non-null predictions were value-incorrect, while `4/5` `not_found` predictions were value-correct (see `docs/data_quality_and_comparability.md`).
   - **Derived vs. Disclosed Values:** Alleima reports renewable energy in MWh (`180,224` MWh of `1,016,096` MWh) but does not print a percentage share. Direct 120B predicted `98%` (purchased fossil-free electricity, representing a metric-definition mismatch), while RAG 120B correctly abstained (`null`) adhering to extraction instructions on unprinted metrics. On disclosed non-financial KPIs ($N=31$), Direct 120B and RAG 120B achieve identical value accuracy: 26/31 (83.9%).
   - **Coarseness of Target Labels:** All four peers are labelled with net-zero target year `2050` and SBTi status `validated` as categorical KPIs, but these are not strictly like-for-like: Boliden's 2050 target covers Scope 1–2 only under ICMM (with near-term 2030 targets SBTi-validated, while long-term net-zero is not yet validated under SBTi Corporate Net-Zero Standard), whereas Sandvik's target is a corporate commitment validated in 2023, and Epiroc and Alleima maintain verified full value-chain targets.
3. **Non-Comparability of Unsupported-Value and Page Metrics:** Method B received pre-sliced 3-page windows (`gold-1` to `gold+1`), and the evidence checker accepts a ±1 page window. Method B's 100% page accuracy and low unsupported rate reflect this pre-slicing window rather than autonomous document navigation, and cannot be compared directly with Method C's whole-document retrieval.
4. **API Token Limits on Open-Weight Reasoning Models:** Models like `gpt-oss-120b` produce 150–860 reasoning tokens before generating JSON output. Running sequential calls with large context windows can exhaust daily token limits on developer tiers.

---

## 10. Retrospective Companion Analyses & Future Work

Detailed retrospective provenance, availability/comparability matrices, and lexical-grounding vs. value-correctness diagnostics are documented in [`docs/source_registry.md`](docs/source_registry.md) and [`docs/data_quality_and_comparability.md`](docs/data_quality_and_comparability.md), and computed offline via [`scripts/audit_summary.py`](scripts/audit_summary.py). Future methodological extensions include:

1. **Table-Aware Parser:** Integrate coordinate-aware bounding-box table extraction to parse multi-column energy and emissions tables without losing temporal column alignment.
2. **Boundary-Aware Dual Extraction:** Extend the extraction schema to record both market-based and location-based Scope 2 figures, reporting-period offsets, and derivation metadata (`printed` vs `calculated`).
3. **Broader Corpus & Missing-Data Sampling:** Expand evaluation beyond Swedish CSRD/ESRS reporters to jurisdictions and sectors with genuine non-disclosure rates.
