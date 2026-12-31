"""Compare identical requests across changes to the available training evidence."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.editions.unpaired import cohort
from ai.training.editions.unpaired.parts.design import OUT, PAIRS, Case
from ai.training.editions.unpaired.parts.evidence import conditions
from ai.training.editions.unpaired.parts.run import jobs
from ai.training.editions.unpaired.write.reference import PANELS, Key
from ai.training.editions.unpaired.write.run import WRITERS
from ai.training.editions.unpaired.write.score import read

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.unpaired.parts.run import Job

type Hits = tuple[int, ...]
type Table = dict[str, Hits]
type Index = tuple[str, int, str, str, str]
FIELDS = ("n", "exact", "other", "gains", "losses", "up", "down", "tied")


@dataclass
class Counts:
    """Sum paired observations and take each book's sign after pooling."""

    n: int = 0
    exact: int = 0
    other: int = 0
    both: int = 0
    margins: Counter[str] = field(default_factory=Counter)

    def update(self, eligible: int, x: int, y: int, books: dict[str, int]) -> None:
        """Count a win only when the two answers differ in correctness."""
        a, b = x & eligible, y & eligible
        self.n += eligible.bit_count()
        self.exact += a.bit_count()
        self.other += b.bit_count()
        self.both += (a & b).bit_count()
        for book, mask in books.items():
            if eligible & mask:
                self.margins[book] += (a & mask).bit_count() - (b & mask).bit_count()

    def fields(self) -> tuple[int, ...]:
        """Verify that the book breakdown and the overall totals agree."""
        if sum(self.margins.values()) != self.exact - self.other:
            raise ValueError("Book totals do not partition the requests")
        return (
            self.n,
            self.exact,
            self.other,
            self.exact - self.both,
            self.other - self.both,
            sum(n > 0 for n in self.margins.values()),
            sum(n < 0 for n in self.margins.values()),
            sum(n == 0 for n in self.margins.values()),
        )

    def include(self, trial: Counts) -> None:
        """Add one trial, keeping signed book differences until the final report."""
        self.n += trial.n
        self.exact += trial.exact
        self.other += trial.other
        self.both += trial.both
        self.margins.update(trial.margins)


def table(job: Job, key: Key) -> Table:
    """Retain the exact hit sets and check independent controls for consistency."""
    result = read(job, key, "second")
    plain = result[("second", "align")].exact
    if any(result[(c, "align")].exact != plain for c in job.conditions):
        raise ValueError("Copying should be independent of training evidence")
    for left, right in (
        ("second", "shuffle"),
        ("second", "shuffle_errors"),
        ("remote", "remote_shuffle"),
    ):
        if right in job.conditions:
            for method in ("loose", "pivot"):
                if result[(left, method)].exact != result[(right, method)].exact:
                    raise ValueError(
                        "Changing only pairing affected an unpaired writer"
                    )
    return {
        (c if w == "strong" else f"{c}.{w}"): r.exact for (c, w), r in result.items()
    }


def comparisons(case: Case) -> Iterator[tuple[str, str]]:
    """Name both members of each comparison, with Strong as the default writer."""
    for name in conditions(case):
        if name != "second":
            yield "second", name
    for writer in WRITERS[1:]:
        yield "second", "second." + writer
    yield "thin", "thin_first"
    if case.quarters:
        for method in ("second", "thin"):
            yield method, method + ".disjoint"
    else:
        yield "remote", "remote_shuffle"
        for writer in WRITERS[1:]:
            yield "remote", "remote." + writer


def direction(pair: str, name: str) -> Iterator[tuple[Case, Key, Table]]:
    """Re-use the same address and cut masks at all five overlaps."""
    tasks = [(c, job) for c, job in jobs(pair) if job.direction == name]
    key = Key.read(tasks[0][1])
    disjoint: dict[Case, Table] = {}
    for case, job in tasks:
        hits = table(job, key)
        start = Case(case.unit, 0, case.side)
        if case.quarters == 0:
            disjoint[start] = hits
        for method in ("second", "thin"):
            hits[method + ".disjoint"] = disjoint[start][method]
        if hits["second.align"] != disjoint[start]["second.align"]:
            raise ValueError("Literal placement changed across datasets")
        yield case, key, hits


def measure(pair: str) -> None:
    """Keep the two halves and writing directions separate as well as combined."""
    base = OUT / pair
    totals: dict[Index, Counts] = defaultdict(Counts)
    headers = ("unit", "quarters", "panel", "choice", "baseline")
    with (base / "trials.tsv").open("w", encoding="ascii") as trials:
        print("direction", "side", *headers, *FIELDS, sep="\t", file=trials)
        for name in cohort.directions((pair,)):
            for case, key, hits in direction(pair, name):
                for x, y in comparisons(case):
                    for panel, level in PANELS.items():
                        index = (case.unit, case.quarters, panel, x, y)
                        current = Counts()
                        current.update(
                            key.panels[panel],
                            hits[x][level],
                            hits[y][level],
                            key.books,
                        )
                        totals[index].include(current)
                        print(
                            name,
                            case.side,
                            *index,
                            *current.fields(),
                            sep="\t",
                            file=trials,
                        )
                print(name, case.name, flush=True)
    with (base / "results.tsv").open("w", encoding="ascii") as merged:
        print(*headers, *FIELDS, sep="\t", file=merged)
        for index, counts in totals.items():
            print(*index, *counts.fields(), sep="\t", file=merged)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=PAIRS)
    measure(PAIRS[parser.parse_args().group])
