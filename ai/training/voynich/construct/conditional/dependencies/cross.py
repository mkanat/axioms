"""Compare sets of four aligned occurrences with identical pair projections."""

from __future__ import annotations

from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import astuple, dataclass
from functools import cache
from hashlib import sha256
from heapq import nsmallest
from itertools import combinations
from math import prod
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.voynich.construct.columns import part, sign
from ai.training.voynich.construct.conditional import corpus
from ai.training.voynich.construct.score import save

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.voynich.construct.data import Rows
    from ai.training.voynich.construct.score import Values

type Cell = tuple[str, str, str]
type Cube = tuple[str, str, str, str, str, str]
type Counts = Counter[Cell]
type Groups = dict[Cell, list[int]]
RESULTS = Path(__file__).parent


@cache
def edges(word: str) -> str:
    """Encode two signs without conflating different splits."""
    return part(word, 1) + "/" + part(word, -1)


def triples(rows: Rows, *, facing: bool) -> Iterator[Cell]:
    """Retain only within-row witnesses."""
    for row in rows:
        for left, middle, right in zip(row, row[1:], row[2:], strict=False):
            if facing:
                yield part(left, -1), middle, part(right, 1)
            else:
                yield left, middle, right


def groups(docs: corpus.Docs, *, facing: bool) -> Groups:
    """Keep the multiplicity of each triple within each held group."""
    result: Groups = defaultdict(lambda: [0] * 4)
    ordered = sorted(docs, key=lambda s: sha256(s.encode()).digest())
    assignment = {name: i % 4 for i, name in enumerate(ordered)}
    # Keep every other slot fixed when reuniting the foldout.
    foldout = [name for name in ("f85", "f86", "fRos") if name in docs]
    for name in foldout:
        assignment[name] = assignment[foldout[0]]
    for name, group in assignment.items():
        for cell in triples(docs[name], facing=facing):
            result[cell][group] += 1
    return result


def across(a: list[int], b: list[int], c: list[int], d: list[int]) -> int:
    """Sum all bijections of four held groups to four cells."""
    return sum(
        (a[i] * b[j] + a[j] * b[i]) * (c[k] * d[m] + c[m] * d[k])
        for i, j, k, m in PARTITIONS
    )


PARTITIONS = tuple(
    (i, j, *(k for k in range(4) if k not in {i, j}))
    for i, j in combinations(range(4), 2)
)


def configurations(cube: Cube) -> tuple[tuple[Cell, ...], tuple[Cell, ...]]:
    """Pair like-indexed flanks at one center and unlike at the other, then reverse."""
    a, b, x, y, r, s = cube
    return ((a, x, r), (a, y, s), (b, x, s), (b, y, r)), (
        (a, x, s),
        (a, y, r),
        (b, x, r),
        (b, y, s),
    )


def cubes(counts: Counts, held: Groups) -> Iterator[Cube]:
    """Enumerate only cubes supporting at least one complete parity in either set."""

    def top(i: int, n: int) -> list[str]:
        column: Counter[str] = Counter()
        for cell, count in counts.items():
            column[cell[i]] += count
        return sorted(nsmallest(n, column, key=lambda w: (-column[w], w)))

    left, middle, right = top(0, 12), top(1, 16), set(top(2, 12))
    for a, b in combinations(left, 2):
        for x, y in combinations(middle, 2):
            options: set[tuple[str, str]] = set()
            for cells in (counts, held):
                same = [r for r in right if (a, x, r) in cells and (b, y, r) in cells]
                crossed = [
                    s for s in right if (a, y, s) in cells and (b, x, s) in cells
                ]
                options.update(
                    (min(r, s), max(r, s)) for r in same for s in crossed if r != s
                )
            for r, s in sorted(options):
                yield a, b, x, y, r, s


@dataclass
class Scores:
    """Paired, occurrence-weighted results with ties worth half."""

    cubes: int = 0
    decided: int = 0
    wins: int = 0
    losses: int = 0
    ties: int = 0
    control2: int = 0
    gain2: int = 0
    loss2: int = 0
    largest: int = 0

    def add(self, even: int, odd: int, vote: int, control: int) -> None:
        """Keep paired differences in half-point units."""
        self.cubes += 1
        self.decided += int(vote != 0)
        self.largest = max(self.largest, even + odd)
        if vote:
            self.wins += even if vote > 0 else odd
            self.losses += odd if vote > 0 else even
        else:
            self.ties += even + odd
        self.control2 += even + odd + control * (even - odd)
        delta = vote - control
        self.gain2 += max(delta, 0) * even + max(-delta, 0) * odd
        self.loss2 += max(-delta, 0) * even + max(delta, 0) * odd


def witnesses(cells: tuple[Cell, ...], held: Groups) -> int:
    """Count comparisons without filling absent cells."""
    a, b, c, d = cells
    if a in held and b in held and c in held and d in held:
        return across(held[a], held[b], held[c], held[d])
    return 0


def compare(counts: Counts, held: Groups) -> tuple[dict[str, Scores], list[Values]]:
    """Accumulate all specified slices and retain examples by training margin."""
    control: Counts = Counter()
    for (a, x, r), n in counts.items():
        control[(a, edges(x), r)] += n
    scores = {k: Scores() for k in ("all", "positive", "matched")}
    best: list[tuple[int, Cube, Values]] = []
    for cube in cubes(counts, held):
        even, odd = configurations(cube)
        e, o = tuple(map(counts.__getitem__, even)), tuple(map(counts.__getitem__, odd))
        first, second = prod(e), prod(o)
        vote = sign(first - second)
        h, k = witnesses(even, held), witnesses(odd, held)
        if vote and (len(best) < 5 or -abs(first - second) < best[-1][0]):
            best.append((-abs(first - second), cube, (*cube, *e, *o, h, k)))
            best.sort()
            del best[5:]
        if not h + k:
            continue
        p, q = (
            prod(control[(a, edges(x), r)] for a, x, r in cells)
            for cells in (even, odd)
        )
        other = sign(p - q)
        scores["all"].add(h, k, vote, other)
        if first and second:
            scores["positive"].add(h, k, vote, other)
        if edges(cube[2]) == edges(cube[3]):
            scores["matched"].add(h, k, vote, other)
    return scores, [v for _, _, v in best]


def panel(key: tuple[str, str]) -> tuple[list[Values], list[Values]]:
    """Split before any counting, including the vocabulary cut."""
    train, held = corpus.load(*key)
    results: list[Values] = []
    examples: list[Values] = []
    for view in ("words", "facing"):
        counts = Counter(triples(corpus.rows(train), facing=view == "facing"))
        test = groups(held, facing=view == "facing")
        scores, best = compare(counts, test)
        for name, s in scores.items():
            results.append(
                (
                    *key,
                    view,
                    name,
                    counts.total(),
                    sum(map(sum, test.values())),
                    *astuple(s),
                )
            )
        examples.extend((*key, view, *r) for r in best)
    print(*key, flush=True)
    return results, examples


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=4, mp_context=get_context("spawn")) as pool:
        tables = list(pool.map(panel, corpus.keys()))
    save(
        RESULTS / "scores.tsv",
        "sample panel view slice train held cubes decided wins losses ties control2 gain2 loss2 largest",
        (row for scores, _ in tables for row in scores),
    )
    save(
        RESULTS / "examples.tsv",
        "sample panel view l0 l1 m0 m1 r0 r1 t000 t011 t101 t110 t001 t010 t100 t111 held_even held_odd",
        (row for _, best in tables for row in best),
    )
