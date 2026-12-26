"""Check the repeat-period test in counting_ions.md with standard Python.

Pass figures/spin_precession_three_panel_collage.pdf from arXiv:2606.16722v1.
This checks the drawing in Fig. 8a. It does not reconstruct the sensor data.
"""

from __future__ import annotations

import re
import sys
import zlib
from hashlib import sha256
from itertools import pairwise
from math import isclose, pi, sqrt
from pathlib import Path

DIGEST = "e36cfdc27ce29c9ae0c54cdf995cca973018fc04a09dd8bf25eb1b21a44ec1b4"
DIGITS, VERTICES, END = 6, 6864, 260
# Axis ticks in millionths of a PDF point.
X = 438_347_283 - 100_419_088  # 800 to 1800 seconds
Y = 485_442_277 - 406_991_880  # -20 to +20 pT
# Start, separation between readings, and range of candidate delays in seconds.
TESTS = (
    (1335, 80, 130, 180),
    (1332, 65, 180, 200),
    (960, 47, 200, 214),
    (951, 45, 214, 233),
    (940, 38, 233, 260),
)

type Segment = tuple[int, int, int, int]


def units(v: bytes) -> int:
    """Read a coordinate in millionths of a PDF point."""
    whole, _, frac = v.partition(b".")
    if len(frac) > DIGITS:
        raise ValueError(v)
    return 1_000_000 * int(whole) + int(frac.ljust(DIGITS, b"0"))


def trace(path: Path) -> list[Segment]:
    """Bound each segment of the original vector drawing by its endpoints."""
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError(
            "Expected the original spin_precession_three_panel_collage.pdf"
        )
    pdf = zlib.decompress(raw.split(b"stream\n", 1)[1])
    color = b"0.1215686275 0.4666666667 0.7058823529 RG /DeviceRGB cs"
    line = pdf.split(color, 2)[1].split(b"\nS\n", 1)[0]
    points = re.findall(rb"([\d.]+) ([\d.]+) [ml]", line)
    if len(points) != VERTICES or line.count(b" m\n") != 1:
        raise ValueError("Expected one continuous path with 6864 vertices")
    # Keep exact integers in units of 1/(4X) seconds and 1/Y picotesla.
    # A constant vertical offset cancels in every difference.
    vertices = [
        (4 * (800 * X + 1000 * (units(x) - 100_419_088)), 40 * (units(y) - 446_217_079))
        for x, y in points
    ]
    return [
        (min(a, b), max(a, b), min(p, q), max(p, q))
        for (a, p), (b, q) in pairwise(vertices)
    ]


def reading(edges: list[Segment], a: int, b: int) -> tuple[int, int]:
    """Enclose the entire graph in a padded window of seconds."""
    # Admit 3/4 second on either side. Include both ends of any edge
    # intersecting this time range, even if drawn backwards.
    start, stop = (4 * a - 3) * X, (4 * b + 3) * X
    hits = [(p, q) for first, last, p, q in edges if first <= stop and last >= start]
    return min(p for p, _ in hits), max(q for _, q in hits)


def difference(
    edges: list[Segment], start: int, step: int, width: int
) -> tuple[int, int]:
    """Bound the third difference for every starting time in the window."""
    low = high = 0
    for i, c in enumerate((-1, 3, -3, 1)):
        a = start + i * step
        p, q = reading(edges, a, a + width)
        low += min(c * p, c * q)
        high += max(c * p, c * q)
    return low, high


def verify(edges: list[Segment]) -> None:
    """Require opposite signs including error on each of the eight readings."""
    next_delay = END // 2
    for a, d, first, last in TESTS:
        if next_delay != first or last <= first:
            raise ValueError("Gap in range")
        low, _ = difference(edges, a, d, 0)
        high = max(difference(edges, a + t, d, 1)[1] for t in range(first, last))
        margin = min(low, -high)
        if 5 * margin <= 8 * 4 * Y:
            raise ValueError("Insufficient margin at 0.8 pT per reading")
        print(
            first,
            last,
            "early minimum, late maximum, allowance per reading (pT)",
            low / Y,
            high / Y,
            margin / (8 * Y),
        )
        next_delay = last
    if next_delay != END:
        raise ValueError("Missing delay")


def sizes() -> None:
    """Calculate the limits before using laboratory gravity as a comparison."""
    electron, light, planck = 9.1093837139e-31, 299_792_458, 6.62607015e-34
    phase = planck / (2 * pi)
    rate = electron * light**2 / planck
    count = END * rate
    print("Max energy increment in eV", planck / END / 1.602176634e-19)
    print(
        "Electron count above",
        count,
        "strength below",
        phase * light / (count * electron) ** 2,
    )
    for measured in (6.67430, 6.67554, 6.67191, 6.67387):
        n = sqrt(phase * light / (measured * 1e-11)) / electron
        print(
            "Lab G in 1e-11 SI, needed count, repeat in seconds", measured, n, n / rate
        )


def inventories() -> None:
    """Bounds from the Sun and the microwave background, in SI units."""
    light, h = 299792458, 6.62607015e-34
    electron, proton = 9.1093837139e-31, 1.67262192595e-27
    alpha, kb = 1 / 137.035999177, 1.380649e-23
    hc = h * light / (2 * pi)
    mu = 132712440042.2565 * 1e9
    lab = 6.67387e-11
    mpc = 1e6 * 149597870700 * 648000 / pi
    energy = (4 * pi / 3) * mpc**3 * (pi**2 / 15) * (kb * 2.72548) ** 4 / hc**3
    print("Joules in photons, minimum count", energy, energy * END / h)
    for coefficient in (alpha * hc / (electron * proton), hc / electron**2):
        ceiling = coefficient**2 * h / (mu * light**2 * END)
        count = (coefficient / lab) ** 2
        sun = mu * light**2 / lab
        if not isclose(ceiling / lab, count * h / (sun * END)):
            raise ArithmeticError("Inconsistent solar limit")
        print("Required count at lab G", count)
        print(
            "Solar ceiling, lab/ceiling, solar period ceiling",
            ceiling,
            lab / ceiling,
            count * h / sun,
        )
        print(
            "Microwave ceiling, radius in Mpc",
            coefficient * sqrt(h / (END * energy)),
            (count * h / (energy * END)) ** (1 / 3),
        )


if __name__ == "__main__":
    verify(trace(Path(sys.argv[1])))
    sizes()
    inventories()
