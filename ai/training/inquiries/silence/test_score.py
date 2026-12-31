# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Check orientation, first-pair denominators and equal-rate comparisons."""

from __future__ import annotations

import unittest
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.inquiries.silence.counts import Balance, score
from ai.training.inquiries.silence.gates import Gate
from ai.training.inquiries.silence.issue import confirm, receipt
from ai.training.inquiries.silence.pairs import Question, pairs, permission, valid
from ai.training.inquiries.silence.test_positions import prompt


def item(q: str, *, supported: bool, correct: bool) -> Question:
    """Assemble constrained questions with explicit answers for testing only."""
    t = Gate.fit([prompt("x a", "x"), prompt("y x a", "x")]).inspect(
        prompt("a y b x d e", q)
    )
    return Question(
        q.split(maxsplit=1)[0],
        (("y",),) if supported else (),
        t,
        ("y",) if correct else ("x",),
    )


class TestScores(unittest.TestCase):
    """Verify that labels are opposite only where intended."""

    def test_refusal(self) -> None:
        """Check both directions of a lost answer under the same vocabulary."""
        pos = item("a y b", supported=True, correct=True)
        neg = item("a x b", supported=False, correct=False)
        self.assertTrue(pos.passed("conflict"))
        self.assertFalse(neg.passed("conflict"))
        self.assertTrue(neg.passed("missing"))
        self.assertTrue(valid(pos.trial))
        self.assertTrue(valid(neg.trial))
        totals = pairs(
            {
                (10, 1): [neg, pos, neg],
                (11, 1): [neg._replace(answers=(("x",),)), pos._replace(answers=())],
            }
        )
        r = totals[("matched", "conflict")]
        self.assertEqual(r["pairs"], 3)
        self.assertEqual(r["wins"], 2)
        self.assertEqual(r["losses"], 1)
        self.assertEqual(r["first_win"], 1)
        self.assertEqual(r["first_loss"], 1)
        self.assertEqual(r["passage_up"], 1)
        self.assertEqual(r["article_down"], 1)
        self.assertEqual(totals[("matched", "missing")]["both"], 3)

    def test_label(self) -> None:
        """A declined wrong attempt does not receive credit for missing an answer."""
        exact = item("a x b", supported=True, correct=True)
        wrong = item("a x b", supported=True, correct=False)
        unsuitable = item("a x b", supported=False, correct=False)
        no = item("a y b", supported=False, correct=False)._replace(response=())
        keep = item("a y b", supported=True, correct=True)
        groups = {(1, 2): [exact, wrong, unsuitable, no, keep]}
        levels = permission(groups)
        self.assertEqual(levels[("all", "conflict")]["veto_supported"], 2)
        self.assertEqual(levels[("all", "conflict")]["pass_unsupported"], 1)
        c = score(groups, answers=True)[("matched", "conflict")]
        self.assertEqual(c["n"], 4)
        self.assertEqual(c["refused"], 3)
        self.assertEqual(c["gains"], 1)
        self.assertEqual(c["losses"], 1)
        self.assertEqual(c["removed_wrong"], 1)
        self.assertEqual(c["net"], 0)
        self.assertEqual(c["replaceable_refusals"], 3)
        self.assertEqual(Fraction(c["change_num"], c["change_den"]), Fraction(3, 4))

    def test_expected(self) -> None:
        """Compare the same-count control with enumeration of every eligible choice."""
        for n in range(1, 6):
            for values in product((-1, 0, 1), repeat=n):
                for k in range(n + 1):
                    controls = [
                        sum(values[i] for i in turn)
                        for turn in combinations(range(n), k)
                    ]
                    expect = Fraction(sum(controls), len(controls))
                    chosen = [i < k for i in range(n)]
                    t = Balance()
                    t.add(0, list(values), chosen)
                    self.assertEqual(t.expect_gain - t.expect_loss, expect)
                    self.assertEqual(t.finish()["net"], sum(values[:k]))

    def test_changed(self) -> None:
        """Reject any edit, extraneous file, omission or change in input order."""
        base = Path(self.enterContext(TemporaryDirectory()))
        path = base / "receipt"
        a, b = base / "first", base / "last"
        a.write_text("a", encoding="ascii")
        b.write_text("b", encoding="ascii")
        receipt((a, b), path)
        confirm((a, b), path)
        for swapped in ((b, a), (a,), (), (a, b, b)):
            with self.assertRaises(ValueError):
                confirm(swapped, path)
        b.write_text("c", encoding="ascii")
        with self.assertRaises(ValueError):
            confirm((a, b), path)
