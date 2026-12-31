"""Let the same Mass have several proposed partners in another edition."""

from __future__ import annotations

from collections import defaultdict
from fractions import Fraction
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.editions.discover.common import Pair

KINDS = {"topic": 5, "gap": 6, "edge": 7}


def distant(x: str, y: str) -> bool:
    """Exclude matching letter pairs at either edge and contained spellings."""
    return x[:2] != y[:2] and x[-2:] != y[-2:] and x not in y and y not in x


def support(path: Path, col: int) -> dict[Pair, Fraction]:
    """Require two separate training rows before proposing a partner."""
    result = {}
    with path.open(encoding="utf-8") as f:
        for line in f:
            fields = line.split()
            count = int(fields[col])
            if count >= 2:
                x, y, n, m = fields[:4]
                result[(x, y)] = Fraction(count, int(n) + int(m))
    return result


def options(items: dict[Pair, Fraction]) -> dict[str, list[Pair]]:
    """Compare each possible link with the strongest one from both ends."""
    left: dict[str, Fraction] = defaultdict(Fraction)
    right: dict[str, Fraction] = defaultdict(Fraction)
    for (x, y), value in items.items():
        left[x] = max(left[x], value)
        right[y] = max(right[y], value)
    either = []
    close = []
    for (x, y), value in items.items():
        if value == left[x] or value == right[y]:
            either.append((x, y))
        if 2 * value >= left[x] and 2 * value >= right[y]:
            close.append((x, y))
    return {"either": either, "close": close}


def write(src: Path) -> None:
    """Use the already recovered training rows for every comparison."""
    with (src / "edge.words").open(encoding="utf-8") as f:
        edge = [line.split() for line in f]
    with (src / "different.words").open("w", encoding="utf-8") as f:
        for x, y in edge:
            if distant(x, y):
                print(x, y, sep="\t", file=f)
    for kind, col in KINDS.items():
        items = support(src / "first.counts", col)
        for name, pairs in options(items).items():
            with (src / f"{kind}_{name}.words").open("w", encoding="utf-8") as f:
                for x, y in pairs:
                    print(x, y, sep="\t", file=f)
