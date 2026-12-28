"""Check minimality against all possible four-token judgment sheets."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]

from __future__ import annotations

import unittest
from collections import Counter
from functools import reduce
from graphlib import CycleError
from itertools import combinations, product

from ai.inference.experiments.compression.tokens.basis import (
    Fact,
    neighbors,
    reduce_facts,
)
from ai.inference.experiments.compression.tokens.particular import (
    alternative,
    distribution,
    graph,
)
from ai.inference.notes.questions import differences, questions


def _sheets(n: int) -> dict[tuple[int, ...], tuple[int, ...]]:
    """Find all possible answers by direct enumeration of numerical assignments."""
    m = n * (n - 1) // 2
    pairs = questions(n)
    result = {}
    for d in product(range(m), repeat=m):
        if set(d) == set(range(max(d) + 1)):
            answers = tuple((d[i] > d[j]) - (d[i] < d[j]) for i, j in pairs)
            result[answers] = d
    return result


def _can_identify(masks: list[int], budget: int) -> bool:
    """Check whether any subset this size selects only one possible sheet."""
    for first, *rest in combinations(masks, budget):
        allowed = first
        for mask in rest:
            allowed &= mask
        if allowed.bit_count() == 1:
            return True
    return False


class TestBasis(unittest.TestCase):
    """Test logical consequences independently of the reduction algorithm."""

    def test_one_question(self) -> None:
        """Count other answers needed without using paths or a proposed basis."""
        for n in (3, 4):
            sheets = _sheets(n)
            masks: Counter[tuple[int, int]] = Counter()
            for index, sheet in enumerate(sheets):
                for q, answer in enumerate(sheet):
                    masks[(q, answer)] |= 1 << index
            zero_necessary = 0
            pairs = questions(n)
            for sheet, values in sheets.items():
                predictions: Counter[int] = Counter()
                edges = graph(n, values)
                for target, a in enumerate(sheet):
                    wrong = ((1 << len(sheets)) - 1) ^ masks[(target, a)]
                    other = [masks[(q, x)] for q, x in enumerate(sheet) if q != target]
                    i, j = pairs[target]
                    forward = alternative(edges, i, j)
                    reverse = alternative(edges, j, i)
                    if reduce(int.__and__, other, wrong):
                        self.assertFalse(forward or reverse)
                        predictions[0] += 1
                        continue
                    self.assertEqual(bool(forward), a <= 0)
                    self.assertEqual(bool(reverse), a >= 0)
                    for k in range(1, len(other) + 1):
                        if any(
                            not reduce(int.__and__, subset, wrong)
                            for subset in combinations(other, k)
                        ):
                            self.assertEqual(len(forward or reverse) - 1, k)
                            predictions[k] += 1
                            break
                actual, _ = distribution(n, values)
                self.assertEqual(actual, predictions)
                zero_necessary += predictions[0] == 0
            self.assertEqual(zero_necessary, 1 if n == 3 else 57)

    def test_tight_cycle(self) -> None:
        """For every tested size a particular target takes n-1 other answers."""
        for n in range(3, 17):
            pairs = differences(n)
            cycle = [pairs.index((i, i + 1)) for i in range(n - 1)] + [
                pairs.index((0, n - 1))
            ]
            values = [i + n for i in range(len(pairs))]
            for rank, index in enumerate(cycle):
                values[index] = rank
            result = alternative(graph(n, values), cycle[0], cycle[-1])
            self.assertEqual(result, cycle)

    def test_all_sheets(self) -> None:
        """Check sufficiency and rule out every smaller set of premises."""
        for n, count in [(3, 13), (4, 3147)]:
            sheets = _sheets(n)
            self.assertEqual(len(sheets), count)
            pairs = questions(n)
            # Each bit represents one possible complete answer sheet.
            masks: dict[tuple[int, int], int] = {}
            for index, sheet in enumerate(sheets):
                for q, answer in enumerate(sheet):
                    masks[(q, answer)] = masks.get((q, answer), 0) | (1 << index)
            sizes: Counter[int] = Counter()
            for sheet, d in sheets.items():
                small = reduce_facts(n, neighbors(n, d))
                k = len(small.facts)
                sizes[k] += 1
                self.assertFalse(
                    _can_identify([masks[(q, a)] for q, a in enumerate(sheet)], k - 1)
                )
                # Discard the original distances and all nonretained facts.
                restored = reduce_facts(n, small.facts)
                self.assertCountEqual(restored.facts, small.facts)
                generated = restored.ranks()
                for (i, j), answer in zip(pairs, sheet, strict=True):
                    self.assertEqual(restored.compare(i, j), answer)
                    self.assertEqual(restored.compare(j, i), -answer)
                    self.assertEqual(
                        (generated[i] > generated[j]) - (generated[i] < generated[j]),
                        answer,
                    )
                    path = restored.proof(i, j)
                    start, end = (j, i) if answer > 0 else (i, j)
                    self.assertEqual(path[0].first, start)
                    self.assertEqual(path[-1].second, end)
                    self.assertEqual(all(f.equal for f in path), answer == 0)
                    for f in path:
                        self.assertEqual(f.first, start)
                        if f not in small.facts:
                            self.assertTrue(f.equal)
                            self.assertIn(
                                Fact(f.second, f.first, equal=True), small.facts
                            )
                        start = f.second
            self.assertEqual(sizes, {2: 13} if n == 3 else {5: 2829, 6: 300, 8: 18})

    def test_cross_anchor_proof(self) -> None:
        """Use B and C's answers to infer A's answer, leaving D open."""
        # AB < BC = AC, in lexicographic order AB AC AD BC BD CD.
        facts = [Fact(0, 3), Fact(1, 3, equal=True)]
        small = reduce_facts(4, facts)
        self.assertEqual(small.compare(0, 1), -1)
        self.assertEqual(small.proof(1, 0), [facts[0], Fact(3, 1, equal=True)])
        self.assertIsNone(small.compare(0, 2))
        with self.assertRaisesRegex(ValueError, "undetermined"):
            small.proof(0, 2)

    def test_malformed(self) -> None:
        """Reject illegal questions and contradictions, even via ties."""
        for bad in [Fact(0, 5), Fact(0, 0), Fact(-1, 1), Fact(0, 6)]:
            with self.assertRaisesRegex(ValueError, "incident"):
                reduce_facts(4, [bad])
        with self.assertRaises(CycleError):
            reduce_facts(3, [Fact(0, 1), Fact(1, 2), Fact(2, 0, equal=True)])
        with self.assertRaises(CycleError):
            reduce_facts(3, [Fact(0, 1), Fact(1, 2), Fact(2, 0)])


if __name__ == "__main__":
    unittest.main()
