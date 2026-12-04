# Sustainability KPI Extraction Benchmark

**Author:** Mohana Kamineni

**Research Question:** *How accurately, reproducibly, and cost-effectively can rule-based, direct-LLM, and retrieval-augmented extraction methods retrieve sustainability KPIs from industrial corporate reports, and does lexical source citation guarantee numerical or semantic correctness?*

---

## 1. Overview & Motivation

Corporate sustainability disclosures under the EU Corporate Sustainability Reporting Directive (CSRD) and European Sustainability Reporting Standards (ESRS) contain hundreds of quantitative and qualitative metrics distributed across dense, multi-year comparative tables, footnotes, and narrative sections. Evaluating automated extraction pipelines on these disclosures requires auditing not only whether a system retrieves a value, but also whether the underlying figures are **available**, **traceable**, **comparable across companies**, and **semantically attributed** to the correct reporting year and boundary.

This repository preserves a frozen empirical benchmark across **four Swedish-headquartered Nordic industrial corporations** reporting under CSRD/ESRS for FY2025, paired with a retrospective offline data-quality and evidence-reliability audit.

### Evaluated Methods & Models
- **Method A: Rule-Based Baseline** — Regex and heuristic scanning across parsed PDF pages ([`src/extraction.py`](src/extraction.py)).
- **Method B: Direct LLM Extraction** — `openai/gpt-oss-20b` and `openai/gpt-oss-120b` via Groq prompted on pre-sliced 3-page oracle windows (`gold_page - 1` to `gold_page + 1`).
- **Method C: Retrieval-Augmented Extraction (RAG)** — Pure-Python lexical BM25 top-3 page retrieval ([`src/retrieval.py`](src/retrieval.py)) over full PDFs followed by LLM extraction.

### Corpus (FY2025 Reports — 761 PDF Pages)
1. **Sandvik AB** (`180` pages, *Sandvik Annual Report 2025*)
2. **Epiroc AB** (`241` pages, *Epiroc Annual and Sustainability Report 2025*)
3. **Alleima AB** (`144` pages, *Alleima Annual Report 2025*)
4. **Boliden AB** (`196` pages, *Boliden Annual and Sustainability Report 2025*)

Full publication metadata, corporate vs. operational geographies, external limited-assurance scopes, and retrospectively computed PDF SHA-256 checksums are catalogued in [`docs/source_registry.md`](docs/source_registry.md).

### 8 Evaluated KPI Categories ($N = 32$ Observations)
1. **Scope 1 GHG Emissions** (`tonnes CO2e`)
2. **Scope 2 GHG Emissions** (market-based `tonnes CO2e`; location-based recorded in notes)
3. **Scope 3 GHG Emissions** (`tonnes CO2e`)
4. **Total Energy Consumption** (`MWh`)
5. **Renewable Energy Share** (`%` of total energy consumption; prompted under key `renewable_electricity_share`)
6. **Net-Zero Target Year** (target year, e.g., `2050`)
7. **SBTi Target Status** (categorical validation status)
8. **Occupational Safety Metric** (`TRIFR` for Sandvik, Epiroc, Alleima; `LTIF` for Boliden)

> [!NOTE]
> **Comparability & Availability Caveats:** Even within CSRD/ESRS filings, these 32 cells are not strictly like-for-like: Boliden reports **LTIF** (`3.6`) rather than **TRIFR** (`10.9` employees / `5.2` contractors in S1-14) and targets **Scope 1–2** net-zero by 2050 under ICMM (with 2030 near-term targets SBTi-validated); Sandvik's FY2025 energy data use a **1-month offset** (Jan–Nov 2025 + Dec 2024 estimate); and Alleima's `17.7%` renewable energy share is **derived** (`180,224 / 1,016,096 MWh`) rather than printed directly. See [`docs/data_quality_and_comparability.md`](docs/data_quality_and_comparability.md) for the complete availability and comparability matrix.

---

## 2. Methodology & Preserved Benchmark Protocol

- **PDF Parsing & Retrieval:** `PyMuPDF` (`fitz`) extracts per-page text ([`src/pdf_parser.py`](src/pdf_parser.py)); Method C ranks pages via pure-Python BM25 ([`src/retrieval.py`](src/retrieval.py)).
- **Normalisation & Scoring:** [`src/normalisation.py`](src/normalisation.py) standardises units (`ktCO2e`, `thousand ton CO2eq`, `GWh`) and compares numeric values within `±2%` relative tolerance, years by exact integer match, and SBTi status with explicit negation guards.
- **Lexical Evidence Verification:** [`src/evidence_check.py`](src/evidence_check.py) checks string presence of extracted values across a `±1` page window (plus `+1` offset for Boliden and Alleima) and classifies citations as `supported`, `ambiguous`, or `not_found`. This check verifies **lexical string presence only**, not semantic or temporal attribution.
- **Statistics:** `95%` Wilson Score intervals and paired bootstrap resampling (`B = 1,000`, `seed = 42`) in [`src/evaluation.py`](src/evaluation.py).
- **Cryptographic Manifest:** [`data/benchmark_manifest.json`](data/benchmark_manifest.json) freezes SHA-256 checksums for the four JSON/JSONL specification files (`gold_annotations.json`, `gold_annotations.jsonl`, `source_manifest.json`, `benchmark_config.json`). Raw PDF binaries are excluded from git and hashed retrospectively in [`docs/source_registry.md`](docs/source_registry.md).

---

## 3. Empirical Results (Initial & Recovered Runs)

Both the unmodified initial run (`max_tokens=2048` in [`benchmark_config.json`](config/benchmark_config.json)) and the recovered run (targeted re-run of failed Method C calls with `max_tokens=4096`, recovering `9` of `15` API failures) are preserved immutably:

### Table 1: Initial Run ([`results/evaluation_results.json`](results/evaluation_results.json))
*Initial 128 LLM calls + 32 rule-based calls, scored with the post-hoc `±1` + folio-aware checker:*

| Configuration | Eval $N$ | Extracted | Tech Failures | Value Accuracy (95% Wilson CI) | Evidence-Page Acc.* | Coverage | Unsupported Rate* | Total Cost | Cost / Correct KPI |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Method A: Rule-Based** | 32 | 19 | 0 (0.0%) | **28.1%** (9/32) [15.6%, 45.4%] | 15.6% (5/32) | 59.4% (19/32) | 5.3% (1/19) | $0.0000 | $0.0000 |
| **Method B: Direct (`20b`)*** | 32 | 32 | 0 (0.0%) | **75.0%** (24/32) [57.9%, 86.8%] | 100.0%* (32/32) | 100.0% (32/32) | 3.1%* (1/32) | $0.0130 | $0.0005 |
| **Method B: Direct (`120b`)*** | 32 | 31 | 0 (0.0%) | **81.2%** (26/32) [64.7%, 91.1%] | 96.9%* (31/32) | 96.9% (31/32) | 6.5%* (2/31) | $0.0255 | $0.0010 |
| **Method C: RAG (`20b`)** | 32 | 20 | 10 (31.2%) | **50.0%** (16/32) [33.6%, 66.4%] | 53.1% (17/32) | 62.5% (20/32) | 5.0% (1/20) | $0.0090 | $0.0006 |
| **Method C: RAG (`120b`)** | 32 | 24 | 5 (15.6%) | **68.8%** (22/32) [51.4%, 82.0%] | 71.9% (23/32) | 75.0% (24/32) | 0.0% (0/24) | $0.0212 | $0.0010 |

### Table 2: Recovered Run ([`results/evaluation_results_recovered.json`](results/evaluation_results_recovered.json))
*Initial run merged with 9 recovered Method C calls (`max_tokens=4096`; 5 calls for 20B and 1 call for 120B remain unrecovered):*

| Configuration | Eval $N$ | Extracted | Tech Failures | Value Accuracy (95% Wilson CI) | Evidence-Page Acc.* | Coverage | Unsupported Rate* | Total Cost | Cost / Correct KPI |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Method A: Rule-Based** | 32 | 19 | 0 (0.0%) | **28.1%** (9/32) [15.6%, 45.4%] | 15.6% (5/32) | 59.4% (19/32) | 5.3% (1/19) | $0.0000 | $0.0000 |
| **Method B: Direct (`20b`)*** | 32 | 32 | 0 (0.0%) | **75.0%** (24/32) [57.9%, 86.8%] | 100.0%* (32/32) | 100.0% (32/32) | 3.1%* (1/32) | $0.0130 | $0.0005 |
| **Method B: Direct (`120b`)*** | 32 | 31 | 0 (0.0%) | **81.2%** (26/32) [64.7%, 91.1%] | 96.9%* (31/32) | 96.9% (31/32) | 6.5%* (2/31) | $0.0255 | $0.0010 |
| **Method C: RAG (`20b`)** | 32 | 25 | 5 (15.6%) | **65.6%** (21/32) [48.3%, 79.6%] | 65.6% (21/32) | 78.1% (25/32) | 4.0% (1/25) | $0.0114 | $0.0005 |
| **Method C: RAG (`120b`)** | 32 | 28 | 1 (3.1%) | **81.2%** (26/32) [64.7%, 91.1%] | 84.4% (27/32) | 87.5% (28/32) | 0.0% (0/28) | $0.0243 | $0.0009 |

*\*Method B Caveat: Method B received pre-sliced 3-page oracle windows (`gold ± 1`), and the adjusted evidence checker accepts a `±1` page tolerance. Method B's `96.9%–100.0%` page accuracy and low unsupported rate reflect oracle pre-slicing rather than document navigation (the unadjusted initial run in [`evaluation_results_original_run.json`](results/evaluation_results_original_run.json) showed `50.0%` page accuracy and `83.9%` unsupported rate for Direct-120B prior to offset relaxation).*

### Main Findings
1. **Extraction Accuracy & Statistical Uncertainty:** On the recovered run, both Direct-120B and RAG-120B achieved **81.25% (`26/32`)** observed value accuracy (`95%` Wilson CI `[64.7%, 91.1%]`) at `~$0.001` per correct KPI, substantially outperforming the Rule-Based baseline (`28.1%`, `9/32`; paired bootstrap `Δ = +53.3 pp`, `95% CI: [+37.5, +71.9] pp`). Comparing RAG-120B against Direct-120B yields an observed accuracy difference of **`0.00 pp`** (bootstrap mean `Δ = -0.27 pp`, `95% CI: [-15.62, +15.62] pp`), so this small sample does not establish a performance difference—nor statistical equivalence—between the two architectures.
2. **Disclosed-Only Sensitivity ($N = 31$):** Excluding Alleima's unprinted derived renewable share (`17.7%`), both Direct-120B and RAG-120B achieve **`83.87%` (`26/31`)** accuracy (`95% CI: [67.4%, 92.9%]`). Direct-120B predicted `98%` (fossil-free purchased electricity), whereas RAG-120B abstained (`null`) in compliance with extraction rules.
3. **Lexical Grounding Does Not Guarantee Correctness:** A retrospective descriptive audit ([`scripts/audit_summary.py`](scripts/audit_summary.py)) of the recovered run across all five configurations (`135` non-null extractions out of `160` pooled predictions—non-independent across the same 32 observations) shows that:
   - **Supported only:** **`17 / 115` (`14.8%`)** predictions classified as `supported` were value-incorrect (`Direct-120B: 4/27`, `RAG-120B: 1/26`).
   - **Ambiguous only:** **`11 / 15` (`73.3%`)** predictions classified as `ambiguous` were value-incorrect (`Direct-120B: 1/2`, `RAG-120B: 1/2`, `Rule-Based: 7/7`).
   - **Supported or ambiguous combined:** **`28 / 130` (`21.5%`)** lexically grounded predictions were value-incorrect (`Direct-120B: 5/29`, `RAG-120B: 2/28`), while **`4 / 5`** `not_found` predictions were value-correct (e.g., Alleima SBTi `"verified"` vs. `"validated"`). Method B figures reflect its 3-page oracle input slices and `±1` checker tolerance.

![Lexical Evidence Grounding vs. Value Correctness](figures/lexical_support_vs_correctness.png)

4. **Dominant Failure Modes:** Manual semantic classification ([`data/diagnostics/error_diagnostics.json`](data/diagnostics/error_diagnostics.json)) identifies:
   - *Base-year & prior-year confusion:* `3/6` Direct-120B errors (`50%`) and `1/6` RAG-120B errors (`Epiroc Scope 2: 56` from 2019 base year instead of `23`), plus multiple 2024/2023 errors in 20B models.
   - *Metric/denominator mismatches & sub-type mix-ups:* Epiroc `55%` (on-site incl. mix) vs. `36%` (total energy); Alleima `98%` (fossil-free electricity) vs. `17.7%`; Sandvik `0.9` LTIFR vs. `2.3` TRIFR (RAG-120B).
   - *Abstentions on explicitly disclosed values:* Both Direct-120B and RAG-120B abstained on Sandvik renewable share (`14.9%`, idx `70`), and both RAG-20B and RAG-120B abstained on Epiroc renewable share (`36%`, idx `105`).
   - *Technical failures:* API token-headroom exhaustion left `5` calls unrecovered in RAG-20B and `1` in RAG-120B (`boliden_2025_occupational_safety_metric`).

---

## 4. Methodological Limitations

- **Sample Size & Scope:** `32` observations across `4` Swedish-headquartered CSRD/ESRS industrial firms yield wide confidence intervals and do not represent non-EU or Global South disclosure ecosystems.
- **No Undisclosed Company-KPI Cells:** All 32 gold observations are populated (`31` printed, `1` derivable), so abstention specificity on truly missing corporate KPIs is not systematically evaluated.
- **Post-Hoc Checker & Folio Parser Limitations:** The `±1` + `+1` checker accepts unrelated page numbers or intensity values (`"see page 98"`, `"98 kg"`). Separately, [`detect_printed_page_number()`](src/pdf_parser.py#L26-L49) returns `25` on **`432 / 761` (`56.8%`)** pages, of which **`423 / 761` (`55.6%`)** are confirmed incorrect detections caused by the trailing `"25"` in `"2025"` headers/footers (plus `1` fallback mismatch on Alleima `idx 24`, `3` genuine printed page-`25` occurrences, and `5` front-matter/divider pages lacking verifiable printed folios).
- **Single-Page Gold Annotations:** Valid duplicate disclosures (e.g., Alleima SBTi on idx `8`, Epiroc TRIFR on idx `127`) are marked `page_correct = False` when compared only against a single primary reference page.

Detailed evidence is documented in [`docs/data_quality_and_comparability.md`](docs/data_quality_and_comparability.md) and [`audit_report.md`](audit_report.md).

---

## 5. Setup & Reproducibility

### Installation
```bash
git clone https://github.com/mohana-kamineni/sustainability-kpi-benchmark.git
cd sustainability-kpi-benchmark
pip install -r requirements.txt
# Optional for regenerating the diagnostic figure: pip install matplotlib
```

### Offline Verification & Retrospective Audit (Zero API Calls)
```bash
# 1. Run full offline test suite (36 tests across unit, invariant, and diagnostic suites)
python -m pytest tests/

# 2. Recompute all retrospective data-quality counts and cross-tabulations from frozen JSONs
python scripts/audit_summary.py

# 3. Regenerate the diagnostic figure
python scripts/generate_audit_figure.py

# 4. Run full benchmark pipeline in offline mock mode (writes to results/evaluation_results_mock.json)
python run_benchmark_evaluation.py --mock
```

### Downloading Source PDFs & Running Live Inference
```bash
python scripts/download_reports.py
# Set GROQ_API_KEY, then run live inference (writes results/evaluation_results_latest.json; default max_tokens=2048):
python run_benchmark_evaluation.py
```
*Note: Published reference artifacts ([`evaluation_results_original_run.json`](results/evaluation_results_original_run.json), [`evaluation_results.json`](results/evaluation_results.json), [`evaluation_results_recovered.json`](results/evaluation_results_recovered.json)) are never overwritten by pipeline runs.*

---

## 6. Repository Structure

```text
sustainability-kpi-benchmark/
├── LICENSE                         # MIT License (Mohana Kamineni)
├── README.md                       # Project overview and main findings
├── audit_report.md                 # Original post-run self-audit (updated with reconciliation notes)
├── report.md                       # Detailed evaluation report
├── pyproject.toml                  # Package & pytest metadata
├── requirements.txt                # Core dependencies
├── config/benchmark_config.json    # Frozen benchmark parameters (seed=42, temperature=0.0, max_tokens=2048)
├── data/
│   ├── source_manifest.json        # Frozen source URLs & section notes
│   ├── benchmark_manifest.json     # Frozen SHA-256 hashes of JSON/JSONL specs
│   ├── annotations/                # Frozen 32-observation gold dataset (.json & .jsonl)
│   └── diagnostics/                # Retrospective manual semantic error annotations
├── docs/
│   ├── source_registry.md          # Retrospective source provenance, PDF SHA-256s, assurance scopes
│   └── data_quality_and_comparability.md  # Availability/comparability matrix & traceability diagnostics
├── figures/
│   └── lexical_support_vs_correctness.png # Reproducible audit visualisation
├── results/                        # Immutable experimental results (original, Table 1, Table 2)
├── scripts/
│   ├── download_reports.py         # Official IR PDF fetcher
│   ├── audit_summary.py            # Retrospective offline audit computations
│   └── generate_audit_figure.py    # Reproducible figure generator
├── src/                            # Frozen extraction, parsing, retrieval, normalisation, evaluation modules
└── tests/                          # 36 automated tests (including immutable fixtures)
```

---

## 7. License

This repository's code, diagnostic scripts, and original documentation are licensed under the [MIT License](LICENSE) (`Copyright (c) 2026 Mohana Kamineni`). Third-party corporate annual reports downloaded via `scripts/download_reports.py` remain the copyright of their respective publishers and are not redistributed in this repository.
