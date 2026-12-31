"""Select demonstration triples from B, then align answers from A to B."""

from __future__ import annotations

from collections import Counter
from itertools import chain
from random import Random
from typing import TYPE_CHECKING

from ai.training.allpairs.questions.observe import (
    NAMES,
    OUT,
    QUESTIONS,
    ROOT,
    decisions,
    matched,
    sign,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.allpairs.questions.observe import Matrix, Pair

DEST = ROOT / "allpairs/purpose"
DIRECT, FLANKS, BACK, WIDE = (
    NAMES.index(s) for s in ("at+1", "share-1,+1", "at-2", "share-2,+2")
)
CHECK = (DIRECT, FLANKS, BACK, WIDE)
SEEDS = range(32)
SIZES = (1, 4, 16, 64)
ABSTAIN = -1


def inputs() -> tuple[list[str], list[int], list[Pair], list[Pair]]:
    """Read just the vocabulary and counts and check both pools."""
    rows = [line.split() for line in (OUT / "choices.tsv").read_text().splitlines()]
    words = [row[0] for row in rows]
    counts = [int(row[1]) for row in rows]
    pairs = matched(counts)
    if len({words[i] for i in chain.from_iterable(pairs)}) != 2 * len(pairs):
        raise ValueError("Mass reuse")
    return words, counts, pairs[::2], pairs[1::2]


def matrix(n: int, half: int) -> Matrix:
    """Read one set of precomputed question observations."""
    data = [bytearray((OUT / f"{half}.{q}").read_bytes()) for q in range(14)]
    if any(len(row) != n * n for row in data):
        raise ValueError("Wrong dimensions")
    return data


def triples(pairs: list[Pair], n: int) -> Iterator[Pair]:
    """Emit oriented flat cell addresses, skipping self comparisons."""
    i = 0
    for x in chain.from_iterable(pairs):
        for y, z in pairs:
            if x not in {y, z}:
                a, b = n * x + y, n * x + z
                yield (b, a) if i % 2 else (a, b)
                i += 1


def decks(rows: list[list[int]]) -> Iterator[tuple[str, list[int]]]:
    """Generate all prefix sequences without access to demonstrations."""
    balance = [min(row.count(1), row.count(-1)) for row in rows]
    conflict = {i for i, row in enumerate(rows) if row[DIRECT] * row[FLANKS] == -1}
    print(
        "cards",
        len(rows),
        "conflict",
        len(conflict),
        "balance",
        sorted(Counter(balance).items()),
    )
    k = max(SIZES)
    if len(conflict) < k:
        raise ValueError("Too few conflicts")
    for seed in SEEDS:
        order = list(range(len(rows)))
        Random(seed).shuffle(order)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
        yield "uniform", order[:k]
        yield "conflict", [i for i in order if i in conflict][:k]
        yield "split", sorted(order, key=balance.__getitem__, reverse=True)[:k]


def select(answers: list[int], rows: list[list[int]], omit: int = ABSTAIN) -> int:
    """Align to one unique, positively supported comparison or abstain."""
    scores = [
        sum(a * v for a, v in zip(answers, col, strict=True))
        for col in zip(*rows, strict=True)
    ]
    if omit != ABSTAIN:
        scores[omit] = 0
    best = max(scores)
    return scores.index(best) if best > 0 and scores.count(best) == 1 else ABSTAIN


def variants(
    q: int, answers: list[int], rows: list[list[int]]
) -> Iterator[tuple[str, int]]:
    """Compare full evidence to altered series and the restricted menu."""
    yield "route", select(answers, rows)
    yield "majority", len(NAMES) + 1 + sign(sum(answers))
    if len(rows) == max(SIZES):
        yield "omit", select(answers, rows, q)
        yield "swap", select([-a for a in answers], rows)
        yield (
            "noise",
            select([-a if i % 4 == 3 else a for i, a in enumerate(answers)], rows),
        )
        yield "rotate", select(answers[1:] + answers[:1], rows)


def main() -> None:
    """Save routes before evaluation."""
    words, _, pairs, _ = inputs()
    n = len(words)
    cells = list(triples(pairs, n))
    b = matrix(n, 1)
    rows = [decisions(b, i, j) for i, j in cells]
    chosen = list(decks(rows))
    a = matrix(n, 0)
    DEST.mkdir(parents=True, exist_ok=True)
    with (DEST / "routes.txt").open("w") as f:
        for kind, indices in chosen:
            labels = [decisions(a, *cells[i]) for i in indices]
            for k in SIZES:
                deck = [rows[i] for i in indices[:k]]
                for q in QUESTIONS:
                    answers = [v[q] for v in labels[:k]]
                    for how, r in variants(q, answers, deck):
                        print(kind, k, q, how, r, k - answers.count(0), file=f)


if __name__ == "__main__":
    main()
