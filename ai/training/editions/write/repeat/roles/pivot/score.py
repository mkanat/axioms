"""Separate changes that were required from changes the authors intended to avoid."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.write.repeat.controlled import Trial
from ai.training.editions.write.repeat.roles.pivot.inputs import (
    AUTHORS,
    DATA,
    all_blocks,
    verify,
)
from ai.training.editions.write.repeat.roles.pivot.origins import MARKED
from ai.training.editions.write.repeat.roles.pivot.read import valid
from ai.training.editions.write.repeat.roles.pivot.run import ARMS, SPLITS, answered
from ai.training.editions.write.repeat.roles.twins.score import (
    Pair,
    Together,
    first,
)
from ai.training.editions.write.run import WIDE

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.write.repeat.roles.pivot.inputs import Block


class Unit(NamedTuple):
    """One listener and several listeners in the two different contexts plus a check."""

    s: Pair
    o: Pair
    extra: Pair
    found: bool

    def quartet(self) -> tuple[Trial, ...]:
        """Keep only the original four requests."""
        return (*self.s.by_number(), *self.o.by_number())

    def check(self, b: Block) -> None:
        """Require a sole earlier difference for both listener choices."""
        s, o, c = self.s, self.o, self.extra
        if s.near() != o.near() or s.near() != c.near():
            raise ValueError("Distinct immediate neighbors")
        i = b.pivot()
        for a, y, z in zip(s.by_number(), o.by_number(), c.by_number(), strict=True):
            x, u, v = (t.t.q.x for t in (a, y, z))
            if (x[i], u[i], v[i]) != (b.one, b.two, b.check):
                raise ValueError("Incorrect pivot")
            if len({w[:i] + w[i + 1 :] for w in (x, u, v)}) != 1:
                raise ValueError("More than one change")
            if s.start == "near" and a.t.q.j - i > WIDE:
                for k in ("joined", "inside"):
                    if len({first(t, ARMS.index(k)) for t in (a, y, z)}) != 1:
                        raise ValueError(
                            "A restricted decision used the distant change"
                        )
            if s.start == "early" and len({t.t.q.prefix for t in (a, y, z)}) != 1:
                raise ValueError("Early opening exposed the change")


def units() -> Iterator[tuple[Block, str, Unit, Unit]]:
    """Check the short and long cases together before scoring."""
    responses = iter(answered("change"))
    for b in all_blocks():
        values = list(b.prompts())
        cases = [[next(responses) for _ in range(4)] for p in values]
        for k, start in enumerate(("early", "near")):
            rows = []
            found = []
            for p, trials in zip(values, cases, strict=True):
                a, c = (Trial.read(*trials[j][:2]) for j in (k, k + 2))
                if (
                    a.t.q.x != p.source
                    or a.t.kind != start
                    or a.t.q.prefix[1:] != c.t.q.prefix[1:]
                ):
                    raise ValueError("Mismatched source, start or opening")
                if a.t.y != p.singular or c.t.y != p.plural:
                    raise ValueError("Incorrect reference order")
                rows.append(Pair(b.key[:-2], b.key, start, p.label, a, c))
                marks = [trials[j][2].split() for j in (k, k + 2)]
                found.append(
                    all(len(v) == 5 and int(v[2]) == a.t.q.j - b.pivot() for v in marks)
                )
            short = Unit(rows[0], rows[1], rows[2], all(found[:2]))
            long = Unit(rows[3], rows[4], rows[5], all(found[3:5]))
            for group in (short, long):
                group.check(b)
            yield b, start, short, long
    if next(responses, None) is not None:
        raise ValueError("Extra ledger records")


class Outcome(NamedTuple):
    """Joint answers, keeping the fixed-role control separate."""

    main: Together
    check_reached: bool
    check_changed: bool
    check_correct: bool
    six_correct: bool

    @classmethod
    def measure(cls, u: Unit, k: int) -> Outcome:
        """Require both numbers when testing the role which should stay fixed."""
        s, o, c, _ = u
        m = Together()
        m.add(s, o, k)
        other = s if c.role == s.role else o
        control = c.by_number()
        earlier = other.by_number()
        reached = all(t.state.reached for t in (*control, *earlier))
        changed = reached and any(
            first(a, k) != first(z, k) for a, z in zip(control, earlier, strict=True)
        )
        correct = all(t.hit(k).word for t in (*control, *earlier))
        return cls(m, reached, changed, correct, bool(m.word and correct))


@dataclass
class Count:
    """Count contrasts with one role change and one control preserving the role."""

    n: int = 0
    reached: int = 0
    found: int = 0
    differ: int = 0
    word: int = 0
    reverse: int = 0
    two: int = 0
    six: int = 0
    whole: int = 0
    checked: int = 0
    changed: int = 0
    unchanged_correct: int = 0
    all_six: int = 0

    def add(self, result: Outcome, *, found: bool) -> None:
        """Track errors after the supplied opening separately from pronoun decisions."""
        m = result.main
        self.n += 1
        self.reached += m.reached
        self.found += found
        self.differ += m.differ
        self.word += m.word
        self.reverse += m.reverse
        self.two += m.two
        self.six += m.six
        self.whole += m.whole
        self.checked += result.check_reached
        self.changed += result.check_changed
        self.unchanged_correct += result.check_correct
        self.all_six += result.six_correct


@dataclass
class Both:
    """Require the correct answers at both lengths."""

    n: int = 0
    word: int = 0
    reverse: int = 0
    short_win: int = 0
    long_win: int = 0
    two: int = 0
    six: int = 0
    whole: int = 0
    all_twelve: int = 0

    def add(self, s: Outcome, long: Outcome) -> None:
        """Separate contrasts gained and lost by the four-word insertion."""
        a, b = s.main, long.main
        self.n += 1
        self.word += a.word and b.word
        self.reverse += a.reverse and b.reverse
        self.short_win += a.word and not b.word
        self.long_win += b.word and not a.word
        self.two += a.two and b.two
        self.six += a.six and b.six
        self.whole += a.whole and b.whole
        self.all_twelve += s.six_correct and long.six_correct


def panels(b: Block, ok: set[str]) -> Iterator[str]:
    """Use the same validity condition at both lengths."""
    yield "all"
    yield "the" if b.x[b.pivot() + 1] == "the" else "other"
    yield "d" + str(b.offset())
    yield b.x[b.x.index("you", 1) - 1]
    if {b.key + w + v for w in "sl" for v in "ab"} <= ok:
        yield "confirmed"
    if {p.key for p in b.prompts()} <= ok:
        yield "confirmed_check"


def change() -> None:
    """Score every authored instruction and use paired membership for length checks."""
    for author in AUTHORS:
        verify(author)
    ok = valid()
    counts: dict[tuple[str, ...], Count] = defaultdict(Count)
    both: dict[tuple[str, ...], Both] = defaultdict(Both)
    for b, start, s, long in units():
        author = b.key[:-2]
        for k, arm in enumerate(ARMS):
            a, c = Outcome.measure(s, k), Outcome.measure(long, k)
            for panel in panels(b, ok):
                counts[(author, start, "short", panel, arm)].add(a, found=s.found)
                counts[(author, start, "long", panel, arm)].add(c, found=long.found)
                both[(author, start, panel, arm)].add(a, c)
            for name, u, result in (("short", s, a), ("long", long, c)):
                if all(t.state.noisy for t in u.quartet()):
                    counts[(author, start, name, "noisy", arm)].add(
                        result, found=u.found
                    )
    with (DATA / "change.tsv").open("w", encoding="utf-8") as f:
        print(
            "author",
            "start",
            "size",
            "panel",
            "method",
            *vars(Count()),
            sep="\t",
            file=f,
        )
        for keys, value in counts.items():
            print(*keys, *vars(value).values(), sep="\t", file=f)
    with (DATA / "length.tsv").open("w", encoding="utf-8") as f:
        print("author", "start", "panel", "method", *vars(Both()), sep="\t", file=f)
        for keys, v in both.items():
            print(*keys, *vars(v).values(), sep="\t", file=f)


def pilot() -> None:
    """Recover the previous matched experiment and extend it to the new methods."""
    ledger = list(answered("pilot"))
    counts: dict[tuple[str, str], Together] = defaultdict(Together)
    for i in range(0, len(ledger), 8):
        for j, start in enumerate(("early", "near")):
            a, b, c, d = (Trial.read(*ledger[k][:2]) for k in range(i + j, i + 8, 2))
            s = Pair("", "", start, "subject", a, b)
            o = Pair("", "", start, "object", c, d)
            for k, arm in enumerate(ARMS):
                if arm not in MARKED:
                    counts[(start, arm)].add(s, o, k)
    with (DATA / "pilot.tsv").open("w", encoding="utf-8") as f:
        print("start", "method", *vars(Together()), sep="\t", file=f)
        for labels, z in counts.items():
            print(*labels, *vars(z).values(), sep="\t", file=f)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    if parser.parse_args().split == "pilot":
        pilot()
    else:
        change()
