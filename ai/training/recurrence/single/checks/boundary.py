"""Compare the two closest switching rules directly on their differing choices."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.recurrence.single.checks.evidence import Materials
from ai.training.recurrence.single.checks.verify import switch

if TYPE_CHECKING:
    from ai.training.recurrence.single.checks.evidence import Aligned, Turn


@dataclass
class Difference:
    """Pair the primary rule with the simpler length comparison on the same pages."""

    n: int = 0
    changes: int = 0
    primary: int = 0
    simpler: int = 0
    gained: int = 0
    lost: int = 0
    pages: Counter[int] = field(default_factory=Counter)

    def add(self, t: Turn, d: Aligned) -> None:
        """Compare only positions allowing a complete six-word answer."""
        if 0 in t.truth:
            return
        a, b = d.site.changed, t.one
        if d.length == t.width:
            a, b = b, a
        self.n += 1
        self.primary += a == t.truth
        self.simpler += b == t.truth
        self.changes += a != b
        self.gained += a == t.truth and b != t.truth
        self.lost += b == t.truth and a != t.truth
        self.pages[t.page.number] += int(a == t.truth) - int(b == t.truth)

    def totals(self) -> tuple[int, ...]:
        """Keep dependence among neighboring cuts visible."""
        if self.primary - self.simpler != self.gained - self.lost:
            raise ValueError("Inconsistent paired changes")
        counts = self.pages.values()
        return (
            self.n,
            self.changes,
            self.primary,
            self.simpler,
            self.gained,
            self.lost,
            len(self.pages),
            sum(m > 0 for m in counts),
            sum(m < 0 for m in counts),
            min(counts, default=0),
            max(counts, default=0),
        )


def run(split: str) -> None:
    """Find the first choice disagreement and first differing reply independently."""
    rows: dict[str, Difference] = defaultdict(Difference)
    first = changed = -1
    s = Materials(split)
    for t in s.turns():
        d = t.aligned
        if d is None or switch(t, d) == (d.length >= t.width):
            continue
        row = t.page.number
        rows["all"].add(t, d)
        rows["equal" if d.length == t.width else "shorter"].add(t, d)
        if not t.tied and not d.tied:
            rows["untied"].add(t, d)
        if t.page.clear:
            rows["clear"].add(t, d)
        if first != row:
            first = row
            rows["first"].add(t, d)
        if t.one != d.site.changed and changed != row:
            changed = row
            rows["first_different"].add(t, d)
        if 0 not in t.truth:
            rows["familiar" if s.seen[t.truth][1] else "new"].add(t, d)
    print(
        "contrast cuts changed primary simpler gained lost pages up down lowest highest"
    )
    for name, score in sorted(rows.items()):
        print(name, *score.totals())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
