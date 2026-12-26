"""Compare two distance dependences in Herbst et al., arXiv:2611.08619, Fig. 4c.

Run without arguments for the numerical check. Optionally supply the authors'
fig4_results.pdf from the arXiv source to verify the transcription too.
Only the black error bars enter. Neither theory curve is read.
"""

from __future__ import annotations

import re
import sys
import zlib
from hashlib import sha256
from math import fsum, sqrt
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

# Surface gap (mm), signed response (aN), plotted half-bar (aN).
# Retain digitization precision so the extraction can be checked.
SCAN = (
    (0.2872, 11.6959, 1.3288),
    (0.3378, 8.0081, 1.1805),
    (0.3818, 9.1419, 1.2224),
    (0.4415, 8.3609, 1.9946),
    (0.5078, 5.2559, 1.0085),
    (0.6098, 5.6307, 0.8147),
    (0.7118, 3.6463, 1.6979),
    (0.8914, 3.7041, 1.4777),
    (1.0498, 2.7575, 1.2016),
    (1.2283, 0.1524, 1.2934),
    (1.5962, 0.6211, 2.0308),
    (2.0652, 0.7568, 1.2771),
    (2.5955, 1.1483, 1.7172),
    (3.3652, 1.6050, 1.3108),
    (4.2208, 0.8482, 1.3029),
)
RADII = 0.250 + 1.02  # mm
DRIVE = 0.0025  # mm
FIGURE = "bb896c0391b135ecf895b981023055f06302f56324d2d8bf688eda002e516edb"


def read_figure(path: Path) -> Iterator[tuple[float, float, float]]:
    """Read paired vertical strokes from the specific vector figure we used."""
    data = path.read_bytes()
    if sha256(data).hexdigest() != FIGURE:
        raise ValueError("Expected the original fig4_results.pdf from arXiv:2611.08619")
    # PDF object 260 contains the drawing commands. In panel c the log
    # distance axis runs from 0.2 to 5 mm, the force axis from -5 to 15 aN.
    stream = data.split(b"260 0 obj", 1)[1].split(b"stream\r\n", 1)[1]
    commands = zlib.decompress(stream).decode("latin1")
    strokes = re.findall(
        r"q 1 0 0 1 ([.\d]+) ([.\d]+) cm\n0 0 m\n0 (-?[.\d]+) l\nS", commands
    )
    left, bottom, width = 338.2092, 24.558, 113.729
    bars: dict[tuple[float, float], list[float]] = {}
    for x_text, y_text, length_text in strokes:
        x, y, length = float(x_text), float(y_text), float(length_text)
        if left < x < left + width and bottom < y < bottom + width:
            bars.setdefault((x, y), []).append(length)
    for (x, y), lengths in sorted(bars.items()):
        if min(lengths) >= 0 or max(lengths) <= 0:
            continue
        low, high = sorted(lengths)
        gap = 0.2 * 25 ** ((x - left) / width)
        force = 20 * (y - bottom) / width - 5
        error = 10 * (high - low) / width
        yield round(gap, 4), round(force, 4), round(error, 4)


def compare(label: str, *, scale_by_distance: bool) -> None:
    """Remove one common amplitude and measure scatter and signed trend."""
    points = []
    for gap, signal, half_bar in SCAN:
        r = gap + RADII
        factor = (r * r - DRIVE * DRIVE) ** 1.5 if scale_by_distance else 1.0
        points.append((r, factor * signal, 1 / (factor * half_bar) ** 2))
    weight = fsum(w for _, _, w in points)
    mean = fsum(w * y for _, y, w in points) / weight
    scatter = fsum(w * (y - mean) ** 2 for _, y, w in points)
    centre = fsum(w * r for r, _, w in points) / weight
    spread = fsum(w * (r - centre) ** 2 for r, _, w in points)
    trend = fsum(w * (r - centre) * (y - mean) for r, y, w in points)
    print(f"{label}  weighted mean {mean:.4f}, scatter {scatter:.3f}")
    print(f"  Signed trend in nominal standard errors  {trend / sqrt(spread):+.3f}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        if tuple(read_figure(Path(sys.argv[1]))) != SCAN:
            raise ValueError("The plotted points differ from the transcription")
        print("All plotted distances, responses and half-bars agree.")
    print(f"{len(SCAN)} points, {len(SCAN) - 1} residual degrees of freedom")
    compare("Constant response", scale_by_distance=False)
    compare("Inverse square", scale_by_distance=True)
    longest = SCAN[0][0] + 2 * RADII + DRIVE
    print(f"Longest pair at closest setting  {longest:.4f} mm")
    print(f"First share threshold requires h below  {longest / 2:.4f} mm")
