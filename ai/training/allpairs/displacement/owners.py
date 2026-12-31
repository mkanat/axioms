"""Exploratory sensitivity of exact recovery to concentration by test owner."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from statistics import mean
from typing import TYPE_CHECKING

from .discover import OUTPUT, ROOT, RULES, rows
from .score import reference

if TYPE_CHECKING:
    from .discover import Pair


@dataclass
class Hits:
    """One vote per distinct pair in an evaluation subset."""

    eligible: set[Pair] = field(default_factory=set)
    direct: set[Pair] = field(default_factory=set)
    change: set[Pair] = field(default_factory=set)

    def record(self, pair: Pair, x: str, direct: str, change: str) -> None:
        """Collect confirmations of eligible answers."""
        self.eligible.add(pair)
        if x == direct:
            self.direct.add(pair)
        if x == change:
            self.change.add(pair)

    def report(self, label: str) -> None:
        """Count paired gains and losses."""
        print(
            label,
            len(self.eligible),
            len(self.direct),
            len(self.change),
            len(self.change - self.direct),
            len(self.direct - self.change),
        )


def answers() -> dict[Pair, tuple[set[str], str, str]]:
    """Keep only eligible pairs to join to test provenance."""
    observed = reference(ROOT / "test.txt")
    found: dict[Pair, tuple[set[str], str, str]] = {}
    with OUTPUT.open(encoding="utf-8") as source:
        for line in source:
            a, b, _, *fields = line.rstrip().split("\t")
            options = fields[len(RULES) :]
            possible = observed.get((a, b), set()).intersection(options)
            if possible:
                found[(a, b)] = (
                    possible,
                    options[int(fields[0].split()[0])],
                    options[int(fields[1].split()[0])],
                )
    return found


def sensitivity() -> None:
    """Count each named owner separately, also removing the most prolific."""
    found = answers()
    owners = (ROOT / "test.owners").read_text(encoding="utf-8").splitlines()
    groups = (ROOT / "test.groups").read_text(encoding="utf-8").splitlines()
    named = Counter(owner for owner in owners if owner != r"\N")
    top = named.most_common(1)[0][0]
    print(
        "named contributors, leading contributor's rows, total",
        len(named),
        named[top],
        len(owners),
    )
    by_owner: dict[str, Hits] = defaultdict(Hits)
    by_group: dict[str, Hits] = defaultdict(Hits)
    remaining = Hits()
    all_hits = Hits()
    for row, owner, group in zip(rows(ROOT / "test.txt"), owners, groups, strict=True):
        for i, a in enumerate(row):
            for j in range(i + 2, min(i + 4, len(row) - 1)):
                pair = a, row[j]
                if pair not in found:
                    continue
                options, direct, change = found[pair]
                x = " ".join(row[i + 1 : j])
                if x not in options:
                    continue
                all_hits.record(pair, x, direct, change)
                by_group[group].record(pair, x, direct, change)
                if owner != r"\N":
                    by_owner[owner].record(pair, x, direct, change)
                    if owner != top:
                        remaining.record(pair, x, direct, change)
    print("subset eligible direct change gain loss")
    all_hits.report("all")
    by_owner[top].report("leading")
    remaining.report("other_named")
    summarize("owner", by_owner)
    summarize("group", by_group)


def summarize(label: str, subsets: dict[str, Hits]) -> None:
    """Summarize exact recoveries with equal weight per source."""
    entries = list(subsets.values())
    diffs = [len(s.change) - len(s.direct) for s in entries]
    print(
        label,
        "count, distinct source-pairs, larger, equal, smaller",
        len(entries),
        sum(len(s.eligible) for s in entries),
        sum(d > 0 for d in diffs),
        diffs.count(0),
        sum(d < 0 for d in diffs),
    )
    print(
        label,
        "mean direct and change recovery",
        mean(len(s.direct) / len(s.eligible) for s in entries),
        mean(len(s.change) / len(s.eligible) for s in entries),
    )


if __name__ == "__main__":
    sensitivity()
