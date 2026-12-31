"""Compare every permutation by the positions it requires of its Masses."""

from __future__ import annotations

from collections import defaultdict
from fractions import Fraction
from itertools import permutations
from math import factorial
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections import Counter
    from collections.abc import Iterable

type Row = tuple[str, ...]
START = "<Start>"
END = "<End>"


def most(eligible: int, events: Iterable[int], *, fewest: bool = False) -> int:
    """Keep all orders that satisfy the most (or fewest) events.

    Each bit in an event stands for one permutation. Add these masks as
    parallel binary counters, then compare the most significant bit first.
    """
    planes: list[int] = []
    for mask in events:
        event = mask
        for i, bits in enumerate(planes):
            if not event:
                break
            planes[i], event = bits ^ event, bits & event
        if event:
            planes.append(event)
    for bits in reversed(planes):
        preferred = eligible & (~bits if fewest else bits)
        eligible = preferred or eligible
    return eligible


def strongest(eligible: int, events: Iterable[tuple[Fraction, int]]) -> int:
    """Maximize the weakest witness, then the next weakest, preserving ties."""
    groups: dict[Fraction, list[int]] = defaultdict(list)
    for support, mask in events:
        groups[support].append(mask)
    for level in sorted(groups):
        eligible = most(eligible, groups[level], fewest=True)
        if eligible.bit_count() == 1:
            break
    return eligible


class Orders:
    """Index all permutations of n word occurrences, independent of the text."""

    def __init__(self, n: int):
        """Precompute position masks for every bag of this length."""
        self.orders = list(permutations(range(n)))
        self.all = (1 << factorial(n)) - 1
        # Bit k of at[x, i] tells whether occurrence x occupies slot i in order k.
        buffers = {
            (x, i): bytearray((factorial(n) + 7) // 8)
            for x in range(n)
            for i in range(n)
        }
        for k, row in enumerate(self.orders):
            for i, x in enumerate(row):
                buffers[(x, i)][k // 8] |= 1 << (k % 8)
        self.at = {key: int.from_bytes(buf, "little") for key, buf in buffers.items()}
        # (x, y, d) tests d in M(y, x). Different positions of x are
        # disjoint, so adding the masks is equivalent to taking their union.
        self.gaps = {
            (x, y, d): sum(self.at[(x, i)] & self.at[(y, i + d)] for i in range(n - d))
            for x, y in permutations(range(n), 2)
            for d in range(1, n)
        }
        # Indices n and n+1 stand for Start and End outside the word slots.
        for (x, i), mask in self.at.items():
            self.gaps[(n, x, i + 1)] = mask
            self.gaps[(x, n + 1, n - i)] = mask
        self.pairs = {(x, y): m for (x, y, d), m in self.gaps.items() if d == 1}
        self.frames = {
            (x, y, z): self.pairs[(x, y)] & self.pairs[(y, z)]
            for x, y, z in permutations(range(n + 2), 3)
            if (x, y) in self.pairs and (y, z) in self.pairs
        }

    def geometry(
        self, bag: Row, observed: set[tuple[str, str, int]], finalists: int
    ) -> dict[str, int]:
        """Compare set membership, with and without direction and endpoints."""
        words = (*bag, START, END)
        unsigned: list[int] = []
        signed: list[int] = []
        bounded: list[int] = []
        adjacent: list[int] = []
        strict = self.all
        for (x, y, d), mask in self.gaps.items():
            a, b = words[x], words[y]
            seen = (a, b, d) in observed
            if max(x, y) < len(bag):
                if seen or (b, a, d) in observed:
                    unsigned.append(mask)
                if seen:
                    signed.append(mask)
            if seen:
                bounded.append(mask)
            if d == 1:
                if seen:
                    adjacent.append(mask)
                else:
                    strict &= ~mask
        return {
            "random": self.all,
            "unsigned": most(self.all, unsigned),
            "signed": most(self.all, signed),
            "bounded": most(self.all, bounded),
            "strict": strict,
            "adjacent": most(self.all, adjacent),
            "extended": most(finalists, bounded),
        }

    def rank(
        self,
        bag: Row,
        counts: Counter[Row],
        *,
        normalized: bool,
        anchors: tuple[str, str] = (START, END),
    ) -> tuple[int, int]:
        """Compare witnesses for adjacent pairs and joint positions in a row."""
        words = (*bag, *anchors)

        def evidence(
            events: Iterable[tuple[tuple[int, ...], int]],
        ) -> Iterable[tuple[Fraction, int]]:
            for positions, mask in events:
                symbols = tuple(words[x] for x in positions)
                denominator = min(counts[(s,)] for s in symbols) if normalized else 1
                yield Fraction(counts[symbols], denominator or 1), mask

        pairs = tuple(evidence(self.pairs.items()))
        frames = strongest(self.all, evidence(self.frames.items()))
        return strongest(self.all, pairs), strongest(frames, pairs)

    def credit(self, bag: Row, target: Row, mask: int) -> tuple[float, float, int]:
        """Average over tied orders. Repeated occurrences have equal multiplicity."""
        if not mask:
            return 0.0, 0.0, 0
        exact = self.all
        slots = 0
        for i, answer in enumerate(target):
            matching = sum(self.at[(x, i)] for x, w in enumerate(bag) if w == answer)
            exact &= matching
            slots += (mask & matching).bit_count()
        size = mask.bit_count()
        return (
            (mask & exact).bit_count() / size,
            slots / size,
            size // exact.bit_count(),
        )

    def display(self, bag: Row, mask: int) -> Iterable[Row]:
        """Enumerate distinct winning orders for display only."""
        previous: set[Row] = set()
        while mask:
            bit = mask & -mask
            row = tuple(bag[x] for x in self.orders[bit.bit_length() - 1])
            if row not in previous:
                previous.add(row)
                yield row
            mask ^= bit
