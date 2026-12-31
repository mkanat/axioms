"""Look inside a word or pair of words after aligning the surrounding Masses."""

from __future__ import annotations

from typing import NamedTuple

type Words = tuple[str, ...]
# Order is left one, right one, left two, right two. The empty string marks
# the relevant boundary. Nothing can occupy the next distance beyond it.
type Positions = tuple[str | None, str | None, str | None, str | None]


class Rule(NamedTuple):
    """A witnessed change in a specific position relative to the two ends."""

    old: int
    new: int
    start: bool
    end: bool
    gone: str
    made: str

    def changes(self, x: str, i: int) -> str | None:
        """Try exactly one placement of the original difference in a new Mass."""
        if self.start != (i == 0) or not x.startswith(self.gone, i):
            return None
        stop = i + len(self.gone)
        if self.end != (stop == len(x)):
            return None
        y = x[:i] + self.made + x[stop:]
        # Require a transfer to have the same shape as its previous witness.
        if 1 + y.count(" ") != self.new:
            return None
        found = change(x, y)
        return y if found == (self, i) else None

    def locations(self, x: str) -> range:
        """Return every possible offset before checking the actual letters."""
        if self.start:
            return range(1)
        high = len(x) - len(self.gone)
        if self.end:
            return range(high, high + 1) if high > 0 else range(0)
        return range(1, high)


def form(x: str) -> bool:
    """Study letters with the corpus's internal separators, excluding numerals."""
    return (
        2 <= len(x) <= 64
        and x[0].isalpha()
        and x[-1].isalpha()
        and all(
            c.isalpha() or (c in " -'" and x[i - 1].isalpha() and x[i + 1].isalpha())
            for i, c in enumerate(x)
        )
    )


def disjoint_edges(x: str, y: str) -> tuple[int, int]:
    """Align at Start as far as possible, then at End without double-counting."""
    n = min(len(x), len(y))
    i = 0
    while i < n and x[i] == y[i]:
        i += 1
    k = 0
    while k < n - i and x[-k - 1] == y[-k - 1]:
        k += 1
    return i, k


def separate(x: str, y: str) -> bool:
    """Check the differing interval for an unchanged whole word at either end."""
    return (
        x.partition(" ")[0] != y.partition(" ")[0]
        and x.rpartition(" ")[2] != y.rpartition(" ")[2]
    )


def change(x: str, y: str) -> tuple[Rule, int] | None:
    """Keep close changes among one and two token intervals."""
    if not form(x) or not form(y) or not separate(x, y):
        return None
    m, n = x.count(" ") + 1, y.count(" ") + 1
    if m * n > 2:
        return None
    i, k = disjoint_edges(x, y)
    if i + k < 2 or max(len(x), len(y)) - i - k > 4:
        return None
    a, b = x[i : len(x) - k], y[i : len(y) - k]
    return Rule(m, n, not i, not k, a, b), i


def positions(x: str, i: int, rule: Rule) -> Positions:
    """Read signed columns around the changing interval, including Start and End."""
    j = i + len(rule.gone)
    return (
        x[i - 1] if i else "",
        x[j] if j < len(x) else "",
        x[i - 2] if i >= 2 else "" if i else None,
        x[j + 1] if j + 1 < len(x) else "" if j < len(x) else None,
    )


def visible(x: str, y: str) -> str:
    """Return the shortest prefix of the current Mass that contradicts copying.

    The caller need only reveal letters consecutively through the first
    mismatch. A truncation alone gives no signal until the word boundary.
    """
    for i, c in enumerate(y):
        if i == len(x) or x[i] != c:
            return y[: i + 1]
    return ""


def family(x: str, y: str) -> str:
    """Classify an already issued answer or a reference for reporting only."""
    if x == y:
        return "same"
    if x.casefold() == y.casefold():
        return "case"
    if x.casefold().replace(" ", "").replace("-", "") == y.casefold().replace(
        " ", ""
    ).replace("-", ""):
        return "boundary"
    found = change(x, y)
    if not found:
        return "other"
    return "ending" if found[0].end else "start" if found[0].start else "inside"
