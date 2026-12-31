"""Measure paired word and continuation changes only after forecasts are complete."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.opening.interior.audit import NAMES, ballots
from ai.training.prose.opening.interior.run import HERE, directories
from ai.training.prose.opening.ledger import Text, numbers
from ai.training.prose.opening.run import compile_cpp
from ai.training.recurrence.interior.report import Paired

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.opening.interior.audit import Ballot
    from ai.training.prose.opening.ledger import Tokens

CHECKS = (
    ("tie", "tie_mass"),
    ("tie", "tie_reverse"),
    ("tie", "tie_slide"),
    ("tie", "tie_either"),
    ("tie_deep", "tie_deep_mass"),
    ("tie_deep", "tie_deep_reverse"),
    ("column_both", "column"),
    ("column_both", "column_mass"),
    ("column_both", "column_reverse"),
    ("mass_both", "tie_mass"),
    ("mass_both", "mass_reverse"),
    ("equal_both", "equal"),
    ("equal_both", "equal_reverse"),
)
SIMPLE = (
    "edge",
    "tie",
    "tie_mass",
    "tie_reverse",
    "column",
    "column_both",
    "mass_both",
    "mass_reverse",
)


class Trial(NamedTuple):
    """Join a sealed ballot, page ordinal and reference answer."""

    page: int
    first: bool
    ballot: Ballot
    left: int
    truth: Tokens
    clear: bool
    new: bool


def requests(split: str, kind: str) -> Iterator[Trial]:
    """Count all active ties in original article order, including positions before End."""
    source, _, out = directories(kind)
    here = source / "prose" / split
    indexed = Text(here)
    pages = numbers(here / "pages")
    screen = source / "prose" / "overlap"
    seen = numbers(screen / f"{split}.six")
    rows = numbers(screen / f"{split}.rows")
    previous = -1
    for v in ballots(out / f"{split}.ballots"):
        start = indexed.starts[v.row] + v.cut
        left = indexed.starts[v.row + 1] - 1 - start
        if v.number != start - v.row - 3 or v.number <= previous or left < 0:
            raise ValueError("Different writing position")
        previous = v.number
        first = not v.row or pages[v.row - 1] != pages[v.row]
        short = tuple(indexed.text[start : start + min(6, left)])
        clear = not any(rows[2 * v.row : 2 * v.row + 2])
        if (seen[v.number] == 2**32 - 1) != (left < 6):
            raise ValueError("Wrong exposure length")
        yield Trial(
            pages[v.row],
            first,
            v,
            left,
            short + (0,) * (6 - len(short)),
            clear,
            not seen[v.number],
        )


@dataclass
class Panel:
    """Collect article signs on each side of the comparison."""

    n: int = 0
    two: int = 0
    three: int = 0
    six: int = 0
    pages: set[int] = field(default_factory=set)
    totals: dict[str, Paired] = field(default_factory=lambda: defaultdict(Paired))
    pairs: dict[str, Paired] = field(default_factory=lambda: defaultdict(Paired))

    def add(self, t: Trial, *, full: bool) -> None:
        """Keep all paired differences on the common exposure."""
        self.n += 1
        self.two += t.left >= 2
        self.three += t.left >= 3
        self.six += t.left >= 6
        if t.left >= 6:
            self.pages.add(t.page)
        a = dict(zip(NAMES, t.ballot.replies, strict=True))
        for k in NAMES if full else SIMPLE:
            self.totals[k].add(t.page, t.left, t.truth, a[k], a["edge"])
        if full:
            for k, j in CHECKS:
                self.pairs[k + "-" + j].add(t.page, t.left, t.truth, a[k], a[j])

    def show(self, group: str) -> None:
        """Print hits, gains, losses and article signs."""
        print("panel", group, self.n, self.two, self.three, self.six, len(self.pages))
        for k, v in self.totals.items():
            print(k, *v.counts())
        for k, v in self.pairs.items():
            print("pair", k, *v.counts()[5:])


def groups(t: Trial) -> Iterator[str]:
    """Distinguish the exposure screens and evidence for a truly new origin."""
    yield "all"
    yield "first_row" if t.first else "later_row"
    if t.clear:
        yield "clear"
    if t.new:
        yield "new"
    b = t.ballot
    yield "singleton" if b.top == 1 else "repeated"
    if b.step < 6:
        yield "return"
    if b.best >= 2 and b.best > max(b.left, b.right):
        yield "new_origin"


def measure(split: str, kind: str) -> dict[str, Panel]:
    """Group first votes before checking the length of any continuation."""
    counts: dict[str, Panel] = defaultdict(Panel)
    previous = -1
    for t in requests(split, kind):
        for key in groups(t):
            counts[key].add(t, full=key in {"all", "clear", "first_row", "later_row"})
        if previous != t.page:
            counts["first_page"].add(t, full=True)
            previous = t.page
    return counts


def score(
    exe: Path, source: Path, split: str, files: Path
) -> dict[str, tuple[int, ...]]:
    """Run the shared all-prefix scorer and retain all relevant panels."""
    raw = subprocess.check_output([exe, source, split, "one", "file", files], text=True)
    table = {}
    for line in raw.splitlines()[1:]:
        key, *x = line.split()
        if key in {"all", "clear", "new", "first_row", "later_row"}:
            table[key] = tuple(map(int, x))
    return table


def verify(split: str, kind: str, counts: dict[str, Panel]) -> None:
    """Check that the overall gain is exactly the effect on the active ties."""
    source, data, out = directories(kind)
    with tempfile.TemporaryDirectory(dir=out) as temp:
        exe = compile_cpp(HERE.parent.parent / "score.cpp", Path(temp))
        old = score(exe, source, split, data / f"{split}.primary")
        new = score(exe, source, split, out / f"{split}.tie")
    print("all-cut group rule articles rows n n2 n3 n6 one two three six full")
    for k, before in old.items():
        after = new[k]
        if before[:11] != after[:11]:
            raise ValueError("Changed baseline")
        for arm, x in (
            ("one", before[6:11]),
            ("edge", before[11:16]),
            ("tie", after[11:16]),
        ):
            print("all-cut", k, arm, *before[:6], *x)
        panel = counts.get(k, Panel())
        edge = panel.totals["edge"].counts()
        tie = panel.totals["tie"].counts()
        if any(after[11 + i] - before[11 + i] != tie[i] - edge[i] for i in range(5)):
            raise ValueError("Different paired change")


def run(split: str, kind: str) -> None:
    """Compare the paired reply differences with a separate complete scan."""
    counts = measure(split, kind)
    verify(split, kind, counts)
    print("panel name n n2 n3 n6 articles6")
    print(
        "rule one two three six full changes6 gains6 losses6 plus6 minus6 changes1 gains1 losses1 plus1 minus1"
    )
    print(
        "pair trial-control changes6 gains6 losses6 plus6 minus6 changes1 gains1 losses1 plus1 minus1"
    )
    for k, v in counts.items():
        v.show(k)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(args.split, "pilot" if args.pilot else "full")
