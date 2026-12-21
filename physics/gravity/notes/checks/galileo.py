"""Compare the radio plot with two days of ESA positions, using the standard library.

Run next to the four files listed under "A satellite on an ellipse" in whole_step.md.
The public plotting coordinates are processed data. The files with positions
are orbit predictions, not the tracking observations used by the authors.
"""

from __future__ import annotations

import hashlib
import math
import re
import zlib
from fractions import Fraction
from functools import cache
from pathlib import Path
from statistics import mean

C = 299_792_458
DAY = 86400
MARKERS = 288
MAX_OFFSET = 0.15
DECIMALS = 3
PLOT = "fig3.pdf"
EARLY = "galileo201_cpf_160329_5901.esa"
LATE = "galileo201_cpf_160330_5911.esa"
OTHER = "galileo202_cpf_160330_5911.esa"
DIGESTS = {
    PLOT: "1b7b1f585a35edb33ab491a3941a9ee30914c35e7a199d1b8cc4889c9c41c78b",
    EARLY: "3169bde7f9c9d2c80ca86f72334ecc4a5d63470fb16b696a265f0b69f8c5e6b6",
    LATE: "f42e0bef1ebd9f3fc203d81ce29f5c96d993c611333d75b1470f3bc2cedb5cdc",
    OTHER: "530aaf986a4aff2a9116be0f43dde238b143e17c1411a3136e31138d085186da",
}


def read(name: str) -> bytes:
    """Verify the archived bytes before parsing or inflating them."""
    body = Path(name).read_bytes()
    if hashlib.sha256(body).hexdigest() != DIGESTS[name]:
        raise ValueError(f"Unexpected copy of {name}")
    return body


def dots() -> tuple[list[int], list[float]]:
    """Only the gold markers in the upper graph, never the theoretical curve."""
    stream = zlib.decompress(read(PLOT).split(b"stream\n", 1)[1]).decode("ascii")
    text = stream.split("BT\n", 1)[1].split("ET\n", 1)[0]
    sx, _, _, sy, x, y = map(float, text.split(" Tm", 1)[0].split())
    points = [(x, y)]
    for a, b in re.findall(r"([-.\d]+) ([-.\d]+) Td", text):
        x += sx * float(a)
        y += sy * float(b)
        points.append((x, y))
    if len(points) != MARKERS or text.count("<0001>Tj") != MARKERS:
        raise ValueError("Unexpected markers")
    # Shift the origin to the center of the dot and read the axis grid.
    # The rounded abscissas identify the nearest five-minute sample.
    index = [(a + 1.555 - 66.332) * 288 / (236.879 - 66.332) for a, _ in points]
    if max(abs(i - round(i)) for i in index) >= MAX_OFFSET:
        raise ValueError("Off the expected plotting grid")
    times = [300 * round(i) for i in index]
    if times != list(range(300, 2 * DAY, 600)):
        raise ValueError("Missing or duplicated times")
    ns = [(129.879 + 1.219 - b) * 400 / (208.602 - 51.160) for _, b in points]
    return times, ns


@cache
def weights(n: int, offset: int) -> tuple[Fraction, ...]:
    """Differentiate each Lagrange basis polynomial on a grid in seconds."""
    grid = range(0, 900 * n, 900)

    def at(j: int) -> Fraction:
        rest = [i for i in grid if i != j]
        return Fraction(
            sum(math.prod(offset - i for i in rest if i != k) for k in rest),
            math.prod(j - i for i in rest),
        )

    w = tuple(at(j) for j in grid)
    if sum(w) != 0 or sum(w[j] * grid[j] for j in range(n)) != 1:
        raise ArithmeticError("Invalid differentiation weights")
    return w


def predict(name: str, times: list[int], n: int = 9) -> list[float]:
    """Interpolate squared distance, in square millimeters, from the CPF records."""
    stamps = []
    square = []
    for line in read(name).decode("ascii").splitlines():
        row = line.split()
        if row[:2] != ["10", "0"]:
            continue
        stamps.append((int(row[2]) - 57478) * DAY + int(float(row[3])) + 17)
        xyz = [int(s.replace(".", "")) for s in row[5:8]]
        if any(len(s.split(".")[1]) != DECIMALS for s in row[5:8]):
            raise ValueError("Coordinate precision changed")
        square.append(sum(x * x for x in xyz))
    if stamps != list(range(stamps[0], stamps[0] + 481 * 900, 900)):
        raise ValueError("Irregular orbit table")
    output = []
    for time in times:
        k = min(max(0, (time - stamps[0] + 450) // 900 - n // 2), len(stamps) - n)
        w = weights(n, time - stamps[k])
        slope = sum(w[j] * square[k + j] for j in range(n))
        # Nanoseconds, height part only. The full modulation is twice this.
        output.append(float(-slope * 1000 / (2 * C**2)))
    return output


def detrend(values: list[float]) -> list[float]:
    """Remove a constant and linear slope separately on each day."""
    if len(values) != MARKERS:
        raise ValueError("Expected two days")
    out = []
    u = [i - 71.5 for i in range(144)]
    for i in (0, 144):
        y = values[i : i + 144]
        slope = math.sumprod(u, y) / math.sumprod(u, u)
        offset = mean(y)
        out.extend(v - offset - slope * t for t, v in zip(u, y, strict=True))
    return out


def compare(signal: list[float], measured: list[float]) -> None:
    """Compare the fixed height and combined curves, then fit a free multiplier."""
    x, y = detrend(signal), detrend(measured)
    factor = math.sumprod(x, y) / math.sumprod(x, x)

    def rms(scale: float) -> float:
        return math.sqrt(mean((b - scale * a) ** 2 for a, b in zip(x, y, strict=True)))

    print("swing (ns), multiplier, RMS at fixed 1, free, fixed 2 (ns)")
    print(
        *(
            f"{v:.7g}"
            for v in (max(signal) - min(signal), factor, rms(1), rms(factor), rms(2))
        )
    )


def step_error() -> None:
    """Bound from the note. h is a trial gap in meters."""
    h = 0.001
    radius = 22_000_000
    mass = 0.005
    speed = 0.000016
    span = 2 * DAY * C
    acc = mass / radius**2
    delta = (span + 2 * h) * acc * h * (speed + speed**2) / radius + acc * h * speed / 2
    ps = 2 * DAY * 1e12
    print(
        "height, combined bounds (ps)",
        (2 * delta + 2 * acc * h) * ps,
        (3 * delta + 3 * acc * h) * ps,
    )


if __name__ == "__main__":
    t, observed = dots()
    print("markers, swing (ns)", len(t), max(observed) - min(observed))
    predicted = predict(EARLY, t)
    for file in EARLY, LATE, OTHER:
        print(file)
        compare(predict(file, t), observed)
    for order in 7, 11:
        trial = predict(EARLY, t, order)
        print(
            order,
            "points, max change (ns)",
            max(abs(x - y) for x, y in zip(trial, predicted, strict=True)),
        )
    step_error()
