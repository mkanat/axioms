"""Construct two tests of expression pairs without reading any evaluation data."""

from __future__ import annotations

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import groupby
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence

ROOT = Path("tmp/symbols/descriptions/meaning/checks")
HERE = Path(__file__).parent
FIELDS = [
    "source",
    "target",
    "pass",
    "pages",
    "origins",
    "positions",
    "pages_x",
    "pages_y",
    "chosen",
    "same_origins",
    "same_pages",
    "dx",
    "dy",
    "joint",
]

type Pair = tuple[str, str]
type Counts = Counter[tuple[str, int]]
type Bucket = tuple[int, int, int, int, int, int]


def order(*args: str) -> bytes:
    """Order plain strings stably across machines and Python releases."""
    return sha256("\t".join(("description/reading/v1", *args)).encode()).digest()


def strict(a: str, b: str) -> bool:
    """Look for a common contiguous run even across a word boundary."""
    x = a.casefold().replace(" ", "")
    y = b.casefold().replace(" ", "")
    return min(len(x), len(y)) >= 4 and not any(
        x[i : i + 3] in y for i in range(len(x) - 2)
    )


def words(x: str) -> set[str]:
    """Keep all distinct case-folded Masses used by an expression."""
    return set(x.casefold().split())


class Edge(NamedTuple):
    """A single proposal, with a zero step for an unchosen expression."""

    x: str
    y: str
    step: int
    pages: int
    origins: int
    placements: int
    source: int
    target: int
    same_origins: int = 0
    same_pages: int = 0
    dx: int = 0
    dy: int = 0
    joint: int = 0
    former: int = 0

    @property
    def key(self) -> Pair:
        """Labels follow the direction of the proposal."""
        return self.x, self.y

    @property
    def bucket(self) -> Bucket:
        """Coarsen opportunities without consulting any reading."""
        return (
            self.step,
            self.x.count(" "),
            self.y.count(" "),
            self.pages.bit_length(),
            self.source.bit_length(),
            self.target.bit_length(),
        )

    @property
    def tokens(self) -> set[str]:
        """Masses excluded from all other readings of the same kind."""
        return words(self.x) | words(self.y)

    def fields(self) -> tuple[str, ...]:
        """Preserve the original order of ledger columns."""
        return (
            *map(str, (*self[:2], self.step or self.former, *self[3:8])),
            str(int(bool(self.step))),
            *map(str, self[8:13]),
        )


def edge(line: str) -> Edge:
    """Require exactly one chosen flag and one first-discovery step."""
    a, b, step, n, k, h, x, y, chosen, i, j, dx, dy, both = line.rstrip("\n").split(
        "\t"
    )
    e = Edge(
        a,
        b,
        int(step),
        int(n),
        int(k),
        int(h),
        int(x),
        int(y),
        int(i),
        int(j),
        int(dx),
        int(dy),
        int(both),
    )
    if e.step < 0 or chosen not in {"1", "0"} or (not e.step and chosen == "1"):
        raise ValueError(f"Inconsistent discovery pass for {e.key}")
    if chosen == "0" and e.step:
        e = e._replace(former=e.step, step=0)
    if e.pages < 2 or min(e.source, e.target) < e.pages:
        raise ValueError(f"Inconsistent exposure for {e.key}")
    if not a or not b or e.x == e.y:
        raise ValueError(f"Missing expression or identity {e.key}")
    return e


def edges(path: Path) -> Iterator[Edge]:
    """Read a grouped ledger one row at a time."""
    with path.open(encoding="utf-8") as f:
        if f.readline().rstrip("\n").split("\t") != FIELDS:
            raise ValueError(f"Unexpected columns in {path}")
        yield from map(edge, f)


class Test(NamedTuple):
    """Compare two assignments on one or two sources."""

    role: str
    first: Edge
    second: Edge

    @property
    def code(self) -> str:
        """Identify the test without revealing its origin to readers."""
        return order(self.role, *self.first.key, *self.second.key).hex()[:16]

    @property
    def tokens(self) -> set[str]:
        """Exclude every word used by either assignment."""
        return self.first.tokens | self.second.tokens

    def pairs(self, *, proposed: bool) -> tuple[Pair, ...]:
        """Return each ordered statement once per assignment."""
        p, q = self.first, self.second
        if self.role in {"rival", "joint", "disputed"}:
            return (p.key if proposed else q.key,)
        if self.role != "cross":
            raise ValueError("Unknown comparison")
        return (p.key, q.key) if proposed else ((p.x, q.y), (q.x, p.y))

    @property
    def apart(self) -> bool:
        """Every combination shown to readers passed the spelling screen."""
        return all(
            strict(x, y) for side in (True, False) for x, y in self.pairs(proposed=side)
        )


def comparable(a: int, b: int, scale: int) -> bool:
    """Check both inclusive limits of a multiplicative interval."""
    return max(a, b) <= min(a, b) * scale


def rival(a: Edge, alternatives: Sequence[Edge], *, joint: bool = False) -> Edge | None:
    """Give one source an observed unchosen competitor of comparable support."""
    distinct = strict(a.x, a.y)
    used = words(a.y)

    def count(t: Edge) -> int:
        return t.joint if joint else t.pages

    def eligible(b: Edge) -> bool:
        return (
            b.x == a.x
            and not b.step
            and b.y.count(" ") == a.y.count(" ")
            and comparable(count(b), count(a), 2)
            and count(b) > 0
            and comparable(b.target, a.target, 4)
            and strict(b.x, b.y) == distinct
            and used.isdisjoint(words(b.y))
            and words(a.x).isdisjoint(words(b.y))
        )

    def priority(b: Edge) -> tuple[bool, int, int, int, int, bytes]:
        return (
            count(b) < count(a),
            abs(count(b) - count(a)),
            abs(b.target - a.target),
            -b.origins,
            -b.placements,
            order("rival", a.x, a.y, b.y),
        )

    return min(filter(eligible, alternatives), key=priority, default=None)


def compare(a: Edge, b: Edge, *, aligned: bool) -> int:
    """Compare support rates exactly after accounting for exposure."""
    x = a.same_pages if aligned else a.joint
    y = b.same_pages if aligned else b.joint
    return x * (b.source + b.target) - y * (a.source + a.target)


def disputed(a: Edge, options: Sequence[Edge]) -> Edge | None:
    """Require a uniquely strongest shared-article rival and a strict positional reversal."""
    if not strict(*a.key) or not a.joint:
        return None
    best = None
    tied = False
    used = a.tokens
    for b in options:
        if b.step or b.x != a.x or b.y.count(" ") != a.y.count(" "):
            continue
        if not used.isdisjoint(words(b.y)) or not strict(b.x, b.y):
            continue
        rank = 1 if best is None else compare(b, best, aligned=False)
        if rank > 0:
            best = b
            tied = False
        elif not rank:
            tied = True
    if (
        best is None
        or tied
        or compare(a, best, aligned=False) >= 0
        or compare(a, best, aligned=True) <= 0
    ):
        return None
    return best


def groups(path: Path) -> Iterator[list[Edge]]:
    """Reject incomplete groupings that could hide stronger alternatives."""
    previous = set()
    for x, part in groupby(edges(path), key=lambda e: e.x):
        if x in previous:
            raise ValueError(f"Repeated source group {x}")
        previous.add(x)
        current = list(part)
        if len({a.y for a in current}) != len(current):
            raise ValueError(f"Duplicate edge for {x}")
        yield current


def prepare(path: Path, counts: Counts) -> tuple[list[Edge], list[Test]]:
    """Buffer only one source's alternatives and the ultimately chosen edges."""
    chosen: list[Edge] = []
    comparisons: list[Test] = []
    for current in groups(path):
        counts[("recurring", 0)] += len(current)
        counts[("groups", 0)] += 1
        selected = [a for a in current if a.step]
        for item in current:
            if item.former:
                counts[("former", item.former)] += 1
        if not selected:
            continue
        for a in selected:
            if not words(a.x).isdisjoint(words(a.y)):
                raise ValueError(f"Shared word inside chosen pair {a.key}")
            chosen.append(a)
            counts[("chosen", a.step)] += 1
            if strict(a.x, a.y):
                counts[("strict", a.step)] += 1
            b = rival(a, current)
            if b is not None:
                comparisons.append(Test("rival", a, b))
            z = rival(a, current, joint=True)
            if z is not None:
                comparisons.append(Test("joint", a, z))
                if z == b:
                    counts[("same_rival", a.step)] += 1
            if (u := disputed(a, current)) is not None:
                comparisons.append(Test("disputed", a, u))
    return chosen, comparisons


def crosses(chosen: Sequence[Edge]) -> Iterator[Test]:
    """Give both assignments the very same four disjoint expressions."""
    selected = {e.key for e in chosen}
    buckets: defaultdict[Bucket, list[Edge]] = defaultdict(list)
    eligible = sorted(
        (e for e in chosen if strict(*e.key)), key=lambda a: order("cross", *a.key)
    )
    for e in eligible:
        buckets[e.bucket].append(e)
    used: set[str] = set()
    for a in eligible:
        used_a = a.tokens
        if not used.isdisjoint(used_a):
            continue
        for b in buckets[a.bucket]:
            if used_a & b.tokens or not used.isdisjoint(b.tokens):
                continue
            check = Test("cross", a, b)
            if any(pair in selected for pair in check.pairs(proposed=False)):
                continue
            if check.apart:
                used.update(used_a)
                used.update(b.tokens)
                yield check
                break


def trim(trials: Iterable[Test]) -> list[Test]:
    """Disallow reuse of even a single word across the strict comparisons."""
    ordered = sorted(trials, key=lambda c: order("trim", c.code))
    used: set[str] = set()
    keep: list[Test] = []
    for c in ordered:
        if not c.apart or not used.isdisjoint(c.tokens):
            continue
        keep.append(c)
        used.update(c.tokens)
    return keep


def draw(trials: Sequence[Test], size: int) -> list[Test]:
    """Allocate half to later discoveries, then fill any shortfall."""
    ordered = sorted(trials, key=lambda c: order("read", c.code))
    first = [c for c in ordered if c.first.step == 1]
    later = [c for c in ordered if c.first.step > 1]
    keep = first[: size // 2] + later[: size // 2]
    extra = set(keep)
    return (keep + [c for c in ordered if c not in extra])[:size]


def reading(rivals: Sequence[Test], balanced: Sequence[Test]) -> list[Test]:
    """Ensure different tests and both arms can be read without repeated words."""
    first = draw(rivals, 128)
    used = {word for t in first for word in t.tokens}
    return first + draw([c for c in balanced if used.isdisjoint(c.tokens)], 64)
