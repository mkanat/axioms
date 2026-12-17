"""Priority and risk when a test can read rows after its own row."""

from __future__ import annotations

from fractions import Fraction
from itertools import product

from .check import require

type Offers = tuple[tuple[int, ...], ...]
type History = tuple[int, ...]
type Bid = tuple[int, int]

# Row n has 2^(n*n) equiprobable words. Group its words by the
# predicates "equals zero" and "top bit". Keep exact multiplicities.
START = 8
CATEGORIES = 3


def choose(offers: Offers, paid: set[int], s: int, horizon: int) -> Bid | None:
    """Scan until no higher priority unpaid request is crossed."""
    first = s + 1
    bid = next(
        (
            (i, first)
            for i, rows in enumerate(offers)
            if i not in paid and first in rows
        ),
        None,
    )
    if bid is None:
        return None
    while True:
        priority, n = bid
        following = next(
            (
                (j, k)
                for j, rows in enumerate(offers[:priority])
                if j not in paid
                for k in rows
                if first <= k <= n + horizon
            ),
            None,
        )
        if following is None:
            return bid
        bid = following


def tail(s: int) -> Fraction:
    """Total budget reserved for all baseline tests after row s."""
    return Fraction(1, (s + 1) ** 4)


def rare(history: History, n: int) -> Fraction:
    """Exact chance that the word is all zeros, conditional on known rows."""
    if n <= START + len(history):
        return Fraction(history[n - START - 1] == 0)
    return Fraction(1, 1 << (n * n))


def failure(history: History, n: int) -> Fraction:
    """Require two all-zero words at distance two for a baseline failure."""
    return rare(history, n) * rare(history, n + 2)


def risk(history: History, lo: int, hi: int) -> Fraction:
    """Sum of the conditional probabilities for rows lo+1 through hi."""
    return sum((failure(history, i) for i in range(lo + 1, hi + 1)), Fraction())


def weight(s: int, h: History) -> Fraction:
    """Mass of a cylinder in the three-category representation."""
    out = Fraction(1)
    for i, x in enumerate(h, s + 1):
        parts = 1 << (i * i - 1)
        out *= Fraction((1, parts - 1, parts)[x], 2 * parts)
    return out


def sharp(history: History, n: int) -> bool:
    """Compare one fair bit of row n with one of a later row."""
    i = n - START - 1
    return (history[i] == CATEGORIES - 1) == (history[i + 2] == CATEGORIES - 1)


def jump(history: History, n: int, r: int) -> History:
    """Enumerate all completions by category until the sharp test is settled."""
    s = START + len(history)
    stop = n + 2
    amount = Fraction()
    mass = Fraction()
    result = None
    for extra in product(range(CATEGORIES), repeat=stop - s):
        full = history + extra
        chance = weight(s, extra)
        more = risk(full, s, stop)
        amount += chance * more
        if not sharp(full, n) or risk(full, START, s):
            continue
        mass += chance
        if result is None and more <= 2 * (r + 2) * (tail(s) - tail(stop)):
            result = full
    require(amount <= tail(s) - tail(stop))
    require(mass >= Fraction(1, 2 * (r + 2)))
    if result is None:
        msg = "No extension"
        raise ArithmeticError(msg)
    return result


def build(offers: Offers, limit: int) -> tuple[History, tuple[Bid, ...], int]:
    """Pick extensions without knowing whether any request recurs."""
    history: History = ()
    paid: set[int] = set()
    bids = []
    pending = 0
    while (s := START + len(history)) < limit:
        r = len(paid)
        chosen = choose(offers, paid, s, 2)
        if chosen is None:
            history = min(
                ((*history, x) for x in range(CATEGORIES)),
                key=lambda h: risk(h, START, s + 1),
            )
        else:
            i, n = chosen
            history = jump(history, n, r)
            paid.add(i)
            bids.append(chosen)
        stop = START + len(history)
        value = risk(history, START, stop)
        pending += int(value > 0)
        require(value + tail(stop) <= Fraction(1, 8 * (len(paid) + 2)))
        require(all(sharp(history, k) for _, k in bids))
    require(not risk(history, START, START + len(history) - 2))
    return history, tuple(bids), pending
