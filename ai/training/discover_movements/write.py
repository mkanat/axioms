"""Find the Collections to move in a fresh sentence, and choose a new Mass."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import combinations, pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.discover_movements.discovery import MODES, observe
from ai.training.discover_movements.mine import Aligned, retained

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence

    from ai.training.discover_movements.mine import Order, Pattern, Words

EMPTY = "\0"
type Parts = tuple[Words, ...]
type Scores = tuple[int, ...]
type Matrix = dict[tuple[int, str], Counter[str]]


def edges(pieces: Parts) -> Words:
    """Give the first and last Masses of each aligned Collection."""
    return tuple(x for p in pieces for x in (p[0], p[-1]))


def majority(d: Counter[str]) -> str:
    """Resolve count ties by the Mass in alphabetical order."""
    return min(d, key=lambda s: (-d[s], s))


def slots(parts: Iterable[tuple[Parts, str]]) -> tuple[Matrix, Counter[str]]:
    """Count uses of an insertion at each edge and over the whole movement."""
    table: Matrix = defaultdict(Counter)
    total: Counter[str] = Counter()
    for item, add in parts:
        total[add] += 1
        for j, x in enumerate(edges(item)):
            table[(j, x)][add] += 1
    return dict(table), total


def priority(matrix: Matrix, width: int) -> tuple[Scores, Scores]:
    """Prefer the origin with the most repeated unopposed insertions."""
    certain = [0] * width
    for (j, _), d in matrix.items():
        if len(d) == 1 and d.total() >= 2:
            certain[j] += d.total()
    return tuple(certain), tuple(sorted(range(width), key=lambda j: (-certain[j], j)))


def choose(table: Matrix, total: Counter[str], keys: Words, which: Scores) -> str:
    """Use the first aligned origin seen before and consult others to break ties."""
    choices: list[str] = []
    for j in which:
        q = table.get((j, keys[j]))
        if q:
            if not choices:
                choices = list(q)
            n = max(q[x] for x in choices)
            choices = [x for x in choices if q[x] == n]
            if len(choices) == 1:
                return choices[0]
    return min(choices or total.keys(), key=lambda x: (-total[x], x))


class Boundary:
    """Record exact positions of Collection edges, retaining their witnesses."""

    def __init__(self, items: Sequence[Parts]) -> None:
        """Store row sets as integers to make repeated intersections cheap."""
        entries: dict[tuple[int, str], int] = defaultdict(int)
        widths: Counter[Scores] = Counter()
        for n, item in enumerate(items):
            for i, x in enumerate(edges(item)):
                entries[(i, x)] |= 1 << n
            widths[tuple(map(len, item))] += 1
        self.size = len(items)
        self.matrix = dict(entries)
        self.widths = widths

    def matches(self, keys: Words, rows: int) -> tuple[int, int]:
        """Highest number of edges matching together on at least two rows."""
        bins = [rows]
        for j, w in enumerate(keys):
            bits = self.matrix.get((j, w), 0) & rows
            if not bits:
                continue
            bins.append(0)
            for p in reversed(range(1, len(bins))):
                bins[p] |= bins[p - 1] & bits
        for n in reversed(range(1, len(bins))):
            hits = bins[n].bit_count()
            if hits >= 2:
                return n, hits
        return 0, rows.bit_count()


class Proposal(NamedTuple):
    """One division of the input and a set of agreeing rows for its movement."""

    pieces: Parts
    remove: str
    witnesses: int
    fixed: str

    def aligned(self, rule: Order, add: str) -> Aligned:
        """Materialize the ordered row with a selected insertion."""
        return Aligned(
            rule._replace(remove=self.remove, add=self.fixed or add), self.pieces
        )


def split(words: Words, shape: Pattern) -> Iterator[tuple[Parts, str]]:
    """Range over every cut with one Mass occupying the changed position."""
    for cuts in combinations(range(1, len(words)), len(shape) - 1):
        parts = []
        removed = ""
        for (i, j), slot in zip(pairwise((0, *cuts, len(words))), shape, strict=True):
            if slot:
                parts.append(words[i:j])
            elif j == i + 1:
                removed = words[i]
            else:
                break
        else:
            yield tuple(parts), removed


class Result(NamedTuple):
    """Return a specific sentence with scores for two ways of choosing the cuts."""

    choice: Aligned
    aligned: Scores
    widths: Scores

    def text(self) -> Words:
        """Recombine the changed row."""
        return self.choice.rows()[1]


class Writer:
    """Transfer a single learned movement to fresh words and optional opening."""

    def __init__(self, rule: Order, training: Sequence[Aligned]) -> None:
        """Associate source shapes with observed lexical anchors."""
        self.rule = rule
        self.left = Boundary([s.pieces for s in training])
        self.matrix, self.counts = slots((s.pieces, s.order.add) for s in training)
        self.scores, self.order = priority(self.matrix, len(training[0].pieces) * 2)
        allowed: dict[str, int] = defaultdict(int)
        given: dict[str, int] = defaultdict(int)
        for i, x in enumerate(training):
            allowed[x.order.remove] |= 1 << i
            given[x.order.add] |= 1 << i
        self.allowed = dict(allowed)
        self.given = dict(given)

    def options(self, source: Words, prefix: Words = ()) -> Iterator[Proposal]:
        """Locate every cut that can write the supplied beginning."""
        for chunks, x in split(source, self.rule.before):
            matches = self.allowed.get(x, 0)
            if not matches:
                continue
            change = Aligned(self.rule._replace(remove=x, add=EMPTY), chunks)
            _, right = change.rows()
            fixed = ""
            if EMPTY in right:
                p = right.index(EMPTY)
                if len(prefix) > p:
                    fixed = prefix[p]
                    matches &= self.given.get(fixed, 0)
                    right = (*right[:p], fixed, *right[p + 1 :])
                elif source == right[:p] + right[p + 1 :] and not x:
                    continue
            if matches and right[: len(prefix)] == prefix:
                yield Proposal(chunks, x, matches, fixed)

    def choices(self, source: Words, prefix: Words = ()) -> Iterator[Result]:
        """Generate the same ordered possibilities for all ways of placing the cuts."""
        for option in self.options(source, prefix):
            keys = edges(option.pieces)
            add = choose(self.matrix, self.counts, keys, self.order)
            candidate = option.aligned(self.rule, add)
            r = candidate.order
            _, b = candidate.rows()
            if retained(source, r.remove).isdisjoint(retained(b, r.add)):
                n = self.left.widths[tuple(map(len, option.pieces))]
                yield Result(
                    candidate,
                    (*self.left.matches(keys, option.witnesses), n),
                    (n, option.witnesses.bit_count()),
                )

    def write(self, source: Words, prefix: Words = ()) -> Aligned | None:
        """Choose cuts and insertion without seeing the requested ending."""
        result = max(
            self.choices(source, prefix), key=lambda item: item.aligned, default=None
        )
        return result.choice if result else None


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("mode", choices=MODES)
    args.add_argument("source")
    args.add_argument("prefix", nargs="?", default="")
    argv = args.parse_args()
    moves, examples = observe()
    program = Writer(moves[argv.mode].rule, examples[argv.mode])
    result = program.write(
        tuple(argv.source.casefold().split()), tuple(argv.prefix.casefold().split())
    )
    if result:
        print(result.order.show())
        print(" | ".join(" ".join(p) for p in result.pieces))
        print(" ".join(result.rows()[1]))
    else:
        print("No eligible change")
