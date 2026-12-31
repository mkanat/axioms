"""Count neighboring writing positions sharing one proposed return of X."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.recurrence.single.checks.evidence import Materials

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.single.checks.evidence import Aligned, Turn
    from ai.training.recurrence.single.checks.literal import Words


@dataclass
class Counts:
    """Count opportunities and successes in the same units."""

    events: Counter[tuple[int, int, int]] = field(default_factory=Counter)
    donors: set[int] = field(default_factory=set)
    labels: set[Words] = field(default_factory=set)
    strings: set[Words] = field(default_factory=set)

    def add(self, t: Turn, d: Aligned) -> None:
        """Treat changes in width at the same absolute position as distinct events."""
        self.events[(t.page.number, t.cut + d.site.delay, len(d.x))] += 1
        self.donors.add(d.site.row)
        self.labels.add(d.x)
        self.strings.add(t.truth)

    def totals(self) -> tuple[int, ...]:
        """Also count places without width, plus the multiplicity of each event."""
        pages = {r for r, _, _ in self.events}
        positions = {(r, i) for r, i, _ in self.events}
        support = Counter(self.events.values())
        if not self.events or max(support) > 6:
            raise ValueError("Invalid set of writing positions")
        return (
            self.events.total(),
            len(self.strings),
            len(pages),
            len(positions),
            len(self.events),
            len(self.labels),
            len(self.donors),
            *(support[k] for k in range(1, 7)),
        )


def samples(t: Turn, d: Aligned, s: Materials) -> Iterator[str]:
    """Mark the full and partial returns represented in the successful cases."""
    yield "all"
    if s.seen[t.truth][1]:
        return
    yield "new"
    if t.page.clear:
        yield "new.clear"
    if len(d.x) + d.site.delay > 6:
        yield "new.part"
        return
    yield "new.whole"
    if not s.seen[d.x][1]:
        yield "new.whole.X.absent"
    if not d.present:
        yield "new.whole.P.absent"
    if t.page.clear and not d.present and len(d.x) + d.site.delay < 6:
        yield "new.clear.tail.P.absent"
        if not s.seen[d.x][1]:
            yield "new.clear.tail.PX.absent"


def run(split: str) -> None:
    """Count each opportunity before selecting the subset of exact hits."""
    s = Materials(split)
    totals: dict[tuple[str, str], Counts] = defaultdict(Counts)
    for t in s.turns():
        d = t.aligned
        if d is None or not d.moving() or 0 in t.truth:
            continue
        for collection in samples(t, d, s):
            totals[(collection, "cuts")].add(t, d)
            if t.truth == d.site.changed:
                totals[(collection, "hits")].add(t, d)
    print("group sample n strings pages places events X first_donors", *range(1, 7))
    for key, row in sorted(totals.items()):
        print(*key, *row.totals())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
