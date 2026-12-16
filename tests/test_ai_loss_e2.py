from __future__ import annotations

import json
import warnings

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from src.ai_loss_e2_cli import _fixture, run_benchmark, run_empirical
from src.analysis.bootstrap import bootstrap_means_sequential, bootstrap_means_vectorized, index_batches, percentile_ci
from src.analysis.multiplicity import holm_adjust
from src.analysis.paired_inference import friedman_omnibus, paired_contrasts
from src.analysis.repeated_measures import long_to_wide, wide_to_long
from src.datasets.ai_loss.e2 import E2SchemaError, CONDITIONS, ITEM_COLUMNS, prepare_frame
from src.datasets.provenance import GovernanceError, sha256_file, validate_empirical_manifest
from src.measurements.ai_loss_e2 import score_e2
from src.reporting.result_bundle import apply_empirical_disclosure_control, write_result_bundle


def test_fixture_schema_and_scoring_are_deterministic():
    prepared = prepare_frame(_fixture(5))
    scored = score_e2(prepared.respondents)
    assert prepared.audit["n_input"] == 5
    assert prepared.audit["n_eligible"] == 5
    # Hand calculation: TEST-0000, AI mourning items are 3 and 6.
    assert scored.loc[0, "mourn_aicomp"] == 4.5
    assert scored.loc[0, "disap_aicomp"] == 9.5


def test_screening_exclusions_are_aggregate_and_sequential():
    frame = _fixture(5)
    frame.loc[0, "Finished"] = 0
    frame.loc[1, "att_1"] = 1
    frame.loc[2, "Q_RecaptchaScore"] = 0.5
    frame.loc[3, "ai_companion_eligible"] = 0
    frame.loc[4, "study_population_eligible"] = 0
    result = prepare_frame(frame)
    assert result.audit["n_eligible"] == 0
    assert result.audit["exclusions_sequential"] == {
        "incomplete": 1, "attention": 1, "bot_score": 1,
        "duplicate": 0, "comprehension": 0, "companion_eligibility": 1, "study_population": 1,
    }
    assert "participant_key" not in result.audit


def test_strict_allowlist_rejects_identifiers_and_unexpected_fields():
    frame = _fixture(2)
    with pytest.raises(E2SchemaError, match="Identifier-like"):
        prepare_frame(frame.assign(prolific_id="sensitive"))
    with pytest.raises(E2SchemaError, match="Schema mismatch"):
        prepare_frame(frame.assign(unreviewed_free_text="not allowed"))


def test_duplicate_participant_and_bad_scale_are_rejected():
    frame = _fixture(3)
    frame.loc[1, "participant_key"] = frame.loc[0, "participant_key"]
    with pytest.raises(E2SchemaError, match="Duplicate internal"):
        prepare_frame(frame)


def test_nonfinite_frequency_is_rejected():
    frame = _fixture(2)
    frame.loc[0, "freq_app"] = np.inf
    with pytest.raises(E2SchemaError, match="Non-finite"):
        prepare_frame(frame)
    frame = _fixture(3)
    frame.loc[0, ITEM_COLUMNS[0]] = 101
    with pytest.raises(E2SchemaError, match="outside configured scale"):
        prepare_frame(frame)


def test_screening_values_are_nonmissing_and_custodian_flags_are_binary():
    frame = _fixture(2)
    frame.loc[0, "att_1"] = np.nan
    with pytest.raises(E2SchemaError, match="must be non-missing"):
        prepare_frame(frame)
    frame = _fixture(2)
    frame["study_population_eligible"] = frame["study_population_eligible"].astype(float)
    frame.loc[0, "study_population_eligible"] = 0.5
    with pytest.raises(E2SchemaError, match="only 0 or 1"):
        prepare_frame(frame)


def test_missing_item_does_not_become_zero():
    frame = _fixture(3)
    frame.loc[0, "mourn_1_aicomp_1"] = np.nan
    scored = score_e2(prepare_frame(frame).respondents)
    assert np.isnan(scored.loc[0, "mourn_aicomp"])
    assert scored.loc[0, "mourn_app"] == (14 + 17) / 2


def test_wide_long_roundtrip_preserves_pairs_and_missing_conditions():
    scored = score_e2(prepare_frame(_fixture(6)).respondents)
    scored.loc[0, "mourn_pet"] = np.nan
    long = wide_to_long(scored)
    assert len(long) == 6 * 7
    assert not long.duplicated(["participant_key", "condition"]).any()
    assert long.loc[(long.participant_key == "TEST-0000") & (long.condition == "pet"), "mourning"].isna().all()
    roundtrip = long_to_wide(long)
    assert len(roundtrip) == 6
    assert np.isnan(roundtrip.loc[0, "mourn_pet"])
    incomplete = long.loc[~((long.participant_key == "TEST-0000") & (long.condition == "car"))]
    restored = long_to_wide(incomplete)
    assert np.isnan(restored.loc[0, "mourn_car"])


def test_paired_estimand_uses_ai_minus_condition_and_friedman_blocks():
    frame = pd.DataFrame({"mourn_aicomp": [5.0, 7.0, 9.0], "mourn_app": [3.0, 6.0, 8.0]})
    # Supply the other columns required by the six-contrast function.
    for condition in CONDITIONS[2:]:
        frame[f"mourn_{condition}"] = [2.0, 3.0, 4.0]
    result = paired_contrasts(frame, reps=5000, seed=9)
    app = result["results"][0]
    assert app["condition"] == "app"
    assert app["n_paired"] == 3
    assert app["mean_difference_ai_minus_condition"] == pytest.approx(4 / 3)
    assert app["cohen_dz"] == pytest.approx((4 / 3) / np.std([2, 1, 1], ddof=1))
    assert "holm_adjusted_p" in app
    full = score_e2(prepare_frame(_fixture(4)).respondents)
    assert friedman_omnibus(full)["n_complete_blocks"] == 4


def test_constant_and_all_zero_paired_differences_are_explicit():
    all_zero = {"mourn_aicomp": [5.0, 5.0], "mourn_app": [5.0, 5.0]}
    constant = {"mourn_aicomp": [6.0, 7.0], "mourn_app": [5.0, 6.0]}
    for condition in CONDITIONS[2:]:
        all_zero[f"mourn_{condition}"] = [4.0, 3.0]
        constant[f"mourn_{condition}"] = [4.0, 3.0]
    zero_result = paired_contrasts(pd.DataFrame(all_zero), reps=5000, seed=13)["results"][0]
    assert zero_result["paired_t_p"] == 1.0
    assert zero_result["cohen_dz"] is None
    assert zero_result["paired_t"] is None
    assert zero_result["paired_t_ci95"] is None
    assert zero_result["paired_t_status"] == "all_zero_differences; t and CI undefined; p=1 convention"
    constant_result = paired_contrasts(pd.DataFrame(constant), reps=5000, seed=13)["results"][0]
    assert constant_result["paired_t_p"] is None
    assert constant_result["paired_t"] is None
    assert constant_result["paired_t_ci95"] is None
    assert constant_result["paired_t_status"].startswith("constant_nonzero_differences")
    assert constant_result["bootstrap_percentile_ci95"] == pytest.approx([1, 1])
    assert constant_result["holm_adjusted_p"] is None


def test_paired_statistics_match_independent_scipy_reference():
    differences = np.array([-3.0, 1.0, 2.0, 4.0, -1.0])
    frame = {"mourn_aicomp": differences, "mourn_app": np.zeros(len(differences))}
    for condition in CONDITIONS[2:]:
        frame[f"mourn_{condition}"] = np.zeros(len(differences))
    row = paired_contrasts(pd.DataFrame(frame), reps=5000, seed=17)["results"][0]
    reference = stats.ttest_rel(differences, np.zeros_like(differences))
    sd = np.std(differences, ddof=1)
    margin = stats.t.ppf(0.975, len(differences) - 1) * sd / np.sqrt(len(differences))
    assert row["mean_difference_ai_minus_condition"] == pytest.approx(np.mean(differences))
    assert row["median_difference"] == pytest.approx(np.median(differences))
    assert row["sd_paired_difference"] == pytest.approx(sd)
    assert row["cohen_dz"] == pytest.approx(np.mean(differences) / sd)
    assert row["paired_t_df"] == len(differences) - 1
    assert row["paired_t"] == pytest.approx(reference.statistic)
    assert row["paired_t_p"] == pytest.approx(reference.pvalue)
    assert row["paired_t_ci95"] == pytest.approx([np.mean(differences) - margin, np.mean(differences) + margin])
    assert row["wilcoxon_method"] == "approx"
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        reference_wilcoxon = stats.wilcoxon(differences, alternative="two-sided", zero_method="wilcox", correction=False, method="approx").pvalue
    assert row["wilcoxon_signed_rank_p"] == pytest.approx(reference_wilcoxon)


def test_wilcoxon_zero_differences_and_ties_match_scipy_convention():
    differences = np.array([0.0, 1.0, 1.0, -1.0, -1.0, 2.0])
    frame = {"mourn_aicomp": differences, "mourn_app": np.zeros(len(differences))}
    for condition in CONDITIONS[2:]:
        frame[f"mourn_{condition}"] = np.zeros(len(differences))
    row = paired_contrasts(pd.DataFrame(frame), reps=5000, seed=19)["results"][0]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        reference = stats.wilcoxon(differences, alternative="two-sided", zero_method="wilcox", correction=False, method="approx")
    assert row["wilcoxon_signed_rank_p"] == pytest.approx(reference.pvalue)


def test_paired_missing_nonfinite_and_insufficient_cases_are_explicit():
    data = {"mourn_aicomp": [1.0, np.nan, np.inf, 4.0], "mourn_app": [0.0, 2.0, 3.0, 1.0]}
    for condition in CONDITIONS[2:]:
        data[f"mourn_{condition}"] = [0.0, 1.0, 2.0, 3.0]
    result = paired_contrasts(pd.DataFrame(data), reps=5000)["results"]
    assert result[0]["n_paired"] == 2
    assert result[0]["mean_difference_ai_minus_condition"] == pytest.approx(2.0)
    assert result[1]["n_paired"] == 2
    sparse = pd.DataFrame({column: [np.nan] for column in data})
    for condition in CONDITIONS:
        if f"mourn_{condition}" not in sparse:
            sparse[f"mourn_{condition}"] = np.nan
    unavailable = paired_contrasts(sparse, reps=5000)["results"][0]
    assert unavailable["n_paired"] == 0
    assert unavailable["status"] == "insufficient_pairs"
    assert unavailable["holm_adjusted_p"] is None


def test_friedman_uses_only_complete_seven_condition_blocks():
    frame = pd.DataFrame({f"mourn_{condition}": [float(i), np.nan if i == 2 else float(i + 1)] for i, condition in enumerate(CONDITIONS)})
    result = friedman_omnibus(frame)
    assert result["n_complete_blocks"] == 1
    assert result["status"] == "insufficient_complete_blocks"


def test_friedman_all_tied_blocks_have_explicit_convention():
    frame = pd.DataFrame({f"mourn_{condition}": [5.0, 9.0, 12.0] for condition in CONDITIONS})
    result = friedman_omnibus(frame)
    assert result["status"] == "all_tied_blocks; p=1 convention"
    assert result["chi_square"] == 0
    assert result["p_value"] == 1


def test_bootstrap_variants_match_on_same_indices_and_percentile_ci():
    values = np.array([1.0, -2.0, 3.0, 4.0])
    batches = list(index_batches(len(values), 101, seed=42, batch_size=13))
    sequential = bootstrap_means_sequential(values, batches)
    vectorized = bootstrap_means_vectorized(values, batches)
    assert len(sequential) == 101
    np.testing.assert_allclose(sequential, vectorized, atol=1e-12, rtol=1e-12)
    assert percentile_ci(np.array([0.0, 1.0, 2.0, 3.0])) == pytest.approx((0.075, 2.925))


def test_bootstrap_rejects_insufficient_or_nonfinite_data():
    with pytest.raises(ValueError, match="at least two finite"):
        bootstrap_means_vectorized(np.array([np.nan]), [np.array([[0]])])
    with pytest.raises(ValueError, match="5,000"):
        from src.analysis.bootstrap import participant_bootstrap_ci
        participant_bootstrap_ci(np.array([1.0, 2.0]), reps=1000)


def test_holm_matches_hand_calculation_and_validates_inputs():
    result = holm_adjust([0.01, 0.04, 0.03])
    assert result["adjusted_p"] == pytest.approx([0.03, 0.06, 0.06])
    assert result["family_size"] == 3
    with pytest.raises(ValueError, match="p-values"):
        holm_adjust([float("nan")])


def test_frequency_within_between_terms_are_centered_per_participant():
    raw = _fixture(12)
    frequency_columns = [f"freq_{condition}" for condition in CONDITIONS]
    raw.loc[:, frequency_columns] = np.random.default_rng(2026).integers(0, 20, size=(12, len(CONDITIONS)))
    scored = score_e2(prepare_frame(raw).respondents)
    from src.analysis.reference_method import frequency_association
    result = frequency_association(scored)
    assert result["status"] == "ok"
    assert result["n_participants"] == 12
    assert result["n_long_rows"] == 12 * len(CONDITIONS)
    # Independent direct construction verifies the person-mean decomposition.
    frequencies = raw[[f"freq_{condition}" for condition in CONDITIONS]].to_numpy(dtype=float)
    means = frequencies.mean(axis=1)
    within = frequencies - means[:, None]
    np.testing.assert_allclose(within.mean(axis=1), np.zeros(len(raw)), atol=1e-12)
    from src.analysis.repeated_measures import wide_to_long
    import statsmodels.formula.api as smf
    long = wide_to_long(scored)
    long["frequency_between"] = long.groupby("participant_key")["frequency_hours_week"].transform("mean")
    long["frequency_within"] = long["frequency_hours_week"] - long["frequency_between"]
    reference = smf.ols("mourning ~ C(condition) + frequency_between + frequency_within", data=long).fit(
        cov_type="cluster", cov_kwds={"groups": long["participant_key"]}, use_t=True
    )
    assert result["coefficients"]["frequency_within"]["estimate"] == pytest.approx(reference.params["frequency_within"])
    assert result["coefficients"]["frequency_within"]["se_clustered"] == pytest.approx(reference.bse["frequency_within"])


def test_source_reference_outcome_uses_its_own_complete_cases():
    raw = _fixture(12)
    scored = score_e2(prepare_frame(raw).respondents)
    scored.loc[0, "disap_pet"] = np.nan
    from src.analysis.reference_method import source_ancova
    mourning_port = source_ancova(scored, "mourn")
    assert mourning_port["n_long_rows"] == 12 * len(CONDITIONS)
    assert len(mourning_port["coefficient_ci95"]["frequency_hours_week"]) == 2
    assert len(mourning_port["standard_errors"]) == len(mourning_port["coefficients"])
    assert source_ancova(scored, "disap")["n_long_rows"] == 83


def test_empirical_disclosure_controls_block_small_and_suppress_small_counts():
    bundle = {
        "execution_mode": "empirical",
        "sample_flow": {"n_eligible": 20, "n_excluded": 3, "exclusions_sequential": {"attention": 2}},
        "measurement_diagnostics": {"scored_n": 8},
        "paired_mourning": {"results": [{"n_paired": 10} for _ in range(6)]},
        "paired_disappointment": {"results": [{"n_paired": 10} for _ in range(6)]},
        "friedman_mourning": {"n_complete_blocks": 20},
        "secondary_frequency_model": {"n_participants": 20},
        "source_method_reference_port": {"n_participants": 20},
    }
    protected = apply_empirical_disclosure_control(bundle)
    assert protected["sample_flow"]["n_excluded"] == "<10"
    assert protected["sample_flow"]["exclusions_sequential"]["attention"] == "<10"
    assert protected["measurement_diagnostics"]["scored_n"] == "<10"
    assert bundle["sample_flow"]["n_excluded"] == 3
    bundle["paired_mourning"]["results"][0]["n_paired"] = 9
    with pytest.raises(ValueError, match="below the disclosure minimum"):
        apply_empirical_disclosure_control(bundle)


def test_benchmark_smoke_records_balancing_memory_and_reproducibility(tmp_path):
    result = run_benchmark(tmp_path, [8], [12], seed=11, measured_runs=2, warmup_runs=1)
    assert result["cases"] == 1
    benchmark = json.loads((tmp_path / "benchmark" / "result_bundle.json").read_text(encoding="utf-8"))
    row = benchmark["benchmark"][0]
    assert row["measured_pairs"] == 2
    assert row["warmup_runs_per_implementation"] == 1
    assert row["execution_order_balanced"] is True
    assert row["max_abs_equivalence_error"] <= 1e-12
    assert row["memory_sequential"]["captures_native_allocations"] is True
    assert "source_fingerprint_sha256" in benchmark["code_version"]
    assert len(benchmark["code_version"]["source_fingerprint_sha256"]) == 64
    assert "container_memory_limit_bytes" in benchmark["environment"]


def test_result_bundle_rejects_row_level_keys(tmp_path):
    with pytest.raises(ValueError, match="Forbidden row-level"):
        write_result_bundle({"execution_mode": "fixture", "participant_key": "TEST-1"}, tmp_path / "bad.json")
    path = write_result_bundle({"execution_mode": "fixture", "sample_flow": {"n_input": 2}}, tmp_path / "ok.json")
    assert json.loads(path.read_text())["sample_flow"]["n_input"] == 2


def test_empirical_manifest_blocks_pending_fixture_authorization(tmp_path):
    source = tmp_path / "data.csv"
    source.write_text("x\n1\n", encoding="utf-8")
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({
        "dataset_release": "test", "source_repository_url": "https://github.com/Ethical-Intelligence-Lab/ai_loss",
        "source_commit": "commit", "dataset_sha256": "bad", "data_use_authorization": "pending",
        "privacy_review": "pending", "schema_version": "ai-loss-e2-v1.1", "schema_status": "pending",
        "protocol_version": "ai-loss-e2-protocol-v1.1", "protocol_sha256": "0" * 64, "protocol_status": "draft",
        "empirical_execution_approved": False, "authorization_document": "auth.json",
        "protocol_approval_document": "protocol.json",
    }), encoding="utf-8")
    with pytest.raises(GovernanceError, match="human-approved protocol"):
        validate_empirical_manifest(source, manifest)


def test_manifest_requires_distinct_human_approval_records(tmp_path):
    source = tmp_path / "approved_release.csv"
    source.write_text("header\n", encoding="utf-8")
    evidence = tmp_path / "evidence.json"
    dataset_hash = sha256_file(source)
    evidence.write_text(json.dumps({
        "decision": "approved", "dataset_sha256": dataset_hash, "protocol_sha256": "0" * 64,
        "protocol_version": "ai-loss-e2-protocol-v1.1", "approved_by": "test", "approved_at": "test",
        "rights_basis": "test",
    }), encoding="utf-8")
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({
        "dataset_release": "test", "source_repository_url": "https://github.com/Ethical-Intelligence-Lab/ai_loss",
        "source_commit": "test", "dataset_sha256": dataset_hash, "data_use_authorization": "documented",
        "privacy_review": "approved_deidentified_release", "schema_version": "ai-loss-e2-v1.1",
        "schema_status": "approved", "protocol_version": "ai-loss-e2-protocol-v1.1",
        "protocol_sha256": "0" * 64, "protocol_status": "approved", "empirical_execution_approved": True,
        "authorization_document": "evidence.json", "protocol_approval_document": "evidence.json",
    }), encoding="utf-8")
    with pytest.raises(GovernanceError, match="separate records"):
        validate_empirical_manifest(source, manifest)


def test_cli_empirical_mode_stops_at_draft_profile_before_opening_data(tmp_path):
    with pytest.raises(GovernanceError, match="profile remains draft/disabled"):
        run_empirical(str(tmp_path / "does-not-exist.csv"), str(tmp_path / "no-manifest.json"), tmp_path / "out", 5000, 42)


def test_resampling_preserves_participant_pairs_across_batch_boundary():
    left = np.array([2., 7., 11., 17., 23.])
    right = np.array([1., 8., 3., 13., 9.])
    indices = np.vstack(list(index_batches(len(left), 259, seed=100042)))
    expected = (left[indices] - right[indices]).mean(axis=1)
    for method in (bootstrap_means_sequential, bootstrap_means_vectorized):
        batches = list(index_batches(len(left), 259, seed=100042))
        np.testing.assert_array_equal(np.vstack(batches), indices)
        actual = method(left - right, batches)
        np.testing.assert_array_equal(actual, expected)
        np.testing.assert_allclose(percentile_ci(actual), np.percentile(expected, [2.5, 97.5]))
