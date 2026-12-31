"""Enumerate the other word orders for the previously sampled primary changes."""

from __future__ import annotations

import argparse
import subprocess
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass, field
from itertools import groupby, permutations
from math import comb, factorial, fsum, prod
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.joint.check.collect import (
    PRIMARY,
    SAMPLE,
    Corpus,
    draw,
    words,
)
from ai.training.prose.joint.check.mirror import ROW, triggered
from ai.training.prose.joint.check.replay import (
    HERE,
    ROW_BYTES,
    WIDTH,
    Record,
    ballots,
    offers,
)
from ai.training.prose.joint.check.sample import Inventory

if TYPE_CHECKING:
    from collections.abc import Iterator

QUERY = Struct("<12I")
RESPONSE = Struct("<9I")
ORIGINAL = 1
REFLECTED = 2
STRICT = 4


class Query(NamedTuple):
    """All visible Masses needed to rearrange one previously sampled opening."""

    n: int
    width: int
    distance: int
    prefix: tuple[int, ...]
    primary: int
    ordinary: Record
    reflected: Record

    def packed(self) -> bytes:
        """Encode the request without the ballots, primary choice or any later word."""
        size = len(self.prefix)
        return QUERY.pack(
            self.n,
            self.width,
            self.distance,
            size,
            *reversed(self.prefix),
            *(0,) * (WIDTH - size),
        )

    def free(self) -> tuple[int, ...]:
        """Extract words beyond the nearest position, preserving the earlier origin."""
        return tuple(
            x
            for j, x in enumerate(reversed(self.prefix), 1)
            if j not in {1, self.distance}
        )

    def possible(self) -> int:
        """Repeated visible words produce fewer distinct rearrangements."""
        multiplicities = Counter(self.free())
        return factorial(len(self.free())) // prod(
            factorial(n) for n in multiplicities.values()
        )

    def preserving(self, inventory: Inventory) -> int:
        """Count arrangements preserving W+1 and keeping every frequency tie behind X."""
        distance = self.distance
        freq = inventory.frequencies
        if inventory.choose(self.prefix, self.width) != distance:
            raise ValueError("Different origin")
        count = freq[self.prefix[-distance]]
        between = distance - self.width - 2
        free = self.free()[self.width :]
        n = len(free)
        repeated = prod(factorial(k) for k in Counter(free).values())
        ties = sum(x < len(freq) and freq[x] == count for x in free)
        return factorial(n) * comb(n - ties, between) // (repeated * comb(n, between))


class Choice(NamedTuple):
    """The result of one rearrangement, including the winning training site."""

    n: int
    flags: int
    y: int
    ballot: Record

    def reply(self, q: Query, old: int) -> int:
        """Retain the original literal fallback wherever evidence would fail."""
        return self.y if triggered(self.ballot.rank, q.width) else old

    def hold(self, q: Query) -> bool:
        """Check whether using this order in place of reflection would keep One."""
        return (
            not self.flags & ORIGINAL
            and triggered(self.ballot.rank, q.width)
            and self.ballot.rank >= q.ordinary.rank
        )


def sample(source: Corpus) -> Iterator[Query]:
    """Use exactly the prior sample, chosen for changing One on the original order."""
    rows = words(source.ledger / f"{source.split}.rows")
    changes = list(
        PRIMARY.iter_unpack((source.ledger / f"{source.split}.primary").read_bytes())
    )
    index: dict[int, int] = dict(
        SAMPLE.iter_unpack((source.work / "sample").read_bytes())
    )
    for i in draw(len(changes), 4096, "changes"):
        n, y = map(int, changes[i][:2])
        row = ROW.unpack_from(rows, ROW_BYTES * (index[n] - 1))
        width = source.one[8 * n]
        if not index[n] or n != row[0] or not triggered(row[5], width):
            raise ValueError("No sampled primary change")
        yield Query(
            n, width, row[1], source.prefix(n), y, Record(*row[2:8]), Record(*row[8:])
        )


def issue(source: Corpus) -> None:
    """Produce orderings and replies without consulting the author's answer."""
    with (source.work / "changed_sample").open("wb") as f:
        for q in sample(source):
            f.write(q.packed())
    binary = source.work / "permute"
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Werror",
            HERE / "orders.cpp",
            "-o",
            binary,
        ],
        check=True,
    )
    subprocess.run([binary, source.work], check=True)


def recalculate(q: Query, inventory: Inventory) -> Iterator[Choice]:
    """Independently check all orders at a few sample cuts with the Python replay."""
    d, free = q.distance, q.free()
    sites = inventory.sites(q.prefix[-d])
    for arrangement in sorted(set(permutations(free))):
        prefix = list(q.prefix)
        positions = (j for j in range(2, len(prefix) + 1) if j != d)
        for j, x in zip(positions, arrangement, strict=True):
            prefix[-j] = x
        new = tuple(prefix)
        same = (
            new[-q.width - 1 :] == q.prefix[-q.width - 1 :]
            and inventory.choose(new, q.width) == d
        )
        flags = (
            (free == arrangement)
            + REFLECTED * (free[::-1] == arrangement)
            + STRICT * same
        )
        entries = list(offers(tuple(map(str, new)), d, sites))
        winner = ballots(entries)[8]
        answers = {row.address: row.mass for row in entries}
        y = int(answers[winner.address] or 0) if winner.address else 0
        yield Choice(q.n, flags, y, winner)


def choices(source: Corpus) -> Iterator[Choice]:
    """Read the decisions in order of sample, then free positions nearest first."""
    for n, flags, y, *record in RESPONSE.iter_unpack(words(source.work / "orders")):
        yield Choice(n, flags, y, Record(*record))


def inspect(q: Query, orders: list[Choice], inventory: Inventory) -> Choice:
    """Validate ordinary and reverse decisions at every sampled cut."""
    if len(orders) != q.possible():
        raise ValueError(f"Missing orders at cut {q.n}")
    if q.preserving(inventory) != sum(bool(c.flags & STRICT) for c in orders):
        raise ValueError(f"Missing origin-preserving orders at cut {q.n}")
    (ordinary,) = [c for c in orders if c.flags & ORIGINAL]
    (reverse,) = [c for c in orders if c.flags & REFLECTED]
    if (
        ordinary.y != q.primary
        or ordinary.ballot != q.ordinary
        or not ordinary.flags & STRICT
        or reverse.ballot != q.reflected
    ):
        raise ValueError(f"Mismatch at cut {q.n}")
    return reverse


class Effect(NamedTuple):
    """Count actions for each opening before weighting alternatives equally."""

    orders: int
    passed: int
    retained: int
    withheld: int
    correct: int
    hold_correct: int


def compare(q: Query, alternatives: list[Choice], old: int, actual: int) -> Effect:
    """Measure whole-order changes and the decision to defer to the literal choice."""
    if old == q.primary:
        raise ValueError("The primary choice must differ from the literal choice")
    passed = retained = withheld = correct = hold_correct = 0
    for order in alternatives:
        if order.flags & ORIGINAL:
            raise ValueError("Ordinary order leaked into the alternatives")
        reply = order.reply(q, old)
        hold = order.hold(q)
        passed += triggered(order.ballot.rank, q.width)
        retained += reply == q.primary
        withheld += hold
        correct += reply == actual
        hold_correct += (old if hold else q.primary) == actual
    return Effect(len(alternatives), passed, retained, withheld, correct, hold_correct)


@dataclass
class Totals:
    """Count one unit per opening, sharing its weight among its alternatives."""

    pages: set[int] = field(default_factory=set)
    effects: list[Effect] = field(default_factory=list)
    literal: int = 0
    ordinary: int = 0
    reflected: int = 0
    held: int = 0
    held_correct: int = 0

    def add(
        self,
        page: int,
        effect: Effect,
        q: Query,
        reverse: Choice,
        answers: tuple[int, int],
    ) -> None:
        """Use the true reflection on the same cuts, even when it is outside the subset."""
        old, actual = answers
        self.effects.append(effect)
        self.pages.add(page)
        self.literal += old == actual
        self.ordinary += q.primary == actual
        self.reflected += reverse.reply(q, old) == actual
        self.held += reverse.hold(q)
        self.held_correct += (old if reverse.hold(q) else q.primary) == actual

    def expectation(self) -> tuple[float, ...]:
        """Give the expected counts for one uniform alternative per eligible cut."""
        return tuple(
            fsum(e[k] / e.orders for e in self.effects)
            for k in range(1, len(Effect._fields))
        )

    def report(self, name: str) -> None:
        """Print the actual totals and the equally weighted expectation separately."""
        print(
            name,
            len(self.effects),
            len(self.pages),
            sum(e.orders for e in self.effects),
            sum(e.passed > 0 for e in self.effects),
            sum(e.retained > 0 for e in self.effects),
            sum(e.retained == e.orders for e in self.effects),
            sum(e.withheld > 0 for e in self.effects),
            self.literal,
            self.ordinary,
            self.reflected,
            self.held,
            self.held_correct,
            *(f"{value:.3f}" for value in self.expectation()),
        )


def report(source: Corpus) -> None:
    """Check and score a completed set of replies against the original continuation."""
    pages = words(source.prose / source.split / "pages")
    previous = words(source.work / "original")
    queries = list(sample(source))
    checks = draw(len(queries), 4, "orders")
    inventory = Inventory(source)
    cases = groupby(choices(source), key=lambda row: row.n)
    totals = {key: Totals() for key in ("all", "first_all", "strict", "first_strict")}
    count = checked = 0
    for i, (q, (n, cases_at_n)) in enumerate(zip(queries, cases, strict=True)):
        orders = list(cases_at_n)
        if q.n != n:
            raise ValueError("Different openings")
        reverse = inspect(q, orders, inventory)
        count += len(orders)
        if i in checks:
            if list(recalculate(q, inventory)) != orders:
                raise ValueError("Different results independently recomputing orders")
            checked += len(orders)
        page = pages[bisect_right(source.first, n) - 1]
        answers = previous[n], source.opening(n)[1]
        for key in ("all", "strict"):
            other = [
                c
                for c in orders
                if not c.flags & ORIGINAL and (key == "all" or c.flags & STRICT)
            ]
            if not other:
                continue
            effect = compare(q, other, *answers)
            if page not in totals[key].pages:
                totals[f"first_{key}"].add(page, effect, q, reverse, answers)
            totals[key].add(page, effect, q, reverse, answers)
    print(
        len(queries),
        "sampled,",
        count,
        "orders including original,",
        checked,
        "directly rechecked",
    )
    print(
        "scope n pages orders any_pass any_same all_same any_hold one ordinary reflected held hold_correct "
        "mean_pass mean_same mean_held mean_correct mean_hold_correct"
    )
    for key, result in totals.items():
        result.report(key)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=("pilot", "dev", "test"))
    parser.add_argument("action", choices=("issue", "report"))
    args = parser.parse_args()
    (issue if args.action == "issue" else report)(Corpus(args.dataset))
