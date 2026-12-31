"""Cross a change of supplied source with a change of edition on the same opening."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.editions.lookup import EDITIONS, rows
from ai.training.corpus.editions.overlap import flagged
from ai.training.editions.write.contrast import Demand, choose, fixed_source
from ai.training.editions.write.ledger import METHODS
from ai.training.editions.write.run import WIDE, Direction, text

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.write.contrast import Books, Replies, Slot
    from ai.training.editions.write.run import Seq


class Side(NamedTuple):
    """A divergence under a single input."""

    i: int
    y: Seq
    z: Seq


@dataclass(frozen=True)
class Four:
    """Two input texts in edition a, two different targets b and c."""

    a: str
    b: str
    c: str
    left: Side
    right: Side
    prefix: Seq

    def labels(self) -> Seq:
        """Read each pair in b,c order for the two sources in turn."""
        return self.left.y[0], self.left.z[0], self.right.y[0], self.right.z[0]

    def positions(self) -> tuple[Slot, ...]:
        """Identify exactly four already-issued predictions."""
        return tuple(
            (e, r.i, len(self.prefix))
            for r in (self.left, self.right)
            for e in (self.b, self.c)
        )

    def key(self) -> bytes:
        """Fix an order for choosing among repeated addresses."""
        return sha256(
            f"four:{self.a}:{self.b}:{self.c}:{self.left.i}:{self.right.i}".encode()
        ).digest()


def eligible(books: Books, a: str, excluded: set[int]) -> Iterator[Four]:
    """Require four distinct lexical answers outside all visible text."""
    others = [b for b in EDITIONS if b != a]
    for b, c in combinations(others, 2):
        starts: dict[Seq, list[Side]] = defaultdict(list)
        for p in fixed_source(books, b, c):
            t = Demand.obtain(books, a, p, excluded)
            if t.clear and t.fresh:
                _, i, k = p.left
                starts[books[b][i][:k]].append(Side(i, t.y, t.z))
        for prefix, group in starts.items():
            for u, v in combinations(group, 2):
                x, y = books[a][u.i], books[a][v.i]
                q = Four(a, b, c, u, v, prefix)
                if x == y or len(set(q.labels())) < 4:
                    continue
                if u.y[0] in y or u.z[0] in y or v.y[0] in x or v.z[0] in x:
                    continue
                yield q


class Panel(NamedTuple):
    """Disjoint checks chosen independently of the writer's replies."""

    questions: dict[str, list[tuple[Four, Seq]]]

    @classmethod
    def prepare(cls, all_cases: list[Four]) -> Panel:
        """Select the no-repeat alternatives in the same fixed order."""
        seen: set[int] = set()
        spellings: set[frozenset[str]] = set()
        result: dict[str, list[tuple[Four, Seq]]] = defaultdict(list)
        for q in sorted(all_cases, key=Four.key):
            labels = ["all"]
            if any(w[0].isalnum() for w in q.prefix):
                labels.append("lexical")
            key = frozenset(q.labels())
            if key not in spellings:
                spellings.add(key)
                labels.append("types")
            if q.left.i not in seen and q.right.i not in seen:
                seen.update((q.left.i, q.right.i))
                labels.append("disjoint")
            result[q.a].append((q, tuple(labels)))
        return cls(result)


def outcomes(q: Four, answers: Replies) -> Iterator[tuple[str, tuple[int, ...]]]:
    """Compare the designated pairing with exchanging the two rows or columns."""
    labels = q.labels()
    w, x, y, z = labels
    expected = (q.left.y, q.left.z, q.right.y, q.right.z)
    complete = min(len(t) for t in expected) == WIDE
    u, v, r, s = (answers[k] for k in q.positions())
    for n, m in enumerate(METHODS):
        texts = (u[n], v[n], r[n], s[n])
        predicted = tuple(t[0] if t else "" for t in texts)
        distinct = len(set(predicted)) == 4 and all(
            p and p[0].isalnum() for p in predicted
        )
        yield (
            m,
            (
                1,
                distinct,
                set(predicted) == set(labels),
                predicted == labels,
                predicted == (y, z, w, x),
                predicted == (x, w, z, y),
                predicted == (z, y, x, w),
                complete,
                complete and texts == expected,
            ),
        )


HEADS = (
    "n",
    "distinct",
    "set",
    "all4",
    "swap_source",
    "swap_edition",
    "swap_both",
    "long",
    "six4",
)


def report(books: Books, panel: Panel, split: str) -> None:
    """Reuse the held-out forecasts regardless of membership of any quartet."""
    print("source", "panel", "method", *HEADS, sep="\t")
    for a, groups in panel.questions.items():
        needed = {s for q, _ in groups for s in q.positions()}
        answers: Replies = {}
        for b in EDITIONS:
            if b != a:
                answers.update(choose(books, needed, Direction(a, b), split))
        if answers.keys() != needed:
            raise ValueError("Missing prior reply")
        counts: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
        for q, labels in groups:
            for method, values in outcomes(q, answers):
                for label in labels:
                    c = counts[(label, method)]
                    for k, v in zip(HEADS, values, strict=True):
                        c[k] += v
        for (group, name), c in counts.items():
            print(a, group, name, *(c[k] for k in HEADS), sep="\t")


def run(split: str) -> None:
    """Hold the opening identical in all four supplied tasks."""
    excluded = flagged(split)
    if split == "test":
        excluded.update(flagged(split, "dev"))
    books: Books = {e: [] for e in EDITIONS}
    for r in rows(split):
        for e in EDITIONS:
            books[e].append(text(r.text[e], words_only=False))
    panel = Panel.prepare([q for a in EDITIONS for q in eligible(books, a, excluded)])
    report(books, panel, split)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
