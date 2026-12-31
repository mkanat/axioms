"""Repeat quarter masking with independent deterministic assignments of glyphs."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from string import ascii_letters
from typing import TYPE_CHECKING

from ai.training.revisions.spell.hidden import cascade, cases, partition, seed
from ai.training.revisions.spell.initials import relations
from ai.training.revisions.spell.prepare import BASE
from ai.training.revisions.spell.scale import FRACTIONS
from ai.training.revisions.spell.trace import sample

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.revisions.spell.hidden import Example
    from ai.training.revisions.spell.initials import Counts
    from ai.training.revisions.spell.produce import Files
    from ai.training.revisions.spell.spelling import Words

REPEATS = 16
type Schedule = dict[str, tuple[int, str]]


def quarter(order: int, symbol: str) -> int:
    """Repeat zero replays the original assignment."""
    if not order:
        return partition(symbol)
    return sha256(f"spell/folds/{order}/{symbol}".encode()).digest()[0] % 4


def discover(
    order: int, counts: Counts, letters: set[str], examples: list[Example]
) -> Schedule:
    """Read the first appearance of each hidden glyph under its own mask."""
    found = {}
    for h in range(4):
        skip = {a for a in letters if quarter(order, a) == h}
        known = seed(counts, skip)
        for rank, added in enumerate(cascade(examples, known), 1):
            for a in skip & added.keys():
                found[a] = rank, added[a]
    return found


def shifts(found: Schedule) -> tuple[int, int, int, int, int, int]:
    """Score ASCII correspondences only after the proposed partners have been fixed."""
    early = early_errors = late = late_errors = 0
    for a, (t, b) in found.items():
        if a not in ascii_letters:
            continue
        if t == 1:
            early += a.swapcase() == b
            early_errors += a.swapcase() != b
        else:
            late += a.swapcase() == b
            late_errors += a.swapcase() != b
    return (
        early,
        early_errors,
        late,
        late_errors,
        len(found),
        max((t for t, _ in found.values()), default=0),
    )


def learn(folder: Path) -> None:
    """Reuse only the training records and rebuild all affected direct choices."""
    examples = list(cases(folder))
    letters = {a for e in examples for u, v, _ in e.positions for a in (u, v)}
    with (
        (folder / "alternate.tsv").open("w", encoding="utf-8") as raw,
        (folder / "stability.tsv").open("w", encoding="utf-8") as report,
    ):
        print(
            "divide",
            "order",
            "early",
            "early_errors",
            "late",
            "late_errors",
            "all",
            "last_pass",
            sep="\t",
            file=report,
        )
        for d in FRACTIONS:
            source = folder if d == 1 else folder / str(d)
            counts = relations(source)["start"]
            pool = letters | counts.keys()
            for candidates in counts.values():
                pool.update(candidates)
            local = examples if d == 1 else [e for e in examples if sample(e.page, d)]
            for order in range(REPEATS + 1):
                entries = discover(order, counts, pool, local)
                for a, (t, b) in sorted(entries.items()):
                    print(d, order, t, a, b, sep="\t", file=raw)
                print(d, order, *shifts(entries), sep="\t", file=report)
            print("done", d, flush=True)


class Consequences:
    """Tally just the cuts where the proposed letter link would change the answer."""

    def __init__(self) -> None:
        """Handle all separations before examining their scores."""
        self.records: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
        self.pages: dict[tuple[str, str], Counter[int]] = defaultdict(Counter)

    def add(
        self, x: str, p: str, replies: dict[str, Words], truth: Words, page: int
    ) -> None:
        """Contrast a literal graft with the common spelling on the same prefix."""
        a, b = replies["popular"], replies["graft"]
        if len(p) > len(x) or a[0] == b[0] or len(truth[0]) <= len(p):
            return
        equal_six = len(truth) == 6 and bool(truth[-1])
        self.records[(x[len(p) - 1], p[-1])].update(
            changed=1,
            win=int(b[0] == truth[0]),
            lose=int(a[0] == truth[0]),
            win6=int(equal_six and b == truth),
            lose6=int(equal_six and a == truth),
        )
        if truth[0] == a[0] or truth[0] == b[0]:
            self.pages[(x[len(p) - 1], p[-1])][page] += 1 if truth[0] == b[0] else -1

    def write(self, paths: Files) -> None:
        """Keep the repeated masks separate. The same pages are used each time."""
        totals: dict[tuple[int, int], Counter[str]] = defaultdict(Counter)
        with (paths.catalog / "alternate.tsv").open(encoding="utf-8") as things:
            for row in things:
                d, order, t, a, b = row.rstrip("\n").split("\t")
                if int(t) > 1:
                    totals[(int(d), int(order))].update(self.records[(a, b)])
        with (paths.dest / "stability.tsv").open("w", encoding="utf-8") as out:
            keys = ("changed", "win", "lose", "win6", "lose6")
            print("divide", "order", *keys, sep="\t", file=out)
            for d in FRACTIONS:
                for order in range(REPEATS + 1):
                    t = totals[(d, order)]
                    print(d, order, *(t[k] for k in keys), sep="\t", file=out)
        self.flexible(paths)

    @staticmethod
    def _edges(path: Path) -> dict[tuple[int, int], set[tuple[str, str]]]:
        keys: dict[tuple[int, int], set[tuple[str, str]]] = defaultdict(set)
        with path.open(encoding="utf-8") as f:
            for line in f:
                d, order, _, a, b = line.rstrip("\n").split("\t")
                keys[(int(d), int(order))].add((a, b))
        return keys

    def flexible(self, paths: Files) -> None:
        """Compare additional relations with disjoint pairs on the very same cuts."""
        closed = self._edges(paths.catalog / "alternate.tsv")
        opened = self._edges(paths.catalog / "additional.tsv")
        with (paths.dest / "conflicts.tsv").open("w", encoding="utf-8") as out:
            keys = ("changed", "win", "lose", "win6", "lose6")
            print(
                "divide",
                "order",
                "new",
                "removed",
                *keys,
                "up",
                "down",
                "drop",
                sep="\t",
                file=out,
            )
            for d in FRACTIONS:
                for order in range(REPEATS + 1):
                    before, after = closed[(d, order)], opened[(d, order)]
                    count: Counter[str] = Counter()
                    net: Counter[int] = Counter()
                    for key in after - before:
                        count.update(self.records[key])
                        net.update(self.pages[key])
                    for key in before - after:
                        # Removing an older graft exchanges which writer wins.
                        t = self.records[key]
                        count.update(
                            changed=t["changed"],
                            win=t["lose"],
                            lose=t["win"],
                            win6=t["lose6"],
                            lose6=t["win6"],
                        )
                        net.subtract(self.pages[key])
                    print(
                        d,
                        order,
                        len(after - before),
                        len(before - after),
                        *(count[k] for k in keys),
                        sum(n > 0 for n in net.values()),
                        sum(n < 0 for n in net.values()),
                        net.total() - max(0, max(net.values(), default=0)),
                        sep="\t",
                        file=out,
                    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=tuple(BASE))
    args = parser.parse_args()
    learn(BASE[args.role])
