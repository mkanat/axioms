"""Measure correctness at the actual dispute and over the entire reply."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.literal.audit import binary
from ai.training.prose.literal.prior import EARLIER
from ai.training.recurrence.interior.clues.elect import RULES
from ai.training.recurrence.interior.clues.write import HERE, ballots
from ai.training.recurrence.interior.report import Paired, through_end
from ai.training.recurrence.interior.request import KINDS, WORK, Request
from ai.training.recurrence.ledger import clean
from ai.training.recurrence.novel import exposures

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.interior.clues.write import Ballot
    from ai.training.recurrence.ledger import Seq


class Trial(NamedTuple):
    """A forecast in its original row with an independently retrieved target."""

    q: Request
    b: Ballot
    clear: bool
    unseen: bool
    reached: bool
    left: int
    truth: Seq

    @property
    def h(self) -> int:
        """The first position that can change."""
        return self.b.fields[4]

    @property
    def changed(self) -> bool:
        """Compare the spelling of the two completed proposals."""
        return self.b.output["cue"] != self.b.output["tie"]


def requests(split: str, kind: str) -> Iterator[tuple[Request, Ballot]]:
    """Pair a saved literal contest to its original visible opening."""
    stream = ballots(split, kind)
    b = next(stream, None)
    with (WORK / f"{split}.{kind}").open(encoding="utf-8") as f:
        for line in f:
            if b is None:
                return
            if b.fields[0] != int(line.partition(" ")[0]):
                continue
            q = Request.parse(line)
            if b.fields[:4] != (q.number, q.row, q.cut, q.width):
                raise ValueError("Wrong opening")
            yield q, b
            b = next(stream, None)
    if b is not None:
        raise ValueError("Unused decision")


def trials(split: str, kind: str) -> Iterator[Trial]:
    """Require the whole first path to be right before awarding any post-return hit."""
    folder = EARLIER / "prose" / split
    clear = clean(split)
    starts = binary(folder / "starts")
    text = binary(folder / "text")
    seen = exposures(split) if kind == "prefix" else {}
    for q, b in requests(split, kind):
        prefix = q.visible + (() if q.matched else q.visible[: q.width])
        start = starts[q.row]
        stop = starts[q.row + 1]
        at = start + len(prefix)
        reached = at < stop and tuple(text[start:at]) == prefix
        if kind != "generated" and not reached:
            raise ValueError("Different observed prefix")
        left = stop - at - 1
        answer = through_end(tuple(text[at : min(stop, at + 6)]))
        novel = kind == "prefix" and left >= 6 and seen[answer].paragraph < 0
        yield Trial(q, b, q.row in clear, novel, reached, left, answer)


@dataclass
class Counts:
    """Retain evidence both before and at the first disputed position."""

    total: int = 0
    two: int = 0
    three: int = 0
    six: int = 0
    reached: int = 0
    before: int = 0
    pages: set[int] = field(default_factory=set)
    totals: dict[str, Paired] = field(default_factory=lambda: defaultdict(Paired))
    here: dict[str, Paired] = field(default_factory=lambda: defaultdict(Paired))
    pairs: dict[str, Paired] = field(default_factory=lambda: defaultdict(Paired))

    def add(self, t: Trial, *, full: bool) -> None:
        """Give no credit to a corrected choice after an earlier missed position."""
        self.total += 1
        self.two += t.left >= 2
        self.three += t.left >= 3
        self.six += t.left >= 6
        row = t.q.row
        if t.left >= 6:
            self.pages.add(row)
        if not t.reached:
            return
        self.reached += t.left >= 6
        a = t.b.output
        h = t.h
        previous = a["tie"][:h]
        ready = t.left >= 6 and t.truth[:h] == previous
        self.before += ready
        for name in RULES if full else ("tie", "cue", "rare", "column", "cue_first"):
            y = a[name]
            if y[:h] != previous:
                raise ValueError("Earlier words changed")
            self.totals[name].add(row, t.left, t.truth, y, a["tie"])
            if ready:
                self.here[name].add(
                    row, 1, t.truth[h : h + 1], y[h : h + 1], a["tie"][h : h + 1]
                )
        if full:
            for trial, base in (
                ("rare", "cue"),
                ("cue", "outside"),
                ("cue", "after"),
                ("signed", "mass"),
                ("signed", "reverse"),
                ("run", "back"),
                ("cue_first", "column"),
                ("column_first", "column"),
                ("cue", "top"),
                ("cue", "frequent"),
                ("column_first", "column_top"),
                ("column_first", "column_frequent"),
            ):
                self.pairs[trial + "-" + base].add(
                    row, t.left, t.truth, a[trial], a[base]
                )

    def show(self, group: str) -> None:
        """Show agreement over the full budget and at the first possible dispute."""
        print(
            "panel",
            group,
            self.total,
            self.two,
            self.three,
            self.six,
            self.reached,
            self.before,
            len(self.pages),
        )
        for k, v in self.totals.items():
            here = self.here[k]
            print(k, *v.counts(), here.one, *here.counts()[10:])
        for k, v in self.pairs.items():
            print("pair", k, *v.counts()[5:])


class Groups:
    """Preserve the first request before checking the downstream words."""

    def __init__(self) -> None:
        """Track pages and unique projected positions."""
        self.pages: set[int] = set()
        self.positions: set[tuple[int, int]] = set()

    def panels(self, t: Trial) -> Iterator[str]:
        """Describe the conditions under which the visible cue changed a decision."""
        yield "all"
        if t.clear:
            yield "clear"
        if t.unseen:
            yield "unseen"
        if not t.b.fields[-1]:
            yield "no_top"
        if not t.b.fields[8]:
            return
        yield "present"
        if not t.changed:
            return
        yield "changed"
        if t.q.row not in self.pages:
            self.pages.add(t.q.row)
            yield "first"
        key = t.q.row, t.q.cut + t.h + (0 if t.q.matched else t.q.width)
        if key not in self.positions:
            self.positions.add(key)
            yield "first_position"
        _, _, _, _, _, _, _, _, present, inside, rare, new, support, _ = t.b.fields
        yield "unique" if present == 1 else "many"
        yield "uncommon" if rare else "common"
        yield "once" if support == 1 else "repeated"
        if not t.h:
            yield "next"
        if inside:
            yield "only_inside"
        if new:
            yield "absent_donor"
        if inside and new:
            yield "both"


def report(split: str, kind: str) -> None:
    """Count a post-return request only if the first path and whole answer agree."""
    counts: dict[str, Counts] = defaultdict(Counts)
    groups = Groups()
    with (HERE / f"{split}.{kind}.changes").open("w", encoding="utf-8") as f:
        for t in trials(split, kind):
            labels = list(groups.panels(t))
            for label in labels:
                counts[label].add(
                    t, full=label in {"all", "changed", "first", "present", "no_top"}
                )
            a = t.b.output
            if (
                t.reached
                and t.changed
                and t.left >= 6
                and t.truth in {a["tie"], a["cue"]}
            ):
                print(
                    "+" if a["cue"] == t.truth else "-",
                    t.q.row,
                    t.q.cut,
                    t.h,
                    ",".join(labels),
                    file=f,
                )
    print("task", kind)
    print("panel name n two three six reached6 before6 pages6")
    print(
        "rule hits1 hits2 hits3 hits6 full changed6 gained6 lost6 plus6 minus6 changed1 gained1 lost1 plus1 minus1 here changed_here gained_here lost_here plus_here minus_here"
    )
    print(
        "pair trial-control changed6 gained6 lost6 plus6 minus6 changed1 gained1 lost1 plus1 minus1"
    )
    for k, v in counts.items():
        v.show(k)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    for name in KINDS:
        report(args.split, name)
