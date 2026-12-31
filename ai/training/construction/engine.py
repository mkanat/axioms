"""Construct whole rows by comparing both sides of an alignment."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from itertools import product
from math import fsum
from sys import intern
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import ROOT, number

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

type Row = tuple[str, ...]
type Score = tuple[float, ...]
type Profile = set[tuple[str, int]]
type Rays = tuple[Row, Row]


@dataclass(frozen=True)
class Origin:
    """One occurrence, with both sides read outwards from it."""

    source: str
    left: Row
    right: Row


@dataclass(frozen=True)
class Join:
    """The two alignments, fused at one origin with a common terminator."""

    pivot: str
    stop: str
    first: Origin
    last: Origin

    @property
    def words(self) -> Row:
        """Read the first left ray backwards and the last right ray forwards."""
        return (*reversed(self.first.left), self.pivot, *self.last.right)

    @property
    def text(self) -> str:
        """Render without inferring case."""
        return " ".join(self.words) + self.stop

    @property
    def sides(self) -> tuple[Rays, Rays]:
        """The two within-column comparisons."""
        return (self.first.left, self.last.left), (self.first.right, self.last.right)


def _corpus() -> Iterator[tuple[str, Row]]:
    for corpus in ("brown", "books"):
        with (ROOT / corpus / "train.txt").open(encoding="utf-8") as stream:
            for i, line in enumerate(stream):
                yield f"{corpus}/{i}", tuple(map(intern, line.casefold().split()))


def clean(row: Row) -> bool:
    """Limit the kind of complete row attempted in both experiments."""
    return row[-1] in {".", "?", "!"} and all(w.isalpha() for w in row[:-1])


def improves(best: dict[str, Score], method: str, score: Score, ties: set[str]) -> bool:
    """Note ties across distinct texts before breaking them by hash."""
    old = best.get(method)
    if old is None or score[:-1] > old[:-1]:
        ties.discard(method)
    elif score[:-1] == old[:-1] and score[-1] != old[-1]:
        ties.add(method)
    if old is None or score > old:
        best[method] = score
        return True
    return False


class Evidence:
    """Observed signed positions, absolute occurrences and possible donor rows."""

    def __init__(self, rows: Iterable[tuple[str, Row]] | None = None):
        """Use every row for Mobility and novelty, simpler rows for construction."""
        self.profiles: dict[str, Profile] = defaultdict(set)
        self.positions: dict[str, list[tuple[Row, int]]] = defaultdict(list)
        self.donors: dict[str, list[tuple[str, Row]]] = defaultdict(list)
        self.similarities: dict[tuple[str, str], float] = {}
        self.sources: dict[Row, str] = {}
        if rows is None:
            rows = _corpus()
        for source, row in rows:
            self.sources.setdefault(row, source)
            for i, mass in enumerate(row):
                self.positions[mass].append((row, i))
                self.profiles[mass].add((row[i - 1] if i else "<Start>", 1))
                self.profiles[mass].add(
                    (row[i + 1] if i + 1 < len(row) else "<End>", -1)
                )
            if clean(row):
                for word in set(row[:-1]):
                    self.donors[word].append((source, row))

    def compare(self, a: str, b: str) -> float:
        """Fraction of both Masses' positions shared with the other."""
        if a == b:
            return 1.0
        key = (a, b) if a < b else (b, a)
        if key not in self.similarities:
            first, second = self.profiles[a], self.profiles[b]
            self.similarities[key] = (
                2 * len(first & second) / (len(first) + len(second))
            )
        return self.similarities[key]

    def agreement(self, rays: Rays, *, exact: bool) -> float:
        """Unpaired outer columns give no credit."""
        a, b = rays
        pairs = zip(a, b, strict=False)
        return fsum((x == y) if exact else self.compare(x, y) for x, y in pairs) / max(
            len(a), len(b)
        )

    def observed(self, words: Row) -> bool:
        """Check exact contiguous support using the rarest member as the origin."""
        i = min(range(len(words)), key=lambda j: len(self.positions[words[j]]))
        return any(
            j >= i and row[j - i : j - i + len(words)] == words
            for row, j in self.positions[words[i]]
        )

    def seen_offset(self, first: str, second: str, distance: int) -> bool:
        """Check the proposed signed offset between the two requested words."""
        return any(
            0 <= i + distance < len(row) and row[i + distance] == second
            for row, i in self.positions[first]
        )

    def longest(self, words: Row) -> int:
        """Longest contiguous run found in any one row."""
        for n in range(len(words), 0, -1):
            if any(self.observed(words[j : j + n]) for j in range(len(words) - n + 1)):
                return n
        return 0

    def fresh(self, words: Row) -> bool:
        """Reject any run longer than three quarters of the proposed row."""
        width = 3 * len(words) // 4 + 1
        return not any(
            self.observed(words[i : i + width]) for i in range(len(words) - width + 1)
        )

    def _origins(
        self, word: str, *, single: bool, left: bool
    ) -> dict[tuple[str, str], list[Origin]]:
        groups: dict[tuple[str, str], list[Origin]] = defaultdict(list)
        # Bound the search for very frequent requests, in a stable order.
        for source, row in sorted(self.donors[word], key=lambda item: number(item[0]))[
            :192
        ]:
            for i in range(1, len(row) - 2):
                if single != (word == row[i]):
                    continue
                origin = Origin(source, row[i - 1 :: -1], row[i + 1 : -1])
                ray = origin.left if left else origin.right
                if 2 <= len(ray) <= 10 and (single or word in ray):
                    groups[(row[i], row[-1])].append(origin)
        return groups

    def joins(self, request: Row) -> Iterator[Join]:
        """Enumerate both orders and align donors on a common Mass."""
        single = len(request) == 1
        for order in [request] if single else [request, request[::-1]]:
            before = self._origins(order[0], single=single, left=True)
            after = self._origins(order[-1], single=single, left=False)
            for key in sorted(before.keys() & after.keys()):
                for a, b in product(before[key], after[key]):
                    if a.source == b.source:
                        continue
                    join = Join(*key, a, b)
                    words = join.words
                    n = len(words)
                    if (
                        n > 15
                        or len(set(words)) != n
                        or 4 * (1 + max(len(a.left), len(b.right))) > 3 * n
                    ):
                        continue
                    if self.fresh(words):
                        yield join

    def choices(self, request: Row, ties: set[str] | None = None) -> dict[str, Join]:
        """Choose a sentence under each rule. Share tie-breaking across rules."""
        best: dict[str, Score] = {}
        if ties is None:
            ties = set()
        selected: dict[str, Join] = {}
        for join in self.joins(tuple(sorted(request))):
            tie = number(join.text)
            a, b = sorted(self.agreement(rays, exact=False) for rays in join.sides)
            c, d = sorted(self.agreement(rays, exact=True) for rays in join.sides)
            for policy, score in (
                ("both", (a, b, tie)),
                ("one", (b, 0.0, tie)),
                ("mass", (c, d, tie)),
                (str(len(join.words)), (0.0, 0.0, tie)),
            ):
                if improves(best, policy, score, ties):
                    selected[policy] = join
        if not selected:
            return {}
        length = str(len(selected["both"].words))
        if length in ties:
            ties.add("plain")
        return {
            "both": selected["both"],
            "one": selected["one"],
            "mass": selected["mass"],
            "plain": selected[length],
        }
