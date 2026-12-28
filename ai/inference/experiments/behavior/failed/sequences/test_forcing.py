"""Test what follows from individual questions without assuming distance values."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]

from __future__ import annotations

import unittest
from collections import defaultdict
from itertools import combinations, product
from random import Random
from typing import TYPE_CHECKING

from ai.inference.experiments.behavior.failed.sequences.forcing import (
    Form,
    comparison,
    drawings,
    forced,
    search,
    shortest,
)
from ai.inference.experiments.compression.tokens.basis import (
    Fact,
    incident,
    neighbors,
    reduce_facts,
)
from ai.inference.experiments.compression.tokens.reduce import satisfies

if TYPE_CHECKING:
    from ai.inference.experiments.compression.tokens.basis import Basis


def sign(x: int) -> int:
    """Use all three possible answers, including equality."""
    return (x > 0) - (x < 0)


def four() -> dict[tuple[int, ...], set[int]]:
    """Independently determine possible midpoint answers within each answer sheet."""
    questions = [pair for row in incident(4) for pair in combinations(row, 2)]
    result = defaultdict[(tuple[int, ...], set[int])](set)
    for levels in product(range(6), repeat=6):
        if len(set(levels)) != max(levels) + 1:
            continue
        sheet = tuple(sign(levels[j] - levels[i]) for i, j in questions)
        # All spacings are positive. A linear expression has each possible
        # strict sign if one spacing alone gives that sign. A gap of 21 beats
        # the total contribution of four ordinary ranks in [0, 5].
        for i in range(max(levels) + 1):
            _, ac, ad, bc, bd, _ = (v + 20 * (v > i) for v in levels)
            result[sheet].add(sign(ad + bd - ac - bc))
    return dict(result)


class TestForcing(unittest.TestCase):
    """Check certificates, alternative drawings, and the best possible count."""

    def check_open(self, basis: Basis, form: Form) -> None:
        """Verify distinct Euclidean completions and every supplied answer."""
        for values, expected in zip(drawings(basis, form), (1, 0, -1), strict=True):
            self.assertTrue(satisfies(basis, values))
            self.assertEqual(sign(form.value(values)), expected)
            self.assertGreater(min(values), (basis.n - 1) * (max(values) - min(values)))

    def test_every_four_word_sheet(self) -> None:
        """Try every possible set of twelve individual answers, including ties."""
        form = comparison(4, (0, 1), (2,), (3,))
        questions = [pair for row in incident(4) for pair in combinations(row, 2)]
        sheets = four()
        agreement = extra = open_questions = 0
        for sheet, possible in sheets.items():
            facts = [
                Fact(j, i) if a < 0 else Fact(i, j, equal=a == 0)
                for (i, j), a in zip(questions, sheet, strict=True)
            ]
            basis = reduce_facts(4, facts)
            if len(possible) == 1:
                self.assertEqual(forced(basis, form), next(iter(possible)))
                # Questions 2 and 5 compare C and D from A and B.
                if sheet[2] * sheet[5] < 0:
                    extra += 1
                else:
                    agreement += 1
            else:
                open_questions += 1
                self.assertEqual({-1, 1} & possible, {-1, 1})
                self.assertIsNone(forced(basis, form))
                self.check_open(basis, form)
        self.assertEqual(len(sheets), 3147)
        self.assertEqual((agreement, extra, open_questions), (2169, 124, 854))

    def test_tight_count(self) -> None:
        """Realize the theoretical minimum for either strict side and for ties."""
        for h, k in product((1, 2, 4, 8), repeat=2):
            if h == k == 1:
                continue
            n = h + 2 * k
            form = comparison(
                n, tuple(range(h)), tuple(range(h, h + k)), tuple(range(h + k, n))
            )
            for answer in (-1, 0, 1):
                facts = shortest(h, k, answer)
                saving = h * (k - 1) // 2 if h <= k else 0
                self.assertEqual(len(facts), h * k + k * (k - 1) - saving)
                if h == k:
                    self.assertCountEqual(
                        [i for f in facts for i in f[:2]], form.minus + form.plus
                    )
                basis = reduce_facts(n, facts)
                self.assertEqual(forced(basis, form), answer)
                with self.assertRaises(ValueError):
                    drawings(basis, form)
                for i in range(len(facts)):
                    less = reduce_facts(n, facts[:i] + facts[i + 1 :])
                    self.assertIsNone(forced(less, form))

    def test_sparse(self) -> None:
        """Check arbitrary partial answers against actual points on a line."""
        rng = Random(738)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible samples
        for h, k in product((1, 2, 4), repeat=2):
            n = h + 2 * k
            groups = (tuple(range(h)), tuple(range(h, h + k)), tuple(range(h + k, n)))
            form = comparison(n, *groups)
            for _ in range(25):
                values = rng.sample(range(-25, 26), n)
                distances = [(i - j) ** 2 for i, j in combinations(values, 2)]
                x, y, z = [
                    sum(values[i] for i in group) * (h * k // len(group))
                    for group in groups
                ]
                actual = sign((x - z) ** 2 - (x - y) ** 2)
                self.assertEqual(sign(form.value(distances)), actual)
                facts = neighbors(n, distances)
                basis = reduce_facts(
                    n, rng.sample(facts, rng.randrange(len(facts) + 1))
                )
                answer = forced(basis, form)
                if answer is None:
                    self.check_open(basis, form)
                else:
                    self.assertEqual(answer, actual)
                    test = form if actual >= 0 else form.reversed()
                    pairs = search(basis, test).pairs
                    self.assertIsNotNone(pairs)
                    if pairs is not None:
                        self.assertCountEqual([a for a, _ in pairs], test.minus)
                        self.assertCountEqual([b for _, b in pairs], test.plus)
                        for a, b in pairs:
                            self.assertIn(basis.compare(a, b), {-1, 0})

    def test_reassignment(self) -> None:
        """The first legal pairing blocks a later term and must be changed."""
        basis = reduce_facts(4, [Fact(0, 2), Fact(0, 1), Fact(4, 2)])
        form = Form((2, 1), (0, 4))
        self.assertEqual(search(basis, form).pairs, ((4, 2), (0, 1)))
        self.assertEqual(forced(basis, form), 1)

    def test_order_only(self) -> None:
        """Check a fixed Ordering that admits all three outcomes for the pair."""
        form = comparison(4, (1, 2), (0,), (3,))
        for distance, want in [(105, -1), (106, 0), (107, 1)]:
            values = [104, 102, 103, 101, distance, 100]
            self.assertIsNone(form.from_order(values))
            self.assertEqual(sign(form.value(values)), want)
        self.assertEqual(form.from_order([1] * 6), 0)
        self.assertEqual(form.from_order([1, 1, 1, 1, 2, 1]), 1)

    def test_invalid(self) -> None:
        """Reject overlapping groups, unbalanced groups and unknown individuals."""
        for alternatives in [
            ((0,), (2,)),
            ((3,), (4, 5)),
            ((3,), (12,)),
            ((2, 3, 4), (5, 6, 7)),
        ]:
            with self.assertRaises(ValueError):
                comparison(8, (0, 1), *alternatives)
        with self.assertRaises(ValueError):
            shortest(3, 2, 1)
        with self.assertRaises(ValueError):
            forced(reduce_facts(4, []), Form((2,), (0, 1)))
