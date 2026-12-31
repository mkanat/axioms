"""Compare first positions and whole replies after freezing the repeated choices."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.prose.opening.interior.mutual.columns.run import (
    CONTROLS,
    HERE,
    METHODS,
    records,
)
from ai.training.prose.opening.interior.resolve.report import Evidence
from ai.training.recurrence.interior.report import Paired

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.opening.interior.mutual.columns.run import Choice
    from ai.training.prose.opening.interior.resolve.report import Reference
    from ai.training.prose.opening.ledger import Tokens

OLD = ("one", "edge", "tie", "prefix", "prefix_one", "mass", "reverse")
BASIC = (
    "joint",
    "g_only",
    "d_only",
    "joint_d",
    "internal",
    "first",
    "flipped",
    "one_col",
    "all_col",
    "column_tie",
    "prefix",
    "tie",
)
FULL = {"all", "first_page", "shared", "tied"}
PAIRS = (
    ("joint", "one_col"),
    ("joint", "all_col"),
    ("joint", "column_tie"),
    ("joint", "prefix"),
    ("joint", "first"),
    ("joint", "internal"),
    ("joint", "g_count"),
    ("joint", "d_count"),
    ("joint", "flipped"),
    ("joint_d", "d_only"),
    ("joint_d", "prefix_one"),
    ("joint_d", "a_only"),
    ("prefix", "one_col"),
    ("prefix", "column_tie"),
)


@dataclass
class Group:
    """Retain identical positions and article IDs for paired comparisons."""

    n: int = 0
    n2: int = 0
    n3: int = 0
    n6: int = 0
    pages: set[int] = field(default_factory=set)
    votes: dict[str, Paired] = field(default_factory=lambda: defaultdict(Paired))

    def add(self, r: Reference, p: dict[str, Tokens], *, full: bool) -> None:
        """Use only the closed decisions for all comparisons."""
        self.n += 1
        self.n2 += r.n >= 2
        self.n3 += r.n >= 3
        self.n6 += r.n >= 6
        if r.n >= 6:
            self.pages.add(r.page)
        for key in (*OLD, *METHODS, *CONTROLS) if full else BASIC:
            self.votes[key].add(r.page, r.n, r.expected, p[key], p["g_only"])
        if full:
            for x, y in PAIRS:
                self.votes[x + "-" + y].add(r.page, r.n, r.expected, p[x], p[y])

    def show(self, key: str) -> None:
        """Compare all rows to G alone unless a specific pair is named."""
        print("group", key, self.n, self.n2, self.n3, self.n6, len(self.pages))
        for name, row in self.votes.items():
            print(name, *row.counts())


def groups(c: Choice, r: Reference, last: int) -> Iterator[str]:
    """Group by exposure and the number of shared or tied first positions."""
    yield "all"
    if r.page != last:
        yield "first_page"
    yield "first_row" if r.first else "later_row"
    if r.clear:
        yield "clear"
    if r.unseen:
        yield "new"
    if not c.depth:
        yield "no_shared"
        return
    yield "shared"
    yield "tied" if c.maxima > 1 else "unique"
    yield "one_option" if c.shared == 1 else "several_options"
    yield f"depth{c.depth}"


def verify(split: str, g: Group) -> None:
    """Check every earlier total on the double ties."""
    raw = (HERE.parent / f"{split}-report.txt").read_text(encoding="ascii")
    part = raw.split("panel all ", 1)[1].split("panel ", 1)[0]
    header, *rows = part.splitlines()
    if list(map(int, header.split()[:5])) != [g.n, g.n2, g.n3, g.n6, len(g.pages)]:
        raise ValueError("Changed double tie population")
    earlier = {row.split()[0]: tuple(map(int, row.split()[1:6])) for row in rows}
    for key in OLD:
        if g.votes[key].counts()[:5] != earlier[key]:
            raise ValueError((key, "Wrong earlier score"))


def run(split: str) -> None:
    """Measure all double ties, including those before End."""
    source = Evidence("full", split)
    tables: dict[str, Group] = defaultdict(Group)
    last = -1
    for t, c, choices in records(split):
        choices.update(t.spellings())
        r = source.reference(t.old)
        for key in groups(c, r, last):
            tables[key].add(r, choices, full=key in FULL)
        last = r.page
    verify(split, tables["all"])
    print("group name n n2 n3 n6 articles6")
    print(
        "rule one two three six full changes6 gains6 losses6 up6 down6 changes1 gains1 losses1 up1 down1"
    )
    for key, g in tables.items():
        g.show(key)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
