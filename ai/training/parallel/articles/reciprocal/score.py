"""Hold the revision fixed while separating the two reciprocal observations."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.parallel.articles.adapt import lexical
from ai.training.parallel.articles.answers import Screening, authors
from ai.training.parallel.articles.evaluate import Pair
from ai.training.parallel.articles.forecast import folded, forecasts
from ai.training.parallel.articles.history.run import panels
from ai.training.parallel.articles.reciprocal.check import WORK, claims

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.adapt import Move
    from ai.training.parallel.articles.answers import Author

type Cell = tuple[int, int]


def new_word(article: Author, base: Row, response: Row) -> bool:
    """Require a new spelling after considering all earlier article paragraphs."""
    extra = set(lexical(response)) - set(lexical(base))
    for source in article.prior():
        if not extra:
            break
        extra.difference_update(source.split())
    return bool(extra)


class Trial(NamedTuple):
    """Describe a proposed change and its alternatives on one screened opening."""

    page: str
    ref: Row
    base: Row
    candidate: Row
    actual: Row
    top: Move
    selected: Move | None
    introduced: bool
    outside: bool

    def old(self) -> bool:
        """Check the old occupant against every rival in that frame."""
        s = self.top.old
        return 2 * s.pages > s.total

    def passes(self) -> bool:
        """Require a repeated majority on both sides and absence of crossed placements."""
        return self.old() and self.top.old.pages >= 2 and not self.top.crossed

    def support(self) -> Cell:
        """Compare only the two observable new-side support counts."""
        return self.top.new.pages, self.top.new.total

    def labels(self, shared: set[Cell]) -> Iterator[str]:
        """Keep one proposed spelling for every decision in this part."""
        yield "majority"
        old = self.old()
        uncrossed = not self.top.crossed
        yield f"old{int(old)}_uncrossed{int(uncrossed)}"
        if old:
            yield "old"
        if uncrossed:
            yield "uncrossed"
        if old and uncrossed:
            yield "both"
        if self.support() in shared:
            yield "matched_accept" if self.passes() else "matched_decline"
        if self.passes():
            yield "fixed_two"
            yield "fixed_left" if self.top.gap.after.direction == -1 else "fixed_right"
            if self.introduced:
                yield "fixed_outside"
            if "sole" in self.top.rules():
                yield "fixed_sole"
        else:
            yield "declined"

    def comparisons(self, shared: set[Cell]) -> Iterator[tuple[str, Row, Row]]:
        """Account separately for the complete procedure and the frozen proposal."""
        for group in self.labels(shared):
            yield group, self.candidate, self.base
        if self.selected:
            yield "actual_two", self.actual, self.base
            side = (
                "actual_left"
                if self.selected.gap.after.direction == -1
                else "actual_right"
            )
            yield side, self.actual, self.base
            if self.outside:
                yield "actual_outside", self.actual, self.base
            if not self.passes():
                yield "actual_alternative", self.actual, self.base
            fixed = self.candidate if self.passes() else self.base
            yield "actual_vs_fixed", self.actual, fixed
        elif self.passes():
            raise ValueError("Two-page revision disappeared")


def trials(split: str) -> Iterator[Trial]:
    """Retain only the original screened cuts with a majority intervention."""
    screen = Screening.read(split)
    for a, p, f, e in zip(
        authors(split), panels(split), forecasts(split), claims(split), strict=True
    ):
        q = a.prompt
        if q.key() != e.key or e.key != (p.row, p.cut) or e.key != (f.row, f.cut):
            raise ValueError("Mismatched opening")
        if not screen.overlap.isdisjoint((q.row, *p.sources)):
            continue
        base, top, actual = (
            folded(f.answers[k]) for k in ("agreement", "majority", "two")
        )
        if "two" not in e.choices and actual != base:
            raise ValueError("Missing two-page evidence")
        if "majority" not in e.choices:
            if top != base:
                raise ValueError("Missing initial evidence")
            continue
        yield Trial(
            q.page,
            folded(a.response()),
            base,
            top,
            actual,
            e.choices["majority"],
            e.choices.get("two"),
            new_word(a, base, top),
            new_word(a, base, actual),
        )


@dataclass
class Counts:
    """Measure wins, losses and concentration among active changes only."""

    pages: Counter[str] = field(default_factory=Counter)
    results: Pair = field(default_factory=Pair)

    def add(self, trial: Trial, answer: Row, base: Row) -> None:
        """Give each changed response credit only on its complete author match."""
        self.pages[trial.page] += 1
        self.results.record(trial.page, trial.ref, answer, base)

    def summary(self) -> dict[str, int | float]:
        """Count proposals that remain unchanged after case folding and clipping too."""
        return {
            "cases": self.pages.total(),
            "pages": len(self.pages),
            **self.results.summary(self.pages),
        }


def report(split: str) -> None:
    """Keep aggregate decisions and the shared new-origin counts in separate columns."""
    items = list(trials(split))
    passed = {t.support() for t in items if t.passes()}
    declined = {t.support() for t in items if not t.passes()}
    shared = passed & declined
    values: dict[tuple[str, int, int], Counts] = defaultdict(Counts)
    for t in items:
        for label, answer, base in t.comparisons(shared):
            values[(label, 0, 0)].add(t, answer, base)
            if label.startswith("matched_"):
                values[(label, *t.support())].add(t, answer, base)
    WORK.mkdir(parents=True, exist_ok=True)
    with (WORK / f"{split}.tsv").open("w", encoding="utf-8") as f:
        header = True
        for (label, n, total), counts in sorted(values.items()):
            record = counts.summary()
            if header:
                print(
                    "group", "target_pages", "target_pairs", *record, sep="\t", file=f
                )
                header = False
            print(label, n, total, *record.values(), sep="\t", file=f)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    report(cli.parse_args().split)
