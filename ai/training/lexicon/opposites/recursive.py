"""Realign pairs through a third occupant using only the sealed position counts."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.lexicon.opposites.screen import OUT

if TYPE_CHECKING:
    from collections.abc import Iterator


type Abc = dict[str, set[str]]


class Entry(NamedTuple):
    """A word exchange with all its independent book evidence."""

    index: int
    x: str
    y: str
    slots: int
    narrow: int
    measures: dict[str, int]


def entries() -> Iterator[Entry]:
    """Verify that every proposed exchange has all comparisons, including zeros."""
    with (OUT / "counts").open() as source, (OUT / "occupants").open() as pairs:
        names = next(source).split()
        for a, b in zip(source, pairs, strict=True):
            data = dict(zip(names, map(int, a.split()), strict=True))
            p, x, y, n, small = b.split()
            if x >= y or data.pop("pair") != int(p):
                raise ValueError("Unaligned inventory")
            both = data["joint_books"]
            if not (
                both
                <= data["inside_books"]
                <= data["distance_books"]
                <= data["all_books"]
                and both <= data["left_books"] <= data["distance_books"]
                and data["joint"] == data["before"] + data["back"]
                and max(data["before_books"], data["back_books"])
                <= both
                <= data["before_books"] + data["back_books"]
            ):
                raise ValueError("Inconsistent position counts")
            yield Entry(int(p), x, y, int(n), int(small), data)


class Neighbors(NamedTuple):
    """Use the same third words and vary which positions may align them."""

    all: Abc
    narrow: Abc
    joint: Abc
    inside: Abc
    left: Abc

    @classmethod
    def learn(cls) -> Neighbors:
        """Keep a unique partner once regardless of the two directions."""
        g = cls(
            defaultdict[(str, set[str])](set),
            defaultdict[(str, set[str])](set),
            defaultdict[(str, set[str])](set),
            defaultdict[(str, set[str])](set),
            defaultdict[(str, set[str])](set),
        )
        for row in entries():
            x, y = row.x, row.y
            for kind, desired in (
                (g.all, True),
                (g.narrow, row.narrow > 0),
                (g.joint, row.measures["joint_books"] >= 2),
                (g.inside, row.measures["inside_books"] >= 2),
                (g.left, row.measures["left_books"] >= 2),
            ):
                if desired:
                    kind[x].add(y)
                    kind[y].add(x)
        return g

    def evidence(self, x: str, y: str) -> dict[str, int]:
        """Count different third words, excluding the two endpoints automatically."""
        a, b = self.joint[x], self.joint[y]
        # Give a signed book observation precedence over mere exchangeability.
        u, v = self.narrow[x] - a, self.narrow[y] - b
        c, d = self.inside[x], self.inside[y]
        e, f = self.left[x], self.left[y]
        return {
            "other": len(self.all[x] & self.all[y]),
            "two": len(self.narrow[x] & self.narrow[y]),
            "mixed": len(a & v) + len(b & u),
            "same": len(a & b),
            "one": len(a & (self.all[y] - b)) + len(b & (self.all[x] - a)),
            "same_inside": len(c & d),
            "mixed_inside": len(c & (self.narrow[y] - d))
            + len(d & (self.narrow[x] - c)),
            "same_left": len(e & f),
            "mixed_left": len(e & (self.narrow[y] - f)) + len(f & (self.narrow[x] - e)),
        }


def run() -> None:
    """Publish all predictions before consulting any evaluation labels."""
    graph = Neighbors.learn()
    counts: Counter[str] = Counter()
    n = 0
    with (OUT / "evidence").open("w") as f:
        for r in entries():
            votes = graph.evidence(r.x, r.y)
            values = {**r.measures, **votes}
            if not n:
                print("index x y slots narrow", *values, file=f)
            n += 1
            print(*r[:5], *values.values(), file=f)
            counts.update(k for k, v in votes.items() if v)
    print("links", n)
    print(counts)


if __name__ == "__main__":
    run()
