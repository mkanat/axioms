"""Let other uses of the changing Masses decide which continuation to follow."""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.frames import OUT
from ai.training.parallel.align import (
    anchors,
    best,
    candidates,
    replace,
    tokenize,
    winners,
)
from ai.training.parallel.compose import changes, extend, sides

if TYPE_CHECKING:
    from collections.abc import Collection

    from ai.training.parallel.align import Row, Span

type Frequencies = dict[tuple[str, str], int]
type Profile = Counter[tuple[int, str]]
type Rank = tuple[int | Fraction, ...]


class Score(NamedTuple):
    """Agreements in other observations about a change of Mass."""

    signed: int
    side: int
    bag: int
    frames: int
    letters: Fraction


class Joint(NamedTuple):
    """Keep the entire row around an origin intact."""

    ordered: int
    pooled: int


def whole(rows: tuple[Row, ...], pairs: set[Span]) -> Joint:
    """Compare whole records and test sensitivity to removing order."""
    ordered = pooled = 0
    for old, new in pairs:
        u = Counter((a, b) for _, a, b in sides(rows, old))
        v = Counter((a, b) for _, a, b in sides(rows, new))
        ordered += (u & v).total()
        left = Counter(tuple(sorted(a + b)) for a, b in u.elements())
        right = Counter(tuple(sorted(a + b)) for a, b in v.elements())
        pooled += (left & right).total()
    return Joint(ordered, pooled)


def unrelated(rows: tuple[Row, ...], initial: set[Span]) -> tuple[Row, ...]:
    """Exclude every record where the first change could have been seen."""
    used = {i for pair in initial for z in pair for i, _, _ in sides(rows, z)}
    return tuple(row for i, row in enumerate(rows) if i not in used)


class Offer(NamedTuple):
    """An earlier completion and two proposed ways to change it."""

    index: int
    visible: Row
    ending: Row
    once: Row
    twice: Row
    first: Score
    second: Score
    rows: Joint
    other: Joint

    def ranks(self) -> dict[str, Rank]:
        """Keep the same ending for every selection rule."""
        a, b = self.first, self.second
        return {
            "intact": (self.rows.ordered,),
            "whole": (self.rows.ordered, self.other.ordered),
            "whole_bag": (self.rows.pooled, self.other.pooled),
            "whole_signed": (self.rows.ordered, self.other.ordered, a.signed, b.signed),
            "twice": (),
            "first": (-self.index,),
            "last": (self.index,),
            "least": (-a.signed, -b.signed),
            "direct": (a.signed,),
            "signed": (a.signed, b.signed),
            "side": (a.side, b.side),
            "bag": (a.bag, b.bag),
            "frames": (a.signed, b.signed, a.frames, b.frames),
            "letters": (a.signed, b.signed, a.letters, b.letters),
        }


RULES = (
    "links",
    "twice",
    "first",
    "last",
    "least",
    "direct",
    "signed",
    "side",
    "bag",
    "frames",
    "letters",
    "intact",
    "whole",
    "whole_bag",
    "whole_signed",
)


def narrow() -> Frequencies:
    """Read counts of positions accepting just two word forms in Tatoeba."""
    with (OUT / "narrow.tsv").open(encoding="utf-8") as f:
        return {(a, b): int(n) for a, b, n in (line.split() for line in f)}


def events(rows: tuple[Row, ...], origin: Row) -> Profile:
    """Measure every occurrence from the nearer end of a Collection."""
    result: Profile = Counter()
    for _, left, right in sides(rows, origin):
        result.update((i, w) for i, w in enumerate(left, -len(left)))
        result.update((i, w) for i, w in enumerate(right, 1))
    return result


def collapse(profile: Profile, *, sign: bool) -> Profile:
    """Remove distance and optionally sign from the evidence."""
    result: Profile = Counter()
    for (i, w), n in profile.items():
        result[((1 if i > 0 else -1) if sign else 0, w)] += n
    return result


@lru_cache(maxsize=16384)
def overlap(x: str, y: str) -> Fraction:
    """Count letters that can be put in correspondence without crossing."""
    return Fraction(2 * len(anchors(tuple(x), tuple(y))), len(x) + len(y))


def score(rows: tuple[Row, ...], pairs: set[Span], evidence: Frequencies) -> Score:
    """Count joint positions and separate alternatives to exact matches."""
    signed = side = bag = frames = 0
    letters = Fraction()
    for old, new in pairs:
        u, v = events(rows, old), events(rows, new)
        match = u & v
        signed += match.total()
        side += (collapse(u, sign=True) & collapse(v, sign=True)).total()
        bag += (collapse(u, sign=False) & collapse(v, sign=False)).total()
        left = {(i, w.casefold()) for i, w in u - match if w[0].isalpha()}
        right = {(i, w.casefold()) for i, w in v - match if w[0].isalpha()}
        for i, x in left:
            for j, y in right:
                if j == i and x != y:
                    frames += evidence.get((min(x, y), max(x, y)), 0)
                    letters += overlap(x, y)
    return Score(signed, side, bag, frames, letters)


def propose(history: list[Row], prefix: Row, evidence: Frequencies) -> list[Offer]:
    """Keep the earlier study's two rounds of transfer as the generator."""
    matches = best(list(candidates(history, prefix)), ordered=True)
    blocked = {m.index for m in matches}
    other = tuple(s for i, s in enumerate(history) if i not in blocked)
    proposals = []
    for m in matches:
        record = history[m.index]
        visible, tail = record[: m.cut], record[m.cut :]
        pool = history[: m.index] + history[m.index + 1 :]
        initial = changes(visible, prefix)
        extra = extend(pool, initial, initial)
        next_changes = extend(pool, initial | extra, extra)
        # For the ranking, exclude the entire set of proposed source rows.
        independent = extend(list(other), initial, initial)
        proposals.append(
            Offer(
                m.index,
                visible,
                tail,
                replace(tail, initial | extra),
                replace(tail, initial | extra | next_changes),
                score(other, initial, evidence),
                score(other, independent, evidence),
                whole(other, initial),
                whole(unrelated(other, initial), independent),
            )
        )
    return proposals


def decide(offers: Collection[Offer]) -> dict[str, list[Row]]:
    """Return all tied winners under each rule."""
    result = {"links": winners([o.once for o in offers])}
    for rule in RULES[1:]:
        ranks = [(o.ranks()[rule], o.twice) for o in offers]
        top = max((rank for rank, _ in ranks), default=())
        result[rule] = winners([row for rank, row in ranks if rank == top])
    return result


def prompt(text: str) -> tuple[list[Row], Row]:
    """Use one explicit record per row."""
    *history, prefix = map(tokenize, text.split("|"))
    return history, prefix


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text", help="Separate records with |")
    parser.add_argument("--frames", action="store_true")
    args = parser.parse_args()
    history, prefix = prompt(args.text)
    offers = propose(history, prefix, narrow() if args.frames else {})
    for item in offers:
        print("Source", item.index + 1, " ".join(item.visible + item.ending))
        print("  Proposed", " ".join(item.twice))
        print("  Shared positions", item.first.signed, "then", item.second.signed)
        print("  Shared rows", item.rows.ordered, "then", item.other.ordered)
    for name, endings in decide(offers).items():
        if name != "frames" or args.frames:
            print(name, [" ".join(z) for z in endings])
