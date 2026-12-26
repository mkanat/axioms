"""Reproduce orbit_and_shape.md and ruler_limit.md with the standard library.

Integrate the two step corrections separately around an unperturbed ellipse.
This checks first-order secular effects, not a fit to pulse arrival times.
"""

from __future__ import annotations

from math import cos, fsum, isclose, pi, sin, sqrt, tau
from typing import TYPE_CHECKING

if TYPE_CHECKING or __package__:
    from .gold_spheres import DRIVE, RADII, SCAN
else:
    from gold_spheres import DRIVE, RADII, SCAN


def period_loss(turn: float, ecc: float, ratio: float) -> float:
    """Predict the positive period loss from advance in turns per orbit."""
    pattern = 1 + 73 * ecc**2 / 24 + 37 * ecc**4 / 96
    share = ratio / (1 + ratio) ** 2
    return 192 * pi / 5 * share * sqrt(turn / 3) ** 5 * pattern / (1 - ecc**2)


def reaction_work(radius: float, radial: float, speed_sq: float, share: float) -> float:
    """Contract the fifth derivative with x and take the negative work rate."""
    along_radius = 100 * radial**3 - 72 * radial * speed_sq - 8 * radial / (3 * radius)
    along_step = 24 * speed_sq - 8 / radius - 60 * radial**2
    return 2 * share / (5 * radius**3) * (along_radius * radial + along_step * speed_sq)


def check_average(ecc: float, ratio: float) -> None:
    """Use the explicit fifth derivative on the ellipse with a=M=1.

    The two perturbations are evaluated as first variations, with the
    common powers of orbital speed divided out. At this normalization
    the period is 2*pi and its derivative is 6*pi times the mean power.
    """
    share = ratio / (1 + ratio) ** 2
    area = sqrt(1 - ecc**2)
    samples = 1024
    turn = []
    work = []
    flux = []
    for index in range(samples):
        angle = tau * index / samples
        radius = area**2 / (1 + ecc * cos(angle))
        radial = ecc * sin(angle) / area
        sideways = area / radius
        weight = radius**2 / area  # dt/d(angle)

        # The extra inward step rotates the eccentricity vector.
        extra = 3 * sideways**2 / radius**2
        turn.append(weight * area * extra * cos(angle) / ecc)

        speed_sq = radial**2 + sideways**2
        work.append(weight * reaction_work(radius, radial, speed_sq, share))
        flux.append(
            weight * 8 * share * (12 * speed_sq - 11 * radial**2) / (15 * radius**4)
        )

    advance = fsum(turn) / samples
    if not isclose(advance, 3 / area**2, rel_tol=1e-12):
        raise ArithmeticError("Advance differs from the integrated radial perturbation")
    if not isclose(fsum(work), fsum(flux), rel_tol=1e-12):
        raise ArithmeticError("Reaction and outgoing flux disagree on average")
    if not isclose(
        6 * pi * fsum(work) / samples, period_loss(advance, ecc, ratio), rel_tol=1e-12
    ):
        raise ArithmeticError("Period change differs from the integrated work")


def gold_limit(projected_speed: float) -> None:
    """Infer the source strength from the measured harmonic, then test U=h."""
    # Fit the force in attonewtons. The unknown amplitude multiplies
    # 1/(R^2-z^2)^(3/2), with R and z in millimeters.
    terms = []
    weights = []
    for gap, signal, error in SCAN:
        shape = 1 / sqrt((gap + RADII) ** 2 - DRIVE**2) ** 3
        terms.append(signal * shape / error**2)
        weights.append((shape / error) ** 2)
    amplitude = fsum(terms) / fsum(weights)
    strength = amplitude * 1e-27 / (2 * DRIVE * 1e-3 * 1.26e-6)
    speed = projected_speed * 299_792_458
    atoms = 0.0866 / 196.966570 * 6.02214076e23
    total = strength / speed**2
    print(f"Gold amplitude {amplitude:.4f} aN mm^3, K {strength:.4g} m^3/s^2")
    print(f"Source atoms {atoms:.4g}, maximum N_s U about {total:.4g} m")
    print(
        f"Maximum U about {total / atoms:.4g} m, common-ruler tick {total / atoms / speed:.4g} s"
    )
    print(
        f"Maximum source count for U=h and a Planck tick {total / speed / 5.391247e-44:.1f}"
    )


def compare() -> None:
    """Use the two projected orbits, then test the Hulse-Taylor upper limit."""
    days, ecc, rate = 0.1022515592973, 0.087777023, 16.899323
    ratio, error = 1.0714, 0.0011
    period = days * 86400
    turn = rate * days / (360 * 365.25)
    beta = sqrt(turn * (1 - ecc**2) / 3)
    projected = tau * 1.415028603 * (1 + ratio) / period
    geometric = 3 * (projected / 0.999936) ** 2 / (1 - ecc**2)
    arcsec = 360 * 3600
    loss = period_loss(turn, ecc, ratio)
    print(
        f"Observed turn {turn * arcsec:.6f} arcsec, from geometry {geometric * arcsec:.6f}"
    )
    print(
        f"Error from orbit ratio {2 * geometric * arcsec * error / (1 + ratio):.5f} arcsec"
    )
    print(f"Predicted loss {loss:.9g} s/s, or {loss * period * 1e9:.4f} ns each orbit")
    print(
        f"Error from orbit ratio {loss * abs(1 - ratio) * error / (ratio * (1 + ratio)):.5g} s/s"
    )
    print(f"Direct multiplier in pull {period_loss(3 * turn, ecc, ratio):.7g} s/s")
    print(f"Implied V sin(i)/c {projected / beta:.8f}")
    other_turn = 4.226598 * 0.322997448911 / (360 * 365.25)
    print(f"Hulse-Taylor maximum {period_loss(other_turn, 0.6171334, 1):.8g} s/s")
    for eccentricity in (ecc, 0.6171334, 0.001, 0.8):
        check_average(eccentricity, ratio)
    gold_limit(projected / beta)


if __name__ == "__main__":
    compare()
