"""Compare the Sun's changing pull with the light and matter it loses.

Use only standard Python. Run with the path to the data directory as
argument. See the source list in verification.md for file names and units.
"""

from __future__ import annotations

import sys
from calendar import isleap
from hashlib import sha256
from math import cos, pi, radians, sin
from pathlib import Path
from statistics import fmean
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

AU = 149_597_870_700
AREA = 4 * pi * AU**2
C = 299_792_458
YEAR = 365.25 * 86_400
PROTON = 1.672_621_925_95e-27
ALPHA = 6.644_657_3450e-27
MU = 132_712_440_042.2565e9
YEARS = range(1990, 2009)
# Dates, sine of latitude and 4 pi r^2 times mass flux, in kg/s.
type Sample = tuple[float, float, float]


def spectrum(path: Path) -> tuple[float, float]:
    """Return the mass equivalents of light and neutrinos in kg/s."""
    content = (path / "sorce.csv").read_bytes()
    expected = "a908af6f968986da5195944dde3a2d72b8df726cff17261a8f18913ed9981706"
    if sha256(content).hexdigest() != expected:
        raise ValueError("Unexpected SORCE data version")
    light = [float(row.split(b",")[1]) for row in content.splitlines()[1:]]
    valid = [x for x in light if x > 0]
    print("SORCE", len(valid), len(light), fmean(valid), min(valid), max(valid))
    # No solar luminosity constraint. /cm^2/s and MeV.
    flux = [6.19e10, 4.95e9, 1.48e8, 3.32e8, 2.41e8, 5.25e6, 5.192e6, 2.9e4]
    energy = [0.2668, 0.813, 1.445, 0.707, 0.997, 1.000, 6.735, 9.630]
    ev = 1.602_176_634e-19
    nu = sum(x * y for x, y in zip(flux, energy, strict=True)) * 1e4 * 1e6 * ev
    print("neutrinos in W/m^2", nu)
    return fmean(valid) * AREA / C**2, nu * AREA / C**2


def reading(fields: list[bytes], *, ulysses: bool) -> tuple[float, float] | None:
    """Use the radial component of the wind and keep complete hours."""
    if ulysses:
        # The team reports the fluid velocity in the Sun's frame.
        r, lat, _, p, alpha, _, _, vr = map(float, fields[5:13])
    else:
        fill = (b"999.9", b"9999.", b"999.9", b"999.9", b"9.999")
        if any(x == missing for x, missing in zip(fields[23:28], fill, strict=True)):
            return None
        p, speed, lon, angle, ratio = map(float, fields[23:28])
        r, lat = 1.0, 0.0
        vr = speed * cos(radians(lon)) * cos(radians(angle))
        alpha = ratio * p
    if min(p, vr, r) <= 0 or alpha < 0:
        raise ValueError("Invalid wind data")
    total = AREA * r**2 * (PROTON * p + ALPHA * alpha) * vr * 1e9
    return sin(radians(lat)), total


def flow(path: Path, *, ulysses: bool) -> Iterator[Sample]:
    """Combine 19 years of hourly samples in calendar order."""
    digest = sha256()
    for year in YEARS:
        content = (
            path / (f"hourav_{year}.asc" if ulysses else f"omni2_{year}.dat")
        ).read_bytes()
        digest.update(content)
        hours = (366 if isleap(year) else 365) * 24
        previous = -1
        for row in content.splitlines():
            fields = row.split()
            if int(fields[0]) != (year % 100 if ulysses else year):
                raise ValueError("Wrong year")
            mark = 24 * (int(fields[1]) - 1) + int(fields[2])
            if not previous < mark < hours:
                raise ValueError("Hours out of order")
            previous = mark
            if pair := reading(fields, ulysses=ulysses):
                yield year + (mark + 0.5) / hours, pair[0], pair[1]
    print("SWOOPS" if ulysses else "OMNI2", digest.hexdigest())
    expected = (
        "34d0457fd38fd3076750fedab35122c35e0933260f25bac6040e194748204e99"
        if ulysses
        else "ecbd52cb00515f3e41212943e6b3c49be1d995b214bb1d4672659c448783786a"
    )
    if digest.hexdigest() != expected:
        raise ValueError("Unexpected NASA data version")


def bands(samples: list[Sample], count: int) -> float:
    """Give each band the same area on the sphere."""
    bins: list[list[float]] = [[] for _ in range(count)]
    for _, s, flux in samples:
        bins[int((1 + s) * count / 2)].append(flux)
    return fmean(fmean(group) for group in bins)


def report(path: Path, *, ulysses: bool) -> float:
    """Vary the weights, dates and latitude coverage."""
    samples = list(flow(path, ulysses=ulysses))
    mean = fmean(x[2] for x in samples)
    years = [fmean(w for t, _, w in samples if int(t) == year) for year in YEARS]
    print("hours, overall rate, equal year weights", len(samples), mean, fmean(years))
    print("by year, billion kg/s", *(round(y / 1e9, 3) for y in years))
    if ulysses:
        for count in (1, 2, 4, 8, 16):
            windows = [
                bands([x for x in samples if start <= x[0] < start + 11.2], count)
                for start in range(1990, 1998)
            ]
            print(
                "bands, whole, window min, mean, max",
                count,
                bands(samples, count),
                min(windows),
                fmean(windows),
                max(windows),
            )
    return mean


def compare(path: Path) -> None:
    """Use the measured change in pull, then compare with a balance."""
    light, neutrinos = spectrum(path)
    wind = report(path, ulysses=True)
    near = report(path, ulysses=False)
    print("light, neutrinos, wind, near Earth", light, neutrinos, wind, near)
    radiation = light + neutrinos
    unit = MU * 1e-14 / YEAR
    # Each drift is a loss (positive sign) in units of 10^-14/year.
    for loss, uncertainty in ((10.2, 1.4), (6.13, 1.47)):
        print(
            "gravity estimate, drift contribution to error, wind alone",
            loss * unit / (wind + radiation),
            uncertainty * unit / (wind + radiation),
            loss * unit / wind,
        )
    # Only now compare with an independent measurement.
    lab = 6.67387e-11
    shift = float("3.14")  # Table 2, last column
    print("ephemeris shift", shift * unit / (wind + radiation))
    print(
        "laboratory scale, light plus wind, wind",
        lab,
        lab * (wind + radiation) / unit,
        lab * wind / unit,
    )
    print(
        "published wind converted with laboratory scale",
        4.8 * unit / lab,
        1.8 * unit / lab,
    )
    for loss in [10.2, 6.13]:
        print(
            "required kg/s",
            loss * unit / lab,
            "radiation multiplier",
            (loss * unit / lab - wind) / radiation,
        )
    print("sunward fall", unit / lab, 10.2 * unit / (wind + radiation - unit / lab))
    print("g drift needed", lab * wind / unit - 10.2)
    print(
        "wind upper end, EPM lower end, difference", 6.6, 10.2 - 1.4, 6.6 - (10.2 - 1.4)
    )
    print(
        "percent of EPM covered by wind and by all losses",
        *(100 * lab * rate / (unit * 10.2) for rate in (wind, wind + radiation)),
    )
    print(
        "pull decrease per year from photons and neutrinos",
        lab * light / unit,
        lab * neutrinos / unit,
    )
    print("radiation, inward m/s per year at Earth", lab * radiation * YEAR / (C * AU))
    print(
        "equivalent G at fixed multiplier, changing reported wind",
        *(10.2 * unit / (f * unit / lab + radiation) for f in (3, 4.8, 6.6)),
    )


if __name__ == "__main__":
    compare(Path(sys.argv[1]))
