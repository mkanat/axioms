"""Locate the loss of literal support on the observed route to each answer."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass, field
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.opening.interior.live.rollout.batch import Writer
from ai.training.prose.opening.interior.live.rollout.report import Comparison
from ai.training.prose.opening.interior.live.rollout.step import COMPARE
from ai.training.prose.opening.interior.live.rollout.width.run import (
    CASES,
    FOLDER,
    HERE,
    read,
)
from ai.training.prose.opening.interior.run import directories
from ai.training.prose.opening.ledger import Text, numbers

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.opening.interior.live.rollout.width.run import (
        Branch,
        TrialRow,
    )
    from ai.training.prose.opening.ledger import Tokens


class History(NamedTuple):
    """The author's continuation and all literal widths through six or earlier End."""

    page: int
    clear: bool
    n: int
    answer: Tokens
    widths: Tokens

    def status(self, j: int) -> str:
        """Distinguish a full match, a shorter context, the reply alone and an absent reply."""
        w = self.widths[j]
        if w == self.widths[0] + j:
            return "kept"
        if w > j:
            return "shorter"
        if w == j:
            return "alone"
        return "unseen"

    def first(self, *, novel: bool) -> int:
        """Return zero for complete retention and j for the first loss."""
        keep = 0 if novel else self.widths[0]
        return next((j for j, w in enumerate(self.widths) if w < keep + j), 0)

    def verify(self, q: TrialRow, seen: int) -> None:
        """Check all width transitions and the independent exposure index."""
        w = self.widths
        if not q.w or w[0] != q.w or len(w) != min(6, self.n) + 1:
            raise ValueError("Wrong starting width")
        if any(b > a + 1 for a, b in pairwise(w)):
            raise ValueError("Width advanced too far")
        if (self.n < 6) != (seen == 2**32 - 1) or (
            self.n >= 6 and bool(seen) != (w[6] >= 6)
        ):
            raise ValueError("Exposure and width disagree")


class Evidence:
    """Read held-out widths only when attributing successes and misses."""

    def __init__(self, split: str) -> None:
        """Map the reference, exposure index and existing name and position votes."""
        root, _, _ = directories("full")
        folder = root / "prose"
        self.writer = Writer(split)
        self.widths = self.writer.one[::8]
        self.data = Text(folder / split)
        self.pages = numbers(folder / split / "pages")
        self.overlap = numbers(folder / "overlap" / f"{split}.rows")
        self.seen = numbers(folder / "overlap" / f"{split}.six")

    def history(self, q: TrialRow) -> History:
        """Stay within the original paragraph, including at the last real position."""
        start = self.data.starts[q.row] + q.cut
        n = self.data.starts[q.row + 1] - start - 1
        if q.number != start - q.row - 3 or n < 0:
            raise ValueError("Wrong request number")
        w = tuple(self.widths[q.number : q.number + min(n, 6) + 1])
        answer = tuple(self.data.text[start : start + min(6, n + 1)])
        clear = not any(self.overlap[2 * q.row : 2 * q.row + 2])
        h = History(self.pages[q.row], clear, n, answer, w)
        h.verify(q, self.seen[q.number])
        return h


@dataclass
class Position:
    """Keep exact answers and exposure counts on identical openings."""

    n: int = 0
    old: int = 0
    six: int = 0
    six_exact: int = 0
    end: int = 0
    reaches: int = 0
    reaches_real: int = 0
    loss: int = 0
    new: int = 0

    def add(self, h: History, x: Branch) -> None:
        """Use all partial agreements regardless of the first error."""
        self.n += 1
        self.old += x.words[: x.k + 1] == h.answer[: x.k + 1]
        self.six += h.n >= 6
        self.six_exact += h.n >= 6 and x.words == h.answer
        self.end += x.words[x.k] == 0
        if x.words[: x.k] == h.answer[: x.k]:
            self.reaches += 1
            self.reaches_real += h.n > x.k
            if h.n > x.k:
                self.loss += h.status(x.k + 1) != "kept"
                self.new += h.status(x.k + 1) == "unseen"

    def totals(self) -> Tokens:
        """Display visible categories alongside conditional author widths."""
        return (
            self.n,
            self.end,
            self.old,
            self.six,
            self.six_exact,
            self.reaches,
            self.reaches_real,
            self.loss,
            self.new,
        )


@dataclass
class Crossing:
    """Count paired successes and compare with the old G offer where k positions matched."""

    n: int = 0
    hits: dict[str, int] = field(default_factory=lambda: defaultdict(int))
    paired: dict[str, Comparison] = field(
        default_factory=lambda: defaultdict(Comparison)
    )

    def add(self, h: History, x: Branch, choices: dict[str, int]) -> None:
        """Count every choice at the same newly reached cut."""
        self.n += 1
        expected = h.answer[x.k]
        base = x.words[x.k] == expected
        for name, word in choices.items():
            yes = word == expected
            self.hits[name] += yes
            self.paired[name].add(h.page, outcome=yes, base=base)

    def show(self, key: str) -> None:
        """Show hits, gains and losses at this one position."""
        print("cross", key, self.n)
        for name, n in self.hits.items():
            print(name, n, *self.paired[name].counts())


@dataclass
class Six:
    """Compare the two distinct release times to the same k."""

    n: int = 0
    hits: int = 0
    novel: int = 0
    novel_hits: int = 0
    lost: int = 0
    lost_hits: int = 0

    def add(self, h: History, x: Branch) -> None:
        """Count only original G offers that exactly match the whole answer."""
        ok = h.answer == x.words
        lost = h.status(6) != "kept"
        novel = h.status(6) == "unseen"
        self.n += 1
        self.hits += ok
        self.lost += lost
        self.lost_hits += ok and lost
        self.novel += novel
        self.novel_hits += ok and novel
        if ok and x.k == 6 and lost:
            raise ValueError("Whole shared agreement cannot leave W")

    def totals(self) -> Tokens:
        """Return the two exposure partitions and the exact matches in each."""
        return self.n, self.hits, self.lost, self.lost_hits, self.novel, self.novel_hits


def relative(j: int, k: int) -> str:
    """Locate the first change with respect to the jointly supported prefix."""
    if not j:
        return "never"
    if j <= k:
        return "within"
    return "at" if j == k + 1 else "later"


def categories(h: History, q: TrialRow, x: Branch, *, first: bool) -> Iterator[str]:
    """Use the visible agreements and the previous evaluation screens."""
    yield "all"
    yield CASES[x.evidence]
    yield "return_here" if x.returning(q.width) else "other_word"
    if first:
        yield "first"
    if h.clear:
        yield "clear"


def answers(writer: Writer, h: History, q: TrialRow, x: Branch) -> dict[str, int]:
    """Reopen the writer only after all k committed positions match."""
    k = x.k
    if x.words[:k] != h.answer[:k] or h.status(k) != "kept":
        raise ValueError("Cannot advance to this request")
    fresh = writer.read(q.number + k)
    if fresh.width != q.w + k:
        raise ValueError("Incorrect reached width")
    words = {
        name: fresh.options[name].words[0]
        for name in (*COMPARE, "one", "one_col", "opening_col")
    }
    words.update(old_g=x.words[k], old_d=x.outside)
    if h.n > k:
        held = h.status(k + 1) == "kept"
        actual = h.answer[k]
        if x.words[k] == actual and x.evidence != 3 and held != (x.evidence in {0, 1}):
            raise ValueError("Incorrect literal support classification")
        required = ["old_d", "one", "one_col"]
        required.extend(r for r in COMPARE if fresh.options[r].k)
        if not held and any(words[rule] == actual for rule in required):
            raise ValueError("A guaranteed witness was missing")
    return words


@dataclass
class Tables:
    """Track all cuts, reached disagreements and six-position exposure separately."""

    positions: dict[str, Position] = field(
        default_factory=lambda: defaultdict(Position)
    )
    crossings: dict[str, Crossing] = field(
        default_factory=lambda: defaultdict(Crossing)
    )
    full: dict[str, Six] = field(default_factory=lambda: defaultdict(Six))
    matrix: dict[tuple[int, int, int], Six] = field(
        default_factory=lambda: defaultdict(Six)
    )
    last: int = -1

    def account(self, writer: Writer, h: History, q: TrialRow, x: Branch) -> None:
        """Assign observed regimes only after all first decision records are frozen."""
        partial = 0 < x.k < 6
        if h.n >= 6:
            j = h.first(novel=False)
            t = h.first(novel=True)
            self.matrix[(x.k, j, t)].add(h, x)
            self.full["all"].add(h, x)
            if partial:
                self.full["partial"].add(h, x)
                self.full["lost_" + relative(j, x.k)].add(h, x)
                self.full["novel_" + relative(t, x.k)].add(h, x)
            else:
                self.full["none" if x.k == 0 else "complete"].add(h, x)
        if not partial:
            return
        names = list(categories(h, q, x, first=self.last != h.page))
        self.last = h.page
        reached = x.words[: x.k] == h.answer[: x.k]
        for name in names:
            self.positions[name].add(h, x)
        if reached:
            choices = answers(writer, h, q, x)
            self.crossings["all"].add(h, x, choices)
            if h.n > x.k:
                self.crossings["real"].add(h, x, choices)
                self.crossings["state_" + h.status(x.k + 1)].add(h, x, choices)
                for name in names[1:]:
                    self.crossings["real_" + name].add(h, x, choices)
            else:
                self.crossings["end"].add(h, x, choices)

    def verify(self, method: str, report: str) -> None:
        """Require the previous partial and all-cut results exactly."""
        body = report.split("panel all ", 1)[1].split("panel ", 1)[0]
        n6 = int(body.splitlines()[0].split()[3])
        values = next(
            r for r in body.splitlines() if r.startswith(method + "_6 ")
        ).split()
        if (self.full["all"].n, self.full["all"].hits) != (n6, int(values[4])):
            raise ValueError("Original exact results changed")
        prior = (
            report.split(f"local {method}_cross ", 1)[1]
            .split("local ", 1)[0]
            .splitlines()
        )
        n, real = map(int, prior[0].split()[:2])
        if (n, real) != (self.crossings["all"].n, self.crossings["real"].n):
            raise ValueError("Reached counts changed")
        for line in prior[1:]:
            name, a, b, *_ = line.split()
            for group, want in (("all", a), ("real", b)):
                hits = self.crossings[group].hits
                if name in hits and hits[name] != int(want):
                    raise ValueError((method, name, "Different first position success"))

    def show(self, method: str) -> None:
        """Report exact and conditional measurements with their denominators."""
        print("method", method)
        print(
            "visible category n proposed_end correct_through_boundary n6 correct6 reached real lost unseen"
        )
        for name, g in self.positions.items():
            print("visible", name, *g.totals())
        print("six group n exact lost lost_exact unseen unseen_exact")
        for name, row in sorted(self.full.items()):
            print("six", name, *row.totals())
        print(
            "timing k first_loss first_unseen n exact lost lost_exact unseen unseen_exact"
        )
        for (k, j, t), row in sorted(self.matrix.items()):
            print("timing", k, j, t, *row.totals())
        print("cross group reached")
        print("rule exact gains losses up down")
        for name, base in sorted(self.crossings.items()):
            base.show(name)


def run(split: str) -> None:
    """Audit the earlier comparisons without using reference widths in any choice."""
    source = Evidence(split)
    tables = {m: Tables() for m in COMPARE}
    for q in read(FOLDER / f"{split}.table"):
        h = source.history(q)
        for method, x in zip(COMPARE, (q.pair, q.prefix), strict=True):
            tables[method].account(source.writer, h, q, x)
    old = (HERE.parent / f"{split}-report.txt").read_text(encoding="ascii")
    for method, table in tables.items():
        table.verify(method, old)
        table.show(method)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
