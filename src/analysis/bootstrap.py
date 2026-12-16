"""Paired participant bootstrap; resampling unit is one participant."""
from __future__ import annotations

from collections.abc import Iterable

import numpy as np


def index_batches(n: int, reps: int, seed: int = 42, batch_size: int = 256):
    if n < 1 or reps < 1 or batch_size < 1:
        raise ValueError("n, reps, and batch_size must be positive")
    rng = np.random.default_rng(seed)
    remaining = reps
    while remaining:
        size = min(batch_size, remaining)
        yield rng.integers(0, n, size=(size, n), dtype=np.int32)
        remaining -= size


def _validate_values(values: np.ndarray) -> np.ndarray:
    x = np.asarray(values, dtype=float)
    if x.ndim != 1 or len(x) < 2 or not np.isfinite(x).all():
        raise ValueError("Bootstrap needs at least two finite paired differences")
    return x


def _checked_batches(x: np.ndarray, batches: Iterable[np.ndarray]):
    found = False
    for raw_batch in batches:
        batch = np.asarray(raw_batch, dtype=np.int64)
        if batch.ndim != 2 or batch.shape[1] != len(x):
            raise ValueError("Resampling batches must have shape (replicates, participants)")
        if batch.size and (batch.min() < 0 or batch.max() >= len(x)):
            raise ValueError("Resampling index out of bounds")
        found = True
        yield batch
    if not found:
        raise ValueError("At least one resampling batch is required")


def bootstrap_means_sequential(values: np.ndarray, batches: Iterable[np.ndarray]) -> np.ndarray:
    x = _validate_values(values)
    return np.fromiter((float(np.mean(x[row])) for batch in _checked_batches(x, batches) for row in batch), dtype=float)


def bootstrap_means_vectorized(values: np.ndarray, batches: Iterable[np.ndarray]) -> np.ndarray:
    x = _validate_values(values)
    estimates = [x[batch].mean(axis=1) for batch in _checked_batches(x, batches)]
    return np.concatenate(estimates)


def percentile_ci(estimates: np.ndarray, alpha: float = 0.05) -> tuple[float, float]:
    vals = np.asarray(estimates, dtype=float)
    if vals.ndim != 1 or len(vals) < 2 or not np.isfinite(vals).all():
        raise ValueError("At least two finite bootstrap estimates are required")
    if not 0 < alpha < 1:
        raise ValueError("alpha must be between 0 and 1")
    low, high = np.quantile(vals, [alpha / 2, 1 - alpha / 2], method="linear")
    return float(low), float(high)


def participant_bootstrap_ci(
    values: np.ndarray, *, reps: int, seed: int,
    batch_size: int, alpha: float,
) -> tuple[float, float]:
    x = np.asarray(values, dtype=float)
    if reps < 2:
        raise ValueError("At least two bootstrap replicates are required")
    estimates = bootstrap_means_vectorized(x, index_batches(len(x), reps, seed, batch_size))
    return percentile_ci(estimates, alpha=alpha)
