"""Hold both inputs fixed across editions, then hold only the opening fixed."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.editions.lookup import EDITIONS, rows
from ai.training.corpus.editions.overlap import flagged
from ai.training.editions.write.ledger import COLUMNS, METHODS, read_line
from ai.training.editions.write.run import WIDE, Direction, text

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.editions.write.run import Seq

type Slot = tuple[str, int, int]
type Key = tuple[str, str]
type Books = dict[str, list[Seq]]
type Replies = dict[Slot, tuple[Seq, ...]]


def first_different(x: Seq, y: Seq) -> int | None:
    """Keep a nonempty shared prefix and two different following words."""
    for i, (u, v) in enumerate(zip(x, y, strict=False)):
        if u != v:
            if i and u[0].isalnum() and v[0].isalnum():
                return i
            break
    return None


class Pair(NamedTuple):
    """Different visible source texts, or different editions of the target."""

    left: Slot
    right: Slot

    def kind(self) -> str:
        """Name what changes between these two requests."""
        return "source" if self.left[0] == self.right[0] else "edition"


def fixed_source(books: Books, b: str, c: str) -> Iterator[Pair]:
    """Choose only the first split in the target texts with a common beginning."""
    for i, (x, y) in enumerate(zip(books[b], books[c], strict=True)):
        k = first_different(x, y)
        if k is not None:
            yield Pair((b, i, k), (c, i, k))


def key(i: int) -> bytes:
    """Choose disjoint pairs before reading the third positions."""
    return sha256(f"unchanged-opening-2026-{i}".encode()).digest()


def fixed_opening(books: Books, b: str) -> Iterator[Pair]:
    """Pair records of one target edition sharing their first two positions."""
    groups: dict[Seq, list[int]] = defaultdict(list)
    for i, y in enumerate(books[b]):
        if len(y) >= 2:
            groups[y[:2]].append(i)
    for group in groups.values():
        ordered = sorted(group, key=key)
        for i, j in zip(ordered[::2], ordered[1::2], strict=False):
            if first_different(books[b][i], books[b][j]) == 2:
                yield Pair((b, i, 2), (b, j, 2))


def choose(books: Books, wanted: set[Slot], job: Direction, split: str) -> Replies:
    """Read the same prior predictions even when two labels differ."""
    result: Replies = {}
    with (
        (job.folder / f"{split}.tsv").open(encoding="utf-8") as output,
        (job.folder / f"{split}.requests").open(encoding="utf-8") as prompts,
    ):
        if tuple(next(output).split()) != COLUMNS:
            raise ValueError("Unexpected output")
        pending = zip(prompts, output, strict=True)
        for i, y in enumerate(books[job.b]):
            for k in range(1, len(y) + 1):
                prompt, line = next(pending)
                s = (job.b, i, k)
                if s in wanted:
                    r = read_line((i, books[job.a][i], y, k), line, prompt)
                    result[s] = tuple(q[:WIDE] for q in r.answers)
        if next(pending, None) is not None:
            raise ValueError("Excess records")
    return result


class Demand(NamedTuple):
    """Check all constraints against the original visible words."""

    y: Seq
    z: Seq
    fresh: bool
    clear: bool

    @classmethod
    def obtain(cls, books: Books, a: str, p: Pair, excluded: set[int]) -> Demand:
        """Exclude literal evidence from the union of the two inputs."""
        (b, i, k), (c, j, q) = p
        x = books[a][i]
        other = books[a][j]
        if k != q or books[b][i][:k] != books[c][j][:q]:
            raise ValueError("No shared prefix")
        if p.kind() == "edition" and (i != j or x != other):
            raise ValueError("Changed source")
        if p.kind() == "source" and x == other:
            raise ValueError("Identical source")
        y, z = books[b][i][k : k + WIDE], books[c][j][q : q + WIDE]
        if not y or not z or y[0] == z[0]:
            raise ValueError("Expected different first words")
        common = books[b][i][:k]
        fresh = all(
            w not in x and w not in other and w not in common for w in (y[0], z[0])
        )
        return cls(y, z, fresh, i not in excluded and j not in excluded)

    def panels(self) -> Iterator[str]:
        """Keep the harder comparisons separate."""
        yield "all"
        if self.fresh:
            yield "fresh"
            if self.clear:
                yield "clear_fresh"


class Counts:
    """Count exact words, reversed assignments and complete continuation pairs."""

    def __init__(self) -> None:
        """Keep a separate counter for every comparison."""
        self.values: dict[Key, Counter[str]] = defaultdict(Counter)

    def add(self, p: Pair, t: Demand, replies: Replies) -> None:
        """Preserve order and count abstentions as missed opportunities."""
        a, b = replies[p.left], replies[p.right]
        u, v = t.y[:1], t.z[:1]
        for label in t.panels():
            scores = self.values[(p.kind(), label)]
            scores["pairs"] += 1
            long = len(t.y) == len(t.z) == WIDE
            scores["long"] += long
            for method, x, y in zip(METHODS, a, b, strict=True):
                if x[:1] != y[:1]:
                    scores[method + "_distinct"] += 1
                if x[:1] == u and y[:1] == v:
                    scores[method + "_both"] += 1
                    scores[method + "_exact6"] += long and x == t.y and y == t.z
                if x[:1] == v and y[:1] == u:
                    scores[method + "_reversed"] += 1

    def show(self, a: str) -> None:
        """Each applicable negative control must give identical words on both inputs."""
        for (kind, label), scores in self.values.items():
            controls = ("align", "equal") if kind == "edition" else ("target", "column")
            if any(scores[m + "_distinct"] for m in controls):
                raise ValueError("A writer changed its answer without new evidence")
            for m in METHODS:
                print(
                    a,
                    kind,
                    label,
                    m,
                    scores["pairs"],
                    scores[m + "_distinct"],
                    scores[m + "_both"],
                    scores[m + "_reversed"],
                    scores["long"],
                    scores[m + "_exact6"],
                    sep="\t",
                )


def matched(books: Books, a: str, others: list[str]) -> Iterable[Pair]:
    """Construct the two tests independently of the outcomes."""
    for b in others:
        for p in fixed_opening(books, b):
            if books[a][p.left[1]] != books[a][p.right[1]]:
                yield p
    for b, c in combinations(others, 2):
        yield from fixed_source(books, b, c)


def run(split: str, *, words_only: bool) -> None:
    """Check the forecasts made without any knowledge of the comparisons."""
    excluded = flagged(split)
    if split == "test":
        excluded.update(flagged(split, "dev"))
    books: Books = {e: [] for e in EDITIONS}
    for row in rows(split):
        for e in EDITIONS:
            books[e].append(text(row.text[e], words_only=words_only))
    print(
        "source",
        "change",
        "group",
        "method",
        "pairs",
        "distinct",
        "both",
        "reversed",
        "n6",
        "both6",
        sep="\t",
    )
    for a in EDITIONS:
        others = [b for b in EDITIONS if a != b]
        pairs = list(matched(books, a, others))
        wanted = {s for p in pairs for s in p}
        answers: Replies = {}
        for b in others:
            answers.update(
                choose(books, wanted, Direction(a, b, words_only=words_only), split)
            )
        if answers.keys() != wanted:
            raise ValueError("Missing forecast")
        counts = Counts()
        for p in pairs:
            counts.add(p, Demand.obtain(books, a, p, excluded), answers)
        counts.show(a)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--words-only", action="store_true")
    args = parser.parse_args()
    run(args.split, words_only=args.words_only)
