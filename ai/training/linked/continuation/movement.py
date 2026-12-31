"""Find unlinked English rows that exchange the order of neighboring Collections."""

from __future__ import annotations

import itertools
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.tatoeba import DEST, digest
from ai.training.linked.continuation.panel import OUT

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.linked.questions import Words

MOVES = OUT / "moves.tsv"


def difference(a: Words, b: Words) -> int:
    """Find the first disagreement, or the end of the shorter row."""
    for index, (x, y) in enumerate(zip(a, b, strict=False)):
        if x != y:
            return index
    return min(len(a), len(b))


def order(left: Words, right: Words) -> tuple[Words, Words]:
    """Combine the two directions of a witnessed exchange."""
    return (left, right) if left < right else (right, left)


def exchanged(a: Words, b: Words) -> Iterator[tuple[Words, Words]]:
    """Verify exact rotations in the shortest interval containing all differences."""
    start = difference(a, b)
    if len(a) != len(b) or start == len(a):
        return
    stop = len(a) - difference(a[::-1], b[::-1])
    if not all(w[0].isalnum() for w in a[start:stop]):
        return
    for mid in range(start + 1, stop):
        left, right = a[start:mid], a[mid:stop]
        if right + left == b[start:stop]:
            yield order(left, right)


def discover(lines: Iterable[str]) -> Counter[tuple[Words, Words, int]]:
    """Group rows by all their Masses to find and verify altered orders."""
    vocab: dict[str, int] = {}
    groups: dict[tuple[int, ...], list[tuple[int, ...]]] = defaultdict(list)
    for line in lines:
        row = tuple(vocab.setdefault(w, len(vocab)) for w in line.casefold().split())
        groups[tuple(sorted(row))].append(row)
    names = list(vocab)
    result: Counter[tuple[Words, Words, int]] = Counter()
    for group in groups.values():
        if len(group) < 2:
            continue
        words = [tuple(names[k] for k in r) for r in sorted(set(group))]
        for a, b in itertools.combinations(words, 2):
            for x, y in set(exchanged(a, b)):
                result[(x, y, difference(a, b))] += 1
    return result


class Move(NamedTuple):
    """A changed order that produces the entire requested beginning."""

    ending: Words
    left: Words
    right: Words
    count: int
    width: int
    at: int


@dataclass
class Swaps:
    """Compare a literal move to moving the same Mass by the same distance."""

    exact: Counter[tuple[Words, Words]] = field(default_factory=Counter)
    positions: Counter[tuple[Words, Words, int]] = field(default_factory=Counter)
    distance: Counter[tuple[Words, int]] = field(default_factory=Counter)

    @classmethod
    def load(cls) -> Swaps:
        """Read counts from training only."""
        data = cls()
        with MOVES.open(encoding="utf-8") as stream:
            for line in stream:
                left, right, start, uses = line.rstrip("\n").split("\t")
                x, y = tuple(left.split()), tuple(right.split())
                data.exact[(x, y)] += int(uses)
                data.positions[(x, y, int(start))] = int(uses)
                data.distance[(x, len(y))] += int(uses)
                data.distance[(y, len(x))] += int(uses)
        return data

    def candidates(self, a: Words, p: Words) -> Iterator[Move]:
        """Give the alternative if rotating at the first disagreement is sufficient."""
        start = difference(a, p)
        if start >= len(p):
            return
        for mid in range(start + 1, len(a)):
            if not a[mid - 1][0].isalnum():
                break
            if a[mid] != p[start]:
                continue
            for stop in range(mid + 1, len(a) + 1):
                if not a[stop - 1][0].isalnum():
                    break
                x, y = a[start:mid], a[mid:stop]
                b = a[:start] + y + x + a[stop:]
                if b[: len(p)] != p or b[stop - 1] == a[stop - 1]:
                    continue
                count = self.exact[order(x, y)]
                width = max(self.distance[(x, len(y))], self.distance[(y, len(x))])
                yield Move(
                    b[len(p) :],
                    x,
                    y,
                    count,
                    width,
                    self.positions[(*order(x, y), start)],
                )


if __name__ == "__main__":
    with (DEST / "train.txt").open(encoding="utf-8") as stream:
        found = discover(stream)
    OUT.mkdir(exist_ok=True, parents=True)
    with MOVES.open("w", encoding="utf-8") as out:
        for (left, right, at), count in sorted(found.items()):
            print(" ".join(left), " ".join(right), at, count, sep="\t", file=out)
    print(len(found), found.total(), found.most_common(12), digest(MOVES))
