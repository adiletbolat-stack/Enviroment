"""Entry point for isolated fixture, bootstrap benchmark, and gated E2 mode."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import subprocess
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from src.analysis.bootstrap import bootstrap_means_sequential, bootstrap_means_vectorized, index_batches
from src.analysis.paired_inference import friedman_omnibus, paired_contrasts
from src.analysis.ordinal_sensitivity import ordinal_model_feasibility
from src.analysis.reference_method import frequency_association, source_ancova
from src.analysis.repeated_measures import long_to_wide, wide_to_long
from src.datasets.ai_loss.e2 import CONDITIONS, ITEM_COLUMNS, SCREENING_COLUMNS, load_e2_csv, prepare_frame
from src.datasets.provenance import GovernanceError, sha256_file, validate_empirical_manifest
from src.measurements.ai_loss_e2 import score_diagnostics, score_e2
from src.reporting.research_figures import benchmark_figure, estimator_comparison_figure, fixture_contrast_figure
from src.reporting.result_bundle import apply_empirical_disclosure_control, write_result_bundle

ROOT = Path(__file__).resolve().parents[1]


def _code_version() -> dict[str, object]:
    fingerprint = hashlib.sha256()
    files = sorted((ROOT / "src").rglob("*.py")) + [
        ROOT / "configs" / "profiles" / "ai_loss_e2.yaml",
        ROOT / "scripts" / "run_all.sh",
        ROOT / "requirements.txt",
    ]
    for path in sorted(set(files)):
        if path.is_file():
            fingerprint.update(path.relative_to(ROOT).as_posix().encode("utf-8"))
            fingerprint.update(b"\0")
            fingerprint.update(path.read_bytes())
            fingerprint.update(b"\0")
    git_head = None
    git_dirty = None
    try:
        safe = f"safe.directory={ROOT.as_posix()}"
        result = subprocess.run(["git", "-c", safe, "rev-parse", "HEAD"], cwd=ROOT, check=True, capture_output=True, text=True)
        status = subprocess.run(["git", "-c", safe, "status", "--porcelain", "--untracked-files=all"], cwd=ROOT, check=True, capture_output=True, text=True)
        git_head = result.stdout.strip()
        git_dirty = bool(status.stdout.strip())
    except (OSError, subprocess.CalledProcessError):
        pass
    return {"git_head": git_head, "git_dirty": git_dirty, "source_fingerprint_sha256": fingerprint.hexdigest()}


def _profile_sha256() -> str:
    return sha256_file(ROOT / "configs" / "profiles" / "ai_loss_e2.yaml")


def _fixture(n: int = 24) -> pd.DataFrame:
    """Create explicitly fabricated rows with no human-derived values."""
    rows = []
    for i in range(n):
        row = {
            "participant_key": f"TEST-{i:04d}", "Finished": 1, "att_1": 2, "att_2": 2,
            "Q_RecaptchaScore": 0.9, "Q_RelevantIDDuplicate": "false", "comp_1": 1,
            "ai_companion_eligible": 1, "study_population_eligible": 1,
        }
        for condition_index, condition in enumerate(CONDITIONS):
            for out_index, outcome in enumerate(("mourn", "disap")):
                for item in (1, 2):
                    value = float((i * 7 + condition_index * 11 + out_index * 5 + item * 3) % 101)
                    row[f"{outcome}_{item}_{condition}_1"] = value
            row[f"freq_{condition}"] = float((i + condition_index) % 20)
        rows.append(row)
    return pd.DataFrame(rows)


def _environment() -> dict[str, object]:
    try:
        import scipy
        import statsmodels
        import yaml
        versions = {"numpy": np.__version__, "pandas": pd.__version__, "scipy": scipy.__version__, "statsmodels": statsmodels.__version__, "pyyaml": yaml.__version__}
    except Exception:
        versions = {}
    try:
        import psutil
        host_memory_bytes = int(psutil.virtual_memory().total)
        cpu_name = platform.processor() or None
    except ImportError:
        host_memory_bytes = None
        cpu_name = platform.processor() or None

    def read_limit(*paths: str) -> int | None:
        for candidate in paths:
            try:
                raw = Path(candidate).read_text(encoding="ascii").strip()
                if raw == "max":
                    return None
                return int(raw)
            except (OSError, ValueError):
                continue
        return None

    cpu_limit = None
    try:
        quota, period = Path("/sys/fs/cgroup/cpu.max").read_text(encoding="ascii").split()[:2]
        cpu_limit = None if quota == "max" else float(quota) / float(period)
    except (OSError, ValueError, ZeroDivisionError):
        pass
    try:
        affinity_count = len(os.sched_getaffinity(0))
    except AttributeError:
        affinity_count = os.cpu_count()
    cpu_line = None
    try:
        for line in Path("/proc/cpuinfo").read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.lower().startswith(("model name", "hardware")):
                cpu_line = line.split(":", 1)[-1].strip()
                break
    except OSError:
        pass
    return {
        "python": platform.python_version(), "platform": platform.platform(),
        "cpu_model": cpu_line or cpu_name, "cpu_count_visible": affinity_count,
        "cpu_count_os": os.cpu_count(), "container_cpu_limit": cpu_limit,
        "host_ram_bytes_visible": host_memory_bytes,
        "container_memory_limit_bytes": read_limit("/sys/fs/cgroup/memory.max", "/sys/fs/cgroup/memory/memory.limit_in_bytes"),
        "docker_image_id": os.environ.get("AI_LOSS_DOCKER_IMAGE_ID"), "packages": versions,
    }


def _memory_worker(n: int, reps: int, seed: int, implementation: str) -> dict[str, object]:
    """Measure isolated-process peak RSS; Linux ru_maxrss includes NumPy native buffers."""
    import psutil

    differences = np.random.default_rng(seed).normal(size=n)
    process = psutil.Process()
    baseline_rss = int(process.memory_info().rss)
    function = bootstrap_means_sequential if implementation == "sequential" else bootstrap_means_vectorized
    function(differences, index_batches(n, reps, seed + 1, batch_size=256))
    if sys.platform == "win32":
        peak_rss = process.memory_info().peak_wset
        method = "isolated subprocess psutil peak working set"
    else:
        import resource
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        peak_rss = peak if sys.platform == "darwin" else peak * 1024
        method = "isolated subprocess resource.getrusage(RUSAGE_SELF).ru_maxrss"
    return {
        "status": "ok", "method": method,
        "captures_native_allocations": True, "peak_process_rss_bytes": peak_rss,
        "baseline_rss_bytes": baseline_rss, "peak_rss_delta_bytes": max(0, peak_rss - baseline_rss),
    }


def _measure_peak_memory(n: int, reps: int, seed: int, implementation: str) -> dict[str, object]:
    command = [sys.executable, "-m", "src.ai_loss_e2_cli", "--memory-worker", "--memory-n", str(n),
               "--memory-replicates", str(reps), "--memory-seed", str(seed), "--memory-implementation", implementation]
    try:
        child = subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True)
        return json.loads(child.stdout.strip().splitlines()[-1])
    except (OSError, subprocess.CalledProcessError, json.JSONDecodeError) as exc:
        return {"status": "failed", "reason": type(exc).__name__}


def _speedup_summary(ratios: np.ndarray, seed: int) -> dict[str, float]:
    rng = np.random.default_rng(seed)
    draws = rng.integers(0, len(ratios), size=(10000, len(ratios)))
    boot = np.median(ratios[draws], axis=1)
    low, high = np.quantile(boot, [0.025, 0.975], method="linear")
    return {"median": float(np.median(ratios)), "ci95_low": float(low), "ci95_high": float(high)}


def run_fixture(output: Path, n: int, reps: int, seed: int) -> dict[str, object]:
    raw = _fixture(n)
    prepared = prepare_frame(raw)
    scored = score_e2(prepared.respondents)
    long = wide_to_long(scored)
    roundtrip = long_to_wide(long)
    contrasts = paired_contrasts(scored, "mourn", reps=reps, seed=seed)
    disappointment = paired_contrasts(scored, "disap", reps=reps, seed=seed)
    # Small hand-checkable parity/equivalence check on fabricated resampling indices.
    diffs = np.array([1.0, -2.0, 3.0, 4.0])
    batches = list(index_batches(len(diffs), 100, seed, batch_size=17))
    seq = bootstrap_means_sequential(diffs, batches)
    vec = bootstrap_means_vectorized(diffs, batches)
    if not np.allclose(seq, vec, atol=1e-12, rtol=1e-12):
        raise RuntimeError("Fixture bootstrap implementations are not numerically equivalent")
    fixture_output = output / "fixture"
    fixture_output.mkdir(parents=True, exist_ok=True)
    fixture_contrast_figure(contrasts, fixture_output / "figures")
    estimator_comparison_figure(contrasts, fixture_output / "figures")
    flow_rows = [{"stage": "input", "n": prepared.audit["n_input"]}, {"stage": "eligible", "n": prepared.audit["n_eligible"]}]
    pd.DataFrame(flow_rows).to_csv(fixture_output / "sample_flow_fixture.csv", index=False)
    pd.DataFrame([
        {"condition": row["condition"], "n_paired": row["n_paired"], "mean_difference": row.get("mean_difference_ai_minus_condition"), "paired_t_p": row.get("paired_t_p"), "holm_adjusted_p": row.get("holm_adjusted_p"), "wilcoxon_p": row.get("wilcoxon_signed_rank_p"), "interval_method": "participant bootstrap percentile", "interval": row.get("bootstrap_percentile_ci95")}
        for row in contrasts["results"]
    ]).to_csv(fixture_output / "robustness_summary_fixture.csv", index=False)
    bundle = {
        "bundle_version": "ai-loss-e2-result-v1", "run_id": "fixture-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
        "execution_mode": "fixture", "data_status": "fabricated test fixture; not human data",
        "dataset_provenance": {"fixture_rows": n, "sha256": None},
        "protocol_version": "draft-0.1", "code_version": _code_version(),
        "configuration_checksum": _profile_sha256(),
        "environment": _environment(), "random_seeds": {"bootstrap": seed},
        "sample_flow": prepared.audit, "measurement_diagnostics": score_diagnostics(scored),
        "paired_mourning": contrasts, "paired_disappointment": disappointment,
        "friedman_mourning": friedman_omnibus(scored, "mourn"),
        "ordinal_sensitivity_feasibility": ordinal_model_feasibility(),
        "secondary_frequency_model": frequency_association(scored),
        "source_method_reference_port": source_ancova(scored),
        "roundtrip": {"n_participants": int(len(roundtrip)), "n_long_rows": int(len(long)), "expected_conditions_per_participant": len(CONDITIONS)},
        "bootstrap_equivalence": {"n_resamples": int(len(seq)), "max_absolute_difference": float(np.max(np.abs(seq - vec))), "tolerance": 1e-12},
    }
    write_result_bundle(bundle, fixture_output / "result_bundle.json")
    return {"mode": "fixture", "output": str(fixture_output), "n_input": n, "n_eligible": prepared.audit["n_eligible"], "bootstrap_equivalent": True}


def run_benchmark(output: Path, participants: list[int], replicates: list[int], seed: int,
                  measured_runs: int = 100, warmup_runs: int = 20) -> dict[str, object]:
    if measured_runs < 2 or warmup_runs < 0:
        raise ValueError("Benchmark requires at least two measured pairs and nonnegative warm-ups")
    if any(n < 2 for n in participants) or any(b < 1 for b in replicates):
        raise ValueError("Participant counts and bootstrap resample counts must be positive")
    rows = []
    pairs = []
    rng = np.random.default_rng(seed)
    for n in participants:
        differences = rng.normal(loc=0.15, scale=1.2, size=n)
        for b in replicates:
            # Equal warm-up counts in both balanced orderings; the fabricated
            # participant vector is created before any timed region.
            warm_order = ["sequential"] * warmup_runs + ["vectorized"] * warmup_runs
            rng.shuffle(warm_order)
            functions = {"sequential": bootstrap_means_sequential, "vectorized": bootstrap_means_vectorized}
            for warm_index, method in enumerate(warm_order):
                functions[method](differences, index_batches(n, b, seed + 1000 + warm_index, batch_size=256))
            seq_times, vec_times, deltas = [], [], []
            order = ["sequential", "vectorized"] * (measured_runs // 2)
            if measured_runs % 2:
                order.append("sequential")
            rng.shuffle(order)
            for run in range(measured_runs):
                run_seed = seed + run + 100000
                outputs = {}
                for method in (order[run], "vectorized" if order[run] == "sequential" else "sequential"):
                    start = time.perf_counter()
                    outputs[method] = functions[method](differences, index_batches(n, b, run_seed, batch_size=256))
                    elapsed = time.perf_counter() - start
                    (seq_times if method == "sequential" else vec_times).append(elapsed)
                seq, vec = outputs["sequential"], outputs["vectorized"]
                deltas.append(float(np.max(np.abs(seq - vec))))
                pairs.append({
                    "participants": n, "bootstrap_replicates": b, "seed": run_seed,
                    "first": order[run], "sequential_seconds": seq_times[-1],
                    "vectorized_seconds": vec_times[-1], "max_abs_error": deltas[-1],
                })
            if not np.isfinite(deltas).all() or max(deltas) > 1e-12:
                raise RuntimeError("Sequential/vectorized bootstrap equivalence tolerance exceeded")
            seq_med, vec_med = statistics.median(seq_times), statistics.median(vec_times)
            speedup = _speedup_summary(np.asarray(seq_times) / np.asarray(vec_times), seed + n + b)
            memory_sequential = _measure_peak_memory(n, b, seed + 200001, "sequential")
            memory_vectorized = _measure_peak_memory(n, b, seed + 200001, "vectorized")
            seq_q1, seq_q3 = np.quantile(seq_times, [0.25, 0.75], method="linear")
            vec_q1, vec_q3 = np.quantile(vec_times, [0.25, 0.75], method="linear")
            rows.append({
                "participants": n, "bootstrap_replicates": b, "measured_pairs": measured_runs,
                "warmup_runs_per_implementation": warmup_runs,
                "execution_order_balanced": measured_runs % 2 == 0,
                "timed_scope": "bootstrap kernel including resampling index generation; excludes fabricated participant-vector generation",
                "sequential_median_seconds": seq_med, "vectorized_median_seconds": vec_med,
                "sequential_iqr_seconds": float(seq_q3 - seq_q1),
                "vectorized_iqr_seconds": float(vec_q3 - vec_q1),
                "sequential_p95_seconds": float(np.quantile(seq_times, 0.95)),
                "vectorized_p95_seconds": float(np.quantile(vec_times, 0.95)),
                "paired_speedup_median_seq_over_vec": speedup["median"],
                "paired_speedup_ci95": [speedup["ci95_low"], speedup["ci95_high"]],
                "memory_sequential": memory_sequential,
                "memory_vectorized": memory_vectorized,
                "max_abs_equivalence_error": max(deltas), "data_status": "fabricated benchmark workload",
            })
    destination = output / "benchmark"
    destination.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(pairs).to_csv(destination / "paired_timings.csv", index=False)
    pd.DataFrame(rows).to_csv(destination / "bootstrap_benchmark.csv", index=False)
    benchmark_figure(rows, destination / "figures")
    bundle = {"bundle_version": "ai-loss-e2-result-v1", "run_id": "benchmark-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"), "execution_mode": "benchmark", "data_status": "fabricated workload; not real-dataset performance", "dataset_provenance": {"sha256": None, "workload": "generated deterministically in memory"}, "configuration_checksum": _profile_sha256(), "code_version": _code_version(), "environment": _environment(), "random_seeds": {"benchmark": seed}, "benchmark": rows}
    write_result_bundle(bundle, destination / "result_bundle.json")
    return {"mode": "benchmark", "output": str(destination), "cases": len(rows), "max_abs_equivalence_error": max((float(row["max_abs_equivalence_error"]) for row in rows), default=0.0)}


def run_empirical(input_path: str, manifest_path: str, output: Path, reps: int, seed: int) -> dict[str, object]:
    import yaml
    profile_path = ROOT / "configs" / "profiles" / "ai_loss_e2.yaml"
    profile = yaml.safe_load(profile_path.read_text(encoding="utf-8"))
    if profile["profile"].get("protocol_status") != "approved" or profile["profile"].get("empirical_execution_enabled") is not True:
        raise GovernanceError("Repository profile remains draft/disabled; empirical execution requires approved methodology")
    evidence = validate_empirical_manifest(input_path, manifest_path)
    if evidence["manifest"]["source_commit"] != profile["profile"]["source_commit"]:
        raise GovernanceError("Manifest source commit differs from the audited source revision")
    before = evidence["dataset_sha256"]
    loaded = load_e2_csv(input_path)
    after = sha256_file(input_path)
    if before != after:
        raise GovernanceError("Input checksum changed while it was being read; empirical run stopped")
    scored = score_e2(loaded.respondents)
    bundle = {
        "bundle_version": "ai-loss-e2-result-v1", "run_id": "empirical-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
        "execution_mode": "empirical", "dataset_provenance": {"release": evidence["manifest"]["dataset_release"], "source_repository_url": evidence["manifest"]["source_repository_url"], "source_commit": evidence["manifest"]["source_commit"], "dataset_sha256": before},
        "protocol_version": evidence["manifest"]["protocol_version"], "code_version": _code_version(), "configuration_checksum": _profile_sha256(), "environment": _environment(),
        "random_seeds": {"bootstrap": seed}, "sample_flow": loaded.audit, "measurement_diagnostics": score_diagnostics(scored),
        "paired_mourning": paired_contrasts(scored, "mourn", reps=reps, seed=seed),
        "paired_disappointment": paired_contrasts(scored, "disap", reps=reps, seed=seed),
        "friedman_mourning": friedman_omnibus(scored, "mourn"),
        "ordinal_sensitivity_feasibility": ordinal_model_feasibility(),
        "source_method_reference_port": source_ancova(scored), "secondary_frequency_model": frequency_association(scored),
    }
    bundle = apply_empirical_disclosure_control(bundle)
    destination = output / "empirical"
    write_result_bundle(bundle, destination / "result_bundle.json")
    return {"mode": "empirical", "output": str(destination), "n_input": loaded.audit["n_input"], "n_eligible": loaded.audit["n_eligible"]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("fixture", "benchmark", "empirical"))
    parser.add_argument("--input", help="Explicit local, approved CSV path; required only for empirical mode")
    parser.add_argument("--manifest", help="Governance/provenance manifest; required only for empirical mode")
    parser.add_argument("--output", default=str(ROOT / "results" / "ai_loss_e2"))
    parser.add_argument("--participants", default="100,500,1000,5000")
    parser.add_argument("--replicates", default="1000,5000,10000")
    parser.add_argument("--measured-runs", type=int, default=100)
    parser.add_argument("--warmup-runs", type=int, default=20)
    parser.add_argument("--fixture-n", type=int, default=24)
    parser.add_argument("--bootstrap-reps", type=int, default=5000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--memory-worker", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--memory-implementation", choices=("sequential", "vectorized"), help=argparse.SUPPRESS)
    parser.add_argument("--memory-n", type=int, default=0, help=argparse.SUPPRESS)
    parser.add_argument("--memory-replicates", type=int, default=0, help=argparse.SUPPRESS)
    parser.add_argument("--memory-seed", type=int, default=0, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.memory_worker:
        result = _memory_worker(args.memory_n, args.memory_replicates, args.memory_seed, args.memory_implementation)
        print(json.dumps(result, sort_keys=True))
        return 0
    if args.mode is None:
        parser.error("--mode is required unless running the internal memory profiler")
    output = Path(args.output)
    try:
        if args.mode == "fixture":
            result = run_fixture(output, args.fixture_n, args.bootstrap_reps, args.seed)
        elif args.mode == "benchmark":
            result = run_benchmark(output, [int(x) for x in args.participants.split(",")], [int(x) for x in args.replicates.split(",")], args.seed, args.measured_runs, args.warmup_runs)
        else:
            if not args.input or not args.manifest:
                raise GovernanceError("Empirical mode requires explicit --input and --manifest")
            result = run_empirical(args.input, args.manifest, output, args.bootstrap_reps, args.seed)
        print(json.dumps(result, sort_keys=True))
        return 0
    except (GovernanceError, ValueError, FileNotFoundError) as exc:
        # Error text contains no raw respondent values or participant identifiers.
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
