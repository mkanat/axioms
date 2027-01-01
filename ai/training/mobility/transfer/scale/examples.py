"""Rank the six supplied word substitutions against the full prefix vocabulary."""

from __future__ import annotations

import csv
from array import array
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from ai.training.mobility.pg19 import TRAIN
from ai.training.mobility.transfer.scale.generate import LIMITS, vocabulary

PAIRS = (("dog", "cat"), ("jumped", "leaped"), ("fence", "wall"))
TARGETS = dict((*PAIRS, *((b, a) for a, b in PAIRS)))
RULES = ("coverage", "union", "joint_union")
SPAN = 1 << 32
type Row = tuple[set[int], set[int]]
type Score = tuple[int, int]


class Evidence:
    """Retain two neighbor IDs per occurrence in an unsigned 64-bit integer."""

    def __init__(self) -> None:
        """Reserve zero for a missing neighbor at a paragraph boundary."""
        self.ids: dict[str, int] = {}
        self.uses: dict[str, array[int]] = defaultdict(lambda: array("Q"))
        self.tokens = 0

    def observe(self, words: list[str]) -> None:
        """Retain case and punctuation for all origins."""
        self.tokens += len(words)
        ids = [0, *(self.ids.setdefault(w, len(self.ids) + 1) for w in words), 0]
        for i, w in enumerate(words):
            if w.isalpha() and w.islower():
                self.uses[w].append(ids[i] * SPAN + ids[i + 2])

    def row(self, word: str) -> Row:
        """Deduplicate signed positions and complete frames independently."""
        signed: set[int] = set()
        joint: set[int] = set()
        for code in self.uses[word]:
            left, right = divmod(code, SPAN)
            if left:
                signed.add(left)
            if right:
                signed.add(-right)
            if left and right:
                joint.add(code)
        return signed, joint


def scores(a: Row, b: Row) -> tuple[Score, Score, Score]:
    """Keep raw numerators and denominators, including unreduced fractions."""
    n = len(a[0] & b[0])
    m = len(a[1] & b[1])
    return (
        (n, len(a[0])),
        (n, len(a[0]) + len(b[0]) - n),
        (m, len(a[1]) + len(b[1]) - m),
    )


@dataclass
class Rank:
    """Count candidates on either side of a supplied score without breaking ties."""

    target: Score
    higher: int = 0
    equal: int = 0
    band_higher: int = 0
    band_equal: int = 0
    best: Score = (-1, 1)
    leaders: list[str] = field(default_factory=list)

    def add(self, word: str, score: Score, *, matched: bool, partner: bool) -> None:
        """Compare by cross multiplication."""
        n, d = score
        gap = n * self.target[1] - d * self.target[0]
        self.higher += gap > 0
        self.equal += gap == 0
        if matched:
            self.band_higher += gap > 0
            self.band_equal += gap == 0
        if partner:
            return
        delta = n * self.best[1] - d * self.best[0]
        if delta > 0:
            self.best = score
            self.leaders = [word]
        elif delta == 0:
            self.leaders.append(word)


def report(data: Evidence, fixed: set[str]) -> list[list[str | int]]:
    """Rank every other lowercase alphabetic candidate once for each query."""
    rows = {w: data.row(w) for w in TARGETS}
    ranks = {
        a: [Rank(score) for score in scores(rows[a], rows[b])]
        for a, b in TARGETS.items()
    }
    counts = {w: len(v) for w, v in data.uses.items()}
    band: dict[str, int] = defaultdict(int)
    for word, count in counts.items():
        candidate = data.row(word)
        for a, query in rows.items():
            if word == a:
                continue
            matched = counts[a] <= 2 * count and count <= 2 * counts[a]
            band[a] += matched
            for rank, score in zip(ranks[a], scores(query, candidate), strict=True):
                rank.add(word, score, matched=matched, partner=word == TARGETS[a])
    result: list[list[str | int]] = []
    for a, b in TARGETS.items():
        included = counts[a] <= 2 * counts[b] and counts[b] <= 2 * counts[a]
        for rule, rank in zip(RULES, ranks[a], strict=True):
            result.append(
                [
                    data.tokens,
                    a,
                    b,
                    counts[a],
                    counts[b],
                    int(a in fixed),
                    int(b in fixed),
                    rule,
                    *rank.target,
                    len(counts) - 1,
                    1 + rank.higher,
                    rank.higher + rank.equal,
                    band[a],
                    rank.band_higher + 1 if included else "-",
                    rank.band_higher + rank.band_equal if included else "-",
                    *rank.best,
                    " ".join(sorted(rank.leaders)),
                ]
            )
    return result


def main() -> None:
    """Use the same paragraph cutoffs as the held substitution experiment."""
    data = Evidence()
    fixed = vocabulary()
    with (
        TRAIN.open(encoding="utf-8") as source,
        Path(__file__).with_suffix(".tsv").open("w", encoding="utf-8") as output,
    ):
        writer = csv.writer(output, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [
                "tokens",
                "A",
                "B",
                "count_A",
                "count_B",
                "fixed_A",
                "fixed_B",
                "rule",
                "shared",
                "denominator",
                "candidates",
                "first",
                "last",
                "frequency_band",
                "band_first",
                "band_last",
                "rival_shared",
                "rival_denominator",
                "rivals",
            ]
        )
        for limit in LIMITS:
            while data.tokens < limit * 10**6:
                data.observe(next(source).split())
            print("ranking", data.tokens, len(data.uses), flush=True)
            writer.writerows(report(data, fixed))
            output.flush()


if __name__ == "__main__":
    main()
