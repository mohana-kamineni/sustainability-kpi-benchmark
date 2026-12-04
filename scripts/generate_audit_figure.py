"""
Reproducible Research Visualisation:
Generates a restrained academic figure showing incorrect values among lexically
supported or ambiguous non-null predictions across all five configurations in
the preserved recovered-run benchmark (results/evaluation_results_recovered.json).

All numbers are computed dynamically via scripts/audit_summary.py.
"""

from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.audit_summary import generate_full_audit

OUTPUT_PATH = PROJECT_ROOT / "figures" / "lexical_support_vs_correctness.png"

METHOD_LABELS = {
    "Method_A_RuleBased": "Method A: Rule-Based\nBaseline",
    "Method_B_Direct_openai_gpt-oss-20b": "Method B: Direct LLM*\n(gpt-oss-20b)",
    "Method_B_Direct_openai_gpt-oss-120b": "Method B: Direct LLM*\n(gpt-oss-120b)",
    "Method_C_RAG_openai_gpt-oss-20b": "Method C: BM25 RAG\n(gpt-oss-20b)",
    "Method_C_RAG_openai_gpt-oss-120b": "Method C: BM25 RAG\n(gpt-oss-120b)",
}


def build_figure(output_path: Path = OUTPUT_PATH) -> Path:
    audit = generate_full_audit()
    rec_run = audit["runs"]["recovered_adjusted"]
    cfgs = rec_run["configurations"]
    pooled = rec_run["pooled_descriptive_summary"]

    order = [
        "Method_A_RuleBased",
        "Method_B_Direct_openai_gpt-oss-20b",
        "Method_B_Direct_openai_gpt-oss-120b",
        "Method_C_RAG_openai_gpt-oss-20b",
        "Method_C_RAG_openai_gpt-oss-120b",
    ]

    labels = []
    supp_wrong_pct = []
    ambig_wrong_pct = []
    totals_wrong = []
    denoms = []
    supp_wrong_counts = []
    ambig_wrong_counts = []

    for m in order:
        c = cfgs[m]
        sa = c["supported_or_ambiguous_extracted"]
        ev = c["evidence_extracted"]
        denom = sa["total"]
        s_w = ev["supported"]["value_incorrect"]
        a_w = ev["ambiguous"]["value_incorrect"]
        tot_w = sa["value_incorrect"]

        labels.append(f"{METHOD_LABELS[m]}\n(n = {denom} lexically grounded)")
        supp_wrong_pct.append(100.0 * s_w / denom if denom else 0.0)
        ambig_wrong_pct.append(100.0 * a_w / denom if denom else 0.0)
        totals_wrong.append(tot_w)
        denoms.append(denom)
        supp_wrong_counts.append(s_w)
        ambig_wrong_counts.append(a_w)

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9.5,
        "axes.edgecolor": "#444444",
        "axes.linewidth": 0.8,
    })

    fig, ax = plt.subplots(figsize=(9.6, 5.4), dpi=300)
    y = np.arange(len(order))
    bar_h = 0.54

    c_supp = "#B24745"   # Muted crimson: lexically 'supported' yet wrong
    c_ambig = "#DF8F44"  # Muted ochre: lexically 'ambiguous' and wrong

    ax.barh(y, supp_wrong_pct, height=bar_h, color=c_supp, edgecolor="white", linewidth=0.6,
            label="Status = 'supported' but value incorrect")
    ax.barh(y, ambig_wrong_pct, left=supp_wrong_pct, height=bar_h, color=c_ambig, edgecolor="white", linewidth=0.6,
            label="Status = 'ambiguous' and value incorrect")

    for i in range(len(order)):
        tot_pct = supp_wrong_pct[i] + ambig_wrong_pct[i]
        tot_w = totals_wrong[i]
        denom = denoms[i]
        s_w = supp_wrong_counts[i]
        a_w = ambig_wrong_counts[i]
        detail = f" [{s_w} supp, {a_w} ambig]" if a_w > 0 else f" [{s_w} supp]"
        ax.text(
            tot_pct + 1.2,
            y[i],
            f"{tot_w}/{denom} ({tot_pct:.1f}%){detail}",
            va="center",
            ha="left",
            fontsize=8.8,
            fontweight="bold",
            color="#222222",
        )

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8.8)
    ax.invert_yaxis()
    ax.set_xlim(0, 76)
    ax.set_xlabel("Share of Lexically Grounded ('supported' or 'ambiguous') Non-Null Predictions That Are Value-Incorrect (%)", fontsize=9.2, labelpad=8)
    ax.xaxis.grid(True, linestyle="--", alpha=0.45, color="#AAAAAA")
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax.text(
        0.0, 1.11,
        "Lexical Evidence Grounding Does Not Guarantee Value Correctness",
        transform=ax.transAxes,
        fontsize=12,
        fontweight="bold",
        color="#111111",
    )
    ax.text(
        0.0, 1.025,
        (
            f"Retrospective audit of preserved recovered run (evaluation_results_recovered.json; N = 32 observations/config)\n"
            f"Pooled descriptive total across 5 configurations: "
            f"{pooled['supported_or_ambiguous_extracted_wrong']}/"
            f"{pooled['supported_or_ambiguous_extracted_total']} "
            f"({pooled['supported_or_ambiguous_incorrect_rate']*100:.1f}%) lexically grounded predictions were value-incorrect"
        ),
        transform=ax.transAxes,
        fontsize=8.2,
        color="#444444",
    )

    ax.legend(
        loc="center right",
        bbox_to_anchor=(0.99, 0.36),
        frameon=True,
        facecolor="white",
        edgecolor="#CCCCCC",
        fontsize=8.5,
    )

    footnote = (
        "*Method B Caveat: Direct LLM configurations received 3-page oracle context windows (gold ± 1) and were checked under ±1 page tolerance;\n"
        "denominators n exclude abstentions (null) and technical failures. Pooled totals are descriptive only (configurations share the same 32 observations)."
    )
    fig.text(0.015, 0.012, footnote, fontsize=7.5, color="#555555", va="bottom", ha="left")

    plt.tight_layout(rect=[0.0, 0.07, 1.0, 0.90])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=300)
    plt.close(fig)
    return output_path


if __name__ == "__main__":
    out = build_figure()
    print(f"Generated figure at {out}")
