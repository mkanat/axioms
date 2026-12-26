"""Compare the finite comparison rule in shape_rule.md to the smooth step.

Use floating point for the trajectories in both runs. The inputs to one
run are also rounded as specified in the note. Run with no arguments for a
short example or pass 64 640 6400 64000 for all four trials.
"""

from __future__ import annotations

import sys
from math import atan2, ceil, frexp, ldexp, sqrt, tau


def lower(value: float, parts: int) -> float:
    """Round the magnitude down in its power-of-two interval."""
    if value == 0:
        return 0.0
    fraction, exponent = frexp(abs(value))
    units = 2 * parts
    magnitude = ldexp(int(fraction * units) / units, exponent)
    return magnitude if value > 0 else -magnitude


def changes(
    radius: float, dot: float, speed_sq: float, strength: float
) -> tuple[float, float]:
    """Return the coefficients of x and v for two equally large groups."""
    z = strength / radius**3
    s = dot / radius**2
    w = speed_sq / radius**2
    sideways_sq = max(0.0, speed_sq - (dot / radius) ** 2)
    inward = -z * (1 + 3 * sideways_sq)
    # The reaction contains the count fraction eta = 1/4.
    factor = -0.1 * strength * z * radius**2
    along_x = factor * (100 * s**3 - 72 * s * w - 8 * s * z / 3)
    along_v = factor * (24 * w - 8 * z - 60 * s**2)
    return inward + along_x, along_v


def step(
    position: complex, previous_step: complex, count: int, *, rounded: bool
) -> complex:
    """Evaluate one step change in the orbital plane."""
    radius = abs(position)
    dot = (position.conjugate() * previous_step).real
    speed_sq = abs(previous_step) ** 2
    unit = 0.001
    if rounded:
        parts = ceil(radius)
        radius = lower(radius, parts)
        dot = lower(dot, parts)
        speed_sq = lower(speed_sq, parts)
        unit = lower(unit, parts)
    along_x, along_v = changes(radius, dot, speed_sq, count * unit)
    return along_x * position + along_v * previous_step


def orbit(count: int, *, rounded: bool) -> tuple[float, float]:
    """Estimate the next minimum by a zero of the centered radial velocity."""
    if count <= 0 or count % 2:
        raise ValueError("Two equal groups need a positive even count")
    ecc, unit = 0.2, 0.001
    radius = count * (1 - ecc)
    position = complex(radius)
    sideways = sqrt(unit) * sqrt((1 + ecc) / (1 - ecc))
    inward = count * unit * (1 + 3 * sideways**2) / radius**2
    previous_step = complex(inward / 2, sideways)
    previous_angle = previous_radial = 0.0
    for tick in range(ceil(9 * count / sqrt(unit))):
        change = step(position, previous_step, count, rounded=rounded)
        radial = (position.conjugate() * (previous_step + change / 2)).real
        if tick > 1 and previous_radial < 0 <= radial:
            part = -previous_radial / (radial - previous_radial)
            angle = atan2(position.imag, position.real)
            turn = previous_angle + part * (angle - previous_angle)
            return tick - 1 + part, turn / tau
        previous_radial = radial
        if radial < 0:
            previous_angle = atan2(position.imag, position.real)
        previous_step += change
        position += previous_step
    raise ArithmeticError("No minimum in the search interval")


if __name__ == "__main__":
    for size in map(int, sys.argv[1:] or ["64", "640"]):
        elapsed, smooth = orbit(size, rounded=False)
        _, finite = orbit(size, rounded=True)
        print(
            f"{size} Entities, {elapsed:.1f} ticks, smooth {smooth:.9f}, rounded {finite:.9f}, difference {abs(finite / smooth - 1):.4%}"
        )
