"""Use the signed position matrix to decide which pair to separate."""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from typing import TYPE_CHECKING, override

from ai.training.questions.discover import MIN_MOVE, rows
from ai.training.questions.panel import WORK, evaluate, pool, priority
from ai.training.questions.revision import Revision
from ai.training.questions.study import predict

if TYPE_CHECKING:
    from ai.training.questions.panel import Item, Words
    from ai.training.questions.run import Observations

RULES = ("after", "raw", "seen", "lost", "gained", "peak", "unsigned", "signed")
SIZE = 240


class Matrix:
    """Observe the same pairs at +1 and at all other distances within each row."""

    def __init__(self, samples: list[Words], *, train: bool = True) -> None:
        """Index only requested pairs, never using query positions as observations."""
        self.index: dict[str, dict[str, Counter[int]]] = {}
        for sample in samples:
            if len(sample) < 4 or sample[-1] != "?":
                continue
            h, *inside = sample[:-1]
            for i in range(1, len(inside)):
                left, right = inside[i - 1 : i + 1]
                for x, y in ((left, h), (h, right), (left, right)):
                    self.index.setdefault(x, {})[y] = Counter()
                    self.index.setdefault(y, {})[x] = Counter()
        if train:
            for words, _ in rows(".", "full"):
                self.observe(words)

    def observe(self, words: Words) -> None:
        """Record distinct positions of repeated Masses separately."""
        for i, x in enumerate(words):
            if x in self.index:
                table = self.index[x]
                for j in range(i + 1, len(words)):
                    y = words[j]
                    if y in table:
                        table[y][j - i] += 1

    def support(self, x: str, y: str, rule: str) -> Fraction:
        """Compare the count at +1 with the largest observed column for this pair."""
        forward = self.index[x][y]
        if rule == "raw":
            return Fraction(forward[1])
        if rule == "seen":
            return Fraction(bool(forward[1]))
        if rule == "unsigned":
            forward = self.index[y][x] + forward
        peak = max(forward.values(), default=0)
        if rule == "signed":
            peak = max(peak, max(self.index[y][x].values(), default=0))
        return Fraction(forward[1], peak or 1)

    def acquired(self, left: str, h: str, right: str, rule: str) -> Fraction:
        """Calculate the two gains separately from the adjacency that disappears."""
        return self.support(left, h, rule) + self.support(h, right, rule)

    def openings(
        self, question: Words, book: Observations, rule: str
    ) -> list[tuple[Fraction, Fraction, int]]:
        """Compare the two gained adjacencies and the one that would be removed."""
        h = question[0]
        rest = question[1:-1]
        options = []
        for p in range(1, len(rest)):
            left, right = rest[p - 1 : p + 1]
            acquired = self.acquired(left, h, right, rule)
            lost = self.support(left, right, rule)
            delta = Fraction(0)
            if rule not in {"after", "lost"}:
                delta += acquired
            if rule not in {"after", "gained"}:
                delta -= lost
            n = book.after[right]
            observed = Fraction(n, book.usage[right]) if n >= MIN_MOVE else Fraction(0)
            options.append((delta, observed, -p))
        return options

    def restore(self, question: Words, book: Observations, rule: str) -> Words:
        """Separate the pair with the greatest increase in position support."""
        p = -max(self.openings(question, book, rule))[-1]
        rest = question[1:-1]
        return (*rest[:p], question[0], *rest[p:], ".")


class Fresh(Revision):
    """Resample after the previous panels' selection cutoffs."""

    def __init__(self) -> None:
        """Preserve the first procedures and collect the required matrix entries."""
        super().__init__()
        self.queries = self.remaining()
        self.matrix = Matrix(
            [tuple(w.casefold() for w in q.text) for q in self.queries]
        )

    def remaining(self) -> list[Item]:
        """Select disjoint groups beyond the earlier cutoffs."""
        limits = {"ask": b"", "tell": b""}
        old = set()
        for name in ("test", "challenge", "revision"):
            with (WORK / f"full-{name}.tsv").open(encoding="utf-8") as stream:
                next(stream)
                for line in stream:
                    uid, direction, _, group, *_ = line.split("\t")
                    old.add(group)
                    if (name, direction) in {
                        ("challenge", "ask"),
                        ("revision", "tell"),
                    }:
                        limits[direction] = max(limits[direction], priority(uid))
        items = []
        for name, ranked in pool("test").items():
            candidates = []
            for q in ranked:
                if priority(q.uid) <= limits[name] or q.group in old:
                    continue
                label = self.label(q)
                if label == "joined" or (
                    label == "reverse" and q.text[0].casefold() not in self.book.ends
                ):
                    candidates.append(q)
            print(name, len(candidates), "available after cutoffs")
            if len(candidates) < SIZE:
                raise ValueError("Insufficient fresh cases")
            candidates.sort(key=lambda item: priority("fresh/" + item.uid))
            items.extend(candidates[:SIZE])
        return items

    @override
    def outputs(self, words: Words) -> dict[str, Words]:
        """Test the new return positions only where a simple movement is requested."""
        tests = super().outputs(words)
        results = {
            k: tests[k]
            for k in (
                "joint",
                "again",
                "checked",
                "pooled",
                "letters",
                "right",
                "edges",
            )
        }
        folded = tuple(w.casefold() for w in words)
        for rule in RULES:
            results[rule] = (
                self.matrix.restore(folded, self.book, rule)
                if words[-1] == "?"
                else results["letters"]
            )
        return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    args = parser.parse_args()
    methods = Fresh()
    if not args.collect:
        predict(methods.queries, methods, WORK / "full-fresh.tsv")
    evaluate("fresh", methods.queries, collect=args.collect)
