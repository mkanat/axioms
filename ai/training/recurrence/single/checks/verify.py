"""Recount the primary comparison at every cut, independently of the C++ scorer."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.recurrence.single.checks.evidence import Materials

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.single.checks.evidence import Aligned, Turn
    from ai.training.recurrence.single.checks.literal import Words

PRIMARY = "longer_return"
HERE = Path(__file__).parent


@dataclass(slots=True)
class Pair:
    """Count exact prefixes directly, with End kept distinct from abstention."""

    pages: int = 0
    previous: int = -1
    n: int = 0
    two: int = 0
    three: int = 0
    six: int = 0
    a: list[int] = field(default_factory=lambda: [0] * 5)
    b: list[int] = field(default_factory=lambda: [0] * 5)
    d1: int = 0
    w1: int = 0
    l1: int = 0
    d6: int = 0
    w6: int = 0
    l6: int = 0
    balance: Counter[int] = field(default_factory=Counter)

    def add(self, t: Turn, result: Words) -> None:
        """Pair every result with One, including agreements that hide a switch."""
        k = t.page.number
        if k != self.previous:
            self.pages += 1
            self.previous = k
        gold = t.truth
        n = len(gold) - int(gold[-1] == 0)
        self.n += 1
        self.two += n >= 2
        self.three += n >= 3
        self.six += n == 6
        base = t.one
        for p, tab in ((base, self.a), (result, self.b)):
            tab[0] += p[:1] == gold[:1]
            tab[1] += n >= 2 and p[:2] == gold[:2]
            tab[2] += n >= 3 and p[:3] == gold[:3]
            tab[3] += n == 6 and p == gold
            tab[4] += p == gold
        if base[:1] != result[:1]:
            self.d1 += 1
            self.w1 += result[:1] == gold[:1]
            self.l1 += base[:1] == gold[:1]
        if n == 6 and base != result:
            self.d6 += 1
            self.w6 += result == gold
            self.l6 += base == gold
            self.balance[k] += int(result == gold) - int(base == gold)

    def totals(self) -> tuple[int, ...]:
        """Use the original report's ordering and count ties in neither direction."""
        return (
            self.pages,
            self.pages,
            self.n,
            self.two,
            self.three,
            self.six,
            *self.a,
            *self.b,
            self.d1,
            self.w1,
            self.l1,
            self.d6,
            self.w6,
            self.l6,
            sum(n > 0 for n in self.balance.values()),
            sum(n < 0 for n in self.balance.values()),
        )


def switch(t: Turn, d: Aligned) -> bool:
    """Take aligned replies for extra matching positions or a proposed return."""
    return d.length > t.width or d.site.delay != 6


def offered(t: Turn, d: Aligned) -> Iterator[tuple[str, Words]]:
    """Verify the side comparisons as well as all primary proposals."""
    move = d.site.changed
    yield "exact", move
    yield "literal", d.literal.plain
    yield "after", d.literal.changed
    if d.length >= t.width:
        yield "match", move
    if d.length > t.width:
        yield "longer", move
    if d.moving():
        yield "return", move
        if d.votes >= 2:
            yield "shared", move
    if switch(t, d):
        yield PRIMARY, move
        yield "chosen_literal", d.literal.plain
        yield "chosen_after", d.literal.changed


@dataclass
class Verification:
    """Count every broad primary panel and the offered subset of each control."""

    table: dict[tuple[str, str], Pair] = field(
        default_factory=lambda: defaultdict(Pair)
    )

    def include(self, t: Turn, words: list[str]) -> None:
        """Make the proposal before checking the screen or the hidden answer."""
        result = t.one
        if t.aligned:
            for name, z in offered(t, t.aligned):
                if name == PRIMARY:
                    result = z
                pair = self.table[(name, "issued")]
                if pair.previous != t.page.number:
                    self.table[(name, "first_page")].add(t, z)
                pair.add(t, z)
                if t.page.clear:
                    self.table[(name, "issued_clear")].add(t, z)
        self.table[(PRIMARY, "all")].add(t, result)
        if not t.prior:
            self.table[(PRIMARY, "no_prior_32")].add(t, result)
        if t.page.clear:
            self.table[(PRIMARY, "clear")].add(t, result)
        if words[t.truth[0]].isalpha():
            self.table[(PRIMARY, "word")].add(t, result)
        if t.new:
            self.table[(PRIMARY, "new")].add(t, result)
            if t.page.clear:
                self.table[(PRIMARY, "clear_new")].add(t, result)

    def verify(self, split: str) -> None:
        """Require every recomputed report cell to agree."""
        path = HERE.parent / f"{split}.txt"
        lines = path.read_text(encoding="ascii").splitlines()
        expected = {}
        for line in lines[1:]:
            base, name, label, *values = line.split()
            if base == "one":
                expected[(name, label)] = tuple(map(int, values))
        fields = lines[0].split()[3:]
        for key, pair in self.table.items():
            for label, a, b in zip(fields, pair.totals(), expected[key], strict=True):
                if a != b:
                    raise ValueError((key, label, a, b))
        print("split panels counts")
        print(split, len(self.table), len(fields) * len(self.table))


def run(split: str) -> None:
    """Read all original leads from the first visible Mass through End."""
    sources = Materials(split)
    v = Verification()
    for t in sources.turns():
        v.include(t, sources.words)
    v.verify(split)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
