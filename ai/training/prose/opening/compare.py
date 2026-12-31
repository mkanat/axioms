"""Compare only sealed replies, including all controlled changes at each cut."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.opening.combine import COLUMN, RULES
from ai.training.prose.opening.ledger import (
    DATA,
    PILOT,
    WRITTEN,
    Matrix,
    Text,
    decisions,
    mapped,
    numbers,
)
from ai.training.recurrence.measure import Score

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.opening.ledger import Decision, Tokens

type Answers = dict[str, Tokens]
NAMES = ("one", "primary", "literal", "after", "shift")
SHORT = ("one", "primary", "all")
UNAVAILABLE = (1 << 32) - 1


def trim(words: Tokens) -> Tokens:
    """Stop at the first End or after six ordinary positions."""
    words = words[:6]
    return words[: words.index(0) + 1] if 0 in words else words


class Table:
    """Read sparse decisions once in request order."""

    def __init__(self, path: Path) -> None:
        """Support empty ledgers and explicit absence outside a switch."""
        self.items = iter(WRITTEN.iter_unpack(mapped(path)))
        self.current = next(self.items, None)

    def read(self, index: int) -> Tokens | None:
        """Return the chosen override if it exists."""
        if self.current is None or index < self.current[0]:
            return None
        if index != self.current[0]:
            raise ValueError("Skipped proposal")
        reply = trim(self.current[1:])
        self.current = next(self.items, None)
        return reply


class Panels(NamedTuple):
    """Characterize a single intervention before applying placement checks."""

    d: Decision
    w: int
    h: int
    page: int
    first: bool
    previous: bool
    clear: bool
    novel: bool
    opening: Tokens
    fresh: bool
    unknown: bool
    answers: Answers
    truth: Tokens

    def returned(self) -> bool:
        """Check the selected vote for markers."""
        return self.h < 6

    def switched(self) -> bool:
        """Apply the predetermined longer-or-return condition."""
        return self.returned() or self.d.length > self.w

    def fits(self) -> bool:
        """Require room for the entire X in the proposed continuation."""
        return self.h + self.d.width <= 6

    def six(self) -> bool:
        """Require six real tokens before calculating a placement."""
        return len(self.truth) == 6 and self.truth[-1] != 0


class Evidence:
    """Read references only after all the corresponding answers exist."""

    def __init__(self, source: Path, folder: Path, split: str) -> None:
        """Load the shared hidden reference and the ID overlap screen."""
        prose = source / "prose"
        self.out = folder
        self.split = split
        self.target = Text(prose / split)
        self.train = Text(source / "links" / "index")
        self.m = Matrix(folder)
        self.ids = (folder / "train.letters").stat().st_size
        self.pages = numbers(prose / split / "pages")
        self.one = numbers(prose / "literal" / f"{split}.one")
        self.overlap = numbers(prose / "overlap" / f"{split}.rows")
        self.six = numbers(prose / "overlap" / f"{split}.six")
        with (ROOT / "encyclopedia" / f"{split}.ids").open(encoding="ascii") as f:
            old = {int(line) for line in f}
        with (source / "links" / f"{split}.pages").open(encoding="utf-8") as f:
            self.previous = [int(line.split("\t", 1)[0]) in old for line in f]
        self.files = {name: Table(folder / f"{split}.{name}") for name in RULES}

    def literal(self, i: int, col: int) -> Tokens:
        """Every qualified frame has a continuous match of at least three."""
        k = self.one[i * 8 + col]
        if not k:
            raise ValueError("No reference for a supported ending")
        return trim(tuple(self.train.text[k + 1 : k + 7]))

    def replies(self, d: Decision, h: int, w: int) -> Answers:
        """Check every switch against the original decision ledgers."""
        a = {"one": self.literal(d.number, 3), "one_col": self.literal(d.number, 5)}
        earlier = self.m.site(d.earlier.index)
        active = h < 6 or d.length > w
        column = self.m.site(d.step.index).step < 6 or d.length > w
        use = {
            "primary": active,
            "shift": active,
            "literal": active,
            "after": active,
            "earlier": earlier.step < 6 and d.earlier.votes >= 2,
            "longer": d.length > w,
            "return": h < 6,
            "column": column,
            "column_literal": column,
        }
        for name, reader in self.files.items():
            result = reader.read(d.number)
            if (result is not None) != use.get(name, True):
                raise ValueError(("Different switch", d.number, name))
            a[name] = (
                result
                if result is not None
                else a["one_col" if name in COLUMN else "one"]
            )
        return a

    def cases(self) -> Iterator[Panels]:
        """Join ordered ledgers, verifying complete and partial return positions."""
        for d in decisions(self.out / f"{self.split}.votes"):
            r, q = d.row, d.cut
            page = self.pages[r]
            first = r == 0 or self.pages[r - 1] != page
            h = self.m.site(d.move.index).step
            w = self.one[d.number * 8]
            a = self.replies(d, h, w)
            row = self.target.row(r)
            x = tuple(row[: d.width + 1])
            if a["primary"][h : h + d.width] != x[: max(0, min(d.width, 6 - h))]:
                raise ValueError("Wrong return")
            n = len(row) - q
            if (n < 6) != (self.six[d.number] == UNAVAILABLE):
                raise ValueError("Wrong exposure address")
            yield Panels(
                d,
                w,
                h,
                page,
                first,
                self.previous[page],
                not any(self.overlap[2 * r : 2 * r + 2]),
                self.six[d.number] == 0,
                x,
                self.one[(d.number - q + d.width) * 8] < d.width,
                any(i >= self.ids for i in x[: d.width]),
                a,
                trim((*row[q : q + 6], 0)),
            )
        if any(f.current is not None for f in self.files.values()):
            raise ValueError("Unused proposal")


@dataclass
class Group:
    """Accumulate page-level paired changes as well as individual cuts."""

    n: int = 0
    two: int = 0
    three: int = 0
    six: int = 0
    last: int = -1
    pages: int = 0
    scores: dict[tuple[str, str], Score] = field(
        default_factory=lambda: defaultdict(Score)
    )

    def add(self, t: Panels, names: tuple[str, ...]) -> None:
        """Use the same writer on every untouched request."""
        n = len(t.truth) - int(t.truth[-1] == 0)
        self.n += 1
        self.two += n >= 2
        self.three += n >= 3
        self.six += n == 6
        self.pages += t.page != self.last
        self.last = t.page
        a = t.answers
        for k in names:
            basis = "one_col" if k in COLUMN or k == "one_col" else "one"
            self.scores[(basis, k)].add(t.page, n, t.truth, a[k], a[basis])
        for winner, backs in (
            ("primary", ("literal", "after")),
            ("all", ("all_literal", "all_after")),
        ):
            if winner in names:
                for b in backs:
                    if b in names:
                        self.scores[(b, winner)].add(
                            t.page, n, t.truth, a[winner], a[b]
                        )


@dataclass
class Placement:
    """Compare proposals to immediate and displaced copies, allowing multiple returns."""

    n: int = 0
    pages: int = 0
    prev: int = -1
    any_start: int = 0
    right: int = 0
    immediate: int = 0
    advanced: int = 0
    shifted: int = 0
    average: int = 0
    full: int = 0

    def add(self, t: Panels) -> None:
        """Use only complete X proposals with six real positions ahead."""
        if not t.six():
            return
        h, w = t.h, t.d.width
        potential = [t.truth[i : i + w] == t.opening[:w] for i in range(7 - w)]
        self.n += 1
        self.pages += t.page != self.prev
        self.prev = t.page
        self.any_start += any(potential)
        self.right += potential[h]
        self.immediate += potential[0]
        self.advanced += potential[(h + 1) % len(potential)]
        self.shifted += t.truth[h : h + w] == t.opening[1 : 1 + w]
        self.average += sum(potential) * (60 // len(potential))
        self.full += t.truth == t.answers["primary"]

    def counts(self) -> Tokens:
        """Return the displayed columns."""
        return (
            self.n,
            self.pages,
            self.any_start,
            self.right,
            self.immediate,
            self.advanced,
            self.shifted,
            self.average,
            self.full,
        )


@dataclass
class Earlier:
    """Select one cut without consulting its answer."""

    page: int = -1
    first: int = -1
    events: set[tuple[int, int, int]] = field(default_factory=set)

    def comparisons(self, t: Panels) -> Iterator[tuple[str, tuple[str, ...]]]:
        """Expose all eligible cuts and distinguish exactly why each change took place."""
        yield "eligible", ("one", "one_col", *RULES)
        if not t.switched():
            yield "kept", SHORT
            return
        yield "selected", NAMES
        yield "old_id" if t.previous else "new_id", NAMES
        yield "first" if t.first else "later", NAMES
        yield (
            ("first" if t.first else "later") + ("_old" if t.previous else "_new"),
            NAMES,
        )
        if t.page != self.page:
            self.page = t.page
            yield "first_switch", NAMES
        if t.clear:
            yield "clear", NAMES
        if t.novel:
            yield "new_six", NAMES
        if not t.returned():
            yield "length_without_return", NAMES
            return
        yield "returns", NAMES
        yield "complete" if t.fits() else "partial", NAMES
        yield "long_return" if t.d.length > t.w else "other_return", NAMES
        yield "return_first" if t.first else "return_later", NAMES
        yield "return_exact" if t.d.exact else "return_interval", NAMES
        if t.clear:
            yield "clear_return", NAMES
        if t.novel:
            yield "new_return", NAMES
        if t.fresh:
            yield "new_opening", NAMES
            if t.fits():
                yield "new_opening_complete", NAMES
            if t.unknown:
                yield "unknown_spelling", NAMES
            else:
                yield "new_combination", NAMES
        if t.d.move.tie:
            yield "tied_return", NAMES

    def positions(self, t: Panels) -> Iterator[str]:
        """Select events before requiring a full-length reference."""
        if not t.fits():
            return
        yield "all"
        yield "single" if t.d.width == 1 else "multiple"
        yield "first" if t.first else "later"
        yield "immediate" if t.h == 0 else "delayed"
        yield "exact" if t.d.exact else "interval"
        if t.clear:
            yield "clear"
        if t.fresh:
            yield "unseen_opening"
        if t.page != self.first:
            self.first = t.page
            yield "first_page"
        key = (t.d.row, t.d.cut + t.h, t.d.width)
        if key not in self.events:
            self.events.add(key)
            yield "first_event"


def summarize(source: Path, out: Path, split: str) -> None:
    """Write one report for agreement and one for the positions within X."""
    groups: dict[str, Group] = defaultdict(Group)
    placements: dict[str, Placement] = defaultdict(Placement)
    tracker = Earlier()
    for t in Evidence(source, out, split).cases():
        for name, names in tracker.comparisons(t):
            groups[name].add(t, names)
        for key in tracker.positions(t):
            placements[key].add(t)
    with (out / f"{split}.paired").open("w", encoding="ascii") as f:
        print(
            "panel pages n n2 n3 n6 basis rule first two three six through changes wins losses up down",
            file=f,
        )
        for k, x in groups.items():
            for (b, j), s in x.scores.items():
                print(k, x.pages, x.n, x.two, x.three, x.six, b, j, *s.counts(), file=f)
    with (out / f"{split}.placement").open("w", encoding="ascii") as f:
        print(
            "panel n pages any placed immediate advanced shifted mean_x60 exact_six",
            file=f,
        )
        for key, u in placements.items():
            print(key, *u.counts(), file=f)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Pilot includes development only")
    summarize(
        PILOT if args.pilot else ROOT,
        DATA / "pilot" if args.pilot else DATA,
        args.split,
    )
