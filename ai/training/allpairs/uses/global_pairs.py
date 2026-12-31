"""Read observed cue-pair distances up to the diameter of the panel."""

from __future__ import annotations

from array import array
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.homographs.panel import ROOT, SIDES

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

# Pack the number of observations above a 64-bit set of directed distances.
WIDTH = SIDES * 2
COUNT = 1 << (2 * WIDTH)


def chunks() -> Iterator[array[int]]:
    """Split only on article boundaries."""
    with (ROOT / "index" / "text").open("rb") as stream:
        tail: array[int] = array("I")
        while data := stream.read(1 << 25):
            tail.frombytes(data)
            end = len(tail)
            while tail[end - 1]:
                end -= 1
            yield tail[:end]
            tail = tail[end:]
        if tail:
            raise ValueError("Unterminated abstract")


def distances(
    groups: Iterable[set[int]], data: Iterable[array[int]]
) -> dict[int, Counter[int]]:
    """Restrict output to requested pairs. Every occurrence contributes."""
    allowed: dict[int, set[int]] = {}
    for group in groups:
        for x in group:
            allowed.setdefault(x, set()).update(group)
    result: dict[int, Counter[int]] = {x: Counter() for x in allowed}
    for chunk in data:
        active: list[tuple[int, int]] = []
        for i, y in enumerate(chunk):
            if not y:
                active.clear()
            if y not in allowed:
                continue
            while active and i - active[0][0] > WIDTH:
                active.pop(0)
            row = result[y]
            keep = allowed[y]
            for j, x in active:
                if x == y or x not in keep:
                    continue
                d = i - j
                row[x] = (row[x] + COUNT) | (1 << (d - 1))
                other = result[x]
                other[y] = (other[y] + COUNT) | (1 << (WIDTH + d - 1))
            active.append((i, y))
    return result
