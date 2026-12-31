"""Hold the entire intervening Collection fixed across books."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.prefix.index import HERE
from ai.training.completion.index import Index
from ai.training.interval_end.collect import WORK
from ai.training.interval_end.overlap import screened
from ai.training.interval_end.population import document
from ai.training.interval_end.traces import decode, encode

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.interval_end.population import Document


class Position(NamedTuple):
    """Use visible coordinates for assignment. The answer is purely for evaluation."""

    book: str
    row: int
    p: int
    origin: list[int]
    answer: int

    def address(self) -> tuple[str, int, int]:
        """Return a location without using its contents."""
        return self.book, self.row, self.p


@dataclass(slots=True)
class Request:
    """Match a proposal to the first eligible alternative origin in a different book."""

    here: Position
    gap: tuple[int, ...]
    z: int
    new: bool
    there: Position | None = None

    def alternative(self, doc: Document, row: int, p: int) -> None:
        """Check origin and book first, then read the reference."""
        n = len(self.here.origin)
        end = p - len(self.gap)
        origin = doc.rows[row][end - n : end]
        if (
            self.here.book == doc.name
            or end < n
            or origin == self.here.origin
            or min(origin) <= 0
            or not all(doc.alphabetic[row][end - n : end])
        ):
            return
        line = doc.rows[row]
        self.there = Position(doc.name, row, p, origin, line[p] if p < len(line) else 0)


def proposals(panel: str) -> Iterator[Request]:
    """Exclude unfamiliar spellings that cannot establish identity."""
    with (WORK / panel / "changes.tsv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            gap = tuple(decode(r["gap"]))
            if min(gap) > 0:
                addr = Position(
                    r["book"],
                    int(r["row"]),
                    int(r["p"]),
                    decode(r["u"]),
                    int(r["answer"]),
                )
                yield Request(addr, gap, int(r["z"]), r["new"] == "1")


def match(panel: str, pending: list[Request]) -> None:
    """Remove each prompt on its first visible match, keeping digest order."""
    remaining: dict[tuple[int, ...], list[Request]] = defaultdict(list)
    sizes: dict[int, set[int]] = defaultdict(set)
    for q in pending:
        remaining[q.gap].append(q)
        sizes[q.gap[-1]].add(len(q.gap))
    tab = Index(HERE)
    for book in screened(panel):
        doc = document(tab, book)
        for row, p, given in doc.requests():
            x = given[-1]
            if x not in sizes:
                continue
            for n in sizes[x]:
                if n >= p:
                    continue
                gap = tuple(given[-n:])
                if candidates := remaining.get(gap):
                    for req in candidates:
                        req.alternative(doc, row, p)
                    remaining[gap] = [q for q in candidates if q.there is None]


def save(panel: str, pending: list[Request]) -> None:
    """Write outcomes plus flags for first uses of controls and distinct proposals."""
    used: set[tuple[str, int, int]] = set()
    unique: set[tuple[tuple[int, ...], tuple[int, ...], int]] = set()
    with (WORK / panel / "matches.tsv").open("w", encoding="utf-8") as f:
        print(
            *[
                "src",
                "row",
                "p",
                "d",
                "u",
                "gap",
                "z",
                "new",
                "hit",
                "alt",
                "arow",
                "ap",
                "v",
                "alt_hit",
                "fresh",
                "unique",
            ],
            sep="\t",
            file=f,
        )
        for q in pending:
            other = q.there
            if not other:
                continue
            origin = q.here.origin
            key = (tuple(origin), q.gap, q.z)
            print(
                *q.here.address(),
                len(q.gap) + 1,
                encode(origin),
                encode(list(q.gap)),
                q.z,
                int(q.new),
                int(q.z == q.here.answer),
                *other.address(),
                encode(other.origin),
                int(q.z == other.answer),
                int(other.address() not in used),
                int(key not in unique),
                sep="\t",
                file=f,
            )
            used.add(other.address())
            unique.add(key)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=("dev", "primary", "repeat"))
    chosen = parser.parse_args().panel
    targets = list(proposals(chosen))
    match(chosen, targets)
    save(chosen, targets)
    print(
        len(targets), "eligible,", sum(t.there is not None for t in targets), "matched"
    )
