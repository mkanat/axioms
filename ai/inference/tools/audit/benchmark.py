"""Measure which proofs separate ranking lists miss on seeded random splits."""

from __future__ import annotations

from random import Random
from typing import NamedTuple

from ai.inference.heuristic.examples.similarity import (
    Closure,
    compare,
    differences,
    questions,
)
from ai.inference.tools.audit.audit import Index, Row

N = 24
LABELS = {-1: "left", 0: "equal", 1: "right"}


class Question(NamedTuple):
    """A row and its two pair indices in the reference implementation."""

    row: Row
    i: int
    j: int

    def known(self, local: list[Closure]) -> bool:
        """Check whether the comparison follows from one anchor alone."""
        anchor, x, y = self.key()
        return local[anchor].answer(x, y) is not None

    def key(self) -> tuple[int, int, int]:
        """Normalize alternatives for duplicate detection."""
        x, y = int(self.row.left), int(self.row.right)
        return int(self.row.anchor), min(x, y), max(x, y)


def _cases(rng: Random) -> list[Question]:
    pairs = differences(N)
    ranks = rng.sample(range(len(pairs)), len(pairs))
    cases: list[Question] = []
    for i, j in questions(N):
        x, y = pairs[i], pairs[j]
        (anchor,) = set(x) & set(y)
        a, b = sum(x) - anchor, sum(y) - anchor
        answer = compare(ranks[i], ranks[j])
        row = Row(str(anchor), str(a), str(b), LABELS[answer])
        cases.append(Question(row, i, j))
    return cases


def _replay(train: list[Row], row: Row, proof: list[int]) -> None:
    current, target = row.pairs(local=False)
    if row.answer == "right":
        current, target = target, current
    for record in proof:
        step = train[record - 1]
        start, stop = step.pairs(local=False)
        if step.answer == "right":
            start, stop = stop, start
        if start != current:
            raise ValueError("broken proof")
        current = stop
    if current != target:
        raise ValueError("incorrect conclusion")


def trial(seed: int) -> tuple[int, int, int, int]:
    """Compare direct reuse, per-anchor closure, and global closure."""
    rng = Random(seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - replicate splits
    local = [Closure(N) for _ in range(N)]
    full = Closure(len(differences(N)))
    train: list[Row] = []
    test: list[Question] = []
    seen: set[tuple[int, int, int]] = set()
    for q in _cases(rng):
        if rng.random() < 0.25:
            train.append(q.row)
            answer = -1 if q.row.answer == "left" else 1
            local[int(q.row.anchor)].record(int(q.row.left), int(q.row.right), answer)
            full.record(q.i, q.j, answer)
            seen.add(q.key())
        else:
            test.append(q)

    index = Index(train)
    direct = single = joint = 0
    for q in test:
        direct += q.key() in seen
        single += q.known(local)
        expected = full.answer(q.i, q.j)
        answer, proof = index.infer(q.row)
        if answer != (LABELS[expected] if expected is not None else None):
            raise ValueError("mismatch with global transitive closure")
        if answer is not None:
            _replay(train, q.row, proof)
            joint += 1
    return len(test), direct, single, joint


if __name__ == "__main__":
    print("seed test direct single joint")
    for n in range(5):
        print(n, *trial(n))
