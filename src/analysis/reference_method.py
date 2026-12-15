"""Source-code-based port of E2's long-table ANCOVA (not repeated-measures-safe)."""
from __future__ import annotations

import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.anova import anova_lm

from src.analysis.repeated_measures import wide_to_long


def source_ancova(scored: pd.DataFrame, outcome: str = "mourn") -> dict[str, object]:
    """Reproduce the published formula shape for comparison only.

    The source R code uses ordinary ``aov(y ~ frequency + entity)`` on long
    rows, without participant error strata or clustered covariance. This port
    therefore documents that reference specification, not valid paired
    inference. It is intended only for approved empirical runs or fixtures.
    """
    if outcome not in ("mourn", "disap"):
        raise ValueError("outcome must be mourn or disap")
    long = wide_to_long(scored)
    response = "mourning" if outcome == "mourn" else "disappointment"
    # R's source loop fits each outcome separately. Do not let missingness in
    # the other outcome change the rows used by this model.
    data = long[["participant_key", response, "frequency_hours_week", "condition"]].dropna(subset=[response, "frequency_hours_week", "condition"])
    levels = sorted(["aicomp", "app", "brand", "game", "voice", "pet", "car"])
    data["condition"] = pd.Categorical(data["condition"], categories=levels, ordered=False)
    missing_levels = [level for level in levels if not (data["condition"] == level).any()]
    if missing_levels:
        return {"port_label": "source-code-based Python port; not numerically verified against R", "status": "unestimable_missing_condition", "missing_conditions": missing_levels, "n_long_rows": int(len(data)), "n_participants": int(data["participant_key"].nunique())}
    if data[response].nunique() < 2:
        return {"port_label": "source-code-based Python port; not numerically verified against R", "status": "constant_outcome", "n_long_rows": int(len(data)), "n_participants": int(data["participant_key"].nunique())}
    model = smf.ols(f"{response} ~ frequency_hours_week + C(condition, Treatment(reference='aicomp'))", data=data).fit()
    if model.model.rank < model.model.exog.shape[1] or model.df_resid <= 0:
        return {"port_label": "source-code-based Python port; not numerically verified against R", "status": "rank_deficient", "n_long_rows": int(len(data)), "n_participants": int(data["participant_key"].nunique())}
    table = anova_lm(model, typ=1)
    return {
        "port_label": "source-code-based Python port; not numerically verified against R",
        "formula": f"{response} ~ frequency_hours_week + C(condition)",
        "sum_of_squares": "Type I; frequency entered before condition, matching source term order",
        "condition_reference": "aicomp; treatment contrasts (R default factor order for these labels)",
        "n_long_rows": int(len(data)),
        "n_participants": int(data["participant_key"].nunique()),
        "participant_clustered": False,
        "coefficients": {name: float(value) for name, value in model.params.items()},
        "standard_errors": {name: float(value) for name, value in model.bse.items()},
        "coefficient_ci95": {name: [float(value[0]), float(value[1])] for name, value in model.conf_int().iterrows()},
        "residual_df": float(model.df_resid),
        "not_ported_from_source": ["effectsize::eta_squared confidence intervals", "source assumption diagnostics"],
        "terms": {str(index): {"df": float(row["df"]), "F": float(row["F"]), "p": float(row["PR(>F)"])} for index, row in table.iterrows() if index != "Residual"},
    }


def frequency_association(scored: pd.DataFrame, outcome: str = "mourn") -> dict[str, object]:
    """Secondary within/between frequency model with participant-clustered SEs."""
    if outcome not in ("mourn", "disap"):
        raise ValueError("outcome must be mourn or disap")
    long = wide_to_long(scored)
    response = "mourning" if outcome == "mourn" else "disappointment"
    long["frequency_hours_week"] = pd.to_numeric(long["frequency_hours_week"], errors="coerce")
    long["frequency_between"] = long.groupby("participant_key")["frequency_hours_week"].transform("mean")
    long["frequency_within"] = long["frequency_hours_week"] - long["frequency_between"]
    data = long[["participant_key", response, "condition", "frequency_between", "frequency_within"]].dropna()
    if data["participant_key"].nunique() < 2:
        return {"status": "insufficient_participants", "n_participants": int(data["participant_key"].nunique())}
    if data[response].nunique() < 2:
        return {"status": "constant_outcome", "n_participants": int(data["participant_key"].nunique()), "n_long_rows": int(len(data))}
    model = smf.ols(f"{response} ~ C(condition) + frequency_between + frequency_within", data=data).fit(
        cov_type="cluster", cov_kwds={"groups": data["participant_key"]}, use_t=True
    )
    if model.model.rank < model.model.exog.shape[1] or model.df_resid <= 0:
        return {"status": "rank_deficient", "n_participants": int(data["participant_key"].nunique()), "n_long_rows": int(len(data))}
    return {
        "status": "ok", "formula": f"{response} ~ C(condition) + frequency_between + frequency_within",
        "n_participants": int(data["participant_key"].nunique()), "n_long_rows": int(len(data)),
        "cluster_df": int(data["participant_key"].nunique() - 1),
        "frequency_unit": "source-reported hours per week",
        "coefficients": {name: {"estimate": float(model.params[name]), "se_clustered": float(model.bse[name]), "ci95": [float(model.conf_int().loc[name, 0]), float(model.conf_int().loc[name, 1])], "p": float(model.pvalues[name])} for name in ("frequency_between", "frequency_within")},
    }
