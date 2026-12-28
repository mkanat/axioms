"""Check the inference rules independently of the neural networks."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library tests.
from __future__ import annotations

from itertools import combinations, product
from pathlib import Path
from unittest import TestCase

from ai.inference.experiments.behavior.failed.judgments.analyze import (
    possible,
    read,
    rules,
    triangles,
)
from ai.inference.experiments.behavior.failed.judgments.words import questions
from ai.inference.tools.audit.audit import Index, Row

ANSWERS = Path(__file__).with_name("answers.csv")


class RulesTests(TestCase):
    """Verify local deductions and the distinction between local and joint order."""

    def test_all_three_entity_answers(self) -> None:
        """Compare the two rules and every held-out prediction with pair rankings."""

        def choose(x: int, y: int, left: str, right: str) -> str:
            return left if x < y else right if x > y else "equal"

        allowed = {
            (
                choose(ab, ac, "b", "c"),
                choose(ab, bc, "a", "c"),
                choose(ac, bc, "a", "b"),
            )
            for ab, ac, bc in product(range(3), repeat=3)
        }
        self.assertEqual(len(allowed), 13)
        keys = questions("a", "b", "c")
        for outcomes in product(*[(b, c, "equal") for _, b, c in keys]):
            known: dict[str, str] = dict(zip("abc", outcomes, strict=True))
            self.assertEqual(all(rules(known)), outcomes in allowed)
            for i, q in enumerate(keys):
                _, b, c = q
                expected = {
                    result[i]
                    for result in allowed
                    if all(result[j] == outcomes[j] for j in range(3) if i != j)
                }
                self.assertEqual(set(possible(q, known[b], known[c])), expected)

    def test_denominators(self) -> None:
        """Every target is either unscorable, ambiguous, correctly forced or wrong."""
        for displays in read(ANSWERS).values():
            stable = {
                q: x for q, (x, y) in displays.items() if x == y and x != "abstain"
            }
            count = triangles(stable)
            cells = (
                "missing_premise",
                "ambiguous",
                "missing_target",
                "correct",
                "wrong",
            )
            self.assertEqual(sum(count[k] for k in cells), len(displays))

    def test_model_counterexample(self) -> None:
        """All 12 answers pass Selection and local order, but force a global cycle."""
        displays = read(ANSWERS)["smol"]
        rows: list[Row] = []
        for face in combinations(("cat", "train", "bed", "star"), 3):
            known = {}
            for a, b, c in questions(*face):
                x, y = displays[(a, b, c)]
                self.assertEqual(x, y)
                self.assertIn(x, (b, c))
                known[a] = x
                rows.append(Row(a, b, c, "left" if x == b else "right"))
            self.assertTrue(all(rules(known)))
        Index(rows, local=True)
        with self.assertRaises(ValueError):
            Index(rows)
