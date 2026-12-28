"""Find integer certificates of unique embedding rows from strict token choices."""

from __future__ import annotations

from typing import TYPE_CHECKING

import numpy as np
from ai.inference.experiments.compression.failed.recovery.proof import (
    bounds,
    finish,
    forced,
    slack,
)
from numpy import arange, asarray, float64, int64, ones, vstack, zeros

if TYPE_CHECKING:
    from ai.inference.experiments.compression.failed.recovery.proof import Ints
    from numpy.typing import NDArray

type Reals = NDArray[float64]


class InconclusiveError(ValueError):
    """The search could not prove all the remaining coordinates."""


def estimated_order(matrix: Ints, rhs: Ints) -> Ints:
    """Guess which observed constraints are tight using only the remaining system."""
    k = matrix.shape[1]
    if len(matrix) <= 5 * k:
        return arange(len(matrix), dtype=int64)
    active = arange(len(matrix), dtype=int64)
    for _ in range(16):
        a = asarray(matrix[active], dtype=float64)
        guess = np.linalg.solve(a.T @ a, a.T @ rhs[active])
        gaps = rhs - matrix @ guess
        active = np.flatnonzero(gaps < 0)
        if len(active) < 1.3 * k:
            break
    return np.argsort(gaps, kind="stable")


def _round(values: Reals) -> Ints:
    if not np.isfinite(values).all() or np.abs(values).max() >= 2**62:
        raise ValueError("Invalid certificate proposal")
    return asarray(np.rint(values), dtype=int64)


def _propose(matrix: Ints, rhs: Ints) -> tuple[Ints, Ints] | None:
    """Propose a center and nonnegative integer weights for both signs of each axis."""
    a = asarray(matrix, dtype=float64)
    # The rows of p satisfy p @ a ~= I. Shift each row of +/-p along
    # a positive vector z with z @ a ~= 0 until every entry is nonnegative.
    p = np.linalg.solve(a.T @ a, a.T)
    z = ones(len(matrix))
    for _ in range(200):
        z -= a @ (p @ z)
        if z.min() > 0.2:
            break
        z = np.maximum(z, 0.25)
    else:
        return None
    w = vstack((p, -p))
    w += (-w / z).max(axis=1)[:, None] * z
    w = np.maximum(0.0, w)
    weights = _round(w / w.max(axis=1)[:, None] * (1 << 18))
    return _round(p @ rhs), weights


def _step(matrix: Ints, rhs: Ints) -> dict[int, int]:
    order = estimated_order(matrix, rhs)
    for factor in (5, 6, 8, 10, 16):
        pick = order[: factor * matrix.shape[1]]
        subset = matrix[pick]
        remaining = rhs[pick]
        proposal = _propose(subset, remaining)
        if proposal is None:
            continue
        interval = bounds(subset, remaining, *proposal)
        if interval is not None:
            identified = forced(interval) or finish(matrix, rhs, interval)
            if identified:
                return identified
    raise InconclusiveError("The search could not certify any more coefficients")


def recover(matrix: Ints, rhs: Ints) -> tuple[Ints, list[int]]:
    """Recover all coordinates, or fail without guessing any unresolved values."""
    width = matrix.shape[1]
    known = zeros(width, dtype=int64)
    missing = ones(width, dtype=bool)
    rounds = []
    while missing.any():
        indices = np.flatnonzero(missing)
        # Substitution uses only previously proved coordinates.
        identified = _step(matrix[:, indices], slack(matrix, rhs, known))
        rounds.append(len(identified))
        for i, value in identified.items():
            if value == 0:
                raise ValueError("Comparisons alone cannot distinguish signed zeros")
            known[indices[i]] = value
            missing[indices[i]] = False
    if int(slack(matrix, rhs, known).min()) < 0:
        raise ValueError("The proposed row violates an observed comparison")
    return known, rounds
