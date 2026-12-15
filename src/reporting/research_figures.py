"""Small publication-style plots with a mandatory non-empirical watermark."""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def fixture_contrast_figure(contrasts: dict[str, object], output_dir: str | Path) -> tuple[Path, Path]:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    rows = [row for row in contrasts["results"] if row.get("status") == "ok"]
    labels = [str(row["condition"]) for row in rows]
    means = [float(row["mean_difference_ai_minus_condition"]) for row in rows]
    lows = [float(row["bootstrap_percentile_ci95"][0]) for row in rows]
    highs = [float(row["bootstrap_percentile_ci95"][1]) for row in rows]
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    fig.subplots_adjust(left=0.22, right=0.98, top=0.86, bottom=0.23)
    if rows:
        ax.errorbar(means, labels, xerr=[[m - lo for m, lo in zip(means, lows)], [hi - m for m, hi in zip(means, highs)]], fmt="o", color="#0072B2", capsize=3)
    ax.axvline(0, color="#555555", linewidth=0.8)
    ax.set_xlabel("AI companion minus comparison condition (0–100 score points)")
    ax.set_ylabel("Comparison condition")
    ax.set_title("Paired mourning contrasts")
    fig.text(0.5, 0.025, "TEST FIXTURE — NOT EMPIRICAL DATA", ha="center", va="bottom", color="#9A3412", fontsize=7, weight="bold")
    png, pdf = out / "paired_contrasts_fixture.png", out / "paired_contrasts_fixture.pdf"
    fig.savefig(png, dpi=300)
    fig.savefig(pdf)
    plt.close(fig)
    return png, pdf


def estimator_comparison_figure(contrasts: dict[str, object], output_dir: str | Path) -> tuple[Path, Path]:
    """Compare paired-t and participant-bootstrap mean-difference intervals."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    rows = [row for row in contrasts["results"] if row.get("status") == "ok"]
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    fig.subplots_adjust(left=0.13, right=0.55, top=0.86, bottom=0.22)
    for idx, row in enumerate(rows):
        mean = float(row["mean_difference_ai_minus_condition"])
        ci_t = row["paired_t_ci95"]
        ci_b = row["bootstrap_percentile_ci95"]
        if ci_t is not None:
            ax.errorbar(mean, idx - 0.1, xerr=[[mean - ci_t[0]], [ci_t[1] - mean]], fmt="o", color="#0072B2", capsize=2, label="Paired t interval" if idx == 0 else None)
        ax.errorbar(mean, idx + 0.1, xerr=[[mean - ci_b[0]], [ci_b[1] - mean]], fmt="s", color="#D55E00", capsize=2, label="Participant bootstrap interval" if idx == 0 else None)
    ax.set_yticks(range(len(rows)), [str(row["condition"]) for row in rows])
    ax.axvline(0, color="#555555", linewidth=0.8)
    ax.set_xlabel("Mean paired difference (AI − comparison; scale points)")
    ax.set_ylabel("Condition")
    handles, labels = ax.get_legend_handles_labels()
    if handles:
        ax.legend(handles, labels, loc="center left", bbox_to_anchor=(1.02, 0.5), frameon=False)
    ax.set_title("Estimator interval comparison")
    fig.text(0.42, 0.025, "TEST FIXTURE — NOT EMPIRICAL DATA", ha="center", va="bottom", color="#9A3412", fontsize=7, weight="bold")
    png, pdf = out / "estimator_comparison_fixture.png", out / "estimator_comparison_fixture.pdf"
    fig.savefig(png, dpi=300)
    fig.savefig(pdf)
    plt.close(fig)
    return png, pdf


def benchmark_figure(rows: list[dict[str, object]], output_dir: str | Path) -> tuple[Path, Path]:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    fig.subplots_adjust(left=0.13, right=0.98, top=0.86, bottom=0.23)
    for reps in sorted({int(row["bootstrap_replicates"]) for row in rows}):
        subset = sorted((row for row in rows if int(row["bootstrap_replicates"]) == reps), key=lambda row: int(row["participants"]))
        ax.plot([int(row["participants"]) for row in subset], [float(row["sequential_median_seconds"]) for row in subset], marker="o", label=f"Sequential, B={reps}")
        ax.plot([int(row["participants"]) for row in subset], [float(row["vectorized_median_seconds"]) for row in subset], marker="s", linestyle="--", label=f"Vectorized, B={reps}")
    ax.set_xlabel("Fabricated participant count")
    ax.set_ylabel("Median runtime (seconds)")
    ax.set_title("Paired bootstrap implementation benchmark")
    ax.legend(frameon=False, fontsize=8)
    fig.text(0.5, 0.025, "FABRICATED BENCHMARK — NOT REAL-DATA PERFORMANCE", ha="center", va="bottom", color="#9A3412", fontsize=7, weight="bold")
    png, pdf = out / "bootstrap_benchmark.png", out / "bootstrap_benchmark.pdf"
    fig.savefig(png, dpi=300)
    fig.savefig(pdf)
    plt.close(fig)
    return png, pdf
