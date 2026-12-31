"""Compare all intervention schedules on fixed and shared relative horizons."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.prose.opening.interior.live.rollout.exit.write import MAIN, Experiment
from ai.training.prose.opening.interior.live.rollout.report import Comparison, cases
from ai.training.prose.opening.interior.live.rollout.step import COMPARE

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.opening.interior.live.rollout.exit.write import Score
    from ai.training.prose.opening.interior.resolve.report import Reference
    from ai.training.prose.opening.ledger import Tokens

PREVIOUS = Path(__file__).parents[1]


@dataclass
class Hits:
    """Include any earlier End in the common relative horizons."""

    here: int = 0
    cross: int = 0
    beyond: int = 0
    six: int = 0
    twelve: int = 0
    full: int = 0
    relative: Comparison = field(default_factory=Comparison)
    real: Comparison = field(default_factory=Comparison)

    def add(self, r: Reference, k: int, m: Score, chosen: Score) -> None:
        """Count changes replacing a row with the exact-boundary intervention."""
        n = r.n + 1
        h = min(n, k + 2)
        self.here += m.hits >= min(n, m.position)
        self.cross += m.hits >= min(n, k + 1)
        self.beyond += m.hits >= h
        self.six += min(r.n, m.hits) >= 6
        self.twelve += min(r.n, m.hits) >= 12
        self.full += min(r.n, m.hits) >= 24
        self.relative.add(r.page, outcome=chosen.hits >= h, base=m.hits >= h)
        if r.n >= 6:
            self.real.add(r.page, outcome=chosen.hits >= 6, base=m.hits >= 6)

    def counts(self) -> Tokens:
        """Display the three relative and three fixed endpoints plus paired differences."""
        return (
            self.here,
            self.cross,
            self.beyond,
            self.six,
            self.twelve,
            self.full,
            *self.relative.counts(),
            *self.real.counts(),
        )


@dataclass
class Group:
    """Apply the same fixed schedules to each partial agreement in a group."""

    n: int = 0
    n6: int = 0
    n12: int = 0
    n24: int = 0
    pages: set[int] = field(default_factory=set)
    totals: dict[str, Hits] = field(default_factory=lambda: defaultdict(Hits))

    def add(self, r: Reference, k: int, results: dict[str, Score]) -> None:
        """Count the eligible comparisons before the first error."""
        self.n += 1
        self.n6 += r.n >= 6
        self.n12 += r.n >= 12
        self.n24 += r.n >= 24
        self.pages.add(r.page)
        for name, m in results.items():
            self.totals[name].add(r, k, m, results[MAIN])

    def show(self, name: str) -> None:
        """Print denominators and hits in stable order."""
        print("panel", name, self.n, self.n6, self.n12, self.n24, len(self.pages))
        for key, tally in self.totals.items():
            print(key, *tally.counts())


def groups(r: Reference, k: int, *, first: bool) -> Iterator[str]:
    """Keep article order, exposure, initial length and common interior cases."""
    yield "all"
    if first:
        yield "first"
    yield f"k{k}"
    if 2 <= k <= 4:
        yield "middle"
    if r.clear:
        yield "clear"
    if r.unseen:
        yield "new"
    yield "first_row" if r.first else "later_row"


def verify(split: str, tables: dict[str, Group]) -> None:
    """Reproduce all comparable earlier position and fixed-length counts."""
    raw = (PREVIOUS / f"{split}-report.txt").read_text(encoding="ascii")
    for rule in COMPARE:
        table = tables[rule + "_all"]
        body = (
            raw.split(f"panel {rule}_partial ", 1)[1]
            .split("panel ", 1)[0]
            .split("local ", 1)[0]
        )
        head, *rows = body.splitlines()
        numbers = list(map(int, head.split()))
        if [numbers[0], *numbers[3:6]] != [table.n, table.n6, table.n12, table.n24]:
            raise ValueError("Changed partial agreement count")
        for name in ("block", "6"):
            previous = next(x for x in rows if x.startswith(f"{rule}_{name} "))
            v = previous.split()
            if tuple(map(int, (v[4], v[6], v[7]))) != table.totals[name].counts()[3:6]:
                raise ValueError("Changed original policy")
        for timing, group in (("at", "cross"), ("early", "inside")):
            rows = (
                raw.split(f"local {rule}_{group} ", 1)[1]
                .split("local ", 1)[0]
                .splitlines()[1:]
            )
            expected = {row.split()[0]: int(row.split()[1]) for row in rows}
            for old, now in (
                (rule, "fresh"),
                ("old_g", "stay"),
                ("one_col", "one_col"),
                ("opening_col", "opening_col"),
            ):
                key = f"{timing}_{now}"
                n = table.totals[key].here
                if timing == "early":
                    n -= tables[rule + "_k1"].totals[key].here
                if n != expected[old]:
                    raise ValueError(
                        (rule, key, "Conditional counts changed", n, expected[old])
                    )


def run(split: str) -> None:
    """Compare the exit positions with identical eligibility and observations."""
    tables: dict[str, Group] = defaultdict(Group)
    last = dict.fromkeys(COMPARE, -1)
    for _, r, route in cases(split):
        for rule in COMPARE:
            k = route.at(0).options[rule].k
            if not 0 < k < 6:
                continue
            result = Experiment(route, rule).scores()
            for label in groups(r, k, first=r.page != last[rule]):
                tables[rule + "_" + label].add(r, k, result)
            last[rule] = r.page
    verify(split, tables)
    print("panel name n n6 n12 n24 pages")
    print(
        "method through_choice through_k1 through_k2 six twelve twentyfour wins_k2 losses_k2 up_k2 down_k2 wins6 losses6 up6 down6"
    )
    for name in sorted(tables):
        tables[name].show(name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
