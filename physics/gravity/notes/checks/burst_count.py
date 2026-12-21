"""Test a total electron count against dispersion of radio bursts.

The primary check uses Table 2 of arXiv:2612.16024. Keep one spectroscopic
association per sightline with 0 < z <= 2.33 and both observed dispersion
and a Galactic disk estimate. Remove all bursts in the 69-row Connor CSV,
the distant burst in arXiv:2508.01648 and any source already used for the
exploration. Pool the remaining instruments. Sort by increasing redshift
then identifier. Pair first with last, second with penultimate, etc.
Drop an unpaired middle row. Do not remove large or small dispersions.

Use the default assumptions and the maximum of the running mean of 64
products. A crossing of 20 tests the specified conditional model at 5%.
Data selection and changes to these assumptions are discussed separately.
The derivation, data checks and sensitivity tests are in the gravity notes.
"""

from __future__ import annotations

from fractions import Fraction as Q
from typing import NamedTuple


class Burst(NamedTuple):
    """Redshift, name, measured dispersion and Galactic disk estimate in pc/cm³."""

    z: Q
    name: str
    measured: Q
    disk: Q


class Assumptions(NamedTuple):
    """Fixed bounds used for the count and the two foregrounds."""

    electrons: int = 55 * 10**77
    ruler_mpc: int = 120
    background: int = 90
    disk_high: Q = Q(5, 4)
    halo_high: int = 50
    disk_low: Q = Q(0)
    halo_low: int = 0
    host_power: int = 0


class Comparison(NamedTuple):
    """One pair in the order of the test."""

    near: str
    far: str
    excess: Q
    allowance: Q
    score: Q


PRIMARY = Assumptions()

# DESI DR2 transverse estimates plus three standard errors, rounded up.
DISTANCES = (
    ("0.510", "14.1"),
    ("0.706", "17.9"),
    ("0.934", "22.1"),
    ("1.321", "28.6"),
    ("1.484", "32.9"),
    ("2.33", "40.6"),
)


def allowance(z: Q, limits: Assumptions) -> Q:
    """Upper mean foreground outside the Milky Way and the host, in host units."""
    # Lower approximations to pi and meters per megaparsec enlarge the allowance.
    mpc = 3085677 * 10**16
    radius = limits.background * limits.ruler_mpc * mpc
    density = 3 * limits.electrons / (4 * Q("3.14159") * radius**3)
    bound = next(Q(r) for end, r in DISTANCES if z <= Q(end))
    # A density of one per cubic meter times a path of one Mpc gives one pc/cm³.
    return density * limits.ruler_mpc * bound * (1 + z) ** 2


def excess(lo: Burst, hi: Burst, limits: Assumptions) -> Q:
    """Lower estimate at the far end minus upper estimate at the near end."""
    low = lo.measured - limits.disk_low * lo.disk - limits.halo_low
    high = hi.measured - limits.disk_high * hi.disk - limits.halo_high
    growth = ((1 + hi.z) / (1 + lo.z)) ** limits.host_power
    return (1 + hi.z) * high - (1 + lo.z) * low * growth


def comparisons(rows: list[Burst], limits: Assumptions = PRIMARY) -> list[Comparison]:
    """Return every product average for a sample with overlap already removed."""
    if len({r.name for r in rows}) != len(rows):
        raise ValueError("Repeated burst")
    if not all(0 < r.z <= Q("2.33") and r.measured > 0 and r.disk >= 0 for r in rows):
        raise ValueError("Check redshift and dispersion columns")
    ordered = sorted(rows)
    grid = [Q(i, 64) for i in range(1, 65)]
    products = [Q(1)] * len(grid)
    out = []
    for i in range(len(ordered) // 2):
        lo, hi = ordered[i], ordered[-1 - i]
        du = excess(lo, hi, limits)
        cap = allowance(hi.z, limits)
        for j, u in enumerate(grid):
            gain = max(Q(-1), min(Q(1), u * du / cap))
            products[j] *= (1 + gain) / (1 + u)
        score = sum(products, Q(0)) / len(grid)
        out.append(Comparison(lo.name, hi.name, du, cap, score))
    return out
