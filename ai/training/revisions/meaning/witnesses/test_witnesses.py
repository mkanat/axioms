# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Check strongest-witness counts, no-peeking choices and paired signs."""

from __future__ import annotations

from unittest import TestCase

from ai.training.revisions.meaning.positions import Window
from ai.training.revisions.meaning.review import Case
from ai.training.revisions.meaning.size.run import key
from ai.training.revisions.meaning.size.trace import Witness
from ai.training.revisions.meaning.witnesses.pairs import draw
from ai.training.revisions.meaning.witnesses.record import (
    Claim,
    Evidence,
    Question,
    choose,
    measure,
)
from ai.training.revisions.meaning.witnesses.score import cells, contrast, outcome

FRAME = (1, 2, 3, 4)
Q = Question(1, FRAME, 2, 3, 4)
ONE = Claim(1, 2, 3, 4, 2, 2, 1, 3, 0, 1, 1, 5, 0)
MANY = Claim(1, 2, 3, 4, 3, 2, 2, 3, 1, 1, 1, 5, 0)


class Counts(TestCase):
    """Highest simultaneous matches and article exposure are different measurements."""

    def test_reset_and_duplicate(self) -> None:
        """A better individual example replaces every prior maximum."""
        rows = [
            Witness(3, 40, 1, 5, 6, 9),
            Witness(4, 80, 1, 2, 7, 8),
            Witness(4, 80, 1, 2, 7, 8),
            Witness(5, 41, 5, 9, 3, 4),
        ]
        self.assertEqual(measure(FRAME, rows), Evidence(2, 2, 3, 1))
        self.assertEqual(measure(FRAME, rows[:-1]), Evidence(2, 1, 2, 0))
        self.assertEqual(measure((0, 0, 0, 0), rows), Evidence(0, 3, 3, 1))
        with self.assertRaisesRegex(ValueError, "Empty competing"):
            measure(FRAME, [])

    def test_retained(self) -> None:
        """Repeated observations on one page cannot become two supporting pages."""
        baseline = [
            Witness(1, 3, 1, 5, 6, 7),
            Witness(2, 5, 6, 7, 8, 9),
            Witness(3, 7, 5, 6, 7, 8),
        ]
        rival = Witness(4, 2, 1, 2, 9, 9)
        data = {key(1, 2): baseline, key(1, 3): [rival, rival]}
        current = choose(Q, data)
        self.assertEqual(current.retained, 2)
        self.assertIn(("1-2", "one"), set(cells(current)))
        data[key(1, 3)].append(rival._replace(page=10))
        changed = choose(Q, data)
        self.assertEqual(changed.retained, 3)
        self.assertIn(("2", "identical"), set(cells(changed)))
        data[key(1, 3)] = [rival._replace(inner_right=3)]
        self.assertEqual(choose(Q, data).retained, 3)
        data[key(1, 3)] = [rival._replace(inner_right=3, right=4)]
        self.assertEqual(choose(Q, data).retained, 3)

    def test_invalid(self) -> None:
        """Require a strict positional advantage at equal or lower total exposure."""
        for item, error in (
            (ONE._replace(other_total=2), "article"),
            (ONE._replace(near=0), "Coverage"),
            (ONE._replace(other_matches=2), "Winning comparison"),
            (ONE._replace(retained=3), "retained decision"),
            (ONE._replace(ranked=2), "Unexpected disagreement"),
        ):
            with self.subTest(row=item), self.assertRaisesRegex(ValueError, error):
                item.validate()
        MANY._replace(other_matches=2).validate()

    def test_ties_or_abstentions(self) -> None:
        """Do not invent evidence where both writers agree or are silent."""
        for x, y in ((1, 2), (0, 0)):
            question = Question(x, FRAME, y, y, y)
            row = choose(question, {})
            self.assertEqual(row.retained, y)
            self.assertEqual(list(cells(row)), [])


def case(page: int, target: str) -> Case:
    """Return a small scored case with a synthetic target spelling."""
    row = Window(page, 10 + page, 1, 1, 3, 3, 1, 1, "word", target, "a", "b", "c", "d")
    return Case(row, 0, 0, 2, 0, None, {"common": "first", "ranked": "second"})


class Matched(TestCase):
    """Check matching by spelling, count and article and contrast orientation."""

    def test_distinct(self) -> None:
        """Only a different held article is eligible."""
        rows = [ONE, MANY, MANY]
        self.assertEqual(list(draw(rows, [9, 9, 12], unique=False)), [(0, 2)])
        self.assertEqual(list(draw(rows, [9, 9, 9], unique=False)), [])

    def test_hold_choices(self) -> None:
        """Every expression and the number of simultaneous matches must agree."""
        for k in ("x", "common", "ranked", "matches"):
            other = MANY._replace(**{k: 9})
            self.assertEqual(list(draw([ONE, other], [1, 2], unique=False)), [])

    def test_no_reuse(self) -> None:
        """Different match counts may share a spelling but the unique draw cannot."""
        rows = [ONE, MANY, ONE._replace(matches=1), MANY._replace(matches=1)]
        self.assertEqual(len(list(draw(rows, [1, 2, 3, 4], unique=False))), 2)
        self.assertEqual(len(list(draw(rows, [1, 2, 3, 4], unique=True))), 1)
        self.assertEqual(len(list(draw(rows, [1, 2, 3, 2], unique=False))), 1)

    def test_comparison(self) -> None:
        """Read the first matrix index as single-article and second as multiple."""
        rows = [case(1, "first"), case(2, "second"), case(3, "never"), case(4, "first")]
        self.assertEqual(list(map(outcome, rows)), [-1, 1, 0, -1])
        result = contrast("fixed", [(0, 1), (2, 3)], rows)
        self.assertEqual(result, "fixed 2 1 0 0 1 1 0 0 0 0 0 1 0 1 1 0 1")
        with self.assertRaisesRegex(ValueError, "origin was reused"):
            contrast("unique", [(0, 1), (2, 3)], rows)
        with self.assertRaisesRegex(ValueError, "page was reused"):
            contrast("fixed", [(0, 1), (1, 3)], rows)
