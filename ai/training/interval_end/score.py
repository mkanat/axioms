"""Check every reference, including marks, End and unseen Masses."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.bridges.prefix.index import HERE
from ai.training.completion.index import Index
from ai.training.interval_end.collect import WORK
from ai.training.interval_end.ledger import cases
from ai.training.interval_end.observations import Pairs
from ai.training.interval_end.overlap import screened
from ai.training.interval_end.population import document, selection
from ai.training.interval_end.write import LOCAL, METHODS

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.interval_end.ledger import Action, Case

REPORT = ("open", "terminal", "omitted", "firm", "firm_hidden")


@dataclass(slots=True)
class Delta:
    """Count disagreements only, including those where both fail."""

    changed: int = 0
    gained: int = 0
    lost: int = 0

    def add(self, *, correct: bool, base: bool) -> None:
        """Observe comparison on one disagreement."""
        self.changed += 1
        self.gained += correct
        self.lost += base


@dataclass(slots=True)
class Level:
    """Measure all changes against the same local writer within one group."""

    n: int = 0
    hits: int = 0
    delta: dict[str, Delta] = field(default_factory=lambda: defaultdict(Delta))

    def add(self, case: Case) -> None:
        """Never omit an error due to a rare spelling or unfamiliar answer."""
        unseen = case.answer
        ref = case.direct[1]
        base = ref == unseen
        self.n += 1
        self.hits += base
        for name, new in zip(LOCAL, case.direct, strict=True):
            if new != ref:
                self.delta[name].add(correct=new == unseen, base=base)
        for name, action in case.actions.items():
            if action.z != ref:
                self.delta[name].add(correct=action.z == unseen, base=base)


@dataclass(slots=True)
class Score:
    """Keep contrasts paired within a book, including prompts selected by each method."""

    words: list[str]
    pairs: Pairs
    levels: dict[str, Level] = field(default_factory=lambda: defaultdict(Level))
    gains: dict[tuple[str, str], Delta] = field(
        default_factory=lambda: defaultdict(Delta)
    )
    supplied: Counter[tuple[str, str]] = field(default_factory=Counter)
    novel: dict[tuple[str, str], Delta] = field(
        default_factory=lambda: defaultdict(Delta)
    )

    def record(self, book: str, c: Case) -> None:
        """Separate visibly known x from an unknown final word."""
        x = c.given[-1]
        if x < 0:
            self.levels["unknown"].add(c)
            return
        self.levels["all"].add(c)
        if (
            c.answer > 0
            and self.words[c.answer].isalpha()
            and not self.pairs.contains(x, c.answer)
        ):
            self.levels["new_answer"].add(c)
        if c.flags & 1:
            self.levels["pending"].add(c)
        if c.flags & 4:
            self.levels["available"].add(c)
        if c.flags & 16:
            self.levels["firm_pending"].add(c)
        if c.flags & 64:
            self.levels["firm_available"].add(c)
        if c.actions:
            self.record_actions(book, c)

    def record_actions(self, book: str, c: Case) -> None:
        """Check all overrides including those that end in the same spelling."""
        x = c.given[-1]
        for method in ("ignore", "firm_ignore"):
            act = c.actions.get(method)
            if act and act.z in c.given[1 - act.d :]:
                self.levels[method + "/closed"].add(c)
                if act.z != x:
                    self.levels[method + "/inside"].add(c)
        for name, choice in c.actions.items():
            self.supplied[(name, book)] += 1
            if choice.z == c.direct[1]:
                continue
            won = choice.z == c.answer
            base = c.direct[1] == c.answer
            self.gains[(name, book)].add(correct=won, base=base)
            if not self.pairs.contains(x, choice.z):
                self.novel[(name, book)].add(correct=won, base=base)
            if name in REPORT:
                self.inspect(name, c, choice)
            if name in {"omitted", "firm_hidden"} and not choice.witnesses:
                self.levels[name + "/absent_width"].add(c)
                if not self.pairs.contains(x, choice.z):
                    self.levels[name + "/absent_both"].add(c)

    def inspect(self, name: str, c: Case, a: Action) -> None:
        """Expose controls on the same prompts and concentration by origin."""
        self.levels[name].add(c)
        for detail in (f"d{a.d}", f"n{a.width}", f"local{c.width}"):
            self.levels[name + "/" + detail].add(c)
        if not self.pairs.contains(c.given[-1], a.z):
            self.levels[name + "/new"].add(c)
        if a.d > 2:
            self.levels[name + "/far"].add(c)
        if a.d > 3:
            self.levels[name + "/beyond"].add(c)
        if a.d > 2 and not self.pairs.contains(c.given[-1], a.z):
            self.levels[name + "/newfar"].add(c)

    def save(self, path: Path, books: list[str]) -> None:
        """Record all denominators, changes and directional comparisons."""
        with (path / "levels.tsv").open("w", encoding="utf-8") as f:
            print(
                "group",
                "method",
                "n",
                "hits",
                "changed",
                "gained",
                "lost",
                "net",
                sep="\t",
                file=f,
            )
            for group, level in sorted(self.levels.items()):
                for k in (*LOCAL, *METHODS):
                    t = level.delta[k]
                    net = t.gained - t.lost
                    print(
                        group,
                        k,
                        level.n,
                        level.hits + net,
                        t.changed,
                        t.gained,
                        t.lost,
                        net,
                        sep="\t",
                        file=f,
                    )
        with (path / "books.tsv").open("w", encoding="utf-8") as f:
            print(
                "method",
                "book",
                "offered",
                "changed",
                "gained",
                "lost",
                "new",
                "won",
                "sacrificed",
                sep="\t",
                file=f,
            )
            for name in METHODS:
                for book in books:
                    d = self.gains[(name, book)]
                    new = self.novel[(name, book)]
                    print(
                        name,
                        book,
                        self.supplied[(name, book)],
                        d.changed,
                        d.gained,
                        d.lost,
                        new.changed,
                        new.gained,
                        new.lost,
                        sep="\t",
                        file=f,
                    )


def submissions(table: Index, panel: str) -> Iterator[tuple[str, Case]]:
    """Walk each ledger against its original source."""
    for name in selection(panel):
        for case in cases(document(table, name), WORK / panel / (name + ".bin")):
            yield name, case


def evaluate(panel: str) -> None:
    """Score every visible request without loading the writing columns."""
    table = Index(HERE)
    score = Score(table.words, Pairs())
    keep = screened(panel)
    active = set(keep)
    for name, case in submissions(table, panel):
        if name in active:
            score.record(name, case)
        elif case.given[-1] > 0:
            score.levels["excluded"].add(case)
    score.save(WORK / panel, keep)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=("dev", "primary", "repeat"))
    evaluate(parser.parse_args().panel)
