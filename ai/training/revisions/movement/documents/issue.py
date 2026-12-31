"""Choose one adjacent exchange from ordinary older page boundaries only."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.movement.documents.anchors import EMPTY, Evidence, Index
from ai.training.revisions.movement.documents.project import group, sites

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.movement.documents.project import Cells


METHODS = (
    "all",
    "majority",
    "count",
    "two",
    "one",
    "bare",
    "location",
    "site",
    "site_majority",
    "site_location",
    "first",
    "last",
)


class Choice(NamedTuple):
    """An old neighboring pair by left ordinal, and its training rule."""

    at: int
    rule: int


def methods(r: Evidence) -> Iterator[str]:
    """Keep the decisions using boundary words distinct from position-only controls."""
    if r.anchor.first == EMPTY:
        yield "location"
        yield "site_location"
        return
    yield "all"
    yield "count"
    yield "site"
    if 2 * r.occurrences > r.positions:
        yield "site_majority"
    if 2 * r.turns > r.exposed:
        yield "majority"
    if r.anchor.other != EMPTY:
        yield "two"
    else:
        yield "one"
    if r.anchor.flag == 0:
        yield "bare"


class Writer:
    """Record only matched paragraph order and the chosen training evidence."""

    def __init__(self, source: Path) -> None:
        """Load all decisions from the catalog, including the positional control."""
        with source.open(encoding="utf-8") as f:
            self.rules = [Evidence.read(line) for line in f]
        self.index = Index(r.anchor for r in self.rules)
        self.available = [tuple(methods(r)) for r in self.rules]
        self.ranks = [
            [r.rank(raw=(i == 1), local=(i == 2)) for r in self.rules] for i in range(3)
        ]

    def choose(self, rows: list[tuple[int, Cells]]) -> dict[str, Choice]:
        """Give each method a single placement for the entire matched sequence."""
        if len(rows) < 2:
            return {}
        best = {"first": Choice(0, -1), "last": Choice(len(rows) - 2, -1)}
        for site in sites(rows):
            for k in self.index.matches(site.columns, site.mask):
                for policy in self.available[k]:
                    rank = self.ranks[
                        2 if policy.startswith("site") else int(policy == "count")
                    ]
                    prev = best.get(policy)
                    if not prev or (rank[k], -site.i, -k) > (
                        rank[prev.rule],
                        -prev.at,
                        -prev.rule,
                    ):
                        best[policy] = Choice(site.i, k)
        return best


def issue(visible: Path, rules: Path, ledger: Path) -> None:
    """Produce an immutable line for each page, including pages with no candidate."""
    writer = Writer(rules)
    offers: Counter[str] = Counter()
    with (
        visible.open(encoding="utf-8") as source,
        ledger.open("w", encoding="ascii") as out,
    ):
        for page, rows in group(source):
            best = writer.choose(rows)
            offers.update(best.keys())
            choices = [
                f"{best[name].at},{best[name].rule}" if name in best else "-"
                for name in METHODS
            ]
            print(page, len(rows), *choices, file=out)
    print(dict(offers), flush=True)


def read(line: str, page: int, n: int) -> dict[str, Choice]:
    """Check page and order at the ledger boundary."""
    key, size, *slots = line.split()
    if int(key) != page or int(size) != n:
        raise ValueError("Different source projection")
    return {
        name: Choice(*map(int, s.split(",")))
        for name, s in zip(METHODS, slots, strict=True)
        if s != "-"
    }
