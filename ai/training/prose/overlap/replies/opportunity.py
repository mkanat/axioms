"""Choose disjoint and first-article openings before consulting later words."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.audit import numbers
from ai.training.prose.overlap.replies.exact import unsupplied
from ai.training.prose.overlap.replies.groups import GROUPS, directory, ledgers

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence
    from pathlib import Path

    from ai.training.prose.overlap.pairs.audit import Answer


class Proposal(NamedTuple):
    """A fixed choice, its position and its source article."""

    request: int
    row: int
    page: int
    words: Answer

    def offset(self) -> int:
        """Convert opening ordinal to the first proposed position."""
        return self.request + self.row + 3


def proposals(
    rows: Iterable[tuple[int, Answer]], first: Sequence[int], pages: Sequence[int]
) -> Iterator[Proposal]:
    """Attach paragraph and article numbers without opening the author observations."""
    for rid, words in rows:
        row = bisect_right(first, rid) - 1
        yield Proposal(rid, row, pages[row], words)


def choices(rows: Iterable[Proposal]) -> Iterator[tuple[Proposal, bool, bool]]:
    """Select by paragraph and article, allowing the paragraph to end early."""
    prior = last = boundary = -1
    for item in rows:
        disjoint = item.row != prior or item.request >= boundary
        if disjoint:
            boundary = item.request + 6
        first = item.page != last
        if first and not disjoint:
            raise ValueError("Article start intersects previous paragraph")
        prior, last = item.row, item.page
        yield item, disjoint, first


class Counts:
    """Count opportunities, exact matches and their article coverage."""

    def __init__(self) -> None:
        """Retain separate totals without storing all article IDs."""
        self.n = self.pages = self.real = self.exact = self.hit_pages = 0
        self.last = self.last_hit = -1

    def record(self, page: int, *, real: bool, exact: bool) -> None:
        """Include any end shorter than six in the number of openings."""
        self.n += 1
        self.real += real
        self.pages += page != self.last
        self.last = page
        if exact:
            self.exact += 1
            self.hit_pages += page != self.last_hit
            self.last_hit = page

    def show(self, ledger: str, panel: str, kind: str) -> None:
        """Keep the actual opening and article denominators."""
        print(
            ledger,
            panel,
            kind,
            self.n,
            self.pages,
            self.real,
            self.exact,
            self.hit_pages,
        )


class Study:
    """Evaluate the selected openings on a separate read of the author text."""

    def __init__(self, root: Path, split: str) -> None:
        """Read paragraph IDs, letter flags and the training vocabulary extent."""
        data = root / "prose" / split
        self.path = data / "text"
        self.first = [p - i - 2 for i, p in enumerate(numbers(data / "starts"))]
        self.pages = numbers(data / "pages")
        self.letters = (data / "letters").read_bytes()
        self.unknown = (root / "links" / "index" / "counts").stat().st_size // 4 - 1

    def evaluate(self, name: str, items: Iterator[tuple[int, Answer]]) -> None:
        """Compare all six words only after the two inclusion decisions."""
        methods = ("all", "disjoint", "first")
        groups = ("all", "unknown", "letters")
        cells = {(m, g): Counts() for m in methods for g in groups}
        rows = proposals(items, self.first, self.pages)
        with self.path.open("rb", buffering=1 << 20) as text:
            for q, separate, first in choices(rows):
                selected = (True, separate, first)
                kinds = (
                    True,
                    max(q.words) >= self.unknown,
                    all(self.letters[x] for x in q.words),
                )
                text.seek(4 * q.offset())
                words = tuple(memoryview(text.read(24)).cast("I"))
                exact = q.words == words
                real = len(words) == 6 and 0 not in words
                for m, take in zip(methods, selected, strict=True):
                    if not take:
                        continue
                    for g, belongs in zip(groups, kinds, strict=True):
                        if belongs:
                            cells[(m, g)].record(q.page, real=real, exact=exact)
        for (m, g), totals in cells.items():
            totals.show(name, m, g)


def run(root: Path, split: str) -> None:
    """Reuse the complete groups and their recorded first occurrences."""
    base = root / "prose"
    study = Study(root, split)
    print("ledger selection kind proposals pages six_left exact pages_with_exact")
    for batch in GROUPS:
        sources = ledgers(base, split, batch)
        path = directory(base, split, sources)
        sites = iter(numbers(path / "positions"))
        for source in sources:
            study.evaluate(source.name, unsupplied(source, path, sites))
        if next(sites, None) is not None:
            raise ValueError("Unused exposure record")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    run(ROOT, args.split)
