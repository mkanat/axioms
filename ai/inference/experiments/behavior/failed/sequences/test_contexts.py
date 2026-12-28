"""Check contextual proofs by exhaustive enumeration and replay the weight edits."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]

from __future__ import annotations

import io
import json
import unittest
from collections import Counter
from contextlib import redirect_stdout
from itertools import combinations, permutations, product
from pathlib import Path

from ai.inference.experiments.behavior.failed.sequences.audit import (
    PHRASE,
    QUESTIONS,
    Query,
    answers,
    replay,
)
from ai.inference.experiments.behavior.failed.sequences.contexts import (
    deduce,
    paths,
    trial,
)
from ai.inference.experiments.behavior.failed.sequences.texts import FOX
from ai.inference.experiments.behavior.failed.sequences.trial import exact, sign


def coefficients(proof: tuple[Query, ...]) -> Counter[int]:
    """Expand the sum directly as a linear form on log probabilities."""
    result = Counter[int]()
    for m, x, y, z in proof:
        result[m | x | y] += 1
        result[m | x | z] -= 1
        result[m | y] -= 1
        result[m | z] += 1
    return result


def enumerate_shortest(
    y: tuple[int, ...], z: tuple[int, ...]
) -> set[tuple[Query, ...]]:
    """At the lower bound each cross term must occur exactly once."""
    n = 2 + len(y) + len(z)
    goal = coefficients((Query(0, 3, sum(y), sum(z)),))
    valid = set[tuple[Query, ...]]()
    for p, q in product(permutations(z), repeat=2):
        choices = []
        for i, perm in ((1, p), (2, q)):
            for j, k in zip(y, perm, strict=True):
                choices.append(
                    [Query(m, i, j, k) for m in range(1 << n) if not m & (i | j | k)]
                )
        for proof in product(*choices):
            if coefficients(proof) == goal:
                valid.add(tuple(sorted(proof)))
    return valid


class TestContexts(unittest.TestCase):
    """Compare the two ways of splitting a group with all shortest identities."""

    def test_exact(self) -> None:
        """Check all shortest proofs and remove a premise in each case."""
        for y, z, count in [((4,), (8,), 2), ((4, 8), (16, 32), 40)]:
            target = Query(0, 3, sum(y), sum(z))
            actual = {tuple(sorted(p)) for p in paths(target)}
            self.assertEqual(len(actual), count)
            self.assertEqual(actual, enumerate_shortest(y, z))
            for proof in actual:
                self.assertTrue(all(q.individual() for q in proof))
                self.assertEqual(len(proof), 2 * len(y))
                for v in (-1, 0, 1):
                    facts = dict.fromkeys(proof, v)
                    result = deduce(target, facts)
                    if result is None:
                        self.fail("A shortest proof was missed")
                    self.assertEqual(result[0], v)
                    del facts[proof[-1]]
                    self.assertIsNone(deduce(target, facts))

    def test_scores(self) -> None:
        """Keep an earlier deletion, reject overlapping words and handle ties."""
        target = Query(1, 6, 24, 96)
        for proof in paths(target):
            self.assertEqual(coefficients(proof), coefficients((target,)))
        for q in (
            Query(0, 3, 1, 4),
            Query(0, 3, 12, 16),
            Query(1, 3, 4, 8),
            Query(0, 7, 8, 16),
        ):
            with self.assertRaises(ValueError):
                paths(q)
        constant = {i: -i.bit_count() for i in range(1 << 7)}
        for size in (1, 2):
            counts = trial(7, constant, size)
            self.assertEqual(counts["deduced"], counts["phrase questions"])

    def test_contrasting_endings(self) -> None:
        """Read a proof in either order and a case where both paths fail."""
        records = json.loads(
            Path(__file__).with_name("smol-fox.json").read_text(encoding="utf-8")
        )
        for word, want, first in [
            ("squirrel", 1, 4),
            ("obscured", -1, 2),
            ("jumped", None, 0),
        ]:
            scores = exact(records[FOX + " " + word])
            facts = {q: sign(q.difference(scores)) for p in paths(PHRASE) for q in p}
            result = deduce(PHRASE, facts)
            if result is None:
                self.assertIsNone(want)
                continue
            self.assertEqual(result[1][0].x, first)
            self.assertEqual(result[0], want)
            self.assertEqual(result[0], sign(PHRASE.difference(scores)))


class TestAudit(unittest.TestCase):
    """Compare all questions and check the distinction between gains and odds."""

    def test_coverage(self) -> None:
        """Check question counts, including the orders with ties."""
        self.assertEqual(len(set(QUESTIONS)), 375)
        self.assertEqual(sum(q.individual() for q in QUESTIONS), 120)
        self.assertEqual(sum(q.balanced() for q in QUESTIONS), 205)
        self.assertEqual(
            Counter(q.removed.bit_count() for q in QUESTIONS), {0: 195, 1: 150, 2: 30}
        )
        with self.assertRaises(ValueError):
            answers({}, ())
        row = {i: float(-i.bit_count()) for i in range(31)}
        sheet = answers(row, ())
        self.assertEqual(sheet.orders, (0,) * 150)
        self.assertEqual(sheet.choices, (0,) * 375)
        self.assertEqual(sheet.prior, (0,) * 10)

    def test_unseen_bias(self) -> None:
        """Reverse a next-token decision without changing any interaction."""
        # Adding a per-word term leaves even the numerical contrasts unchanged.
        # Keep the initial order and reverse the preference after the first word.
        retained = {
            31 ^ m: -20 * m.bit_count() + int(bool(m & 8)) + 2 * int((m & 17) == 17)
            for m in range(1, 32)
        }
        shifted = {m: v + 2 * int(not m & 8) for m, v in retained.items()}
        for q in QUESTIONS:
            self.assertEqual(q.difference(retained), q.difference(shifted))
        before, after = [
            answers({k: float(v) for k, v in d.items()}, ())
            for d in (retained, shifted)
        ]
        self.assertEqual(before.prior, after.prior)
        self.assertEqual(before.orders, after.orders)
        self.assertFalse(before.changes(after))
        self.assertEqual((before.next_word, after.next_word), (-1, 1))

    def test_models(self) -> None:
        """Check the archived interventions and the odds identity on each one."""
        path = Path(__file__).with_name("effects.json")
        with redirect_stdout(io.StringIO()):
            replay(path)
        saved = json.loads(path.read_text(encoding="utf-8"))
        for group in saved.values():
            for obs in group.values():
                r = exact(obs["scores"])
                for i, j in combinations(range(1, 5), 2):
                    # Keep any subset of the earlier positions as the prefix.
                    a, b = 1 << i, 1 << j
                    for prefix in range(1, a):
                        keep = prefix | a | b
                        q = Query(31 ^ keep, prefix, a, b)
                        odds = r[31 ^ (prefix | a)] - r[31 ^ (prefix | b)]
                        initial = r[31 ^ a] - r[31 ^ b]
                        self.assertEqual(q.difference(r), odds - initial)
