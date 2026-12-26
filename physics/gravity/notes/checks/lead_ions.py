"""Check the integer-count limit in counting_ions.md with Python 3.

With no argument, compute the bound conditional on one positive comparison
below 6e-10. Supply Fig1.pdf from arXiv:2310.19365 to check that premise
against the individual vertical bars in panel c as well.
"""

from __future__ import annotations

import re
import sys
import zlib
from fractions import Fraction
from hashlib import sha256
from math import fsum
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

FIGURE = "b1679cd571ac8f1fc6cb6a1dc5d68a80208eb3d11a0e2227eac8993f8ae77e6c"
COLORS = ("0.247059 0.490196 0.419608", "0.760784 0.729412 0.317647")
UPPER = 6  # Units of 1e-10
EXTRA = 0.17  # Allow for systematics and digitization in the same units.
ROUNDING = 0.01  # PDF coordinate units


def bars(commands: str, color: str) -> Iterator[tuple[float, float]]:
    """Read paired strokes from one series, returning centers and half-heights."""
    series = commands.split(color + " RG", 1)[1].split(" RG", 1)[0]
    lines = re.findall(r"([.\d]+) -([.\d]+) m ([.\d]+) -([.\d]+) l S Q", series)
    stroke = [
        (float(x), float(y), float(end)) for x, y, other, end in lines if x == other
    ]
    # Grid at 0, 1, 2 and 3 in order of increasing ratio difference.
    zero, unit = 244.762, 24.531
    for first, second in zip(stroke[::2], stroke[1::2], strict=True):
        x, y, top = first
        other_x, other_y, bottom = second
        if (
            abs(x - other_x) > ROUNDING
            or abs(y - other_y) > ROUNDING
            or abs(top + bottom - 2 * y) > ROUNDING
            or not top < y < bottom
        ):
            raise ValueError("Unpaired vertical strokes")
        yield (zero - y) / unit, (bottom - top) / (2 * unit)


def read_figure(path: Path) -> None:
    """Check only this exact figure and the assumed comparison margins."""
    data = path.read_bytes()
    if sha256(data).hexdigest() != FIGURE:
        raise ValueError("Expected the original Fig1.pdf from arXiv:2310.19365")
    stream = data.split(b"4 0 obj", 1)[1].split(b"stream\n", 1)[1]
    commands = zlib.decompress(stream).decode("latin1")
    groups = [list(bars(commands, color)) for color in COLORS]
    if [len(g) for g in groups] != [108, 73]:
        raise ArithmeticError("Unexpected number of plotted ratios")
    values = [point for group in groups for point in group]
    mean = fsum(y / e**2 for y, e in values) / fsum(1 / e**2 for _, e in values)
    print(f"{len(values)} comparisons. Inverse-square bar weighted mean {mean:.5f}e-10")
    for multiple in (5, 6):
        positive = [sum(y > multiple * e + EXTRA for y, e in g) for g in groups]
        largest = max(y + multiple * e + EXTRA for y, e in values)
        print(
            f"Using {multiple} half-bars plus {EXTRA}e-10,"
            f" positive intervals per trap {positive}, largest end {largest:.5f}e-10"
        )
        if not all(positive) or largest >= UPPER:
            raise ArithmeticError("The indicated margins do not support the premise")


def bounds() -> None:
    """Propagate the conditional count limit to the gold source."""
    limit = Fraction(UPPER, 10**10)
    minimum = 1 // limit + 1
    if not Fraction(1, minimum) < limit <= Fraction(1, minimum - 1):
        raise ArithmeticError("Integer bound failed")
    print(f"At least {minimum:,} Entities in the ground-state ion")
    # Only the following comparison uses the mass scale of the ion and sphere.
    ratio = 0.0866 * 6.02214076e23 / 209
    source = minimum * ratio
    strength = 5.84e-15  # Approximate measured K from orbit_and_shape.py
    each = strength / source
    speed = 0.99987 * 299_792_458  # Projected lower estimate in ruler_limit.md
    print(f"Approximate lower estimate for the gold source {source:.4g}")
    print(f"Upper estimate per Entity {each:.4g} m^3/s^2")
    print(f"With the leading orbital turn, U at most about {each / speed**2:.4g} m")


if __name__ == "__main__":
    if sys.argv[1:]:
        read_figure(Path(sys.argv[1]))
    bounds()
