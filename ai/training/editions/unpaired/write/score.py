"""Compare sealed completions on each book, using the same requests for every condition."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.unpaired.write.reference import (
    PANELS,
    Key,
    Masks,
)
from ai.training.editions.unpaired.write.run import (
    FIELDS,
    HEADER,
    WRITERS,
    arguments,
)
from ai.training.editions.write.run import END, WIDE

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.editions.unpaired.write.reference import Wanted
    from ai.training.editions.unpaired.write.run import Job

BY_BOOK = (
    "direction",
    "book",
    "panel",
    "condition",
    "writer",
    "n",
    "exact",
    "differ",
    "gains",
    "losses",
)
PAIRED = ("direction", "book", "panel", "condition", "baseline", "n", "gains", "losses")


class Answer(NamedTuple):
    """Issued text at each scoring extent."""

    first: str
    six: str
    full: str

    @classmethod
    def read(cls, raw: str, k: int) -> Answer:
        """Count early stops as failures for six real positions and check termination."""
        full = k in {0, WIDE}
        first = raw.partition(" ")[0]
        end = raw == END or raw.endswith(" " + END)
        if not first or raw.endswith(" ") or "  " in raw or END + " " in raw:
            raise ValueError("Malformed issued continuation")
        if full and not end:
            raise ValueError("Missing End at complete opening")
        if not full and (
            raw.count(" ") > WIDE - 1 or (not end and raw.count(" ") != WIDE - 1)
        ):
            raise ValueError("Incomplete or overlong issued continuation")
        if full:
            return cls(first, " ".join(raw.split(" ", WIDE)[:WIDE]), raw)
        return cls(first, raw, "")


class Result(NamedTuple):
    """Packed sets in order first, continue, six, full."""

    exact: tuple[int, ...]
    differ: tuple[int, ...]


class Counts:
    """Collect hits and disagreements for one method while scanning the ledger."""

    def __init__(self, n: int) -> None:
        """Allocate one mask per comparison."""
        self.hit = tuple(Masks(n) for _ in range(4))
        self.differ = tuple(Masks(n) for _ in range(4))

    def add(self, i: int, expected: Wanted, a: Answer, focus: Answer) -> None:
        """Compare actual answers with each other even when neither matches."""
        first, more, six, full = self.hit
        d_first, d_more, d_six, d_full = self.differ
        if a.first == expected.first:
            first.add(i)
        if a.first != END:
            more.add(i)
        if expected.six and a.six == expected.six:
            six.add(i)
        if expected.full and a.full == expected.full:
            full.add(i)
        if a.first != focus.first:
            d_first.add(i)
            if (a.first == END) != (focus.first == END):
                d_more.add(i)
        if expected.six and a.six != focus.six:
            d_six.add(i)
        if expected.full and a.full != focus.full:
            d_full.add(i)

    def result(self) -> Result:
        """Enable exact intersections by row using integer bit operations."""
        return Result(
            tuple(m.packed() for m in self.hit),
            tuple(m.packed() for m in self.differ),
        )


def responses(path: Path, key: Key) -> Iterator[tuple[Wanted, list[Answer]]]:
    """Read exactly one response per request in the supplied order."""
    with path.open(encoding="utf-8") as f:
        if f.readline() != HEADER:
            raise ValueError(f"Incorrect header in {path}")
        for line, expected in zip(f, key.requests, strict=True):
            fields = line.removesuffix("\n").split("\t")
            if (
                len(fields) != len(FIELDS) + len(WRITERS)
                or int(fields[0]) != expected.k
            ):
                raise ValueError(f"Inconsistent response in {path}")
            yield expected, [Answer.read(t, expected.k) for t in fields[len(FIELDS) :]]


type Method = tuple[str, str]
type Results = dict[Method, Result]


def read(job: Job, key: Key, name: str) -> Results:
    """Keep the focused answers and only bit sets for the remaining methods."""
    reference: list[Answer] = []
    results = {}
    for condition in (name, *(n for n in job.conditions if n != name)):
        methods = tuple(Counts(len(key.requests)) for _ in WRITERS)
        for i, (expected, answers) in enumerate(responses(job.ledger(condition), key)):
            if condition == name:
                reference.append(answers[0])
            for counts, answer in zip(methods, answers, strict=True):
                counts.add(i, expected, answer, reference[i])
        for writer, counts in zip(WRITERS, methods, strict=True):
            results[(condition, writer)] = counts.result()
    return results


@dataclass(frozen=True)
class Panel:
    """All the requests eligible for a particular book and metric."""

    key: tuple[str, str, str]
    level: int
    members: int

    def by_book(self, results: Results, name: str) -> Iterator[tuple[str | int, ...]]:
        """Gains are requests where the focused Strong alone is right in this pair."""
        n = self.members.bit_count()
        main = results[(name, "strong")].exact[self.level] & self.members
        hits = main.bit_count()
        for (condition, writer), r in sorted(results.items()):
            own = r.exact[self.level] & self.members
            exact = own.bit_count()
            both = (main & own).bit_count()
            differ = (r.differ[self.level] & self.members).bit_count()
            yield (
                *self.key,
                condition,
                writer,
                n,
                exact,
                differ,
                hits - both,
                exact - both,
            )

    def paired(self, results: Results) -> Iterator[tuple[str | int, ...]]:
        """Gains are requests where the first condition's Strong alone is right."""
        n = self.members.bit_count()
        clipped = {
            c: r.exact[self.level] & self.members
            for (c, writer), r in sorted(results.items())
            if writer == "strong"
        }
        exact = {c: bits.bit_count() for c, bits in clipped.items()}
        for c, bits in clipped.items():
            for d, other in clipped.items():
                if c != d:
                    both = (bits & other).bit_count()
                    yield (*self.key, c, d, n, exact[c] - both, exact[d] - both)


def score(job: Job, focus: str = "second") -> None:
    """Write complete books, including cells with no eligible requests."""
    if focus not in job.conditions:
        raise ValueError("Expected focus among named conditions")
    key = Key.read(job)
    results = read(job, key, focus)
    with (
        (job.out / "by_book.tsv").open("w", encoding="utf-8") as by_book,
        (job.out / "paired.tsv").open("w", encoding="utf-8") as paired,
    ):
        print(*BY_BOOK, sep="\t", file=by_book)
        print(*PAIRED, sep="\t", file=paired)
        for book, members in key.books.items():
            for panel, level in PANELS.items():
                report = Panel(
                    (job.direction, book, panel), level, key.panels[panel] & members
                )
                for row in report.by_book(results, focus):
                    print(*row, sep="\t", file=by_book)
                for row in report.paired(results):
                    print(*row, sep="\t", file=paired)


if __name__ == "__main__":
    task, chosen = arguments(__doc__, scoring=True)
    score(task, chosen)
