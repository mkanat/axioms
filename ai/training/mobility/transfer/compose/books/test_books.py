"""Controls for signed novelty, the unchanged word map and blinded items."""

from __future__ import annotations

from collections import Counter

from ai.training.mobility.transfer.compose.books.generate import best_triple, mapping
from ai.training.mobility.transfer.compose.books.run import outcome, packs, selected
from ai.training.mobility.transfer.compose.test_run import check


def test_offsets() -> None:
    """Reject the exact signed gap and keep reversed or different distances."""
    pairs = [[0] * 3 for _ in range(3)]
    changes = {1: 0, 2: 1, 6: 2}
    pairs[1][0] = 1 | (1 << 1)
    pairs[0][2] = 1 | (1 << 4)
    row = best_triple("title", 0, changes, pairs)
    if row is None:
        raise AssertionError("The reverse direction must remain distinct")
    check(row.apart, 4)
    pairs[0][2] |= 1 << 5
    check(best_triple("title", 0, changes, pairs), None)


def test_panel() -> None:
    """Each document gets one row, and each pair of readers one variant per row."""
    sample = selected()
    check(len({c.doc for c in sample}), 600)
    fixed = mapping()
    check(fixed["leaped"], "jumped")
    check(fixed["jumped"], "leaped")
    counts = Counter()
    for _, pack in packs(sample):
        check(len({c.doc for c, _ in pack}), 150)
        for c, m in pack:
            counts[(c.doc, m)] += 1
            a, b, d = c.edits
            check(min(b - a, d - b), 1)
            check(len({c.original[i] for i in c.edits}), 3)
            check(
                sum(
                    a != b
                    for a, b in zip(c.original, c.sentence(m).split(), strict=True)
                ),
                m.bit_count(),
            )
    check(len(counts), 4200)
    check(set(counts.values()), {1})


def test_outcome() -> None:
    """A failed combination is decisive even if a second one is uncertain."""
    scores = dict.fromkeys(range(1, 8), "P")
    check(outcome(scores), "success")
    scores[3] = "U"
    check(outcome(scores), "uncertain")
    scores[7] = "F"
    check(outcome(scores), "failure")
    scores[1] = "U"
    check(outcome(scores), "outside")


if __name__ == "__main__":
    test_offsets()
    test_panel()
    test_outcome()
