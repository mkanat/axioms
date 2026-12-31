"""Count further transfers only after all fresh proposals have been written."""

from __future__ import annotations

import argparse
from collections import defaultdict
from csv import DictReader
from dataclasses import astuple, dataclass, field, fields
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.opening.following.again import Positions, Second, parse, twice
from ai.training.prose.opening.following.carry.write import NAMES, read
from ai.training.prose.opening.following.records import generated
from ai.training.prose.opening.following.score import Hits, Pair, Reference, observed
from ai.training.prose.opening.ledger import DATA, PILOT

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path
    from typing import TextIO

    from ai.training.prose.opening.following.carry.write import Record
    from ai.training.prose.opening.following.records import Case, Replies
    from ai.training.prose.opening.following.score import Outcome, Trial
    from ai.training.prose.opening.ledger import Tokens

OLD = ("edge", "pool", "one", "again")
RULES = (*NAMES, *OLD)
PAIRS = (
    ("carry", "pool"),
    ("carry", "late"),
    ("carry", "early"),
    ("carry", "shift"),
    ("carry", "one"),
    ("carry", "again"),
    ("late", "pool"),
    ("early", "edge"),
    ("every", "carry"),
)


class Request(NamedTuple):
    """All existing second answers at one position, plus a marker comparison."""

    t: Trial
    r: Record
    prefix: Tokens
    live: Second
    first: bool

    def panels(self) -> Iterator[str]:
        """Separate literal wins, the restarted returns and repeated opportunities."""
        d = self.t.case.d
        fields = self.r.result
        yield "all"
        yield "first" if self.t.first else "later"
        if self.first:
            yield "first_page"
        if self.t.unseen:
            yield "unseen"
        if self.t.unknown:
            yield "unknown"
        if self.t.clear:
            yield "clear"
        if fields.candidates:
            yield "candidates"
        if fields.repeated:
            yield "several_possible"
        if fields.several > 1:
            yield "several_chosen"
        if fields.h < 6:
            yield "return"
            if fields.h + d.width <= 6:
                yield "complete"
                if twice(self.prefix, d.width):
                    yield "twice"
        if self.live.width == d.width and self.live.h + d.width <= 6:
            yield "restart_complete"
            if fields.h == self.live.h:
                yield "both_same_position"

    def replies(self) -> Replies:
        """Require each newly supplied X to have come from the visible source."""
        d = self.t.case.d
        f = self.r.result
        if f.number != d.number or f.candidates > d.support:
            raise ValueError("Inconsistent second decision")
        if f.h < 6:
            n = min(d.width, 6 - f.h)
            region = slice(f.h, f.h + n)
            if (
                self.r.replies["carry"][region] != self.prefix[:n]
                or self.r.replies["shift"][region] != self.prefix[1 : 1 + n]
            ):
                raise ValueError("Missing repeated collection")
        elif self.r.replies["carry"] != self.r.replies["shift"]:
            raise ValueError("Shifted a literal proposal")
        earlier = {k: self.t.case.replies[k] for k in OLD}
        if not f.candidates and self.r.replies["carry"] != earlier["pool"]:
            raise ValueError("Unexplained change without a candidate")
        return earlier | self.r.replies


def questions(folder: Path, ref: Reference) -> Iterator[tuple[Case, bool, Second]]:
    """Choose the first event per article before checking whether it stopped."""
    previous = -1
    with (folder / "beyond.live").open(encoding="ascii") as f:
        for c in generated(folder, "beyond"):
            page = ref.pages[c.d.row]
            first = page != previous
            previous = page
            if not c.d.terminal:
                yield c, first, parse(next(f), active=c.active)
        if next(f, None) is not None:
            raise ValueError("Spare restart decisions")


@dataclass
class Panel:
    """Thoroughly count the two blocks on identical populations."""

    n: int = 0
    n6: int = 0
    head: int = 0
    head6: int = 0
    hits: dict[str, Hits] = field(default_factory=lambda: defaultdict(Hits))
    paired: dict[tuple[str, str], Pair] = field(
        default_factory=lambda: defaultdict(Pair)
    )

    def add(self, t: Trial, replies: Replies, outcomes: dict[str, Outcome]) -> None:
        """Keep preceding errors and abstentions in the denominator."""
        self.n += 1
        self.n6 += t.six
        self.head += t.correct
        self.head6 += t.six and t.correct
        for name, reply in replies.items():
            self.hits[name].add(outcomes[name], reply)
        if t.six:
            for a, b in PAIRS:
                self.paired[(a, b)].add(
                    t.page, outcomes[a], outcomes[b], different=replies[a] != replies[b]
                )

    def output(self, name: str, scores: TextIO, paired: TextIO) -> None:
        """Check gains and losses against both separate and joint successes."""
        for rule in RULES:
            h = self.hits[rule]
            print(
                name,
                rule,
                self.n,
                self.n6,
                self.head,
                self.head6,
                h.given,
                h.first,
                h.six,
                h.through,
                h.suffix,
                file=scores,
            )
        for a, b in PAIRS:
            p = self.paired[(a, b)]
            both = self.hits[a].six - p.wins
            if both < 0 or both != self.hits[b].six - p.losses:
                raise ValueError(("Inconsistent pair", a, b))
            print(
                name,
                a,
                b,
                self.n6,
                self.head6,
                p.changed,
                p.wins,
                p.losses,
                both,
                p.pages.up,
                p.pages.down,
                file=paired,
            )


def verify(panel: Panel, folder: Path) -> None:
    """Require the four existing decisions to reproduce their complete totals."""
    with (folder / "beyond.scores").open(encoding="ascii") as f:
        rows = {
            row["rule"]: row
            for row in DictReader(f, delimiter=" ")
            if row["panel"] == "all"
        }
    for name in OLD:
        h = panel.hits[name]
        observed_counts = (
            panel.n,
            panel.n6,
            panel.head,
            panel.head6,
            h.given,
            h.first,
            h.six,
            h.through,
            h.suffix,
        )
        columns = "n n6 head head6 given first six through suffix6"
        if observed_counts != tuple(int(rows[name][k]) for k in columns.split()):
            raise ValueError(("Different earlier outcome", name))


def score(source: Path, base: Path, split: str) -> None:
    """Read sealed responses and reference text after writing has completed."""
    ref = Reference(source, base, split)
    folder = base / "following" / split
    panels: dict[str, Panel] = defaultdict(Panel)
    positions: dict[str, Positions] = defaultdict(Positions)
    for (case, first, live), r in zip(
        questions(folder, ref), read(folder / "carry.records"), strict=True
    ):
        d = case.d
        prefix = (*ref.target.row(d.row, d.cut), *case.block)
        t = ref.trial(case)
        q = Request(t, r, prefix, live, first)
        replies = q.replies()
        outcomes = {k: observed(t, v) for k, v in replies.items()}
        for name in q.panels():
            panels[name].add(t, replies, outcomes)
            if name in {"complete", "twice"}:
                positions[name].add(t, prefix, Second(d.width, r.result.h))
    verify(panels["all"], folder)
    with (
        (folder / "carry.scores").open("w", encoding="ascii") as scores,
        (folder / "carry.pairs").open("w", encoding="ascii") as paired,
    ):
        print("panel rule n n6 head head6 given first six through suffix6", file=scores)
        print("panel rule basis n6 head6 changed wins losses both up down", file=paired)
        for name, panel in sorted(panels.items()):
            panel.output(name, scores, paired)
    with (folder / "carry.positions").open("w", encoding="ascii") as f:
        print("panel", *(x.name for x in fields(Positions)), file=f)
        for name, pos in sorted(positions.items()):
            print(name, *astuple(pos), file=f)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Pilot data are development only")
    score(
        PILOT if args.pilot else ROOT,
        DATA / "pilot" if args.pilot else DATA,
        args.split,
    )
