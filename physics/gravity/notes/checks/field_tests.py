"""Checks for the falling probes, source strength and binary timing notes.

Inputs are summarized in the notes. No gravitational constant or tick duration
is used to predict a timing comparison. This does not refit the experiments.
"""

from __future__ import annotations

from math import hypot, isclose, pi, sqrt, tau
from typing import NamedTuple

LIGHT = 299_792_458
PLANCK_ACTION = 6.62607015e-34
DAY = 86_400
YEAR = 365.25 * DAY


def require(value: float, expected: float, tolerance: float) -> None:
    """Check an algebraic identity or a quoted rounded number."""
    if not isclose(value, expected, rel_tol=0, abs_tol=tolerance):
        raise ArithmeticError(f"Expected {expected} within {tolerance}, got {value}")


def source_strength() -> None:
    """Infer a time scale, including its linearized standard uncertainty."""
    reference, sigma = 6.67387, 0.00038
    measurements = (
        ("NIST", reference, sigma),
        ("BIPM", 6.67554, 0.00016),
        ("LENS", 6.67191, 0.00099),
        ("Cosmology", 6.75, 0.12),
    )
    for name, value, error in measurements:
        inferred = sqrt(value * 1e-11 * PLANCK_ACTION / (tau * LIGHT**5))
        uncertainty = inferred * error / (2 * value)
        difference = (value - reference) / hypot(error, sigma)
        print(name, "seconds", inferred, uncertainty, "difference", difference)
        require(LIGHT**5 * inferred**2 * tau / PLANCK_ACTION * 1e11, value, 1e-13)
        if name == "BIPM":
            # Even the largest possible variance of a difference
            # uses the two reported marginal uncertainties.
            minimum = abs(value - reference) / (error + sigma)
            require(difference, 4.05, 0.005)
            require(minimum, 3.09, 0.005)
            print("Smallest standardized discrepancy over correlations", minimum)


def alloy_test() -> None:
    """Extremize over all mixtures of the tabulated naturally occurring isotopes."""
    platinum = (
        189.9599297,
        191.9610387,
        193.9626809,
        194.9647917,
        195.96495209,
        197.9678949,
    )
    rhodium = 102.9054980
    titanium = (45.95262772, 46.95175879, 47.94794198, 48.94786568, 49.94478689)
    aluminum = 26.98153853
    vanadium = (49.94715601, 50.94395704)
    # For these particular isotopes the nearest integer is the nucleon count.
    first = 0.9 * max(round(m) / m for m in platinum) + 0.1 * 103 / rhodium
    second = (
        0.9 * min(round(m) / m for m in titanium)
        + 0.06 * 27 / aluminum
        + 0.04 * min(round(m) / m for m in vanadium)
    )
    fractional = 2 * (second - first) / (second + first)
    print(
        "Maximum Pt alloy, minimum Ti alloy, minimum contrast",
        first,
        second,
        fractional,
    )
    require(fractional, 0.000725942, 1e-9)


def solar_tests() -> None:
    """Check the perihelion rate, vertical clock gradient and published comparisons."""
    orbit = 0.38709927 * 149_597_870_700
    ecc = 0.20563593
    period = 0.2408467 * YEAR
    speed = tau * orbit / period / LIGHT
    extra = 3 * speed**2 / (1 - ecc**2)
    advance = extra * 360 * 3600 * (100 * YEAR / period)
    print("Mercury, arcseconds per century", advance)
    require(advance, 42.98, 0.01)
    print(
        "Light travel time scale of the Sun in microseconds",
        speed**2 * orbit / LIGHT * 1e6,
    )
    slope = -9.81e-3 / LIGHT**2 * 1e20
    print("Clock slope in units of 1e-20/mm", slope)
    for name, pred, obs, err in [
        ("Clock gradient", slope, -9.8, 2.3),
        ("Cassini", 0.0, 2.1, 2.3),
        ("Radio deflection", 0.0, -1.6, 1.5),
        ("Geodetic drift", -6606.1, -6601.8, 18.3),
        ("Frame dragging", -39.2, -37.2, 7.2),
    ]:
        print(
            name,
            "signed measurement minus prediction in quoted errors",
            (obs - pred) / err,
        )


PERIOD = 0.1022515592973 * DAY
FREQUENCY = tau / PERIOD
PROJECTED = 1.415028603
ECC = 0.087777023
ADVANCE = 16.899323
TILT = 0.999936
RATIO = 1.0714


class Orbit(NamedTuple):
    """Orbital speed scale, companion's mass fraction and projection correction."""

    speed: float
    fraction: float
    projection: float


def infer_orbit(
    *, ratio: float = RATIO, tilt: float | None = None, spin: float | None = None
) -> Orbit:
    """Use either the orbit ratio or the propagation shape, never both.

    When supplied, spin is the estimated angular contribution in degrees per
    year. In this case include the next terms for advance and projection.
    """
    turn = (ADVANCE - (spin or 0.0)) * PERIOD / (360 * YEAR)
    leading = turn * (1 - ECC**2) / 3
    square = leading
    b = 1 / (1 + ratio)
    projection = 1.0
    for _ in range(6):
        a = 1 - b
        share = a * b
        if spin is not None:
            factor = (39 * a**2 / 4 + 27 * b**2 / 4 + 15 * share) / (1 - ECC**2) - (
                13 * a**2 / 4 + b**2 / 4 + 13 * share / 3
            )
            square = leading / (1 + factor * square)
            projection = 1 + (3 - share / 3) * square
        if tilt is not None:
            b = FREQUENCY * PROJECTED * projection / (tilt * sqrt(square))
    return Orbit(sqrt(square), b, projection)


def pulsar(orbit: Orbit) -> None:
    """Calculate timing observables and check two ways of eliminating the masses."""
    speed, b, projection = orbit
    tilt = FREQUENCY * PROJECTED * projection / (speed * b)
    light = 1e6 * b * speed**3 / FREQUENCY
    gravity = 1e6 * ECC * b * speed**2 / FREQUENCY
    motion = b * gravity
    pulse = gravity + motion
    pattern = (1 + 73 * ECC**2 / 24 + 37 * ECC**4 / 96) / (1 - ECC**2) ** 3.5
    loss = 1e12 * 192 * pi / 5 * b * (1 - b) * speed**5 * pattern
    print("Orbit", orbit, "tilt", tilt, "ratio", 1 / b - 1)
    print("Microseconds for range, pulse, motion", light, pulse, motion)
    print("Period loss per trillion", loss)
    print("Response factors", (384.045 - motion) / gravity, 6.162 / light)
    require(light * tilt / PROJECTED / 1e6, projection * speed**2, 1e-18)
    require(
        pulse * tilt / ECC / PROJECTED / 1e6,
        projection * (speed + FREQUENCY * PROJECTED * projection / tilt),
        1e-16,
    )


def main() -> None:
    """Print central calculations and sensitivity to individual inputs."""
    source_strength()
    alloy_test()
    solar_tests()
    for ratio in (RATIO, RATIO - 0.0011, RATIO + 0.0011):
        pulsar(infer_orbit(ratio=ratio))
    for tilt in (TILT, TILT - 0.000010, TILT + 0.000009):
        pulsar(infer_orbit(tilt=tilt))
    pulsar(infer_orbit(tilt=TILT, spin=-0.000483))


if __name__ == "__main__":
    main()
