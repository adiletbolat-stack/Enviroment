"""Entry point for E2 technical validation, empirical analysis, and benchmarking."""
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
from src.analysis.empirical_sensitivity import condition_descriptives, robustness_sensitivity
from src.analysis.ordinal_sensitivity import ordinal_model_feasibility
from src.analysis.repeated_measures import long_to_wide, wide_to_long
from src.datasets.ai_loss.e2 import (
    CONDITIONS, INTERNAL_ROW_INDEX, OBSERVABLE_PROFILE, VERIFIED_PROFILE,
    inspect_e2_csv, load_e2_csv, prepare_frame,
)
from src.datasets.provenance import GovernanceError, sha256_file, validate_empirical_manifest
from src.measurements.ai_loss_e2 import score_diagnostics, score_e2
from src.reporting.research_figures import (
    benchmark_figure, condition_summary_figure, estimator_comparison_figure,
    fixture_contrast_figure, paired_contrast_forest_figure, robustness_comparison_figure,
)
from src.reporting.result_bundle import (
    apply_empirical_disclosure_control, apply_sensitivity_disclosure_control,
    write_aggregate_artifacts, write_result_bundle,
)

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


def _configured_dataset_path() -> str:
    import yaml
    profile = yaml.safe_load((ROOT / "configs" / "profiles" / "ai_loss_e2.yaml").read_text(encoding="utf-8"))["profile"]
    return str(ROOT / profile["source_data_path"])


def _configured_analysis_parameters() -> tuple[int, int, int, float]:
    import yaml
    profile = yaml.safe_load((ROOT / "configs" / "profiles" / "ai_loss_e2.yaml").read_text(encoding="utf-8"))["profile"]
    return (int(profile["bootstrap"]["replicates"]), int(profile["bootstrap"]["seed"]),
            int(profile["bootstrap_batch_size"]), float(profile["inference"]["alpha"]))


def _assert_technical_execution_ready(profile: dict[str, object]) -> None:
    if profile.get("protocol_status") != "researcher_approved_frozen":
        raise GovernanceError("The researcher-approved protocol is not frozen")
    if profile.get("technical_execution_ready") is not True:
        raise GovernanceError("The empirical pipeline is not technically ready")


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
            for item in (1, 2):
                value = float((i * 7 + condition_index * 11 + item * 3) % 101)
                row[f"mourn_{item}_{condition}_1"] = value
        rows.append(row)
    return pd.DataFrame(rows)


def _observable_fixture(n: int = 24) -> pd.DataFrame:
    """Fabricated rows matching the actual 20-column source allowlist."""
    return _fixture(n).drop(columns=["participant_key", "ai_companion_eligible", "study_population_eligible"])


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


def run_fixture(output: Path, n: int, reps: int, seed: int, batch_size: int, alpha: float) -> dict[str, object]:
    raw = _fixture(n)
    prepared = prepare_frame(raw)
    scored = score_e2(prepared.respondents)
    long = wide_to_long(scored)
    roundtrip = long_to_wide(long)
    contrasts = paired_contrasts(scored, "mourn", reps=reps, seed=seed, batch_size=batch_size, alpha=alpha)
    # Small hand-checkable parity/equivalence check on fabricated resampling indices.
    diffs = np.array([1.0, -2.0, 3.0, 4.0])
    seq = bootstrap_means_sequential(diffs, index_batches(len(diffs), 100, seed, batch_size=17))
    vec = bootstrap_means_vectorized(diffs, index_batches(len(diffs), 100, seed, batch_size=17))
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
        "paired_mourning": contrasts,
        "friedman_mourning": friedman_omnibus(scored, "mourn"),
        "ordinal_sensitivity_feasibility": ordinal_model_feasibility(),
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


def run_empirical(
    input_path: str, manifest_path: str, output: Path,
    reps: int | None = None, seed: int | None = None,
) -> dict[str, object]:
    import yaml
    profile_path = ROOT / "configs" / "profiles" / "ai_loss_e2.yaml"
    profile = yaml.safe_load(profile_path.read_text(encoding="utf-8"))
    settings = profile["profile"]
    _assert_technical_execution_ready(settings)
    parameters = settings["bootstrap"]
    batch_size = int(settings["bootstrap_batch_size"])
    alpha = float(settings["inference"]["alpha"])
    reps = int(parameters["replicates"]) if reps is None else reps
    seed = int(parameters["seed"]) if seed is None else seed
    if reps != int(parameters["replicates"]) or seed != int(parameters["seed"]):
        raise GovernanceError("Analysis parameters must match the versioned approved profile")
    cohort_profile = str(settings["analysis_cohort_profile"])
    evidence = validate_empirical_manifest(input_path, manifest_path, expected_cohort_profile=cohort_profile)
    before = evidence["dataset_sha256"]
    loaded = load_e2_csv(input_path, profile=cohort_profile)
    after = sha256_file(input_path)
    if before != after:
        raise GovernanceError("Input checksum changed while it was being read; empirical run stopped")
    scored = score_e2(loaded.respondents)
    implementation_equivalence = {}
    for offset, condition in enumerate(condition for condition in CONDITIONS if condition != "aicomp"):
        pair = scored[["mourn_aicomp", f"mourn_{condition}"]].dropna()
        differences = (pair["mourn_aicomp"] - pair[f"mourn_{condition}"]).to_numpy(dtype=float)
        if len(differences) < 2:
            implementation_equivalence[condition] = {"status": "insufficient_pairs"}
            continue
        # Re-create the deterministic index stream for each kernel. Keeping a
        # list would retain every participant index (O(Bn)) and defeat the
        # bounded-batch memory characteristic being checked here.
        sequential = bootstrap_means_sequential(
            differences, index_batches(len(differences), reps, seed + offset, batch_size),
        )
        vectorized = bootstrap_means_vectorized(
            differences, index_batches(len(differences), reps, seed + offset, batch_size),
        )
        max_error = float(np.max(np.abs(sequential - vectorized)))
        implementation_equivalence[condition] = {
            "status": "equivalent" if np.allclose(sequential, vectorized, atol=1e-12, rtol=1e-12) else "mismatch",
            "resamples": reps, "seed": seed + offset, "max_absolute_difference": max_error,
            "tolerance": 1e-12,
        }
        if implementation_equivalence[condition]["status"] != "equivalent":
            raise RuntimeError(f"Sequential/vectorized bootstrap mismatch for contrast {condition}")
    robustness = robustness_sensitivity(
        scored, replicate_counts=tuple(int(x) for x in settings["robustness"]["bootstrap_replicates"]),
        seeds=tuple(int(x) for x in settings["robustness"]["seeds"]),
        batch_size=batch_size, alpha=alpha,
    )
    bundle = {
        "bundle_version": "ai-loss-e2-result-v1", "run_id": "empirical-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
        "execution_mode": "empirical", "dataset_provenance": {"release": evidence["manifest"]["dataset_release"], "source_repository_url": evidence["manifest"]["source_repository_url"], "source_commit": evidence["manifest"].get("source_commit"), "source_commit_dataset_match": "unverified", "dataset_sha256": before},
        "external_status": evidence["manifest"].get("external_status", {}),
        "protocol_version": evidence["manifest"]["protocol_version"], "code_version": _code_version(), "configuration_checksum": _profile_sha256(), "environment": _environment(),
        "protocol_sha256": evidence["manifest"]["protocol_sha256"],
        "analysis_metadata": {
            "analysis_timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "bootstrap_replicates": reps, "bootstrap_batch_size": batch_size,
            "confidence_level": float(parameters["confidence"]), "alpha": alpha,
            "random_seed": seed, "screening_profile": loaded.audit["screening_profile"],
            "cohort_definition": loaded.audit["cohort_definition"],
            "source_records_are_verified_unique_participants": loaded.audit["source_records_are_verified_unique_participants"],
        },
        "random_seeds": {"bootstrap": seed}, "sample_flow": loaded.audit, "measurement_diagnostics": score_diagnostics(scored),
        "condition_descriptives": condition_descriptives(scored, "mourn", reps=reps, seed=seed, batch_size=batch_size, alpha=alpha),
        "paired_mourning": paired_contrasts(scored, "mourn", reps=reps, seed=seed, batch_size=batch_size, alpha=alpha),
        "friedman_mourning": friedman_omnibus(scored, "mourn"),
        "robustness": robustness,
        "implementation_equivalence": implementation_equivalence,
        "sample_selection_sensitivity": {
            "available_profile": "observable_screening",
            "verified_original_eligibility": "not estimable from supplied file; required custodian eligibility fields are absent",
            "scope": "observable screening does not establish source-study residence or AI-companion eligibility",
        },
        "missingness_reporting": _missingness_reporting(scored),
        "source_study_mapping_note": "Secondary reproduction; verify exact final-paper mapping before interpretation.",
    }
    bundle = apply_empirical_disclosure_control(bundle)
    destination = output / "empirical"
    bundle_path = write_result_bundle(bundle, destination / "result_bundle.json")
    aggregate_artifacts = write_aggregate_artifacts(bundle, destination / "artifacts")
    figures = destination / "figures"
    condition_summary_figure(bundle["condition_descriptives"], figures, synthetic=False)
    paired_contrast_forest_figure(bundle["paired_mourning"], figures, synthetic=False)
    robustness_comparison_figure(bundle["robustness"], figures, synthetic=False)
    return {"mode": "empirical", "output": str(destination), "result_bundle": str(bundle_path),
            "aggregate_artifacts": aggregate_artifacts, "figures": str(figures),
            "n_input": loaded.audit["n_input"], "n_eligible": loaded.audit["n_eligible"]}


def _missingness_reporting(scored: pd.DataFrame) -> dict[str, object]:
    """Describe whether the paired and complete-block cohorts differ, without counts."""
    condition_columns = [f"mourn_{condition}" for condition in CONDITIONS]
    complete_block = scored[condition_columns].notna().all(axis=1)
    contrast_masks = [
        scored["mourn_aicomp"].notna() & scored[f"mourn_{condition}"].notna()
        for condition in CONDITIONS if condition != "aicomp"
    ]
    same_cohort = all(mask.equals(complete_block) for mask in contrast_masks)
    if same_cohort:
        status = "same_cohort_no_missingness_comparison"
        interpretation = (
            "Contrast-specific complete pairs and complete seven-condition blocks contain the same records; "
            "no alternative missingness-based cohort is available. This does not assess robustness to missing-data mechanisms."
        )
    else:
        status = "complete_block_selection_sensitivity_available"
        interpretation = (
            "Contrast-specific complete pairs and complete seven-condition blocks differ; the reported comparison "
            "is a sample-selection sensitivity and does not assess robustness to missing-data mechanisms."
        )
    return {
        "status": status,
        "all_seven_condition_scores_complete": bool(complete_block.all()),
        "contrast_and_complete_block_cohorts_identical": bool(same_cohort),
        "interpretation": interpretation,
    }


def _validated_scored_input(input_path: str, manifest_path: str):
    """Validate technical inputs before loading; return a locally scored cohort."""
    import yaml
    profile_path = ROOT / "configs" / "profiles" / "ai_loss_e2.yaml"
    profile = yaml.safe_load(profile_path.read_text(encoding="utf-8"))["profile"]
    _assert_technical_execution_ready(profile)
    cohort_profile = str(profile["analysis_cohort_profile"])
    evidence = validate_empirical_manifest(input_path, manifest_path, expected_cohort_profile=cohort_profile)
    before = evidence["dataset_sha256"]
    loaded = load_e2_csv(input_path, profile=cohort_profile)
    if sha256_file(input_path) != before:
        raise GovernanceError("Input checksum changed while it was being read; processing stopped")
    scored = score_e2(loaded.respondents)
    return profile, evidence, loaded, scored


def run_inspect(input_path: str) -> dict[str, object]:
    """Inspect file metadata/schema only; output contains no header names or rows."""
    inspected = inspect_e2_csv(input_path)
    import yaml
    profile = yaml.safe_load((ROOT / "configs" / "profiles" / "ai_loss_e2.yaml").read_text(encoding="utf-8"))["profile"]
    expected = profile["expected_source_metadata"]
    expected_matches = {
        "data_rows": inspected.n_rows == int(expected["records"]),
        "columns": inspected.n_columns == int(expected["columns"]),
        "sha256": inspected.sha256.lower() == str(expected["sha256"]).lower(),
    }
    supplied_path = Path(input_path)
    try:
        display_path = supplied_path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        display_path = supplied_path.name
    return {
        "mode": "inspect", "path": display_path, "sha256": inspected.sha256,
        "data_rows": inspected.n_rows, "columns": inspected.n_columns,
        "observable_required_columns_present": inspected.required_columns_present,
        "required_allowlist_columns_missing": len(inspected.missing_required_columns),
        "extra_source_columns_excluded_before_load": inspected.extra_source_columns,
        "duplicate_header_count": len(inspected.duplicate_headers),
        "encoding_valid": inspected.encoding_valid,
        "schema_compatible": inspected.observable_screening_compatible,
        "observable_screening_compatible": inspected.observable_screening_compatible,
        "verified_original_eligibility_compatible": inspected.verified_original_eligibility_compatible,
        "data_use_authorization": "unresolved; inspect does not evaluate authorization",
        "expected_metadata_matches": expected_matches,
    }


def run_validate(output: Path | None = None) -> dict[str, object]:
    """Validate both schemas and the full aggregate pipeline on fabricated data."""
    prepared = prepare_frame(_observable_fixture(), profile=OBSERVABLE_PROFILE)
    scored = score_e2(prepared.respondents)
    long = wide_to_long(scored)
    restored = long_to_wide(long)
    reps, seed, batch_size, alpha = _configured_analysis_parameters()
    contrasts = paired_contrasts(scored, "mourn", reps=reps, seed=seed, batch_size=batch_size, alpha=alpha)
    descriptives = condition_descriptives(scored, reps=reps, seed=seed, batch_size=batch_size, alpha=alpha)
    robustness = robustness_sensitivity(
        scored, replicate_counts=(1000, 5000, 10000), seeds=(42, 123, 2026),
        batch_size=batch_size, alpha=alpha,
    )
    observable_complete = (
        INTERNAL_ROW_INDEX in scored.columns
        and len(contrasts["results"]) == 6
        and len(descriptives["conditions"]) == 7
        and len(restored) == len(scored)
        and robustness["complete_seven_condition_blocks"]["n_complete_blocks"] == len(scored)
    )
    if not observable_complete:
        raise RuntimeError("Observable-schema synthetic end-to-end validation failed")
    diagnostics = score_diagnostics(scored)
    artifact_status = None
    if output is not None:
        destination = output / "synthetic_validation"
        figures = destination / "figures"
        condition_summary_figure(descriptives, figures, synthetic=True)
        paired_contrast_forest_figure(contrasts, figures, synthetic=True)
        robustness_comparison_figure(robustness, figures, synthetic=True)
        fixture_bundle = {
            "bundle_version": "ai-loss-e2-result-v1", "run_id": "synthetic-validation",
            "execution_mode": "fixture", "data_status": "fabricated synthetic validation; not empirical data",
            "dataset_provenance": {"dataset_sha256": None, "source_schema_columns": len(_observable_fixture().columns), "fixture_records": len(scored)},
            "sample_flow": prepared.audit, "condition_descriptives": descriptives,
            "paired_mourning": contrasts, "measurement_diagnostics": diagnostics,
            "robustness": robustness,
            "analysis_metadata": {
                "protocol_version": "ai-loss-e2-protocol-v1.2", "configuration_checksum": _profile_sha256(),
                "code_version": _code_version(), "environment": _environment(),
                "random_seeds": {"primary_bootstrap": seed, "sensitivity": [42, 123, 2026]},
                "bootstrap_replicates": reps, "bootstrap_batch_size": batch_size,
                "confidence_level": 0.95, "fixture_only": True,
            },
        }
        bundle_path = write_result_bundle(fixture_bundle, destination / "result_bundle.json")
        artifact_status = write_aggregate_artifacts(fixture_bundle, destination / "artifacts")
        artifact_status["result_bundle"] = str(bundle_path)
        artifact_status["figures"] = str(figures)
    return {
        "mode": "validate", "data_status": "fabricated synthetic fixture; not empirical evidence",
        "schema_profile": OBSERVABLE_PROFILE,
        "fixture_source_columns": len(_observable_fixture().columns),
        "fixture_rows": int(len(prepared.respondents)), "eligible_fixture_rows": prepared.audit["n_eligible"],
        "outcome_conditions": len(CONDITIONS), "primary_contrasts": len(contrasts["results"]),
        "paired_t_and_holm": "computed", "cohen_dz": "computed", "wilcoxon": "computed",
        "friedman": friedman_omnibus(scored, "mourn"),
        "bootstrap_sensitivity_settings": list(robustness["bootstrap_settings"]),
        "population_eligibility": prepared.audit["population_eligibility"],
        "ai_companion_eligibility": prepared.audit["ai_companion_eligibility"],
        "source_rows_claimed_unique_participants": prepared.audit["source_records_are_verified_unique_participants"],
        "validation": "passed",
        "measurement_diagnostics": diagnostics,
        "aggregate_artifacts": artifact_status,
    }


def run_prepare(input_path: str, manifest_path: str) -> dict[str, object]:
    profile, evidence, loaded, scored = _validated_scored_input(input_path, manifest_path)
    return {
        "mode": "prepare", "status": "input prepared in memory; no participant-level file written",
        "dataset_sha256": evidence["dataset_sha256"], "protocol_version": profile["protocol_version"],
        "input_records": loaded.audit["n_input"] if loaded.audit["n_input"] >= 10 else "<10",
        "eligible_records": loaded.audit["n_eligible"] if loaded.audit["n_eligible"] >= 10 else "<10",
        "valid_mourning_scores_by_condition": {
            condition: (int(scored[f"mourn_{condition}"].notna().sum())
                        if int(scored[f"mourn_{condition}"].notna().sum()) >= 10 else "<10")
            for condition in CONDITIONS
        },
    }


def run_sensitivity(input_path: str, manifest_path: str, output: Path) -> dict[str, object]:
    profile, evidence, loaded, scored = _validated_scored_input(input_path, manifest_path)
    settings = profile["robustness"]
    result = robustness_sensitivity(
        scored, replicate_counts=tuple(int(x) for x in settings["bootstrap_replicates"]),
        seeds=tuple(int(x) for x in settings["seeds"]),
        batch_size=int(profile["bootstrap_batch_size"]), alpha=float(profile["inference"]["alpha"]),
    )
    bundle = {
        "bundle_version": "ai-loss-e2-sensitivity-v1", "run_id": "sensitivity-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
        "execution_mode": "sensitivity", "dataset_provenance": {"dataset_sha256": evidence["dataset_sha256"]},
        "protocol_version": profile["protocol_version"], "code_version": _code_version(),
        "configuration_checksum": _profile_sha256(), "environment": _environment(),
        "analysis_metadata": {
            "analysis_timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "bootstrap_replicates": settings["bootstrap_replicates"], "random_seeds": settings["seeds"],
            "batch_size": int(profile["bootstrap_batch_size"]),
        },
        "sample_flow": loaded.audit, "robustness": result,
    }
    bundle = apply_sensitivity_disclosure_control(bundle)
    destination = output / "sensitivity" / "result_bundle.json"
    write_result_bundle(bundle, destination)
    return {"mode": "sensitivity", "output": str(destination), "status": "completed under technical readiness checks"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("inspect", "validate", "prepare", "analyze", "sensitivity", "fixture", "benchmark", "empirical"))
    parser.add_argument("--input", help="Local E2 CSV path; defaults to the path in the versioned profile")
    parser.add_argument("--manifest", help="Governance/provenance manifest; required only for empirical mode")
    parser.add_argument("--output", default=str(ROOT / "results" / "ai_loss_e2"))
    parser.add_argument("--participants", default="100,500,1000,5000")
    parser.add_argument("--replicates", default="1000,5000,10000")
    parser.add_argument("--measured-runs", type=int, default=100)
    parser.add_argument("--warmup-runs", type=int, default=20)
    parser.add_argument("--fixture-n", type=int, default=24)
    parser.add_argument("--bootstrap-reps", type=int)
    parser.add_argument("--seed", type=int)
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
    input_path = args.input or _configured_dataset_path()
    default_reps, default_seed, batch_size, alpha = _configured_analysis_parameters()
    try:
        if args.mode == "inspect":
            result = run_inspect(input_path)
        elif args.mode == "validate":
            result = run_validate(output)
        elif args.mode == "fixture":
            result = run_fixture(output, args.fixture_n,
                                 default_reps if args.bootstrap_reps is None else args.bootstrap_reps,
                                 default_seed if args.seed is None else args.seed, batch_size, alpha)
        elif args.mode == "benchmark":
            result = run_benchmark(output, [int(x) for x in args.participants.split(",")], [int(x) for x in args.replicates.split(",")], args.seed or 42, args.measured_runs, args.warmup_runs)
        else:
            if not args.manifest:
                raise GovernanceError("Empirical mode requires explicit --input and --manifest")
            if args.mode in ("analyze", "empirical"):
                result = run_empirical(input_path, args.manifest, output, args.bootstrap_reps, args.seed)
            elif args.mode == "prepare":
                result = run_prepare(input_path, args.manifest)
            else:
                result = run_sensitivity(input_path, args.manifest, output)
        print(json.dumps(result, sort_keys=True))
        return 0
    except (GovernanceError, ValueError, FileNotFoundError) as exc:
        # Error text contains no raw respondent values or participant identifiers.
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
