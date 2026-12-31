"""Keep the literal choice when reversing other visible positions preserves the evidence."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import defaultdict
from dataclasses import dataclass, field
from math import fsum
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.prose.joint.check.collect import PRIMARY, Corpus, words
from ai.training.prose.joint.check.mirror import Comparison, alternatives

if TYPE_CHECKING:
    from ai.training.prose.joint.check.mirror import Trial

NAMES = ("rank", "both", "higher", "tie", "rank_or_tie")
ROW = Struct("<I5B7I")


def exclusions(case: Trial, prefix: tuple[int, ...]) -> tuple[bool, ...]:
    """Test the ordinary choice without seeing the author's answer."""
    moved = case.right and "both_moved" in case.levels(prefix)
    rank = moved and case.mirror.rank >= case.raw.rank
    tie = bool(case.raw.tie)
    return rank, moved, moved and case.mirror.rank > case.raw.rank, tie, rank or tie


def issue(source: Corpus) -> None:
    """Write the same six-position changes, except where the new rule keeps One."""
    changes = (source.ledger / f"{source.split}.primary").read_bytes()
    raw = {i: PRIMARY.pack(i, *reply) for i, *reply in PRIMARY.iter_unpack(changes)}
    with (
        (source.work / "hold").open("wb") as ledger,
        (source.work / "withheld").open("wb") as details,
    ):
        for case in alternatives(source):
            n = case.number
            if n not in raw:
                continue
            if not case.left:
                raise ValueError("No ordinary proposal")
            actions = exclusions(case, source.prefix(n))
            reply = raw.pop(n)
            if not actions[0]:
                ledger.write(reply)
            details.write(
                ROW.pack(n, *actions, source.one[8 * n], case.distance, *case.raw[1:])
            )
    if raw:
        raise ValueError("Unaccounted changes")


@dataclass
class Group:
    """Ordinary cases with identical evidence strength."""

    n: int = 0
    held: int = 0
    available: int = 0
    observed: int = 0

    def add(self, shift: int, *, hold: bool) -> None:
        """Count the exact effect of withholding this change."""
        self.n += 1
        self.available += shift
        if hold:
            self.held += 1
            self.observed += shift

    def expected(self) -> float:
        """Each opening is chosen in held/n of subsets with this size."""
        return self.available * self.held / self.n


@dataclass
class Totals:
    """Score the same primary change positions for each fixed action."""

    n: int = 0
    pages: set[int] = field(default_factory=set)
    base: Comparison = field(default_factory=Comparison)
    main: Comparison = field(default_factory=Comparison)
    groups: dict[tuple[int, ...], Group] = field(
        default_factory=lambda: defaultdict(Group)
    )

    def add(
        self,
        page: int,
        answers: tuple[int, int, int],
        group: tuple[int, ...],
        *,
        hold: bool,
    ) -> None:
        """Compare with One and primary on the same openings."""
        truth, old, trial = answers
        self.n += 1
        self.pages.add(page)
        given = old if hold else trial
        self.base.add(page, truth, given, old)
        self.main.add(page, truth, given, trial)
        self.groups[group].add(int(truth == old) - int(truth == trial), hold=hold)

    def report(self, scope: str, name: str) -> None:
        """Keep exact counts and the reference mean together."""
        variable = [g for g in self.groups.values() if 0 < g.held < g.n]
        print(
            scope,
            name,
            self.n,
            len(self.pages),
            self.base.reflected,
            self.main.reflected,
            self.main.ordinary,
            self.main.different,
            *self.main.values()[3:],
            *self.base.values()[3:],
            f"{fsum(g.expected() for g in self.groups.values()):.3f}",
            sum(g.held for g in variable),
            sum(g.observed for g in variable),
            f"{fsum(g.expected() for g in variable):.3f}",
        )


def report(source: Corpus) -> None:
    """Score only after all choices have been written."""
    previous = words(source.work / "original")
    pages = words(source.prose / source.split / "pages")
    changed = PRIMARY.iter_unpack(
        (source.ledger / f"{source.split}.primary").read_bytes()
    )
    retained = PRIMARY.iter_unpack((source.work / "hold").read_bytes())
    full = [Totals() for _ in NAMES]
    first = [Totals() for _ in NAMES]
    for n, *rest in ROW.iter_unpack((source.work / "withheld").read_bytes()):
        flags, key = rest[: len(NAMES)], tuple(rest[len(NAMES) :])
        row = next(changed)
        if n != row[0] or (not flags[0] and next(retained) != row):
            raise ValueError("Different filed reply")
        page = pages[bisect_right(source.first, n) - 1]
        answers = (source.opening(n)[1], previous[int(n)], int(row[1]))
        for dst, single, flag in zip(full, first, flags, strict=True):
            dst.add(page, answers, key, hold=bool(flag))
            if page not in single.pages:
                single.add(page, answers, key, hold=bool(flag))
    if next(changed, None) or next(retained, None):
        raise ValueError("Extra replies")
    print(
        "scope rule n pages one ordinary chosen held gain loss up down vs_one_gain vs_one_loss vs_one_up vs_one_down matched_mean variable_held variable_net variable_mean"
    )
    for name, group, single in zip(NAMES, full, first, strict=True):
        group.report("changes", name)
        single.report("first", name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=("pilot", "dev", "test"))
    parser.add_argument("action", choices=("issue", "report"))
    args = parser.parse_args()
    (issue if args.action == "issue" else report)(Corpus(args.dataset))
