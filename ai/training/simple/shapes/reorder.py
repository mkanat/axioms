"""Observe nonlocal movement of a Collection around another in paired openings."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.shapes.ballot import shared
from ai.training.simple.shapes.observe import load
from ai.training.simple.shapes.rows import (
    SIMPLE,
    WORK,
    bodies,
    double,
    pairs,
    singleton,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.simple.shapes.rows import Rows, Words

LINK = 5
LEAD = 8


class Bridges(NamedTuple):
    """Read A L B R C against A C then M B, for three shared Collections A, B and C."""

    left: Words
    right: Words
    opening: Words


class Transfer(NamedTuple):
    """Identify ordered flanks and the Collection moving between them."""

    a: int
    b: int
    c: int
    links: Bridges

    def rank(self) -> tuple[int, int, int]:
        """Extend exact agreements first, then prefer a smaller change."""
        return (
            self.a + self.b + self.c,
            min(self.a, self.b, self.c),
            -sum(map(len, self.links)),
        )

    def complete(self, one: Words, first: Words, second: Words) -> bool:
        """Require equality to both edges in every unit."""
        u, v, w = self.links
        return (
            len(one) == self.a + len(u) + self.b + len(v) + self.c
            and len(first) == self.a + self.c
            and len(second) == len(w) + self.b
        )

    def split(self, text: Words, end: str) -> Words:
        """Move all of B and keep the remainder of C, including any unaligned suffix."""
        left, right, m = self.links
        i = self.a + len(left)
        j = i + self.b
        if text[self.a : i] != left or text[j : j + len(right)] != right:
            raise ValueError("Absent bridges")
        return (*text[: self.a], *text[j + len(right) :], end, *m, *text[i:j])

    def join(self, text: Words, end: str) -> Words:
        """Move everything after M in front of C."""
        i = text.index(end)
        left, right, m = self.links
        if text[i + 1 : i + len(m) + 1] != m:
            raise ValueError("Absent opening")
        return (
            *text[: self.a],
            *left,
            *text[i + 1 + len(m) :],
            *right,
            *text[self.a : i],
        )


def word(row: Words) -> bool:
    """Require some potential content in each agreement."""
    return any(x.isalpha() or x.isdecimal() for x in row)


def arrivals(first: Words, second: Words) -> dict[Words, list[int]]:
    """Locate feasible openings of B in the second unit."""
    out: dict[Words, list[int]] = defaultdict(list)
    if not double(first, second):
        return out
    for m in range(min(LEAD + 1, len(second) - 1)):
        out[second[m : m + 2]].append(m)
    return out


def follow(
    one: Words, first: Words, second: Words, a: int, index: dict[Words, list[int]]
) -> Iterator[Transfer]:
    """Fix A and examine matching beginnings of B and C."""
    if not word(one[:a]) or not word(first[a : a + 2]):
        return
    for i in range(a, min(len(one) - 3, a + LINK + 1)):
        for m in index.get(one[i : i + 2], ()):
            span = shared(one[i:], second[m:])
            for j in range(i + 2, min(len(one) - 2, i + span) + 1):
                for t in range(j, min(j + LINK + 1, len(one) - 1)):
                    if one[t : t + 2] != first[a : a + 2] or not word(one[i:j]):
                        continue
                    links = Bridges(one[a:i], one[j:t], second[:m])
                    yield Transfer(a, j - i, shared(one[t:], first[a:]), links)


def transfers(
    one: Words, first: Words, second: Words, index: dict[Words, list[int]] | None = None
) -> tuple[Transfer, ...]:
    """Rank alignments where A B C and A C B occur in that order."""
    if not singleton(one) or not double(first, second):
        return ()
    heads = arrivals(first, second) if index is None else index
    best: list[Transfer] = []
    up_to = min(shared(one, first), len(one) - 4, len(first) - 2)
    for a in range(1, up_to + 1):
        for step in follow(one, first, second, a, heads):
            if best and step.rank() > best[0].rank():
                best.clear()
            if not best or step.rank() == best[0].rank():
                best.append(step)
    return tuple(best)


def observe(
    singles: Rows, doubles: Rows
) -> Iterator[tuple[int, int, Transfer, int, bool, bool]]:
    """Compare all complete units in introductions and retain ties."""
    for j, (x, y) in enumerate(pairwise(doubles)):
        if not double(x, y):
            continue
        index = arrivals(x, y)
        for i, text in enumerate(singles):
            if not text or text[0] != x[0]:
                continue
            moves = transfers(text, x, y, index)
            if moves:
                m = moves[0]
                yield (
                    i,
                    j,
                    m,
                    len(moves),
                    m.complete(text, x, y),
                    len(m.links.opening) + m.b == len(y),
                )


def learn(folder: Path = SIMPLE, work: Path = WORK) -> None:
    """Keep enough positions to reconstruct every observed exchange."""
    end = load(work).end
    stats: Counter[str] = Counter()
    forms: Counter[Bridges] = Counter()
    with (work / "moved.tsv").open("w", encoding="utf-8") as out:
        for page, a, b in pairs(folder, "train"):
            x, y = bodies(a, end), bodies(b, end)
            for simple, left, right in ((0, x, y), (1, y, x)):
                for i, j, m, ties, complete, tail in observe(left, right):
                    print(
                        page,
                        simple,
                        i,
                        j,
                        ties,
                        m.a,
                        m.b,
                        m.c,
                        int(complete),
                        int(tail),
                        *(" ".join(t) for t in m.links),
                        sep="\t",
                        file=out,
                    )
                    if ties > 1:
                        stats["ambiguous"] += 1
                        continue
                    stats["detected"] += 1
                    stats["complete"] += complete
                    stats["tail"] += tail
                    stats["initial"] += i == j == 0
                    forms[m.links] += 1
    print(stats)
    print("forms", len(forms))
    for links, n in forms.most_common(20):
        print(n, links)


if __name__ == "__main__":
    learn()
