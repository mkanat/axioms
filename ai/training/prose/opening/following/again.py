"""Trace returns proposed by the second call of the live opening rule."""

from __future__ import annotations

import argparse
from collections import defaultdict
from csv import DictReader
from dataclasses import astuple, dataclass, fields
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.opening.following.records import generated
from ai.training.prose.opening.following.score import Reference, observed
from ai.training.prose.opening.ledger import DATA, PILOT
from ai.training.prose.opening.reference.counts import Spread

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.opening.following.score import Trial
    from ai.training.prose.opening.ledger import Tokens


class Second(NamedTuple):
    """Width and proposed starting position from the sealed live output."""

    width: int
    h: int

    def kind(self, width: int) -> str:
        """Classify the second switch independently of any withheld text."""
        if not self.width:
            return "inactive"
        if self.h == 6:
            return "literal"
        if self.width == width:
            return "same"
        return "wider" if self.width > width else "narrower"


def parse(line: str, *, active: bool) -> Second:
    """Keep a rejected vote inactive even if a frame was found."""
    r = tuple(map(int, line.split()))
    if not r or (r != (0,) and len(r) != 28) or r[0] != active:
        raise ValueError("Inconsistent switch")
    return Second(r[2], r[5]) if active else Second(0, 6)


def twice(prefix: Tokens, width: int) -> bool:
    """Include overlaps across the start of the generated block."""
    x = prefix[:width]
    return sum(prefix[i : i + width] == x for i in range(len(prefix))) == 2


def panels(t: Trial, prefix: Tokens, second: Second) -> Iterator[str]:
    """Require both occurrences to use exactly the same width for placements."""
    yield "all"
    width = t.case.d.width
    kind = second.kind(width)
    yield kind
    if kind in {"inactive", "literal"}:
        return
    yield "moving"
    used = min(second.width, 6 - second.h)
    reply = t.case.replies["again"]
    if reply[second.h : second.h + used] != prefix[:used]:
        raise ValueError("No return in the proposed continuation")
    if kind == "same" and second.h + width <= 6:
        yield "complete"
        if t.clear:
            yield "complete_clear"
        if twice(prefix, width):
            yield "twice"


@dataclass
class Chains:
    """Recover a whole chain after the unchanged first block."""

    n: int = 0
    n6: int = 0
    head6: int = 0
    edge: int = 0
    pool: int = 0
    one: int = 0
    again: int = 0
    wins: int = 0
    losses: int = 0
    unseen: int = 0
    unseen_again: int = 0

    def add(self, t: Trial, pages: Spread) -> None:
        """Check against both restarted and continuous comparison counts."""
        self.n += 1
        if not t.six:
            return
        self.n6 += 1
        self.head6 += t.correct
        answers = t.case.replies
        one = observed(t, answers["one"]).six
        again = observed(t, answers["again"]).six
        self.edge += observed(t, answers["edge"]).six
        self.pool += observed(t, answers["pool"]).six
        self.one += one
        self.again += again
        self.wins += again and not one
        self.losses += one and not again
        self.unseen += t.unseen
        self.unseen_again += t.unseen and again
        pages.add(t.page, int(again) - int(one))


@dataclass
class Positions:
    """Locate X again even when the preceding generated block is wrong."""

    n6: int = 0
    placed: int = 0
    head6: int = 0
    both: int = 0
    immediate: int = 0
    advanced: int = 0
    shifted: int = 0
    can_reuse: int = 0
    proposed: int = 0
    reused: int = 0

    def add(self, t: Trial, prefix: Tokens, second: Second) -> None:
        """Score placement at the predicted and alternative starts."""
        if not t.six:
            return
        self.n6 += 1
        width, h = second
        x = prefix[:width]
        placed = t.truth[h : h + width] == x
        self.placed += placed
        if not t.correct:
            return
        self.head6 += 1
        self.both += placed
        self.immediate += t.truth[:width] == x
        after = (h + 1) % (7 - width)
        self.advanced += t.truth[after : after + width] == x
        self.shifted += t.truth[h : h + width] == prefix[1 : 1 + width]
        initial = t.case.d.h
        if initial + width <= 6:
            self.can_reuse += 1
            self.proposed += placed
            self.reused += t.truth[initial : initial + width] == x


def verify(path: Path, counts: Chains) -> None:
    """Require agreement with the complete earlier evaluation."""
    with path.open(encoding="ascii") as f:
        rows = {
            row["rule"]: row
            for row in DictReader(f, delimiter=" ")
            if row["panel"] == "all"
        }
    record = rows["again"]
    if (counts.n, counts.n6, counts.head6) != tuple(
        int(record[k]) for k in ("n", "n6", "head6")
    ):
        raise ValueError("Different population")
    for name in ("one", "again", "edge", "pool"):
        if int(rows[name]["six"]) != getattr(counts, name):
            raise ValueError(("Different chain count", name))


def run(source: Path, base: Path, split: str) -> None:
    """Use the sealed second votes, including the cases where the block failed."""
    ref = Reference(source, base, split)
    folder = base / "following" / split
    chains: dict[str, Chains] = defaultdict(Chains)
    pages: dict[str, Spread] = defaultdict(Spread)
    checks: dict[str, Positions] = defaultdict(Positions)
    with (folder / "beyond.live").open(encoding="ascii") as decisions:
        for c in generated(folder, "beyond"):
            if c.d.terminal:
                continue
            second = parse(next(decisions), active=c.active)
            prefix = (*ref.target.row(c.d.row, c.d.cut), *c.block)
            t = ref.trial(c)
            for name in panels(t, prefix, second):
                chains[name].add(t, pages[name])
                if name in {"complete", "twice", "complete_clear"}:
                    checks[name].add(t, prefix, second)
        if next(decisions, None) is not None:
            raise ValueError("Unmatched live reply")
    verify(folder / "beyond.scores", chains["all"])
    with (folder / "again.chains").open("w", encoding="ascii") as f:
        print("panel", *(x.name for x in fields(Chains)), "up down", file=f)
        for name, chain in sorted(chains.items()):
            print(name, *astuple(chain), pages[name].up, pages[name].down, file=f)
    with (folder / "again.positions").open("w", encoding="ascii") as f:
        print("panel", *(x.name for x in fields(Positions)), file=f)
        for name, check in sorted(checks.items()):
            print(name, *astuple(check), file=f)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Pilot data are development only")
    run(
        PILOT if args.pilot else ROOT,
        DATA / "pilot" if args.pilot else DATA,
        args.split,
    )
