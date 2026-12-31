"""Compare two consecutive generated blocks without teacher-supplied corrections."""

from __future__ import annotations

import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.opening.compare import trim
from ai.training.prose.opening.following.records import RULES, generated
from ai.training.prose.opening.following.run import VIEWS
from ai.training.prose.opening.ledger import DATA, PILOT, Text, numbers
from ai.training.prose.opening.reference.counts import Spread

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path
    from typing import TextIO

    from ai.training.prose.opening.following.records import Case
    from ai.training.prose.opening.ledger import Tokens

PAIRS = (
    ("edge", "fixed"),
    ("pool", "pool_fixed"),
    ("pool", "edge"),
    ("pool", "one"),
    ("again", "one"),
    ("placeholder", "one"),
    ("short", "one"),
    ("again", "pool"),
    ("placeholder", "pool"),
)


class Trial(NamedTuple):
    """Observed answer at the proposed displacement, even after an incorrect block."""

    case: Case
    page: int
    first: bool
    placed: bool
    correct: bool
    six: bool
    truth: Tokens
    clear: bool
    unknown: bool
    unseen: bool


class Reference:
    """Answer checks and growth into sequences absent from training."""

    def __init__(self, source: Path, out: Path, split: str) -> None:
        """Load a separate evaluation copy of the paragraphs and common ledgers."""
        prose = source / "prose"
        self.target = Text(prose / split)
        self.train = Text(source / "links" / "index")
        self.literal = numbers(prose / "literal" / f"{split}.one")
        self.primary = numbers(out / f"{split}.primary")
        self.indices = self.primary[::7]
        self.pages = numbers(prose / split / "pages")
        self.exposure = numbers(prose / "overlap" / f"{split}.rows")
        self.vocabulary = (out / "train.letters").stat().st_size

    def verify(self, t: Case) -> None:
        """Check restarted answers on every correctly generated prefix."""
        d = t.d
        number = d.number + d.g
        w = self.literal[number * 8]
        p = self.literal[number * 8 + 3]
        one = trim(tuple(self.train.text[p + 1 : p + 7])) if p else ()
        if d.literal != w or t.replies["one"] != one:
            raise ValueError(("Different literal decision", number))
        at = bisect_left(self.indices, number)
        active = at < len(self.indices) and self.indices[at] == number
        reply = trim(tuple(self.primary[at * 7 + 1 : at * 7 + 7])) if active else one
        if active != t.active or t.replies["again"] != reply:
            raise ValueError(("Different restarted opening", number))

    def trial(self, t: Case) -> Trial:
        """Require enough room for both blocks to count a real-six comparison."""
        d = t.d
        row = self.target.row(d.row)
        page = self.pages[d.row]
        point = d.cut + d.g
        first = not d.row or self.pages[d.row - 1] != page
        actual = tuple(row[d.cut : point])
        n = len(row) - point
        truth = trim((*row[point : point + 6], 0)) if n >= 0 else ()
        x = tuple(row[: d.width])
        if t.block[d.h : d.anchor()] != x:
            raise ValueError("Generated block lacks the chosen opening")
        correct = t.block == actual
        if correct:
            self.verify(t)
        absent = n >= 6 and self.literal[(d.number + d.g + 6) * 8] < d.g + 6
        return Trial(
            t,
            page,
            first,
            actual[d.h : d.anchor()] == x,
            correct,
            n >= 6,
            truth,
            clear=not any(self.exposure[2 * d.row : 2 * d.row + 2]),
            unknown=any(z >= self.vocabulary for z in x),
            unseen=absent,
        )

    def stopped(self, t: Case) -> bool:
        """Check whether the generated terminal block itself matched through End."""
        row = self.target.row(t.d.row)
        return t.block == (*row[t.d.cut :], 0)


class Outcome(NamedTuple):
    """Keep exact chain and displaced-only recovery separate."""

    first: bool
    six: bool
    through: bool
    suffix: bool


def observed(t: Trial, answer: Tokens) -> Outcome:
    """Count abstentions as misses even on an immediate End."""
    right = bool(answer) and answer == t.truth
    return Outcome(
        first=t.correct and bool(answer) and answer[:1] == t.truth[:1],
        six=t.correct and t.six and right,
        through=t.correct and right,
        suffix=t.six and right,
    )


@dataclass
class Hits:
    """Count outcomes for one writer on all nonterminal blocks of a panel."""

    given: int = 0
    first: int = 0
    six: int = 0
    through: int = 0
    suffix: int = 0

    def add(self, x: Outcome, reply: Tokens) -> None:
        """Keep missing replies in the denominator."""
        self.given += bool(reply)
        self.first += x.first
        self.six += x.six
        self.through += x.through
        self.suffix += x.suffix


@dataclass
class Pair:
    """Compare exact chains at matched prompts and keep pages together."""

    changed: int = 0
    wins: int = 0
    losses: int = 0
    pages: Spread = field(default_factory=Spread)

    def add(self, page: int, a: Outcome, b: Outcome, *, different: bool) -> None:
        """Use only prompts with six real positions after the first block."""
        self.changed += different
        self.wins += a.six and not b.six
        self.losses += b.six and not a.six
        self.pages.add(page, int(a.six) - int(b.six))


@dataclass
class Panel:
    """One common denominator for all writers including abstentions."""

    n: int = 0
    n6: int = 0
    pages: int = 0
    prev: int = -1
    placed: int = 0
    head: int = 0
    head6: int = 0
    hits: dict[str, Hits] = field(default_factory=lambda: defaultdict(Hits))
    pairs: dict[tuple[str, str], Pair] = field(
        default_factory=lambda: defaultdict(Pair)
    )

    def add(self, t: Trial, values: dict[str, Outcome]) -> None:
        """Include every case in the prefix, terminal and displacement checks."""
        self.n += 1
        self.n6 += t.six
        self.placed += t.placed
        self.head += t.correct
        self.head6 += t.six and t.correct
        self.pages += t.page != self.prev
        self.prev = t.page
        replies = t.case.replies
        for name, answer in replies.items():
            self.hits[name].add(values[name], answer)
        if t.six:
            for a, b in PAIRS:
                self.pairs[(a, b)].add(
                    t.page, values[a], values[b], different=replies[a] != replies[b]
                )

    def output(self, name: str, scores: TextIO, paired: TextIO) -> None:
        """Verify paired totals before publishing counts."""
        for k in RULES:
            hit = self.hits[k]
            print(
                name,
                k,
                self.n,
                self.n6,
                self.pages,
                self.placed,
                self.head,
                self.head6,
                hit.given,
                hit.first,
                hit.six,
                hit.through,
                hit.suffix,
                file=scores,
            )
        for a, b in PAIRS:
            p = self.pairs[(a, b)]
            if self.hits[a].six - self.hits[b].six != p.wins - p.losses:
                raise ValueError(("Broken pair", a, b))
            print(
                name,
                a,
                b,
                self.n6,
                self.head6,
                p.changed,
                p.wins,
                p.losses,
                p.pages.up,
                p.pages.down,
                file=paired,
            )


def groups(t: Trial) -> Iterator[str]:
    """Separate moved widths, serious changes of spelling and duplicated text."""
    d = t.case.d
    yield "all"
    yield "first" if t.first else "later"
    yield "tie" if d.tie else "untied"
    yield "single" if d.support == 1 else "several"
    yield "identical" if d.same else "different"
    yield "overlap" if d.anchor() < 6 else "no_overlap"
    if d.anchor() > 6:
        yield "partial"
    if d.width != d.y:
        yield "changed_width"
        yield "longer" if d.width > d.y else "shorter"
        if d.both_full:
            yield "changed_width_full"
        if t.clear:
            yield "changed_width_clear"
    elif not d.same:
        yield "new_spelling_same_width"
    if t.clear:
        yield "clear"
    if t.unknown:
        yield "unknown"
    if t.unseen:
        yield "unseen"
    if t.case.active:
        yield "restart_switch"


@dataclass
class Report:
    """Choose the first event per page before checking for a generated End."""

    stats: Counter[str] = field(default_factory=Counter)
    panels: dict[str, Panel] = field(default_factory=lambda: defaultdict(Panel))
    previous: int = -1

    def add(self, r: Reference, c: Case) -> None:
        """Count stopped cases before allocating the continuation questions."""
        self.stats["events"] += 1
        page = r.pages[c.d.row]
        first = page != self.previous
        self.previous = page
        self.stats["pages"] += first
        if c.d.terminal:
            self.stats["terminal"] += 1
            self.stats["terminal_correct"] += r.stopped(c)
            return
        t = r.trial(c)
        self.stats["restarted"] += 1
        self.stats["verified"] += t.correct
        values = {name: observed(t, answer) for name, answer in c.replies.items()}
        for group in groups(t):
            self.panels[group].add(t, values)
        if first:
            self.panels["first_page"].add(t, values)

    def publish(self, folder: Path, view: str) -> None:
        """Keep the coupled edge view outside the primary extension counts."""
        with (folder / f"{view}.check").open("w", encoding="ascii") as out:
            for name, n in sorted(self.stats.items()):
                print(name, n, file=out)
        with (
            (folder / f"{view}.scores").open("w", encoding="ascii") as scores,
            (folder / f"{view}.pairs").open("w", encoding="ascii") as paired,
        ):
            print(
                "panel rule n n6 pages placed head head6 given first six through suffix6",
                file=scores,
            )
            print("panel rule basis n6 head6 changed wins losses up down", file=paired)
            for name, counts in sorted(self.panels.items()):
                counts.output(name, scores, paired)


def report(source: Path, out: Path, split: str) -> None:
    """Compare the shared events without pooling them across views."""
    reference = Reference(source, out, split)
    folder = out / "following" / split
    a, b = VIEWS
    first = Report()
    second = Report()
    for x, y in zip(generated(folder, a), generated(folder, b), strict=True):
        if (
            x.d.number != y.d.number
            or x.block != y.block[: x.d.g]
            or (x.d.g >= 6 and x != y)
        ):
            raise ValueError("Inconsistent views of the generated prefix")
        first.add(reference, x)
        second.add(reference, y)
    first.publish(folder, a)
    second.publish(folder, b)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Only development openings are in the pilot")
    report(
        PILOT if args.pilot else ROOT,
        DATA / "pilot" if args.pilot else DATA,
        args.split,
    )
