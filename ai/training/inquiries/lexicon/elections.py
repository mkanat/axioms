"""Choose reciprocal spelling partners and use them to set fresh origins."""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

from ai.training.inquiries.lexicon.observations import GROUPS, key, observe, pair

if TYPE_CHECKING:
    from ai.training.inquiries.lexicon.observations import (
        Bank,
        Counts,
        Families,
        Group,
        Origins,
    )


class Ledger(NamedTuple):
    """Counts before requiring reciprocal agreement."""

    offered: Counts
    available: Counts
    votes: Counts


class Winner(NamedTuple):
    """Best position fraction, spelling offered and presence of a tie."""

    fraction: Fraction
    partner: int
    tied: bool = False

    def unique(self, spelling: int) -> bool:
        """Whether this spelling wins strictly."""
        return not self.tied and self.partner == spelling


def prefer(table: dict[int, Winner], x: int, y: int, value: Fraction) -> None:
    """Apply the same comparison in either direction. Leave exact ties open."""
    old = table.get(x)
    if old is None or value > old.fraction:
        table[x] = Winner(value, y)
    elif value == old.fraction:
        table[x] = old._replace(tied=True)


def elect(data: Ledger, minimum: int = 2, *, raw: bool = False) -> Origins:
    """Require the same pair to win with either position serving as the origin."""
    forward: dict[int, Winner] = {}
    reverse: dict[int, Winner] = {}
    for k, n in data.votes.items():
        if n < minimum:
            continue
        x, y = pair(k)
        a, b = data.offered[x], data.available[y]
        if x == y or min(a, b) < n:
            raise ValueError((x, y, n, a, b))
        f = Fraction(n) if raw else Fraction(n, a + b - n)
        prefer(forward, x, y, f)
        prefer(reverse, y, x, f)
    return {
        x: r.partner
        for x, r in forward.items()
        if not r.tied and reverse[r.partner].unique(x)
    }


def literal(bank: Bank) -> dict[int, Counts]:
    """Preserve the original observations separately in each group."""
    return {k: observe(bank, (k,), {}) for k in GROUPS}


def pool(bank: Bank, data: dict[int, Counts], parts: Group = GROUPS) -> Ledger:
    """Sum evidence only over disjoint sets of paragraphs."""
    total: Counts = Counter()
    for i in parts:
        total.update(data[i])
    return Ledger(*bank.margins(parts), total)


def outside(k: int) -> Group:
    """Get all the other groups."""
    return tuple(i for i in GROUPS if i != k)


def second(bank: Bank, data: dict[int, Counts]) -> Families:
    """Elect the first partners without any observation from the recipient group."""
    return {k: elect(pool(bank, data, outside(k))) for k in GROUPS}


def third(bank: Bank, data: dict[int, Counts]) -> Families:
    """Keep the recipient group out of both elections of the proposed origin."""
    from_single = {i: elect(pool(bank, data, (i,))) for i in GROUPS}
    out: Families = {}
    for i in GROUPS:
        a, b = outside(i)
        seed = {a: from_single[b], b: from_single[a]}
        totals = observe(bank, (a, b), seed)
        out[i] = elect(Ledger(*bank.margins((a, b)), totals))
    return out


def evidence(data: Ledger, choices: Origins) -> dict[int, tuple[int, int, int]]:
    """Extract support and denominator terms for a one-to-one election."""
    return {
        x: (data.votes[key(x, y)], data.offered[x], data.available[y])
        for x, y in choices.items()
    }
