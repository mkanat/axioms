"""Vary recipient exposure and the independence required of later witnesses."""

from __future__ import annotations

from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.compare import Experiment, credit, partner
from ai.training.bridges.frames import OUT
from ai.training.bridges.probe import Evidence
from ai.training.bridges.sets import STUDY
from ai.training.bridges.tables import PG, Books, Cells
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.bridges.compare import Confirmation, Test, Winners

METHODS = ("narrow", "crossed", "raw", "neighbors_a", "neighbors_b", "size_b")


def quota(trial: Test) -> int:
    """Give all four donors and all four recipients the same number of turns."""
    counts = Counter(row.case.donor for row in trial.later)
    return min(counts[i] for i in range(4))


def frequent(sizes: Sequence[int]) -> Winners:
    """Choose the commonest available recipient separately for each donor."""
    largest = max(sizes)
    return tuple(i for i, n in enumerate(sizes) if n == largest)


def agreement(data: Sequence[Test], method: str) -> Counter[str]:
    """Compare actual assignments as well as the resulting number of hits."""
    counts: Counter[str] = Counter()
    for t in data:
        selected = t.predictions[method]
        winner = t.group.winner
        if winner not in selected:
            counts["excluded"] += 1
        else:
            counts["same" if len(selected) == 1 else "included_in_tie"] += 1
        hits = t.scores()
        delta = hits[winner] - credit(selected, hits)
        counts["won" if delta > 0 else "lost" if delta < 0 else "tied"] += 1
    return counts


def window(index: Index, end: int) -> tuple[int, ...]:
    """Keep the adjacency and up to four tokens on either side in its paragraph."""
    start, stop = index.starts[index.row(end) : index.row(end) + 2]
    return tuple(index.text[max(start, end - 5) : min(stop - 1, end + 5)])


class Replay(NamedTuple):
    """Locate each proposed adjacency using the book index instead of the probe."""

    index: Index
    books: Books

    def support(self, x: str, y: str, sign: int, seen: Evidence) -> tuple[int, int]:
        """Check both distinct windows and appearances in both halves of C."""
        pair = (x, y) if sign == 1 else (y, x)
        ends = self.index.witnesses(self.index.encode(pair), 2)
        starts, cut = self.books.starts, self.books.cut
        docs = {bisect_right(starts, p) - 1 for p in ends}
        if len(ends) != seen.count or len(docs) != seen.books:
            raise ValueError(f"Probe and independent lookup disagree for {pair}")
        if docs and min(docs) < cut:
            raise ValueError(f"Proposed position already seen in B for {pair}")
        if len(docs) < 2:
            return 0, 0
        first = window(self.index, ends[0])
        varied = any(window(self.index, p) != first for p in ends[1:])
        middle = cut + (len(self.books.ids) - cut) // 2
        return int(varied), int(min(docs) < middle <= max(docs))


def contrasts(
    study: Experiment,
    replay: Replay,
    recipients: dict[str, int],
    row: Confirmation,
    limit: int,
) -> Iterator[tuple[str, list[int]]]:
    """Apply each screen to all three recipients of the very same offer."""
    f = row.case
    hits = row.counts("twice")
    yield "all", hits
    if f.rank <= limit:
        yield "equal_quota", hits
    if max(recipients.values()) <= 2 * min(recipients.values()):
        yield "similar_frequency", hits
    reverse = [(x, f.word, -f.sign) for x in recipients]
    if not any(study.a.get(k, Evidence()).count or study.b[k].count for k in reverse):
        yield "both_unseen", hits
        yield "both_unseen_reversed", row.counts("reverse")
    checks = [
        replay.support(x, f.word, f.sign, h)
        for x, h in zip(recipients, row.seen, strict=True)
    ]
    yield "different_windows", [v for v, _ in checks]
    yield "both_halves", [h for _, h in checks]


@dataclass
class Comparison:
    """Count tied decisions exactly and count sets before pooling their offers."""

    donors: set[tuple[int, int]] = field(default_factory=set)
    margins: Counter[int] = field(default_factory=Counter)
    hits: dict[str, Fraction] = field(default_factory=lambda: defaultdict(Fraction))
    attempts: int = 0

    def add(self, t: Test, donor: int, sizes: list[int], hits: list[int]) -> None:
        """Keep the original pairings fixed even on a reduced list of offers."""
        self.attempts += 1
        self.donors.add((t.number, donor))
        self.margins[t.number] += 3 * hits[t.group.winner] - sum(hits)
        for method in METHODS:
            self.hits[method] += credit(t.predictions[method], hits)
        self.hits["frequent"] += credit(frequent(sizes), hits)

    def report(self, name: str) -> None:
        """Show the number of sets and donors still represented in this test."""
        outcomes = Counter((x > 0) - (x < 0) for x in self.margins.values())
        print(
            name,
            f"sets={len(self.margins)} donors={len(self.donors)} attempts={self.attempts}",
            f"won={outcomes[1]} tied={outcomes[0]} lost={outcomes[-1]}",
            *(f"{k}={float(v):.2f}".removesuffix(".00") for k, v in self.hits.items()),
        )


def main() -> None:
    """Replay the main and resolved mixed panels in both directions."""
    study = Experiment.open()
    index = Index(PG / "index")
    replay = Replay(index, Books.find(index))
    totals = Cells(OUT, "b", index).totals
    for name in STUDY:
        for sign in (1, -1):
            print(name, sign, flush=True)
            scores: dict[str, Comparison] = defaultdict(Comparison)
            trials = study.trials(name, sign)
            for t in trials:
                limit = quota(t)
                for row in t.later:
                    i = row.case.donor
                    words = [t.group.words[partner(k, i)] for k in range(3)]
                    recipients = {x: totals[x] for x in words}
                    sizes = list(recipients.values())
                    for label, hits in contrasts(study, replay, recipients, row, limit):
                        scores[label].add(t, i, sizes, hits)
            for label, stats in scores.items():
                stats.report(label)
            for method in ("raw", "neighbors_a", "neighbors_b"):
                print("narrow versus", method, dict(agreement(trials, method)))


if __name__ == "__main__":
    main()
