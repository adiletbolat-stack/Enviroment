"""Build evidence and engineering artifacts from the benchmark."""

from __future__ import annotations

import argparse
import ast
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
def read_rows(source: Path) -> list[dict[str, str]]:
    with source.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, object]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def memory(item: str) -> tuple[float, float]:
    record = ast.literal_eval(item)
    return record["peak_process_rss_bytes"] / 1024**2, record["peak_rss_delta_bytes"] / 1024**2


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-dir", type=Path, default=ROOT / "results/ai_loss_e2")
    run = parser.parse_args().run_dir
    FIG = run / "stage5/figures"
    TABLES = run / "stage5/tables"
    FIG.mkdir(parents=True, exist_ok=True)
    TABLES.mkdir(parents=True, exist_ok=True)
    rows = read_rows(run / "benchmark/bootstrap_benchmark.csv")
    counts = {int(row["measured_pairs"]) for row in rows}
    if len(counts) != 1:
        raise ValueError("Expected one common pair count")
    pair_count = counts.pop()
    sizes = sorted({int(row["participants"]) for row in rows})
    resamples = sorted({int(row["bootstrap_replicates"]) for row in rows})

    comparisons = []
    memories = []
    for row in rows:
        n, b = int(row["participants"]), int(row["bootstrap_replicates"])
        seq_abs, seq_delta = memory(row["memory_sequential"])
        vec_abs, vec_delta = memory(row["memory_vectorized"])
        ci = ast.literal_eval(row["paired_speedup_ci95"])
        comparisons.append({
            "participants": n,
            "bootstrap_replicates": b,
            "measured_pairs": int(row["measured_pairs"]),
            "warmups_per_implementation": int(row["warmup_runs_per_implementation"]),
            "sequential_median_ms": 1000 * float(row["sequential_median_seconds"]),
            "sequential_iqr_ms": 1000 * float(row["sequential_iqr_seconds"]),
            "sequential_p95_ms": 1000 * float(row["sequential_p95_seconds"]),
            "vectorized_median_ms": 1000 * float(row["vectorized_median_seconds"]),
            "vectorized_iqr_ms": 1000 * float(row["vectorized_iqr_seconds"]),
            "vectorized_p95_ms": 1000 * float(row["vectorized_p95_seconds"]),
            "paired_speedup_median": float(row["paired_speedup_median_seq_over_vec"]),
            "paired_speedup_ci95_low": ci[0],
            "paired_speedup_ci95_high": ci[1],
            "max_abs_equivalence_error": float(row["max_abs_equivalence_error"]),
            "data_status": row["data_status"],
        })
        memories.append({
            "participants": n,
            "bootstrap_replicates": b,
            "sequential_peak_process_rss_mib": seq_abs,
            "sequential_additional_rss_mib": seq_delta,
            "vectorized_peak_process_rss_mib": vec_abs,
            "vectorized_additional_rss_mib": vec_delta,
            "memory_capture": ast.literal_eval(row["memory_sequential"])["method"],
            "data_status": row["data_status"],
        })

    comp_fields = list(comparisons[0])
    write_csv(TABLES / "benchmark_comparison.csv", comp_fields, comparisons)
    write_csv(TABLES / "memory_comparison.csv", list(memories[0]), memories)
    write_csv(TABLES / "numerical_equivalence.csv", [
        "participants", "bootstrap_replicates", "measured_pairs", "max_abs_equivalence_error", "status", "data_status"
    ], [{
        "participants": r["participants"],
        "bootstrap_replicates": r["bootstrap_replicates"],
        "measured_pairs": r["measured_pairs"],
        "max_abs_equivalence_error": r["max_abs_equivalence_error"],
        "status": "exact equality observed" if r["max_abs_equivalence_error"] == 0 else "nonzero numerical difference",
        "data_status": r["data_status"],
    } for r in comparisons])

    plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
    colors = {1000: "#0072B2", 5000: "#D55E00", 10000: "#009E73"}
    fig, ax = plt.subplots(figsize=(7.2, 4.5))
    for b in resamples:
        group = [r for r in comparisons if r["bootstrap_replicates"] == b]
        group.sort(key=lambda x: x["participants"])
        x = np.array([r["participants"] for r in group])
        y = np.array([r["paired_speedup_median"] for r in group])
        lo = y - np.array([r["paired_speedup_ci95_low"] for r in group])
        hi = np.array([r["paired_speedup_ci95_high"] for r in group]) - y
        ax.errorbar(x, y, yerr=np.vstack((lo, hi)), marker="o", capsize=3, linewidth=1.8,
                    color=colors.get(b), label=f"{b:,} resamples")
    ax.axhline(1, color="#555555", linestyle="--", linewidth=1)
    ax.set(xlabel="Fabricated participant count", ylabel="Paired median speedup (sequential / vectorized)",
           title="Vectorized bootstrap speedup by workload size")
    ax.set_xscale("log")
    ax.set_xticks(sizes, labels=[f"{n:,}" for n in sizes])
    ax.legend(frameon=False, ncol=3, loc="upper right")
    ax.grid(axis="y", alpha=0.22)
    fig.text(0.01, 0.01, f"Synthetic workload; bars show bootstrap 95% CIs over {pair_count} paired measurements.", fontsize=8)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(FIG / "speedup_vs_participant_count.pdf", bbox_inches="tight")
    fig.savefig(FIG / "speedup_vs_participant_count.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(9, 4.1))
    for ax, implementation, key, color, label in [
        (axes[0], "sequential", "sequential_median_ms", "#0072B2", "Sequential"),
        (axes[1], "vectorized", "vectorized_median_ms", "#D55E00", "Vectorized"),
    ]:
        for b in resamples:
            group = [r for r in comparisons if r["bootstrap_replicates"] == b]
            group.sort(key=lambda x: x["participants"])
            ax.plot([r["participants"] for r in group], [r[key] for r in group], marker="o",
                    color=colors.get(b), linewidth=1.8, label=f"B={b:,}")
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xticks(sizes, labels=[f"{n:,}" for n in sizes])
        ax.set_xlabel("Fabricated participant count", fontsize=12)
        ax.set_ylabel("Median bootstrap runtime (ms)", fontsize=12)
        ax.set_title(label, fontsize=12, pad=7)
        ax.tick_params(axis="both", labelsize=10)
        ax.grid(alpha=0.2, which="both")
    axes[0].legend(frameon=False, fontsize=10, title="Resamples", title_fontsize=10)
    fig.tight_layout()
    fig.savefig(FIG / "runtime_scaling.pdf", bbox_inches="tight")
    fig.savefig(FIG / "runtime_scaling.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    common = {
        "source": "De Freitas et al., Nature Human Behaviour (2026), publisher abstract",
        "study_or_scope": "Article-level abstract summary across two natural experiments and seven surveys",
        "population_or_n": "1,452 survey respondents total (not E2-specific n); 54,861 subreddit posts for the natural experiments",
        "derivation_status": "directly reported; no independent calculation",
        "extraction_method": "publisher article abstract; supplementary information is listed by the publisher but its full contrast table was not extractable in this review",
    }
    evidence = [
        {**common, "evidence_id": "PUB-ABSTRACT-01", "outcome": "anticipated mourning of AI companion loss", "comparison": "Replika users versus other technologies", "reported_estimate": "standardized effects d=0.32–0.57", "uncertainty_or_test": "contrast-specific uncertainty and test statistics not in abstract", "p_value": "not reported in abstract", "rounding_precision": "d range to two decimals", "use_limit": "do not treat as protocol paired dz, reconstruct six contrasts, or adjust p-values"},
        {**common, "evidence_id": "PUB-ABSTRACT-02", "outcome": "negative subreddit posts after product changes", "comparison": "pre/post change: Replika and ChatGPT", "reported_estimate": "Replika +24.7 percentage points; ChatGPT +13.0 percentage points", "uncertainty_or_test": "95% CI: Replika 20.1–29.2; ChatGPT 10.8–15.2 percentage points", "p_value": "not reported in abstract", "rounding_precision": "estimate and CI to one decimal place", "use_limit": "natural-experiment outcomes, not the E2 anticipated-mourning survey"},
        {**common, "evidence_id": "PUB-ABSTRACT-03", "outcome": "sadness effect after updates", "comparison": "Replika versus ChatGPT change", "reported_estimate": "d=2.67 versus d=1.41", "uncertainty_or_test": "contrast-specific uncertainty and test statistics not in abstract", "p_value": "not reported in abstract", "rounding_precision": "d to two decimals", "use_limit": "natural-experiment outcome, not an E2 condition contrast"},
        {**common, "evidence_id": "PUB-ABSTRACT-04", "outcome": "negative mental-health effect after updates", "comparison": "Replika versus ChatGPT change", "reported_estimate": "d=1.72 versus d=0.63", "uncertainty_or_test": "contrast-specific uncertainty and test statistics not in abstract", "p_value": "not reported in abstract", "rounding_precision": "d to two decimals", "use_limit": "natural-experiment outcome, not an E2 condition contrast"},
        {**common, "evidence_id": "PUB-ABSTRACT-05", "outcome": "perceived closeness to AI companion", "comparison": "Replika versus friend", "reported_estimate": "d=0.47", "uncertainty_or_test": "contrast-specific uncertainty and test statistics not in abstract", "p_value": "not reported in abstract", "rounding_precision": "d to two decimals", "use_limit": "do not treat as mourning outcome or E2 sample estimate"},
    ]
    write_csv(TABLES / "published_aggregate_evidence.csv", list(evidence[0]), evidence)
    derived = [{
        "quantity": "E2 paired standardized effects / adjusted tests / participant bootstrap intervals",
        "value": "not calculated",
        "source_inputs_available": "No contrast-specific paired n, compatible paired effect, exact paired statistics, or paired covariance in extracted abstract",
        "reason": "The available aggregate summary is insufficient for a valid derivation; no participant records reconstructed",
        "status": "unsupported from currently extracted published aggregates",
    }]
    write_csv(TABLES / "supported_derived_statistics.csv", list(derived[0]), derived)
    comparison = [
        {"dimension": "Population", "published_article": "Across two natural experiments and seven surveys; abstract reports 1,452 survey respondents overall", "proposed_protocol_v1_1": "Eligible participants in a secondary E2 within-person analysis; sample not yet available/approved", "comparability": "Cannot equate article-wide N with E2 paired N"},
        {"dimension": "Primary outcome", "published_article": "Article summary reports anticipated mourning contrasts; exact E2-specific paired statistic unavailable from abstract", "proposed_protocol_v1_1": "Two-item anticipated-mourning composite, both items required", "comparability": "Related construct; exact scoring/contrast reconciliation requires supplement-level detail"},
        {"dimension": "Estimand", "published_article": "Original source analysis includes long-row ANCOVA with frequency and entity; post-hoc AI versus entity paired tests", "proposed_protocol_v1_1": "Six paired raw mean differences AI companion minus each non-AI entity; paired dz and participant bootstrap", "comparability": "Different primary estimands and multiplicity plan"},
        {"dimension": "Inference", "published_article": "Published d range 0.32–0.57 in abstract; exact test family values not extracted", "proposed_protocol_v1_1": "Paired t intervals, 5,000 participant bootstrap replicates, Holm six-test family; Wilcoxon/Friedman sensitivities", "comparability": "No reanalysis or method-level head-to-head comparison possible from the extracted aggregates"},
        {"dimension": "Current evidence status", "published_article": "Published empirical findings", "proposed_protocol_v1_1": "Draft, unapproved, empirical mode disabled", "comparability": "Do not describe proposed analysis as executed or preregistered"},
    ]
    write_csv(TABLES / "published_vs_proposed_methodology.csv", list(comparison[0]), comparison)


if __name__ == "__main__":
    main()
