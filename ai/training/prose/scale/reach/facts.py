"""Read exact witness sets and check their implications across all training draws."""

from __future__ import annotations

from functools import lru_cache
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.scale.reach.questions import (
    HALVES,
    MISSING,
    PROBE,
    RULES,
    cases,
    encode,
)
from ai.training.prose.scale.shared import TAGS

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.live.names import Words
    from ai.training.prose.scale.reach.questions import Case

LEVELS = ("4096", "512", "64", "8", "2")
A = tuple("a" + d for d in LEVELS)
B = tuple("b" + d for d in LEVELS)
POOLS = (*("pool" + d for d in LEVELS[:-1]), "full")
DRAWS = (*TAGS, *POOLS[:-1], "h", *(t + "+h" for t in TAGS))
BITS = {t: 1 << i for i, t in enumerate(DRAWS)}
FULL = BITS["full"]
H = BITS["h"]
ALL = (1 << len(DRAWS)) - 1
PAIR = Struct("<9I")
SEGMENT = Struct("<5I")


def unions(m: int) -> int:
    """Return the pooled-draw flags from smallest to full."""
    return ((m >> 11) & 15) | ((m >> 6) & 16)


def nested(m: int) -> bool:
    """Check both ladders through their common endpoint."""
    return not (((m & 255) << 2) & ~m) and (not m & 768 or bool(m & FULL))


@lru_cache(maxsize=4096)
def validate(m: int, *, atomic: bool) -> None:
    """Check monotonicity. A single site cannot be split across two pools."""
    t = m & 2047
    union = unions(m)
    plus = m >> 16
    if m & ~ALL or not nested(t) or not nested(plus) or ((union & 15) << 1) & ~union:
        raise ValueError(("Lost observation", m))
    either = sum((int(bool(t & (3 << (2 * i)))) << i) for i in range(5))
    or_history = 2047 if m & H else t
    if either & ~union or or_history & ~plus:
        raise ValueError(("Inconsistent pool", m))
    if atomic and (either != union or or_history != plus):
        raise ValueError(("Split site", m))


class Facts(NamedTuple):
    """One bit per available source, before or after adding the supplied article."""

    mass: int
    known: int
    adjacent: int
    internal: int
    cross: int
    reverse: int
    either: int
    nearby: int
    seam: int
    context: int
    target: int
    one: int
    whole: int
    triples: int

    @property
    def signed(self) -> int:
        """Require all signed placements internal to or crossing into Y."""
        return self.internal & self.cross

    @property
    def combined(self) -> int:
        """Require signed placements and all short uninterrupted Collections."""
        return self.signed & self.triples

    def check(self) -> None:
        """Enforce all containment relationships that hold independently of scale."""
        for i, m in enumerate(self):
            validate(m, atomic=8 <= i <= 12)
        if not self.context & H:
            raise ValueError("C must occur in H")
        for strong, weak in (
            (self.known, self.mass),
            (self.adjacent, self.mass & self.seam),
            (self.internal, self.mass),
            (self.cross, self.known & self.either & self.nearby & self.seam),
            (self.reverse, self.either & self.known),
            (self.signed, self.adjacent),
            (self.target, self.internal),
            (self.one, self.target & self.adjacent),
            (self.whole, self.context & self.one & self.combined),
            (self.triples, self.adjacent),
        ):
            if strong & ~weak:
                raise ValueError(("Contradictory observations", self))


def verify(q: Case, table: dict[Words, Facts]) -> None:
    """Compare all whole author sixes against the independent overlap check."""
    m = table[q.goal].target
    if (q.goal[-1] == 0) != (q.whole == MISSING):
        raise ValueError(("Inconsistent End", q.opening))
    if q.whole != MISSING and bool(m & FULL) != bool(q.whole):
        raise ValueError(("Exposure mismatch", q.opening, q.whole, m))
    if q.main:
        for tag in HALVES:
            for rule in RULES:
                y = q.issued[(tag, rule)]
                if not y:
                    continue
                f = table[y]
                if not f.mass & BITS[tag + "+h"]:
                    raise ValueError(("Unseen writer Mass", q.opening, tag, rule))
                if rule.startswith("short_") and not f.one & BITS[tag]:
                    raise ValueError(("Missing literal site", q.opening, tag, rule))


def records(
    base: Path, split: str, path: Path
) -> Iterator[tuple[Case, dict[Words, Facts]]]:
    """Match all three binary streams to the same independently generated questions."""
    with (
        (path / "probes").open("rb") as requests,
        (path / "pairs").open("rb") as pairs,
        (path / "segments").open("rb") as segments,
    ):
        for q in cases(base, split):
            table = {}
            for y in q.words():
                if requests.read(PROBE.size) != encode(q, y):
                    raise ValueError(("Question drift", q.opening, y))
                m = Facts(
                    *PAIR.unpack(pairs.read(PAIR.size)),
                    *SEGMENT.unpack(segments.read(SEGMENT.size)),
                )
                m.check()
                table[y] = m
            verify(q, table)
            yield q, table
        if requests.read(1) or pairs.read(1) or segments.read(1):
            raise ValueError("Unconsumed answers")
