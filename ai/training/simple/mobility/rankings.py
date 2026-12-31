"""Identify which use of X takes the offered Y."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from itertools import groupby
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.mobility.answers import (
    OUTCOMES,
    articles,
    correct,
    discovery_counts,
    latest,
    lexical,
    outcome,
    placement,
)
from ai.training.simple.mobility.positions import (
    FILES,
    METHODS,
    addresses,
    claims,
    entries,
)
from ai.training.simple.mobility.train import OUT

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.simple.mobility.answers import Article
    from ai.training.simple.mobility.positions import Claim, Entry, Support

SCORES = (*METHODS, "alone", "present", "balance", "raw-y", "drop", "among-changes")
PRIMARY = SCORES.index("joint")
type Counts = tuple[int, int, int]
type Groups = tuple[list[Claim], list[Claim]]


def compare(n: int, d: int, m: int, e: int) -> int:
    """Compare exact shares. Missing evidence is a distinct kind of tie."""
    if d == 0 or e == 0:
        return 2
    margin = n * e - m * d
    return (margin > 0) - (margin < 0)


def ratios(a: Support, b: Support) -> int:
    """Give one vote to each training article containing just one spelling."""
    return compare(a.y, a.x + a.y, b.y, b.x + b.y)


def verdicts(a: Claim, b: Claim) -> tuple[int, ...]:
    """Evaluate all forecasts on these same two article placements."""
    if a.k != b.k or a.row == b.row:
        raise ValueError(
            "Questions must be for distinct articles with the same exchange"
        )
    p = a.counts["joint"]
    q = b.counts["joint"]
    results = tuple(ratios(a.counts[m], b.counts[m]) for m in METHODS)
    if results[0] not in {0, 2}:
        raise ValueError("Unconditional use distinguished the two articles")
    return (
        *results,
        compare(p.y, p.total, q.y, q.total),
        compare(p.y + p.both, p.total, q.y + q.both, q.total),
        compare(p.y - p.x, p.total, q.y - q.x, q.total),
        compare(p.y, 1, q.y, 1),
        compare(p.y + p.neither, p.total, q.y + q.neither, q.total),
        compare(p.y, p.y + p.neither, q.y, q.y + q.neither),
    )


class Choice(NamedTuple):
    """Record outcomes for the proposed Y position and the opposing X position."""

    k: int
    for_y: int
    for_x: int
    results: tuple[int, ...]

    def order(self) -> bytes:
        """Use no outcomes of the comparison to allocate an independent subset."""
        return hashlib.sha256(
            f"sample/{self.k}/{self.for_y}/{self.for_x}".encode()
        ).digest()


def disjoint(options: list[Choice]) -> Iterator[Choice]:
    """Use each page and each exchange at most once in a deterministic second check."""
    pages: set[int] = set()
    terms: set[int] = set()
    for c in sorted(options, key=Choice.order):
        if c.k in terms or c.for_y in pages or c.for_x in pages:
            continue
        terms.add(c.k)
        pages.update((c.for_y, c.for_x))
        yield c


@dataclass
class Results:
    """Count failures, equal answers, missing evidence and changes versus joint."""

    greater: int = 0
    equal: int = 0
    missing: int = 0
    lower: int = 0
    improved: int = 0
    worsened: int = 0
    exchanges: dict[int, list[int]] = field(default_factory=dict)

    def include(self, k: int, v: int, joint: int) -> None:
        """Compare with joint placement after missing answers receive a tie."""
        self.greater += v == 1
        self.equal += v == 0
        self.missing += v == 2
        self.lower += v == -1
        score = 0 if v == 2 else v
        self.improved += score > joint
        self.worsened += score < joint
        bucket = self.exchanges.setdefault(k, [0, 0])
        bucket[0] += score
        bucket[1] += 1

    def summarize(self) -> tuple[int | str, ...]:
        """Report the pooled and equally exchange-weighted shares with half credit."""
        n = self.greater + self.equal + self.missing + self.lower
        macro = sum(0.5 + 0.5 * a / b for a, b in self.exchanges.values()) / len(
            self.exchanges
        )
        pooled = 0.5 + 0.5 * (self.greater - self.lower) / n
        return (
            n,
            self.greater,
            self.equal,
            self.missing,
            self.lower,
            f"{pooled:.8f}",
            len(self.exchanges),
            f"{macro:.8f}",
            self.improved,
            self.worsened,
        )


def scopes(e: Entry, previous: Counts) -> Iterator[str]:
    """Wholly new exchanges and broad subdivisions, defined before matching pages."""
    yield "all"
    yield f"round-{e.round}"
    if latest(e, previous):
        yield f"new-{e.round}"
    if len(e.x) + len(e.y) > 2:
        yield "collection"
    else:
        yield "words"
        if lexical(e):
            yield "distinct-spellings"
    if e.round > 1:
        yield "later"


def strata(article: Article, c: Claim, e: Entry, answer: int) -> Iterator[str]:
    """Check aligned choices in addition to use anywhere on the new page."""
    if article.clean:
        yield "clean"
    if not article.equal:
        yield "changed"
    if article.longest < 8:
        yield "under-eight"
    internal = c.i >= 3 and c.i + len(e.x) + 3 <= len(article.ordinary)
    if internal:
        yield "internal"
    unseen = not c.counts["exact"].total
    if unseen:
        yield "new-edges"
    if article.clean and unseen and not article.equal:
        yield "clean-changed-new"
    phrase = e.y if answer == 2 else e.x
    if correct(article, c.i, e, phrase):
        yield "aligned"
        if not article.equal:
            yield "aligned-changed"
        if unseen:
            yield "aligned-new"
        if internal:
            yield "aligned-internal"
        if correct(article, c.i, e, phrase, 3):
            yield "six-neighbors"


def partition(
    e: Entry, rows: list[Article], questions: Iterable[Claim], outcomes: Counter[int]
) -> dict[str, Groups]:
    """Classify the new choices using no ordering derived from a forecast."""
    parts: defaultdict[str, Groups] = defaultdict(lambda: ([], []))
    for c in questions:
        row = rows[c.row]
        result = outcome(row, e)
        outcomes[result] += 1
        if result not in {1, 2}:
            continue
        index = result - 1
        parts["all"][index].append(c)
        for label in strata(row, c, e, result):
            parts[label][index].append(c)
    return dict(parts)


def pair(groups: Groups, rows: list[Article]) -> Iterator[Choice]:
    """Within the exchange and subgroup use each row no more than once."""
    for bucket in groups:
        bucket.sort(key=lambda c: rows[c.row].order)
    for x, y in zip(*groups, strict=False):
        yield Choice(x.k, y.row, x.row, verdicts(y, x))


def fixed(groups: Groups, rows: list[Article], e: Entry, d: int) -> Iterator[Choice]:
    """Require the same d nearest ordinary words or boundaries on both sides."""
    if not all(groups):
        return
    # Index the less frequent outcome first.
    frames: dict[tuple[str, ...], Groups] = {}
    first = int(len(groups[0]) > len(groups[1]))
    for j in (first, 1 - first):
        for c in groups[j]:
            frame = placement(rows[c.row], c.i, e, e.x, d)
            if j == first:
                frames.setdefault(frame, ([], []))
            if frame in frames:
                frames[frame][j].append(c)
    for matched in frames.values():
        for decision in pair(matched, rows):
            if decision.results[METHODS.index("near")] not in {0, 2}:
                raise ValueError("One-neighbor ballots disagree on identical neighbors")
            yield decision


class Census:
    """Keep every conditional comparison, including unanswered ones."""

    def __init__(self) -> None:
        """Start with no chosen answers."""
        self.results: defaultdict[tuple[str, str], Results] = defaultdict(Results)
        self.signals: defaultdict[str, Counter[int]] = defaultdict(Counter)
        self.options: list[Choice] = []
        self.detail: list[tuple[int, ...]] = []

    def add(self, scope: str, c: Choice) -> None:
        """Include all controls on the same physical pair of questions."""
        baseline = c.results[PRIMARY]
        joint = 0 if baseline == 2 else baseline
        for m, v in zip(SCORES, c.results, strict=True):
            self.results[(scope, m)].include(c.k, v, joint)

    def observe(
        self,
        k: int,
        e: Entry,
        previous: Counts,
        rows: list[Article],
        questions: Iterable[Claim],
    ) -> None:
        """Match the trials and preserve the opportunity denominator at each exchange."""
        answers: Counter[int] = Counter()
        groups = partition(e, rows, questions, answers)
        self.detail.append((k, *(answers[i] for i in range(5))))
        for category in scopes(e, previous):
            self.signals[category].update(answers)
        for label, subset in groups.items():
            for c in pair(subset, rows):
                if label == "all":
                    self.options.append(c)
                    for category in scopes(e, previous):
                        self.add(category, c)
                else:
                    self.add(label, c)
        if "all" in groups:
            for width in (1, 2):
                for c in fixed(groups["all"], rows, e, width):
                    self.add(f"fixed-{width}", c)

    def save(self, folder: Path) -> None:
        """Retain the comparison columns needed to independently pool articles."""
        folder.mkdir(exist_ok=True)
        with (folder / "paired.tsv").open("w", encoding="utf-8") as f:
            print("k", "uses_y", "uses_x", *SCORES, sep="\t", file=f)
            for c in self.options:
                print(c.k, c.for_y, c.for_x, *c.results, sep="\t", file=f)
        for c in disjoint(self.options):
            self.add("disjoint", c)
        with (folder / "ranks.tsv").open("w", encoding="utf-8") as f:
            print(
                "scope",
                "method",
                "pairs",
                "wins",
                "ties",
                "missing",
                "losses",
                "share",
                "types",
                "macro",
                "better",
                "worse",
                sep="\t",
                file=f,
            )
            for (scope, m), r in sorted(self.results.items()):
                print(scope, m, *r.summarize(), sep="\t", file=f)
        with (folder / "opportunities.tsv").open("w", encoding="utf-8") as f:
            print("scope", *OUTCOMES, sep="\t", file=f)
            for scope, counter in sorted(self.signals.items()):
                print(scope, *(counter[i] for i in range(5)), sep="\t", file=f)
        with (folder / "individual.tsv").open("w", encoding="utf-8") as f:
            print("k", *OUTCOMES, sep="\t", file=f)
            for row in self.detail:
                print(*row, sep="\t", file=f)


def assess(split: str, *, different: bool) -> None:
    """Read new placements and report matched choices, independently by cohort."""
    _, ledger = addresses(split, different=different)
    rows = articles(split, different=different)
    proposals = entries(OUT / "exchanges.tsv")
    chances = discovery_counts(proposals)
    census = Census()
    for k, questions in groupby(claims(ledger), key=lambda question: question.k):
        census.observe(k, proposals[k], chances[k], rows, questions)
    census.save(ledger.with_suffix(".scores"))
    print(
        ledger,
        len(census.options),
        "assignments",
        census.results[("all", "joint")].summarize(),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=FILES)
    parser.add_argument("--different", action="store_true")
    args = parser.parse_args()
    assess(args.split, different=args.different)
