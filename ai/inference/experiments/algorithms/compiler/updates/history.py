"""Measure weak-component reuse across actual versions of the word data."""

from __future__ import annotations

import csv
import io
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

type Pair = tuple[str, str]
type Edge = tuple[Pair, Pair, bool]
type Component = tuple[Edge, ...]

REVISIONS = (
    "f3cad03",
    "39afb59",
    "a4843ee",
    "11a8291",
    "066ae65",
    "7a36b59",
    "646d783",
)


def pair(a: str, b: str) -> Pair:
    """Use stable sense labels instead of line or Entity numbers."""
    return (a, b) if a < b else (b, a)


def components(text: str) -> set[Component]:
    """Represent each complete component by its sorted multiset of edges."""
    parent: dict[Pair, Pair] = {}

    def root(p: Pair) -> Pair:
        parent.setdefault(p, p)
        while p != parent[p]:
            parent[p] = parent[parent[p]]
            p = parent[p]
        return p

    edges: list[Edge] = []
    rows = csv.reader(io.StringIO(text))
    next(rows)
    for p, a, b, v in rows:
        x = pair(p.removesuffix("[1]"), a.removesuffix("[1]"))
        y = pair(p.removesuffix("[1]"), b.removesuffix("[1]"))
        if v == "SECOND" or (v == "EQUAL" and y < x):
            x, y = y, x
        edges.append((x, y, v == "EQUAL"))
        parent[root(x)] = root(y)
    groups: defaultdict[Pair, list[Edge]] = defaultdict(list)
    for edge in edges:
        groups[root(edge[0])].append(edge)
    return {tuple(sorted(g)) for g in groups.values()}


def report(repo: Path) -> None:
    """Count rows whose complete component occurred in the preceding file."""
    previous: set[Component] = set()
    print("revision rows components largest common_rows added_rows removed_rows")
    for rev in REVISIONS:
        text = subprocess.check_output(
            ["git", "-C", str(repo), "show", f"{rev}:space/words.csv"], encoding="utf-8"
        )
        current = components(text)
        new = Counter(e for c in current for e in c)
        old = Counter(e for c in previous for e in c)
        print(
            rev,
            new.total(),
            len(current),
            max(map(len, current)),
            sum(map(len, current & previous)),
            (new - old).total(),
            (old - new).total(),
        )
        previous = current


if __name__ == "__main__":
    report(Path(sys.argv[1]))
