"""Separate movement relative to boundaries from changes elsewhere in the paragraph."""

from __future__ import annotations

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.meaning.blind import Duel, matching
from ai.training.revisions.meaning.offsets.inventory import DIR, SOURCE, read

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.revisions.meaning.offsets.inventory import Exchange

KINDS = (
    ("position", "displaced", "aligned"),
    ("other", "aligned", "isolated"),
    ("joint", "displaced", "isolated"),
)


class Candidate(NamedTuple):
    """One partner observed once in the chosen direction."""

    y: int
    frequency: int
    event: Exchange


def eligible(a: Candidate, b: Candidate, names: list[str], *, position: bool) -> bool:
    """Require exactly equal ordinary signed support for both alternatives."""
    if a.event.page == b.event.page or a.event.signed != b.event.signed:
        return False
    if position and (a.event.left, a.event.right) != (b.event.left, b.event.right):
        return False
    f, g = sorted((a.frequency, b.frequency))
    return g <= 2 * f and matching(names, a.y, b.y)


def addresses() -> dict[tuple[int, bool], dict[str, list[Candidate]]]:
    """Group by exact original spelling and its temporal role at the exchange."""
    out: dict[tuple[int, bool], dict[str, list[Candidate]]] = defaultdict(
        lambda: defaultdict[(str, list[Candidate])](list)
    )
    for e in read():
        out[(e.x, True)][e.kind].append(Candidate(e.y, e.pages_y, e))
        out[(e.y, False)][e.kind].append(Candidate(e.x, e.pages_x, e))
    return out


def contrasts(names: list[str]) -> Iterator[Duel]:
    """Pair only equal direction, article support, case, width and similar opportunity."""
    for (x, _), group in addresses().items():
        for role, u, v in KINDS:
            if not group.get(u) or not group.get(v):
                continue
            for a, b in product(group[u], group[v]):
                if eligible(a, b, names, position=role == "position"):
                    yield Duel(
                        role,
                        x,
                        a.y,
                        b.y,
                        a.event.line,
                        b.event.line,
                        a.event.signed,
                        b.event.signed,
                        a.frequency,
                        b.frequency,
                    )


def order(item: Duel) -> bytes:
    """Draw independently of which of the two alternatives changed position."""
    a, b = sorted((item.first, item.second))
    return sha256(f"offset/{item.x}/{a}/{b}".encode()).digest()


def save() -> None:
    """Take the first eligible comparison per origin and role by a fixed hash."""
    names = (SOURCE / "centers").read_text(encoding="utf-8").splitlines()
    winners: dict[tuple[str, int], Duel] = {}
    counts: Counter[str] = Counter()
    for d in contrasts(names):
        counts[d.role] += 1
        k = d.role, d.x
        if k not in winners or order(d) < order(winners[k]):
            winners[k] = d
    with (DIR / "contests").open("w", encoding="ascii") as f:
        for item in sorted(winners.values()):
            print(*item, file=f)
    print("possible", dict(counts))
    print("per_origin", dict(Counter(d.role for d in winners.values())))


def selected() -> dict[int, list[Duel]]:
    """Restore the held-out candidates without reading a label."""
    out: dict[int, list[Duel]] = defaultdict(list)
    with (DIR / "contests").open(encoding="ascii") as f:
        for line in f:
            role, *parts = line.split()
            d = Duel._make((role, *map(int, parts)))
            out[d.x].append(d)
    return out


if __name__ == "__main__":
    save()
