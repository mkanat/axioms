"""Use examples in a prompt to locate the same position in another paragraph."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from itertools import combinations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping

type Row = tuple[str, ...]
type Examples = list[tuple[str, str]]
type Cell = tuple[int, str]
type Span = tuple[int, int]
RADIUS = 4
WIDTH = 5


def occurrences(row: Row, text: str) -> Iterator[Span]:
    """Locate every exact occurrence. The upper bound is exclusive."""
    words = tuple(text.split())
    for i in range(len(row) - len(words) + 1):
        if row[i : i + len(words)] == words:
            yield i, i + len(words)


def spans(row: Row) -> Iterator[Span]:
    """Include all spans through the fixed maximum width."""
    for i in range(len(row)):
        for j in range(i + 1, min(len(row), i + WIDTH) + 1):
            yield i, j


def cells(row: Row, i: int, j: int) -> set[Cell]:
    """Make the entire interval [i, j) the origin, with its neighbors at ±1."""
    return {(-k, row[i - k]) for k in range(1, min(i, RADIUS) + 1)} | {
        (k, row[j + k - 1]) for k in range(1, min(len(row) - j, RADIUS) + 1)
    }


def intervals(row: Row, i: int, j: int) -> set[Cell]:
    """Require agreement on every Mass between the origin and each position."""
    return {(-k, " ".join(row[i - k : i])) for k in range(1, min(i, RADIUS) + 1)} | {
        (k, " ".join(row[j : j + k])) for k in range(1, min(len(row) - j, RADIUS) + 1)
    }


def form(words: Row) -> Row:
    """Keep the initial case of words, width of numbers and exact punctuation."""
    return tuple(
        "0" * len(w)
        if w.isdecimal()
        else "A"
        if w[0].isupper()
        else "a"
        if w[0].islower()
        else w
        for w in words
    )


@dataclass
class Table:
    """For each observation keep the set of example rows witnessing it."""

    positions: Counter[Cell] = field(default_factory=Counter)
    distances: Counter[Cell] = field(default_factory=Counter)
    masses: Counter[str] = field(default_factory=Counter)
    adjacent: Counter[Cell] = field(default_factory=Counter)
    start: Counter[int] = field(default_factory=Counter)
    forms: set[Row] = field(default_factory=set)
    examples: list[set[Cell]] = field(default_factory=list)

    def observe(self, row: Row, answer: str, extra: tuple[Span, ...] = ()) -> None:
        """Each example contributes at most once to a particular cell."""
        local: set[Cell] = set()
        whole: set[Cell] = set()
        starts: set[int] = set()
        for i, j in (*occurrences(row, answer), *extra):
            local.update(cells(row, i, j))
            whole.update(intervals(row, i, j))
            starts.add(i)
        self.examples.append(local)
        self.forms.add(form(tuple(answer.split())))
        self.start.update(starts)
        self.positions.update(local)
        self.distances.update({(abs(d), w) for d, w in local})
        self.masses.update({w for _, w in local})
        self.adjacent.update(whole)

    def compare(self, local: set[Cell]) -> dict[str, int]:
        """Compare signed agreement with removing, ignoring or reversing order."""
        return {
            "signed": sum(self.positions[c] for c in local),
            "reflected": sum(self.positions[(-d, w)] for d, w in local),
            "unsigned": sum(self.distances[c] for c in {(abs(d), w) for d, w in local}),
            "bag": sum(self.masses[w] for w in {w for _, w in local}),
        }


def align(pages: Mapping[str, Row], examples: Examples) -> Table:
    """Use the paragraph under each example title. Never infer a missing row."""
    table = Table()
    for title, answer in examples:
        table.observe(pages.get(title, ()), answer)
    return table


@dataclass
class Best:
    """Keep every distinct answer at the highest positive score."""

    score: int = 0
    answers: set[str] = field(default_factory=set)

    def add(self, answer: str, score: int) -> None:
        """Use the strongest occurrence as the answer's score."""
        if score > self.score:
            self.score = score
            self.answers = {answer}
        elif score and score == self.score:
            self.answers.add(answer)


def predict(
    row: Row, table: Table, rotated: Table, examples: Examples
) -> dict[str, list[str]]:
    """Rank all paragraph spans of width one to five, including punctuation."""
    results = {
        method: Best()
        for method in (
            "copy",
            "first",
            "frequency",
            "start",
            "bag",
            "unsigned",
            "reflected",
            "rotated",
            "interval",
            "signed",
            "form",
        )
    }
    for answer, count in Counter(y for _, y in examples).items():
        results["copy"].add(answer, count)
    counts: Counter[str] = Counter()
    for i, j in spans(row):
        answer = " ".join(row[i:j])
        local = cells(row, i, j)
        scores = table.compare(local)
        for name, score in scores.items():
            results[name].add(answer, score)
        contiguous = sum(table.adjacent[c] for c in intervals(row, i, j))
        results["interval"].add(answer, contiguous)
        results["rotated"].add(answer, sum(rotated.positions[c] for c in local))
        if form(row[i:j]) in table.forms:
            results["form"].add(answer, scores["signed"])
            results["start"].add(answer, table.start[i])
            results["first"].add(answer, len(row) - i)
            counts[answer] += 1
    for answer, count in counts.items():
        results["frequency"].add(answer, count)
    return {name: sorted(best.answers) for name, best in results.items()}


def subsets(row: Row, table: Table) -> Iterator[tuple[int, list[str]]]:
    """Try the signed rule with every subset of one, two and four examples."""
    support = []
    for i, j in spans(row):
        local = cells(row, i, j)
        scores = [len(local & demo) for demo in table.examples]
        if any(scores):
            support.append((" ".join(row[i:j]), scores))
    for size in (1, 2, 4):
        for subset in combinations(range(len(table.examples)), size):
            best = Best()
            for answer, scores in support:
                best.add(answer, sum(scores[index] for index in subset))
            yield size, sorted(best.answers)
