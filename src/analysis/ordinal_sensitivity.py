"""Ordinal model capability decision and implemented rank-based fallback."""
from __future__ import annotations

import statsmodels


def ordinal_model_feasibility() -> dict[str, object]:
    """Report current environment limitation rather than fit a false CLMM."""
    # statsmodels 0.14.x exposes ordinal regression for independent observations,
    # but does not provide a maintained cumulative-link mixed model with a
    # respondent random intercept. Do not substitute an independent model.
    return {
        "status": "not_implemented",
        "preferred_model": "cumulative-link mixed model with participant random intercept",
        "available_environment": f"statsmodels {statsmodels.__version__}",
        "reason": "available OrderedModel does not model participant random intercepts; no unsupported dependency added",
        "implemented_sensitivity": ["Friedman complete-block omnibus", "paired Wilcoxon signed-rank per contrast"],
        "comparability": "ordinal-model odds ratios and raw-scale mean differences are distinct estimands",
    }
