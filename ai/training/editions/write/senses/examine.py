"""Hold all opening words, the current source Mass and both editions fixed."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass, field
from hashlib import sha256
from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.editions.lookup import EDITIONS, rows
from ai.training.corpus.editions.overlap import flagged
from ai.training.editions.write.ledger import COLUMNS, MAIN, METHODS, read_line
from ai.training.editions.write.run import OUT, WIDE, directions, text

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.write.contrast import Books
    from ai.training.editions.write.run import Direction, Seq

DATA = OUT / "senses"
FIXED = ("align", "equal", "loose", "copy", "paired", "target", "column")


class Query(NamedTuple):
    """Pair two different passages with a shared opening through a lexical word."""

    d: Direction
    i: int
    j: int
    k: int
    clear: bool
    fresh: bool
    common: int
    source: str
    u: str
    v: str

    def priority(self) -> bytes:
        """Choose order independently of the responses."""
        return sha256(f"x|{self.d.name}|{self.k}|{self.i}|{self.j}".encode()).digest()

    def panels(self) -> Iterator[str]:
        """Apply the restrictions before reading the outputs."""
        yield "all"
        if self.clear:
            yield "clear"
            if self.fresh:
                yield "main"
                if self.k >= 2:
                    yield "long"
                if self.common > 1:
                    yield "later"


def pairs(d: Direction, books: Books, exclude: set[int]) -> Iterator[Query]:
    """Collect pairs under the shared source prefix including X."""
    groups: dict[Seq, list[int]] = defaultdict(list)
    sources, targets = books[d.a], books[d.b]
    for i, (a, b) in enumerate(zip(sources, targets, strict=True)):
        for k in range(1, min(len(a), len(b))):
            if a[k - 1] != b[k - 1]:
                break
            if a[k][0].isalnum() and b[k][0].isalnum():
                groups[a[: k + 1]].append(i)
    for shared, group in groups.items():
        k = len(shared) - 1
        for i, j in combinations(group, 2):
            x, y = sources[i], sources[j]
            u, v = targets[i][k], targets[j][k]
            if x == y or u == v:
                continue
            p = k + 1
            while p < min(len(x), len(y)) and x[p] == y[p]:
                p += 1
            fresh = all(w not in x and w not in y for w in (u, v))
            yield Query(
                d,
                i,
                j,
                k,
                i not in exclude and j not in exclude,
                fresh,
                p - k,
                shared[-1],
                u,
                v,
            )


def panels(questions: list[Query]) -> dict[Direction, list[tuple[Query, list[str]]]]:
    """Retain disjoint rows and different spelling triples in separate panels."""
    grouped: dict[Direction, list[tuple[Query, list[str]]]] = defaultdict(list)
    local: dict[Direction, set[int]] = defaultdict(set)
    seen: set[int] = set()
    types: set[tuple[str, frozenset[str]]] = set()
    for q in sorted(questions, key=Query.priority):
        names = list(q.panels())
        if q.fresh and q.clear:
            for name, used in (("direction", local[q.d]), ("disjoint", seen)):
                if q.i not in used and q.j not in used:
                    used.update((q.i, q.j))
                    names.append(name)
            item = q.source, frozenset({q.u, q.v})
            if item not in types:
                types.add(item)
                names.append("types")
        grouped[q.d].append((q, names))
    return grouped


class Trial(NamedTuple):
    """The recorded decisions and whether one Mass replaced one Mass."""

    actual: Seq
    proposed: tuple[Seq, ...]
    simple: bool
    depth: int


def responses(
    d: Direction, split: str, wanted: set[tuple[int, int]], books: Books
) -> dict[tuple[int, int], Trial]:
    """Read only selected requests and require that all start exactly at X."""
    results = {}
    with (
        (d.folder / f"{split}.requests").open(encoding="utf-8") as prompts,
        (d.folder / f"{split}.tsv").open(encoding="utf-8") as outputs,
    ):
        if tuple(next(outputs).split()) != COLUMNS:
            raise ValueError("Ledger changed")
        pending = zip(prompts, outputs, strict=True)
        for i, (x, y) in enumerate(zip(books[d.a], books[d.b], strict=True)):
            for k in range(1, len(y) + 1):
                a, b = next(pending)
                if (i, k) not in wanted:
                    continue
                t = read_line((i, x, y, k), b, a)
                first = tuple(map(int, t.fields[-1].split()[0].split(",")))
                if (
                    first[:3] != (k, k, 0)
                    or t.prefix != t.x[:k]
                    or int(t.fields[1]) != k
                ):
                    raise ValueError("Unexpected source cursor")
                simple = first[3:5] == (1, 1) and first[6] >= 2
                results[(i, k)] = Trial(
                    y[k : k + WIDE],
                    tuple(y[:WIDE] for y in t.answers),
                    simple,
                    first[-1],
                )
        if next(pending, None) or results.keys() != wanted:
            raise ValueError("Request count changed")
    return results


@dataclass
class Count:
    """Record both successes in the right order or the reverse."""

    n: int = 0
    distinct: int = 0
    exact: int = 0
    exchanged: int = 0
    long: int = 0
    six: int = 0

    def include(self, a: Trial, b: Trial, k: int) -> None:
        """Require two independent continuations to agree with their references."""
        x, y = a.proposed[k], b.proposed[k]
        self.n += 1
        self.distinct += x[:1] != y[:1]
        self.exact += x[:1] == a.actual[:1] and y[:1] == b.actual[:1]
        self.exchanged += x[:1] == b.actual[:1] and y[:1] == a.actual[:1]
        if len(a.actual) == len(b.actual) == WIDE:
            self.long += 1
            self.six += x == a.actual and y == b.actual


@dataclass
class Study:
    """Track cause of variation separately from exactness."""

    counts: dict[tuple[str, str], Count] = field(
        default_factory=lambda: defaultdict(Count)
    )
    examples: list[tuple[int, int, int, int, str, str, str]] = field(
        default_factory=list
    )

    def add(self, q: Query, groups: list[str], a: Trial, b: Trial) -> None:
        """Make extra checks after the shared source cursor has been verified."""
        if a.actual[0] != q.u or b.actual[0] != q.v:
            raise ValueError("Expected two different tokens")
        if q.clear and q.fresh and a.simple and b.simple:
            groups = [*groups, "simple"]
            if min(a.depth, b.depth) > 2 * q.common:
                groups.append("reached")
                if a.proposed[MAIN][:1] == (q.u,) and b.proposed[MAIN][:1] == (q.v,):
                    self.examples.append((q.i, q.j, q.k, q.common, q.source, q.u, q.v))
        for group in groups:
            for k, name in enumerate(METHODS):
                self.counts[(group, name)].include(a, b, k)

    def check(self) -> None:
        """Check that the fixed negative controls never distinguish the requests."""
        if any(p.distinct for (_, name), p in self.counts.items() if name in FIXED):
            raise ValueError("Answer changed without applicable observations")


def run(split: str, *, words_only: bool) -> None:
    """Address every eligible comparison before choosing disjoint subsets."""
    DATA.mkdir(parents=True, exist_ok=True)
    label = split + (".words" if words_only else "")
    books: Books = {k: [] for k in EDITIONS}
    for r in rows(split):
        for k in EDITIONS:
            books[k].append(text(r.text[k], words_only=words_only))
    exclude = flagged(split)
    if split == "test":
        exclude.update(flagged(split, "dev"))
    groups = panels(
        [
            q
            for d in directions(None, None, 1, words_only=words_only)
            for q in pairs(d, books, exclude)
        ]
    )
    with (
        (DATA / f"{label}.tsv").open("w", encoding="utf-8") as f,
        (DATA / f"{label}.examples.tsv").open("w", encoding="utf-8") as g,
    ):
        print("direction", "group", "method", *vars(Count()), sep="\t", file=f)
        print(
            "direction",
            "left",
            "right",
            "opening",
            "common",
            "source",
            "first",
            "second",
            sep="\t",
            file=g,
        )
        for d, items in groups.items():
            needed = {(i, q.k) for q, _ in items for i in (q.i, q.j)}
            trials = responses(d, split, needed, books)
            trial = Study()
            for q, names in items:
                trial.add(q, names, trials[(q.i, q.k)], trials[(q.j, q.k)])
            trial.check()
            for key, value in sorted(trial.counts.items()):
                print(d.name, *key, *vars(value).values(), sep="\t", file=f)
            for entry in trial.examples:
                print(d.name, *entry, sep="\t", file=g)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--words-only", action="store_true")
    opt = parser.parse_args()
    run(opt.split, words_only=opt.words_only)
