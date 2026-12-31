"""Propose wider intervals using observed changes of distance."""

from __future__ import annotations

import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from heapq import nsmallest
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

ROOT = Path("tmp/symbols/tatoeba")
OUTPUT = Path("tmp/symbols/allpairs/displacement/proposals.tsv")
RULES = ("direct", "change", "exterior", "placebo", "raw", "frequency", "short")
type Span = tuple[str, ...]
type Pair = tuple[str, str]


def rows(path: Path) -> Iterator[list[str]]:
    """Keep sentence boundaries distinct from all possible words."""
    with path.open(encoding="utf-8") as source:
        for line in source:
            yield ["", *(sys.intern(t) for t in line.casefold().split()), ""]


@dataclass(slots=True)
class Short:
    """Short witnesses indexed by either exterior, with row and start position."""

    count: int = 0
    left: dict[str, tuple[int, int]] = field(default_factory=dict)
    right: dict[str, tuple[int, int]] = field(default_factory=dict)

    def add(self, lhs: str, rhs: str, pos: tuple[int, int]) -> None:
        """Index one occurrence and retain first pointers per exterior."""
        self.count += 1
        self.left.setdefault(lhs, pos)
        self.right.setdefault(rhs, pos)


@dataclass(slots=True)
class Votes:
    """Expanded window counts and evidence for a displacement."""

    total: int = 0
    joint: int = 0
    exterior: int = 0
    placebo: int = 0

    def add(self, short: Short | None, lhs: str, rhs: str, *, control: bool) -> None:
        """Check each expanded window against the short matrix."""
        self.total += 1
        self.placebo += control
        if short:
            self.joint += 1
            self.exterior += lhs in short.left or rhs in short.right

    def adjusted(self) -> tuple[float, ...]:
        """Give one fallback success to each conditional count."""
        return tuple(
            (v + 1) * self.total / (self.total + 1)
            for v in (self.joint, self.exterior, self.placebo)
        )


def inventory(
    path: Path, limit: int
) -> tuple[dict[Pair, Short], dict[str, str], dict[Span, int]]:
    """Observe all adjacent pairs and choose the frequent interiors."""
    short: dict[Pair, Short] = defaultdict(Short)
    words: Counter[str] = Counter()
    counts: Counter[Span] = Counter()
    for num, row in enumerate(rows(path)):
        for i, a in enumerate(row):
            if not a.isalpha():
                continue
            words[a] += 1
            b = row[i + 1]
            if b.isalpha() and a != b:
                short[(a, b)].add(row[i - 1], row[i + 2], (num, i))
            for j in range(i + 2, min(i + 4, len(row) - 1)):
                if not row[j - 1].isalpha():
                    break
                if a != row[j] and row[j].isalpha():
                    counts[tuple(row[i + 1 : j])] += 1
    ranked = sorted(words, key=lambda t: (-words[t], t))
    swap = {
        w: ranked[i ^ 1] if i ^ 1 < len(ranked) else w for i, w in enumerate(ranked)
    }
    spans = {
        x: counts[x]
        for width in (1, 2)
        for x in nsmallest(
            limit, (x for x in counts if len(x) == width), key=lambda x: (-counts[x], x)
        )
    }
    return short, swap, spans


type Index = dict[str, dict[Span, Votes]]


def observe(
    path: Path, short: dict[Pair, Short], swap: dict[str, str], spans: dict[Span, int]
) -> tuple[set[Pair], Index, Index]:
    """Retain targets with neither wider distance, counting all donor windows."""
    targets = set(short)
    left: Index = defaultdict(lambda: defaultdict(Votes))
    right: Index = defaultdict(lambda: defaultdict(Votes))
    changes: set[Pair] = set()
    for row in rows(path):
        for i, a in enumerate(row):
            if not a.isalpha():
                continue
            for j in range(i + 2, min(i + 4, len(row) - 1)):
                b = row[j]
                if not b.isalpha() or a == b:
                    continue
                targets.discard((a, b))
                x = tuple(row[i + 1 : j])
                if x not in spans:
                    continue
                prior = short.get((a, b))
                if prior:
                    changes.add((a, b))
                left[a][x].add(
                    prior, row[i - 1], row[j + 1], control=(a, swap[b]) in short
                )
                right[b][x].add(
                    prior, row[i - 1], row[j + 1], control=(swap[a], b) in short
                )
    print(
        "short, targets, pairs with listed changes",
        len(short),
        len(targets),
        len(changes),
    )
    return targets, left, right


def scores(lhs: Votes, rhs: Votes, n: int, base: int) -> tuple[float, ...]:
    """Return scores in rule order."""
    direct = lhs.total * rhs.total / n
    return (
        direct,
        *(a * b / n for a, b in zip(lhs.adjusted(), rhs.adjusted(), strict=True)),
        lhs.joint * rhs.joint / n,
        n,
        base,
    )


def propose(path: Path, out: Path, limit: int = 128) -> None:
    """Write each opportunity and the winning interior for every rule."""
    short, swap, spans = inventory(path, limit)
    targets, left, right = observe(path, short, swap, spans)
    for side, index in (("left", left), ("right", right)):
        votes = [v for group in index.values() for v in group.values()]
        print(
            side,
            "total joint exterior placebo",
            sum(v.total for v in votes),
            sum(v.joint for v in votes),
            sum(v.exterior for v in votes),
            sum(v.placebo for v in votes),
        )
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as dest:
        for a, b in sorted(targets):
            if a not in left or b not in right:
                continue
            options = sorted(
                x for x in left[a].keys() & right[b].keys() if a not in x and b not in x
            )
            if not options:
                continue
            base = short[(a, b)].count
            values = [scores(left[a][x], right[b][x], spans[x], base) for x in options]
            winners = [
                max(
                    range(len(options)), key=lambda i, k=k: (values[i][k], values[i][0])
                )
                for k in range(len(RULES))
            ]
            print(
                a,
                b,
                base,
                *[f"{i} {values[i][k]} {values[i][0]}" for k, i in enumerate(winners)],
                *[" ".join(x) for x in options],
                sep="\t",
                file=dest,
            )


if __name__ == "__main__":
    propose(ROOT / "train.txt", OUTPUT)
