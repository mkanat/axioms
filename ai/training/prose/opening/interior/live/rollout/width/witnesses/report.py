"""Check the actual width after a disputed choice and evaluate one decision rule."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.prose.opening.interior.live.rollout.exit.write import (
    WRITERS,
    Experiment,
)
from ai.training.prose.opening.interior.live.rollout.report import Comparison, cases
from ai.training.prose.opening.interior.live.rollout.step import COMPARE
from ai.training.prose.opening.interior.live.rollout.width.run import CASES
from ai.training.prose.opening.interior.live.rollout.width.witnesses.run import (
    HERE,
    records,
)
from ai.training.prose.opening.interior.resolve.run import pad

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.opening.interior.live.rollout.follow import Route
    from ai.training.prose.opening.interior.live.rollout.width.run import Branch
    from ai.training.prose.opening.interior.live.rollout.width.witnesses.run import (
        Counts,
    )
    from ai.training.prose.opening.interior.resolve.report import Reference
    from ai.training.prose.opening.ledger import Tokens

BASE = "opening_col"


def check(route: Route, rule: str, x: Branch, c: Counts) -> None:
    """Verify the number of actual surviving witnesses each time G or D is taken."""
    k = x.k
    old = route.at(0)
    if old.options[rule].k != k or pad(old.options[rule].words) != x.words:
        raise ValueError("Changed original proposal")
    if not 0 < k < 6:
        if any(c):
            raise ValueError("Expected an empty record")
        return
    if not (
        0 < c.outside <= c.n <= old.sites
        and 0 < c.other_alternate <= c.alternate
        and c.other_complete <= c.complete <= c.keep
        and c.other_complete <= c.different <= c.keep
        and c.different + c.other_alternate <= c.outside
        and c.keep + c.alternate <= c.n
    ):
        raise ValueError("Invalid counts")
    if x.words[:k] != route.expected[:k]:
        return
    new = route.check_width(k)
    if new.sites != c.n:
        raise ValueError("Wrong number of survivors")
    word = route.expected[k]
    if not word or word not in {x.words[k], x.outside}:
        return
    count = c.keep if word == x.words[k] else c.alternate
    actual = route.at(k + 1)
    if actual.width > old.width + k + 1 or (actual.width == old.width + k + 1) != bool(
        count
    ):
        raise ValueError("Wrong survival of original sites")
    if count and actual.sites != count:
        raise ValueError("Wrong number after taking the disputed position")


def scores(route: Route, rule: str, c: Counts) -> dict[str, int]:
    """Intervene at one position and then use the agreed prefix or six."""
    experiment = Experiment(route, rule)
    k = experiment.x.k
    result = {name: experiment.choose(k, name).hits for name in WRITERS}
    for name, keep in c.decisions().items():
        result[name] = result["stay" if keep else BASE]
    return result


@dataclass
class Measure:
    """Count all opportunities, including failed attempts to reach the intervention."""

    keep: int = 0
    here: int = 0
    beyond: int = 0
    six: int = 0
    first: Comparison = field(default_factory=Comparison)
    primary: Comparison = field(default_factory=Comparison)
    whole: Comparison = field(default_factory=Comparison)

    def add(self, r: Reference, k: int, hit: int, base: int, *, keep: bool) -> None:
        """Use exactly the earlier horizons over the same opportunities."""
        self.keep += keep
        here = min(k + 1, r.n + 1)
        next_position = min(k + 2, r.n + 1)
        self.here += hit >= here
        self.beyond += hit >= next_position
        self.six += min(r.n, hit) >= 6
        self.first.add(r.page, outcome=hit >= here, base=base >= here)
        self.primary.add(
            r.page, outcome=hit >= next_position, base=base >= next_position
        )
        if r.n >= 6:
            self.whole.add(r.page, outcome=hit >= 6, base=base >= 6)

    def totals(self) -> Tokens:
        """Count the assigned choices and results against always asking at the boundary."""
        return (
            self.keep,
            self.here,
            self.beyond,
            self.six,
            *self.first.counts(),
            *self.primary.counts(),
            *self.whole.counts(),
        )


@dataclass
class Group:
    """One group of openings, before asking if the writer reached the disputed position."""

    n: int = 0
    n6: int = 0
    pages: set[int] = field(default_factory=set)
    reached: int = 0
    real: int = 0
    end: int = 0
    support: int = 0
    outside: int = 0
    full: int = 0
    full_outside: int = 0
    totals: dict[str, Measure] = field(default_factory=lambda: defaultdict(Measure))

    def add(self, r: Reference, x: Branch, c: Counts, results: dict[str, int]) -> None:
        """Count every rule on every original opening in a group."""
        self.n += 1
        self.n6 += r.n >= 6
        self.pages.add(r.page)
        k = x.k
        reached = results["stay"] >= k
        self.reached += reached
        self.real += reached and r.n > k
        self.end += not x.words[k]
        self.support += bool(c.keep)
        self.outside += bool(c.different)
        self.full += bool(c.complete)
        self.full_outside += bool(c.other_complete)
        choices = c.decisions()
        for name, hit in results.items():
            self.totals[name].add(
                r, k, hit, results[BASE], keep=choices.get(name, name == "stay")
            )

    def show(self, name: str) -> None:
        """Print denominators and through-position results."""
        print(
            "panel",
            name,
            self.n,
            self.n6,
            len(self.pages),
            self.reached,
            self.real,
            self.end,
            self.support,
            self.outside,
            self.full,
            self.full_outside,
        )
        for label, t in self.totals.items():
            print(label, *t.totals())


def groups(r: Reference, x: Branch, c: Counts, *, first: bool) -> Iterator[str]:
    """Partition the earlier visible labels by their complete observed counts."""
    old = CASES[x.evidence]
    support = "outside" if c.different else "retained" if c.keep else "none"
    yield "all"
    yield old
    yield support
    yield old + "_" + support
    yield f"k{x.k}"
    if first:
        yield "first"
    if r.clear:
        yield "clear"
    if r.unseen:
        yield "new"


def verify(split: str, tables: dict[str, Group]) -> None:
    """Require all previously reported results for fixed one-position interventions."""
    prior = (HERE.parents[1] / "exit" / f"{split}-report.txt").read_text(
        encoding="ascii"
    )
    for rule in COMPARE:
        for part in ("all", "first", "clear", "new", *(f"k{k}" for k in range(1, 6))):
            name = rule + "_" + part
            table = tables[name]
            panel = prior.split(f"panel {name} ", 1)[1].split("panel ", 1)[0]
            head, *rows = panel.splitlines()
            if tuple(map(int, head.split()[:2])) != (table.n, table.n6):
                raise ValueError("Original opportunities changed")
            for method in WRITERS:
                row = next(s for s in rows if s.startswith(f"at_{method} "))
                original = tuple(map(int, row.split()[2:5]))
                if original != table.totals[method].totals()[1:4]:
                    raise ValueError("Changed intervention results")


def run(split: str) -> None:
    """Score only after publication of the visible support counts."""
    tables: dict[str, Group] = defaultdict(Group)
    last = dict.fromkeys(COMPARE, -1)
    for (q, p, d), (s, r, route) in zip(records(split), cases(split), strict=True):
        if s.entry.number != q.number:
            raise ValueError("Different openings")
        for rule, x, c in zip(COMPARE, (q.pair, q.prefix), (p, d), strict=True):
            check(route, rule, x, c)
            if not c.n:
                continue
            result = scores(route, rule, c)
            for key in groups(r, x, c, first=last[rule] != r.page):
                tables[rule + "_" + key].add(r, x, c, result)
            last[rule] = r.page
    verify(split, tables)
    print(
        "panel name n n6 pages reached real proposed_end any outside whole whole_outside"
    )
    print(
        "method stay through_k1 through_k2 six win1 loss1 up1 down1 win2 loss2 up2 down2 win6 loss6 up6 down6"
    )
    for name in sorted(tables):
        tables[name].show(name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
