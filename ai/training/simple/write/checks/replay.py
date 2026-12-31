"""Independently check two-ended omissions on pairs of supplied paragraphs."""

from __future__ import annotations

import argparse
import bisect
import csv
import hashlib
import json
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.prepare import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

DATA = ROOT / "simple"
OUT = DATA / "write" / "checks"
SPLITS = ("dev", "calibrate", "reserve", "test")
MAXIMUM = 64
type Words = tuple[str, ...]
type Key = tuple[str, str]


class Pair(NamedTuple):
    """Keep the original row numbers even for empty lines."""

    page: int
    source: Words
    target: Words


def rows(split: str, *, different: bool = False) -> Iterator[Pair]:
    """Read LF-delimited introductions without consulting metadata."""
    base = DATA / "different" if different else DATA
    with (
        (base / f"{split}.en.txt").open(encoding="utf-8") as a,
        (base / f"{split}.simple.txt").open(encoding="utf-8") as t,
    ):
        for page, (x, y) in enumerate(zip(a, t, strict=True)):
            yield Pair(page, tuple(x.casefold().split()), tuple(y.casefold().split()))


class Align:
    """Record the contiguous width at every matching source position."""

    def __init__(self, source: Words) -> None:
        """Index the source by zero-based position."""
        self.source = source
        self.posts: dict[str, list[int]] = defaultdict(list)
        for i, word in enumerate(source):
            self.posts[word].append(i)

    def walk(self, target: Iterable[str]) -> Iterator[tuple[int, int]]:
        """Yield only aligned cuts, as counts through both matched positions."""
        a = b = 0
        runs: dict[int, int] = {}
        for n, word in enumerate(target, 1):
            here = self.posts.get(word)
            if not here:
                runs = {}
                continue
            runs = {i + 1: runs.get(i, 0) + 1 for i in here}
            if len(here) == 1:
                a = here[0] + 1
            else:
                projected = a + n - b
                a = min(
                    (-width, abs(i - projected), abs(i - n), i)
                    for i, width in runs.items()
                )[3]
            b = n
            yield n, a

    def possible(self, target: Words) -> set[Key]:
        """Screen by landing at the author's next word, even at later opportunities."""
        s = self.source
        found: set[Key] = set()
        for n, u in self.walk(target):
            if n == len(target) or u + 2 >= len(s) or s[u] == target[n]:
                continue
            for d in self.posts.get(target[n], []):
                if d - u > MAXIMUM:
                    break
                if d - u >= 2 and s[d + 1 : d + 2] == target[n + 1 : n + 2]:
                    found.add((s[u], s[d - 1]))
        return found


@dataclass(slots=True)
class Votes:
    """The first opportunity at a pair of edges in each distinct training article."""

    attempted: int = 0
    widths: Counter[int] = field(default_factory=Counter)
    landings: set[str] = field(default_factory=set)

    @property
    def positive(self) -> int:
        """The number of supporting articles."""
        return self.widths.total()

    def keep(self) -> bool:
        """Require both enough support and variation of widths."""
        return (
            len(self.widths) > 1
            and self.positive >= 3
            and 2 * self.positive > self.attempted
        )

    @property
    def modal(self) -> int:
        """Tied counts use first observed order."""
        return self.widths.most_common(1)[0][0]


type Support = dict[Key, Votes]


class Choices:
    """Search a supplied source for potential right edges only after alignment."""

    def __init__(self, table: Support) -> None:
        """Group keys by left edge."""
        self.table = table
        self.right: dict[str, set[str]] = defaultdict(set)
        for lhs, rhs in table:
            self.right[lhs].add(rhs)

    def eligible(self, origin: Align, u: int) -> Iterator[tuple[Key, int]]:
        """Use only the nearest of each right edge within range, leaving a landing token."""
        s = origin.source
        if u + 2 >= len(s) or not (ends := self.right.get(s[u])):
            return
        last = min(u + MAXIMUM, len(s) - 1)
        for rhs in ends.intersection(s[u + 1 : last]):
            positions = origin.posts[rhs]
            yield (s[u], rhs), positions[bisect.bisect_right(positions, u)] + 1

    def observe(self, pair: Pair) -> None:
        """Recount the first opportunity, including failures."""
        _, s, t = pair
        used: set[Key] = set()
        index = Align(s)
        for n, u in index.walk(t):
            for key, d in self.eligible(index, u):
                if key in used:
                    continue
                used.add(key)
                vote = self.table[key]
                vote.attempted += 1
                if t[n : n + 2] == s[d : d + 2] and s[u] != t[n]:
                    vote.widths[d - u] += 1
                    vote.landings.add(s[d])

    def issue(
        self, page: int, source: Words, supplied: Iterable[str]
    ) -> Iterator[Claim]:
        """Propose only when a retained pair can move the origin."""
        index = Align(source)
        for n, u in index.walk(supplied):
            options = [
                (-self.table[k].positive, self.table[k].attempted, d, k)
                for k, d in self.eligible(index, u)
            ]
            if options:
                negative, total, d, key = min(options)
                vote = self.table[key]
                yield Claim(
                    page,
                    n,
                    u,
                    d,
                    vote.modal,
                    -negative,
                    total,
                    len(vote.widths),
                    int(source[d] not in vote.landings),
                )


class Claim(NamedTuple):
    """All independently replayed fields of the writer's principal omission."""

    page: int
    cut: int
    u: int
    d: int
    fixed: int
    passed: int
    seen: int
    widths: int
    novel: int


def screen(pairs: Iterable[Pair]) -> Support:
    """Any accepted key must have three possible successes on different pages."""
    counts: Counter[Key] = Counter()
    for _, s, t in pairs:
        if s and t:
            counts.update(Align(s).possible(t))
    return {k: Votes() for k, n in counts.items() if n >= 3}


def recount(table: Support, pairs: Iterable[Pair]) -> Support:
    """Discard the provisional counts, keeping only actual first opportunities."""
    lookup = Choices(table)
    for pair in pairs:
        if pair.source and pair.target:
            lookup.observe(pair)
    return {k: v for k, v in table.items() if v.keep()}


def save(votes: Support, path: Path) -> None:
    """Keep widths in discovery order for ties, spellings sorted."""
    data = [
        [x, y, v.attempted, list(v.widths.items()), sorted(v.landings)]
        for (x, y), v in sorted(votes.items())
    ]
    path.write_text(json.dumps(data, ensure_ascii=False) + "\n", encoding="utf-8")


def load(path: Path) -> Support:
    """Restore a training-only table."""
    values: list[tuple[str, str, int, list[tuple[int, int]], list[str]]] = json.loads(
        path.read_text(encoding="utf-8")
    )
    return {
        (x, y): Votes(n, Counter(dict(counts)), set(words))
        for x, y, n, counts, words in values
    }


def stamp(path: Path) -> None:
    """Record the replay before comparing to the original ledger."""
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    path.with_name(path.name + ".sha256").write_text(
        f"{digest}  {path}\n", encoding="utf-8"
    )


def main() -> None:
    """Learn from primary training pairs or issue proposals for one split."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("train", *SPLITS))
    parser.add_argument("--different", action="store_true")
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True, parents=True)
    evidence = OUT / "evidence.json"
    if args.split == "train":
        if args.different:
            parser.error("Use only the ordinary equal-title training pairs")
        keys = screen(rows("train"))
        print(len(keys), "possible keys", flush=True)
        accepted = recount(keys, rows("train"))
        save(accepted, evidence)
        stamp(evidence)
        print(len(accepted), "accepted keys")
        return
    lookup = Choices(load(evidence))
    label = ("different-" if args.different else "") + args.split
    path = OUT / f"{label}.tsv"
    total = 0
    with path.open("w", encoding="utf-8", newline="") as file:
        out = csv.writer(file, delimiter="\t", lineterminator="\n")
        out.writerow(Claim._fields)
        for page, s, t in rows(args.split, different=args.different):
            for item in lookup.issue(page, s, iter(t)):
                out.writerow(item)
                total += 1
    stamp(path)
    print(label, total, "issued")


if __name__ == "__main__":
    main()
