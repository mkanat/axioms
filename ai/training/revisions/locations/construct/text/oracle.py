"""Enumerate completed paragraphs from all longest Mass alignments on tiny inputs."""

from __future__ import annotations

from itertools import pairwise
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

type Words = tuple[int, ...]
type Runs = tuple[Words, ...]
type Path = tuple[tuple[int, int], ...]


def _longest(x: Words, y: Words) -> list[Path]:
    """Walk every increasing chain from Start to End before selecting by length."""

    def walk(a: int, b: int) -> Iterator[Path]:
        yield ((a, b), (len(x), len(y)))
        for i in range(a + 1, len(x)):
            for j in range(b + 1, len(y)):
                if x[i] == y[j]:
                    for tail in walk(i, j):
                        yield ((a, b), *tail)

    paths = list(walk(-1, -1))
    length = max(map(len, paths))
    return [p for p in paths if len(p) == length]


def _insertions(x: Words, y: Words, path: Path) -> Runs:
    """Transfer each interval whose endpoints are adjacent in the visible text."""
    at = {j: i for i, j in path}
    return tuple(
        x[at[j - 1] + 1 : at[j]] if j - 1 in at and j in at else ()
        for j in range(len(y) + 1)
    )


def _render(visible: Words, runs: Runs) -> Words:
    """Emit each gap's insertion and its following word, if present."""
    return tuple(
        word for j, run in enumerate(runs) for word in run + visible[j : j + 1]
    )


def oracle(x: Words, y: Words) -> dict[str, Words]:
    """Apply each agreement rule directly to every longest chain."""
    paths = _longest(x, y)
    first = min(paths)
    last = max(path[::-1] for path in paths)[::-1]
    runs = {p: _insertions(x, y, p) for p in paths}
    agreed = tuple(
        column[0] if len(set(column)) == 1 else ()
        for column in zip(*runs.values(), strict=True)
    )
    primary = _render(y, runs[first])
    gap = _render(y, agreed)
    unanimous = all(_render(y, row) == primary for row in runs.values())
    result = {"gap": gap, "first": primary, "whole": primary if unanimous else gap}

    anchors = [pair for pair in first if all(pair in path for path in paths)]
    for (_, b), (_, j) in pairwise(anchors):
        # Include the shared right word once. At End only its gap exists.
        part = slice(b + 1, j + 1)
        completed = {p: _render(y[part], row[part]) for p, row in runs.items()}
        fallback = _render(y[part], agreed[part])
        interior = set(range(b + 1, j))
        promote = {
            "text": len(set(completed.values())) == 1,
            "count": len({len(words) for words in completed.values()}) == 1,
            "embedded": any(interior <= {k for _, k in p} for p in paths),
            "ends": completed[first] == completed[last],
        }
        for rule, accept in promote.items():
            result[rule] = result.get(rule, ()) + (
                completed[first] if accept else fallback
            )
    return result
