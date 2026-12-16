"""Family-wise Holm adjustment."""
from __future__ import annotations

import numpy as np
from statsmodels.stats.multitest import multipletests


def holm_adjust(p_values: list[float] | np.ndarray, alpha: float = 0.05) -> dict[str, list[float] | list[bool]]:
    p = np.asarray(p_values, dtype=float)
    if not 0 < alpha < 1 or p.ndim != 1 or len(p) == 0 or not np.isfinite(p).all() or ((p < 0) | (p > 1)).any():
        raise ValueError("p-values must be a non-empty vector in [0, 1]")
    reject, adjusted, _, _ = multipletests(p, alpha=alpha, method="holm")
    return {"raw_p": p.tolist(), "adjusted_p": adjusted.tolist(), "reject": reject.tolist(), "alpha": float(alpha), "method": "holm", "family_size": int(len(p))}
