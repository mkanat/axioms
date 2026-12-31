"""Group sealed decisions by their shared Masses and article addresses."""

from __future__ import annotations

import argparse
from csv import DictReader
from dataclasses import dataclass, field
from itertools import groupby
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.opening.compare import Evidence
from ai.training.prose.opening.ledger import DATA, FRAME, PILOT, numbers

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable, Iterator
    from pathlib import Path
    from typing import TextIO


class Switch(NamedTuple):
    """One chosen override, including unchanged and short answers."""

    pair: int
    frame: int
    donor: int
    page: int
    first: bool
    clear: bool
    returns: bool
    six: bool
    unseen: bool
    change: int


def decisions(source: Path, folder: Path, split: str) -> Iterator[Switch]:
    """Check frame identity and read actual replies without redoing the vote."""
    ref = Evidence(source, folder, split)
    pages = numbers(source / "prose" / "train" / "pages")
    for item in ref.cases():
        if not item.switched():
            continue
        d = item.d
        key = FRAME.unpack_from(ref.m.frames, FRAME.size * d.frame)
        p = ref.target.row(d.row, d.cut)
        if (*p[d.width : d.width + 2], *p[-3:]) != key[:5]:
            raise ValueError("Mismatched five-position frame")
        donor = pages[ref.m.site(d.move.index).row]
        win = item.six() and item.answers["primary"] == item.truth
        other = item.six() and item.answers["one"] == item.truth
        if item.novel and other:
            raise ValueError("Literal six on unseen text")
        yield Switch(
            (key[0] << 32) + key[1],
            d.frame,
            donor,
            item.page,
            item.first,
            item.clear,
            item.returned(),
            item.six(),
            item.novel,
            int(win) - int(other),
        )


@dataclass(slots=True)
class Tally:
    """All chosen cuts and the subset where six ordinary positions follow."""

    n: int = 0
    n6: int = 0
    wins: int = 0
    losses: int = 0
    new: int = 0
    placed: int = 0

    def add(self, x: Switch) -> None:
        """Record the first opportunity before checking remaining length."""
        self.n += 1
        self.n6 += x.six
        self.wins += x.change > 0
        self.losses += x.change < 0
        self.new += x.unseen
        self.placed += x.unseen and x.change > 0

    def merge(self, x: Tally) -> None:
        """Combine disjoint sets of cuts."""
        self.n += x.n
        self.n6 += x.n6
        self.wins += x.wins
        self.losses += x.losses
        self.new += x.new
        self.placed += x.placed

    def fields(self) -> tuple[int, ...]:
        """Keep denominators alongside gains, losses and novel recoveries."""
        return self.n, self.n6, self.wins, self.losses, self.new, self.placed


@dataclass(slots=True)
class Summary:
    """All cuts and the two deduplicated views of each group."""

    groups: int = 0
    up: int = 0
    down: int = 0
    novel: int = 0
    all_cuts: Tally = field(default_factory=Tally)
    first: Tally = field(default_factory=Tally)
    per_article: Tally = field(default_factory=Tally)

    def group(self, cases: Iterable[Switch]) -> Tally:
        """Receive one group in the original prefix order."""
        count = Tally()
        last = -1
        for item in cases:
            if item.page < last:
                raise ValueError("Decisions out of article order")
            if not count.n:
                self.first.add(item)
            if last != item.page:
                self.per_article.add(item)
            last = item.page
            count.add(item)
        self.all_cuts.merge(count)
        self.groups += 1
        self.up += count.wins > count.losses
        self.down += count.wins < count.losses
        self.novel += count.placed > 0
        return count


def half(counts: Iterable[int]) -> int:
    """Minimum number of groups accounting for at least half the total."""
    values = sorted(counts, reverse=True)
    need = (sum(values) + 1) // 2
    if not need:
        return 0
    for i, n in enumerate(values, 1):
        need -= n
        if need <= 0:
            return i
    raise ValueError("Missing gains")


type Selector = Callable[[Switch], bool]
type Groups = dict[int, Tally]
PANELS: dict[str, Selector] = {
    "all": lambda _: True,
    "first": lambda x: x.first,
    "later": lambda x: not x.first,
    "return": lambda x: x.returns,
    "literal": lambda x: not x.returns,
    "clear": lambda x: x.clear,
}
KEYS: dict[str, Callable[[Switch], int]] = {
    "pair": lambda x: x.pair,
    "frame": lambda x: x.frame,
    "donor": lambda x: x.donor,
    "page": lambda x: x.page,
}
RANKS: dict[str, Callable[[Tally], int]] = {
    "switches": lambda t: t.n,
    "net": lambda t: t.wins - t.losses,
    "novel": lambda t: t.placed,
}


def grouped(ordered: list[Switch], key: str, panel: str) -> tuple[Summary, Groups]:
    """Preserve order within groups even when the first choice has no six."""
    stats = Summary()
    items = filter(PANELS[panel], ordered)
    groups = {k: stats.group(cases) for k, cases in groupby(items, KEYS[key])}
    if stats.groups != len(groups):
        raise ValueError("Group order not contiguous")
    return stats, groups


def remaining(groups: Groups, rank: str) -> Iterator[tuple[int, Tally]]:
    """Remove the top groups, breaking ties by ascending integer ID."""
    metric = RANKS[rank]
    ranked = sorted(groups, key=lambda k: (-metric(groups[k]), k))
    counts = {min(len(ranked), n) for n in (1, 10, 100, 1000)}
    result = Tally()
    for n in range(len(ranked), -1, -1):
        if n in counts:
            yield n, Tally(*result.fields())
        if n:
            result.merge(groups[ranked[n - 1]])


def check(path: Path, s: Summary) -> None:
    """Reproduce previously published six-position and article counts."""
    with path.open(encoding="ascii") as f:
        rows = {
            r["group"]: r
            for r in DictReader(f, delimiter=" ")
            if r["rule"] == "primary"
        }
    for name, totals in (("issued", s.all_cuts), ("first_page", s.first)):
        if totals.fields()[:4] != tuple(
            int(rows[name][k]) for k in ("n", "n6", "win6", "lose6")
        ):
            raise ValueError(("Mismatched shared scores", name))
    r = rows["issued"]
    if (s.up, s.down) != (int(r["pages_up"]), int(r["pages_down"])):
        raise ValueError("Mismatched net article counts")
    if s.all_cuts.placed != int(rows["issued_new"]["win6"]):
        raise ValueError("Mismatched novel gains")


def output_group(
    s: Summary, groups: Groups, name: str, key: str, files: tuple[TextIO, TextIO]
) -> None:
    """Write concentration, first choices and every fixed removal."""
    main, rest = files
    print(
        name,
        key,
        s.groups,
        s.up,
        s.down,
        s.novel,
        half(x.wins for x in groups.values()),
        half(x.placed for x in groups.values()),
        *s.all_cuts.fields(),
        *s.first.fields(),
        *s.per_article.fields(),
        file=main,
    )
    for rank in RANKS:
        for count, left in remaining(groups, rank):
            print(name, key, rank, count, *left.fields(), file=rest)


def measure(source: Path, folder: Path, split: str) -> None:
    """Start each grouping in the same original order."""
    items = list(decisions(source, folder, split))
    dest = folder / "families"
    dest.mkdir(exist_ok=True)
    with (
        (dest / f"{split}.groups").open("w", encoding="ascii") as main,
        (dest / f"{split}.rest").open("w", encoding="ascii") as rest,
    ):
        fields = "n n6 wins losses unseen recovered"
        totals = (f"{v}{x}" for v in ("", "first_", "article_") for x in fields.split())
        print("panel key groups up down novel half half_new", *totals, file=main)
        print("panel key rank dropped", fields, file=rest)
        for key, selector in KEYS.items():
            ordered = sorted(items, key=selector)
            for panel in PANELS:
                stats, groups = grouped(ordered, key, panel)
                if key == "page" and panel == "all" and source != PILOT:
                    check(folder / f"{split}.total", stats)
                output_group(stats, groups, panel, key, (main, rest))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Pilot data are development only")
    measure(
        PILOT if args.pilot else ROOT,
        DATA / "pilot" if args.pilot else DATA,
        args.split,
    )
