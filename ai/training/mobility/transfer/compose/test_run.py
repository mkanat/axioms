"""Small controls for joint frames, blinding and the conditional test."""

from __future__ import annotations

from math import isclose

from ai.training.mobility.transfer.compose.recheck import classify, inputs
from ai.training.mobility.transfer.compose.run import Case, learn, limit, packs, tail


def check(actual: object, expected: object) -> None:
    """Show the discrepancy on failure."""
    if actual != expected:
        raise AssertionError(f"Expected {expected}, got {actual}")


def test_joint_observations() -> None:
    """Keep identical marginals with permuted partners separate."""
    train = []
    for i in range(5):
        for word in ("red", "blue", "gray"):
            j = (i + int(word == "gray")) % 5
            train.extend([[str(i), word, str(j)]] * 10)
    check(learn(train), {"red": ("blue", 1.0), "blue": ("red", 1.0)})


def test_subsets() -> None:
    """Check all edits including repeated positions and a duplicate row."""
    before = ["the", "red", "dog", "saw", "the", "bird", "."]
    after = ["a", "pink", "cat", "saw", "a", "duck", "."]
    case = Case("test", 0, "doc", (0, 1, 5), before, after, (), ())
    check(case.sentence(5), "a red dog saw the duck .")
    check(case.sentence(7), "a pink dog saw the duck .")
    variants = {case.sentence(i) for i in range(1, 8)}
    check(len(variants), 7)
    check(case.sentence(0) in variants, expected=False)
    blinded = [sentences for _, sentences in packs([case, case], [])]
    check({s for pack in blinded for s in pack}, variants)
    check(sum(map(len, blinded)), 7)


def test_sensitivity() -> None:
    """Only count failed combinations after the three singles have passed."""
    case = Case("test", 1, "doc", (0, 1, 2), list("abc"), list("xyz"), (), ())
    panel = inputs([case])
    check(len({key[0] for key in panel}), 7)
    labels = dict.fromkeys(panel.values(), "P")
    check(classify(case, labels), "passed")
    labels[case.sentence(3)] = "U"
    check(classify(case, labels), "uncertain")
    labels[case.sentence(7)] = "F"
    check(classify(case, labels), "failed")
    labels[case.sentence(1)] = "F"
    check(classify(case, labels), "outside")


def test_power() -> None:
    """Check exact critical counts on both sides and invert one tail."""
    check(tail(320, 8, 0.05) <= 0.025, expected=True)
    check(tail(320, 9, 0.05) > 0.025, expected=True)
    check(1 - tail(320, 24, 0.05) <= 0.025, expected=True)
    check(1 - tail(320, 23, 0.05) > 0.025, expected=True)
    check(tail(320, 8, 0.01) > 0.99, expected=True)
    check(1 - tail(320, 24, 0.1) > 0.92, expected=True)
    check(isclose(limit(10, 0, 0.025), 1 - 0.025**0.1), expected=True)


if __name__ == "__main__":
    test_joint_observations()
    test_subsets()
    test_power()
    test_sensitivity()
