"""Align a second location after the opening has moved and align its letters."""

from __future__ import annotations

import csv
import random
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.questions.discover import PREFIX, SEED, VARIANTS, rows
from ai.training.questions.panel import HERE
from ai.training.questions.run import Observations

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.questions.panel import Words

type Pair = tuple[str, str]
type Pairs = Counter[Pair]
type Edges = dict[Pair, Counter[str]]


def align(variant: str, book: Observations) -> tuple[Pairs, Pairs]:
    """Compare A H B X C . or A B X C . with H A B Y C ? for one X != Y."""
    questions: dict[Words, list[str]] = defaultdict(list)
    for q, _ in rows("?", variant):
        if q[0] in book.mobile or q[0] == book.add:
            for i in range(2, len(q)):
                questions[(*q[:i], "", *q[i + 1 :])].append(q[i])

    def collect(seq: Words, left: int, dest: Pairs) -> None:
        for j in range(left + 1, len(seq)):
            x = seq[j]
            if x == seq[0]:
                continue
            for y in questions.get((*seq[:j], "", *seq[j + 1 :]), ()):
                if x != y:
                    dest[(x, y)] += 1

    moving = book.mobile - book.ends - {book.add}
    moves = Counter[Pair]()
    inserts = Counter[Pair]()
    for s, _ in rows(".", variant):
        # Count a single row pair once even if moving either copy of a
        # repeated word would align it. Keep the earliest admissible cut.
        for p in range(1, min(PREFIX + 1, len(s) - 1)):
            h = s[p]
            if h in moving and (p == 1 or h != s[p - 1]):
                collect((h, *s[:p], *s[p + 1 :]), p, moves)
        if book.add:
            collect((book.add, *s), 1, inserts)
    return moves, inserts


def links(cc: Pairs, *, bare: int = 1, shared: int = 2) -> Edges:
    """Seek the same two beginnings both bare and with different shared endings."""
    observed: Edges = defaultdict(Counter)
    for (x, y), n in cc.items():
        common = 0
        for a, b in zip(reversed(x), reversed(y), strict=False):
            if a != b:
                break
            common += 1
        if 2 <= common < min(len(x), len(y)):
            p, q = x[:-common], y[:-common]
            if p.isalpha() and q.isalpha() and cc[(p, q)] >= bare:
                observed[(p, q)][x[-common:]] += n
    result: Edges = {}
    for key, endings in observed.items():
        if len(endings) >= shared:
            result[key] = Counter({"": cc[key], **endings})
    return result


class Triangle(NamedTuple):
    """U → V, V → W and U → W."""

    origin: str
    middle: str
    end: str

    @property
    def edges(self) -> tuple[Pair, Pair, Pair]:
        """List each edge exactly once."""
        u, v, w = self
        return ((u, v), (v, w), (u, w))


def triangles(edges: Edges) -> Iterator[Triangle]:
    """Keep every ordered triple on distinct beginnings satisfying all edges."""
    for x, y in sorted(edges):
        for v, z in sorted(edges):
            if v == y and (x, z) in edges and len({x, y, z}) == 3:
                yield Triangle(x, y, z)


class Family:
    """Transfer endings across the unique triangle, keeping witnessed spellings."""

    def __init__(self, edges: Edges, usage: Counter[str]) -> None:
        """Stop if a further selection would be needed."""
        (self.roots,) = triangles(edges)
        _, a, b = self.roots
        self.direct = set(edges[(a, b)])
        endings = {f for pair in self.roots.edges for f in edges[pair]}
        self.parts = {
            p + f: (p, f) for p in self.roots for f in endings if usage[p + f]
        }

    def site(self, row: Words) -> int | None:
        """Require exactly one family occurrence in this arrangement."""
        found = [i for i, m in enumerate(row) if m in self.parts]
        return found[0] if len(found) == 1 else None


def write(edges: Edges) -> None:
    """Record all productive links, including unrelated or misleading ones."""
    with (HERE / "families.tsv").open("w", encoding="utf-8", newline="") as file:
        out = csv.writer(file, delimiter="\t", lineterminator="\n")
        out.writerow(("left", "right", "ending", "witnesses"))
        for (x, y), endings in sorted(edges.items()):
            for ending, n in sorted(endings.items()):
                out.writerow((x, y, ending, n))


def read() -> Edges:
    """Read the complete set of productive links for the full training data."""
    edges: Edges = defaultdict(Counter)
    with (HERE / "families.tsv").open(encoding="utf-8", newline="") as file:
        for r in csv.DictReader(file, delimiter="\t"):
            edges[(r["left"], r["right"])][r["ending"]] = int(r["witnesses"])
    return edges


def controls(cc: Pairs) -> Iterator[tuple[str, Pairs]]:
    """Break witness correspondence, preserving the counts of each changed Mass."""
    left, right = zip(*cc.elements(), strict=True)
    permuted = list(right)
    for i in range(20):
        rng = random.Random(SEED + i)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
        rng.shuffle(permuted)
        yield f"permute-{i}", Counter(zip(left, permuted, strict=True))


def main() -> None:
    """Check contributor, sample size, End, letters and alignment controls."""
    with (HERE / "family-checks.tsv").open("w", encoding="utf-8", newline="") as file:
        out = csv.writer(file, delimiter="\t", lineterminator="\n")
        out.writerow(
            (
                "condition",
                "contrasts",
                "pairs",
                "min_bare",
                "min_shared",
                "edges",
                "triangles",
                "unique",
            )
        )

        def details(name: str, cc: Pairs, *, bare: int = 1, shared: int = 2) -> Edges:
            edges = links(cc, bare=bare, shared=shared)
            triples = list(triangles(edges))
            unique = ",".join(triples[0]) if len(triples) == 1 else "-"
            row = (
                name,
                cc.total(),
                len(cc),
                bare,
                shared,
                len(edges),
                len(triples),
                unique,
            )
            print(*row, flush=True)
            out.writerow(row)
            return edges

        for variant in VARIANTS:
            book = Observations(variant)
            direct, added = align(variant, book)
            combined = direct + added
            edges = details(variant, combined)
            if variant == "full":
                write(edges)
                print("Family", Family(edges, book.usage).parts, flush=True)
                details("movement", direct)
                details("insertion", added)
                details("two-bare", combined, bare=2)
                details("one-ending", combined, shared=1)
                details("three-endings", combined, shared=3)
                for condition, broken in controls(combined):
                    details(condition, broken)
            elif variant == "shuffled":
                fixed = align(variant, Observations("full"))
                details("shuffled-fixed", fixed[0] + fixed[1])


if __name__ == "__main__":
    main()
