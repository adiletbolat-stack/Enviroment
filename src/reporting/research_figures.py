"""Small publication-style plots with a mandatory non-empirical watermark."""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def _synthetic_watermark(fig, synthetic: bool) -> None:
    if synthetic:
        fig.text(0.5, 0.02, "SYNTHETIC VALIDATION FIXTURE — NOT EMPIRICAL RESULTS",
                 ha="center", va="bottom", color="#9A3412", fontsize=7, weight="bold")


def condition_summary_figure(
    summaries: dict[str, object], output_dir: str | Path, *, synthetic: bool = True,
) -> tuple[Path, Path]:
    """Plot aggregate means and percentile intervals for the seven conditions."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    conditions = summaries.get("conditions", {})
    rows = [(name, row) for name, row in conditions.items() if row.get("status") == "ok"]
    labels = [name for name, _ in rows]
    means = [float(row["mean"]) for _, row in rows]
    lows = [float(row["bootstrap_percentile_ci95"][0]) for _, row in rows]
    highs = [float(row["bootstrap_percentile_ci95"][1]) for _, row in rows]
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    fig.subplots_adjust(left=0.2, right=0.97, top=0.92, bottom=0.17)
    if rows:
        ax.errorbar(means, range(len(rows)), xerr=[[m - lo for m, lo in zip(means, lows)], [hi - m for m, hi in zip(means, highs)]],
                    fmt="o", color="#0072B2", ecolor="#56B4E9", capsize=3)
    ax.set_yticks(range(len(labels)), labels)
    ax.set_xlabel("Mean anticipated mourning (0–100)")
    ax.set_ylabel("Entity condition")
    ax.set_xlim(0, 100)
    ax.grid(axis="x", color="#dddddd", linewidth=0.6)
    _synthetic_watermark(fig, synthetic)
    png, pdf = out / "condition_means.png", out / "condition_means.pdf"
    fig.savefig(png, dpi=300, bbox_inches="tight")
    fig.savefig(pdf, bbox_inches="tight")
    plt.close(fig)
    return png, pdf


def paired_contrast_forest_figure(
    contrasts: dict[str, object], output_dir: str | Path, *, synthetic: bool = True,
) -> tuple[Path, Path]:
    """Plot the six AI-minus-comparator estimates and marginal bootstrap CIs."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    rows = [row for row in contrasts.get("results", []) if row.get("status") == "ok"]
    labels = [str(row["condition"]) for row in rows]
    means = [float(row["mean_difference_ai_minus_condition"]) for row in rows]
    lows = [float(row["bootstrap_percentile_ci95"][0]) for row in rows]
    highs = [float(row["bootstrap_percentile_ci95"][1]) for row in rows]
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    fig.subplots_adjust(left=0.22, right=0.97, top=0.92, bottom=0.17)
    if rows:
        ax.errorbar(means, range(len(rows)), xerr=[[m - lo for m, lo in zip(means, lows)], [hi - m for m, hi in zip(means, highs)]],
                    fmt="o", color="#D55E00", ecolor="#E69F00", capsize=3)
    ax.set_yticks(range(len(labels)), labels)
    ax.axvline(0, color="#555555", linewidth=0.8)
    ax.set_xlabel("AI companion minus comparator (score points)")
    ax.set_ylabel("Comparator condition")
    ax.grid(axis="x", color="#dddddd", linewidth=0.6)
    _synthetic_watermark(fig, synthetic)
    png, pdf = out / "paired_contrast_forest.png", out / "paired_contrast_forest.pdf"
    fig.savefig(png, dpi=300, bbox_inches="tight")
    fig.savefig(pdf, bbox_inches="tight")
    plt.close(fig)
    return png, pdf


def robustness_comparison_figure(
    robustness: dict[str, object], output_dir: str | Path, *, synthetic: bool = True,
) -> tuple[Path, Path]:
    """Compare prespecified bootstrap intervals across B and seeds."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    runs = robustness.get("bootstrap_settings", {})
    conditions = list(next(iter(runs.values())).keys()) if runs else []
    fig, axes = plt.subplots(2, 3, figsize=(10.0, 6.2), sharex=True)
    fig.subplots_adjust(left=0.08, right=0.98, top=0.88, bottom=0.14, hspace=0.4, wspace=0.32)
    seed_colors = {"42": "#0072B2", "123": "#E69F00", "2026": "#009E73"}
    for ax, condition in zip(axes.flat, conditions[:6]):
        points = []
        for run_name, run in runs.items():
            row = run.get(condition, {})
            estimate = row.get("mean_difference_ai_minus_condition")
            interval = row.get("bootstrap_percentile_ci95")
            if estimate is not None and interval is not None:
                seed_value = run_name.rsplit("seed", 1)[-1]
                b_value = int(run_name.split("_", 1)[0][1:])
                points.append((b_value, seed_value, float(estimate), float(interval[0]), float(interval[1])))
        seeds = sorted({row[1] for row in points})
        for seed_index, seed_value in enumerate(seeds):
            selected = sorted((row for row in points if row[1] == seed_value), key=lambda row: row[0])
            offsets = [row[0] * (1 + (seed_index - (len(seeds) - 1) / 2) * 0.05) for row in selected]
            means = [row[2] for row in selected]
            lows = [row[3] for row in selected]
            highs = [row[4] for row in selected]
            ax.errorbar(offsets, means, yerr=[[m - lo for m, lo in zip(means, lows)], [hi - m for m, hi in zip(means, highs)]],
                        marker="o", linewidth=0.9, capsize=2, color=seed_colors.get(seed_value), label=f"seed {seed_value}")
        ax.axhline(0, color="#555555", linewidth=0.7)
        ax.set_title(condition)
        ax.set_xscale("log")
        ax.set_xticks([1000, 5000, 10000], labels=["1k", "5k", "10k"])
        ax.tick_params(axis="x", labelrotation=25, labelsize=8)
        for label in ax.get_xticklabels():
            label.set_ha("right")
        ax.grid(axis="y", color="#dddddd", linewidth=0.5)
    for ax in axes[1, :]:
        ax.set_xlabel("Bootstrap replicates B (log scale)")
    axes[0, 0].set_ylabel("Mean paired difference")
    axes[1, 0].set_ylabel("Mean paired difference")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    if handles:
        fig.legend(handles, labels, loc="upper center", ncol=min(len(handles), 3), frameon=False, bbox_to_anchor=(0.5, 0.995))
    _synthetic_watermark(fig, synthetic)
    png, pdf = out / "bootstrap_robustness.png", out / "bootstrap_robustness.pdf"
    fig.savefig(png, dpi=300, bbox_inches="tight")
    fig.savefig(pdf, bbox_inches="tight")
    plt.close(fig)
    return png, pdf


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
