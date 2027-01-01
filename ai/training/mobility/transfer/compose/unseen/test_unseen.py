"""Exercise the distance-free exclusion and audit every chosen combination."""

from __future__ import annotations

from collections import Counter
from itertools import combinations

from ai.training.mobility.transfer.compose.run import rows
from ai.training.mobility.transfer.compose.test_run import check
from ai.training.mobility.transfer.compose.unseen.coverage import find, index, prefix
from ai.training.mobility.transfer.compose.unseen.run import bounds, packs, selected


def test_pairs() -> None:
    """Reverse order, different case, duplicates and intervening distance matter."""
    fixed: dict[str, str] = dict(zip("abcd", "xyzz", strict=True))
    training = [["y", *(["other"] * 100), "x"], ["z"], ["Y", "z"]]
    source = index("example", fixed, training, set())
    check(find(source, "t", 0, list("abc"), b""), None)
    repeat = find(source, "t", 0, list("acd"), b"")
    if repeat is None:
        raise AssertionError("Two z tokens in different rows cannot witness z z")
    check(repeat.different, None)
    check(find(source, "t", 0, list("aad"), b""), None)
    training.append(["z", "z"])
    source = index("example", fixed, training, set())
    check(find(source, "t", 0, list("acd"), b""), None)


def test_panel() -> None:
    """Audit reader assignment and check the three pairs against raw training rows."""
    sample = selected()
    counts: Counter[tuple[str, str, str | int]] = Counter()
    for name, pack in packs(sample):
        check(len(pack), 151)
        for c, m in pack:
            counts[(c.split, c.doc, m)] += 1
            counts[(c.split, c.doc, name[1])] += 1
    check(len(counts), 8456)
    check(set(counts.values()), {1})
    for study, training, n in (("brown", rows("train"), 600), ("books", prefix(), 4)):
        panel = [c for c in sample if c.split == study]
        check(len(panel), n)
        obligations = set()
        for c in panel:
            i, j, k = c.edits
            check(min(j - i, k - j) == 1, expected=study == "brown")
            obligations.update(
                frozenset((c.changed[a], c.changed[b]))
                for a, b in combinations(c.edits, 2)
            )
        targets = set().union(*obligations)
        for row in training:
            if any(
                frozenset(pair) in obligations
                for pair in combinations(targets.intersection(row), 2)
            ):
                raise AssertionError("Pair found in training")


def test_bounds() -> None:
    """An unknown single can remove a row, an unknown double cannot."""
    accepted = dict.fromkeys(range(1, 8), "P")
    failed = accepted | {7: "F"}
    cases = [
        accepted,
        failed,
        accepted | {3: "U"},
        accepted | {1: "U"},
        failed | {1: "U"},
        failed | {2: "F"},
    ]
    check(bounds(cases), ((1, 4), (3, 4)))


if __name__ == "__main__":
    test_bounds()
    test_pairs()
    test_panel()
