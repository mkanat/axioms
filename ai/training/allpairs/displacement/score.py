"""Compare all proposals and a fixed budget per rule to held-out windows."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from heapq import heappush, heappushpop
from typing import TYPE_CHECKING

from .discover import OUTPUT, ROOT, RULES, rows

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from .discover import Pair


def reference(path: Path) -> dict[Pair, set[str]]:
    """Read actual interiors, preserving order and counting each type once."""
    observed: dict[Pair, set[str]] = defaultdict(set)
    for row in rows(path):
        for i, a in enumerate(row):
            if not a.isalpha():
                continue
            for j in range(i + 2, min(i + 4, len(row) - 1)):
                if not row[j - 1].isalpha():
                    break
                b = row[j]
                if b.isalpha() and a != b:
                    observed[(a, b)].add(" ".join(row[i + 1 : j]))
    return observed


@dataclass(slots=True)
class Result:
    """Outcomes of a proposal, beyond the information available for ranking."""

    pair: Pair
    repeated: bool
    choice: bool
    observed: bool
    possible: bool
    width: bool
    exact: bool
    double: bool
    supported: bool
    mixed: bool
    possible_double: bool


@dataclass
class Summary:
    """Counts with matched gains and losses."""

    counts: Counter[str] = field(default_factory=Counter)
    correct: set[Pair] = field(default_factory=set)

    def record(self, r: Result) -> None:
        """Count a pair only once per rule."""
        c = self.counts
        c["n"] += 1
        c["any"] += r.observed
        c["possible"] += r.possible
        c["width"] += r.width
        c["choice"] += r.choice
        c["possible_choice"] += r.possible and r.choice
        c["once"] += not r.repeated
        c["possible_once"] += r.possible and not r.repeated
        c["double"] += r.double
        c["supported"] += r.supported
        c["mixed"] += r.mixed
        c["mixed_possible"] += r.mixed and r.possible
        c["mixed_double_possible"] += r.mixed and r.possible_double
        c["mixed_width"] += r.mixed and r.width
        c["possible_double"] += r.possible_double
        if r.exact:
            self.correct.add(r.pair)
            c["exact"] += 1
            c["exact_choice"] += r.choice
            c["exact_once"] += not r.repeated
            c["exact_double"] += r.double
            c["exact_supported"] += r.supported


def report(stats: list[Summary]) -> None:
    """Report paired gains against direct by target pair."""
    keys = list(stats[0].counts)
    print("rule", *keys, "gain loss")
    direct = stats[0].correct
    for name, summary in zip(RULES, stats, strict=True):
        print(
            name,
            *(summary.counts[k] for k in keys),
            len(summary.correct - direct),
            len(direct - summary.correct),
        )


def outcomes(
    pair: Pair, count: str, fields: list[str], actual: set[str]
) -> Iterator[tuple[float, float, Result]]:
    """Score each rule against the same opportunities."""
    options = fields[len(RULES) :]
    possible = actual.intersection(options)
    widths = {" " in x for x in possible}
    mixed = len({" " in x for x in options}) > 1
    supported = float(fields[RULES.index("raw")].split()[1]) > 0
    for winner in fields[: len(RULES)]:
        i, value, direct = winner.split()
        option = options[int(i)]
        double = " " in option
        result = Result(
            pair,
            int(count) > 1,
            len(options) > 1,
            bool(actual),
            bool(possible),
            double in widths,
            option in actual,
            double,
            supported,
            mixed,
            True in widths,
        )
        yield float(value), float(direct), result


def score(path: Path, proposals: Path, budget: int = 10000) -> None:
    """Rank independently of confirmation, resolving ties in file order."""
    observed = reference(path)
    full = [Summary() for _ in RULES]
    limited = [Summary() for _ in RULES]
    heaps: list[list[tuple[float, float, int, Result]]] = [[] for _ in RULES]
    total = 0
    with proposals.open(encoding="utf-8") as source:
        for num, line in enumerate(source):
            a, b, count, *fields = line.rstrip().split("\t")
            total += len(fields) - len(RULES)
            for k, (value, direct, result) in enumerate(
                outcomes((a, b), count, fields, observed.get((a, b), set()))
            ):
                heap = heaps[k]
                full[k].record(result)
                item = (value, direct, -num, result)
                if len(heap) < budget:
                    heappush(heap, item)
                else:
                    heappushpop(heap, item)
    print("options", total)
    report(full)
    for heap, summary in zip(heaps, limited, strict=True):
        for *_, result in heap:
            summary.record(result)
    report(limited)


if __name__ == "__main__":
    score(ROOT / "test.txt", OUTPUT)
