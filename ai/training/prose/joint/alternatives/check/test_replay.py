# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Small adversarial cases for the independent position and article checks."""

from __future__ import annotations

import unittest
from itertools import chain
from typing import TYPE_CHECKING

from ai.training.prose.joint.alternatives.check.replay import (
    SILENCE,
    Cut,
    Literal,
    Paragraph,
    Training,
    Trial,
    View,
)
from ai.training.prose.joint.alternatives.check.summary import invariant

if TYPE_CHECKING:
    from ai.training.prose.joint.alternatives.check.replay import Words


KEY = (1, 2, 3, 4, 5)
OLD = (7, 8, 9, 10, 11, 12)
NEW = (13, 14, 15, 16, 17, 18)
AUTHOR = (19, 20, 21, 22, 23, 24)
LETTERS = set(chain(KEY, OLD, NEW, AUTHOR))
ONE = Literal(4, OLD[:1], OLD)


def fixtures(*records: tuple[int, Words, bool]) -> list[Paragraph]:
    """Assign consecutive starts to paragraphs as in the source ledger."""
    rows = []
    n = 0
    for page, words, clean in records:
        rows.append(Paragraph(page, n, words, clean))
        n += len(words)
    return rows


def changed(row: Paragraph, horizon: int, used: int = 5) -> Trial:
    """Make a disagreement at a visible position."""
    return Trial(Cut(row, used), ONE, NEW[:horizon])


class LiteralTest(unittest.TestCase):
    """Check training evidence from uninterrupted text."""

    def test_width_and_tie(self) -> None:
        """The first token's majority need not give the most observed six."""
        train = Training(
            [
                KEY + OLD,
                KEY + NEW,
                KEY + NEW,
                KEY + OLD[:-1] + (9,),
                KEY + OLD[:-1] + (10,),
            ]
        )
        self.assertEqual(train.vote((3, *KEY)), Literal(5, OLD[:1], NEW))
        tied = Training([KEY + OLD, KEY + NEW])
        self.assertEqual(tied.vote(KEY), Literal(5, OLD[:1], OLD))
        self.assertEqual(tied.vote((55, 5)), Literal(1, OLD[:1], OLD))

    def test_end_and_absence(self) -> None:
        """End stops all six positions. A missing training origin is separate."""
        train = Training([KEY, NEW, OLD])
        self.assertEqual(train.vote(KEY), Literal(5, (0,), (0,) * 6))
        self.assertEqual(train.vote((4,)), Literal(1, (5,), (5, 0, 0, 0, 0, 0)))
        self.assertEqual(train.vote((77,)), Literal(0, (SILENCE,), (SILENCE,) * 6))
        self.assertTrue(train.clear(KEY + NEW))

    def test_overlap(self) -> None:
        """An internal run of 32 anywhere suffices, 31 in a longer row does not."""
        words = tuple(range(1, 41))
        train = Training([words])
        self.assertFalse(train.clear(words[2:4]))
        self.assertTrue(train.clear((90, *words[:31], 91)))
        self.assertFalse(train.clear((90, *words[-32:], 91)))


class ArticleTest(unittest.TestCase):
    """Vary page, answer and clearance independently."""

    def test_overlap(self) -> None:
        """Two other pages overlap partially. Repeats on one page count once."""
        rows = fixtures(
            (0, KEY + AUTHOR, True),
            (0, KEY + OLD, True),
            (1, KEY + OLD, False),
            (1, KEY + OLD, True),
            (1, KEY + NEW, True),
            (2, KEY + NEW, False),
            (2, KEY + AUTHOR, True),
        )
        for h in (1, 6):
            result = list(
                View(h, five=False).evaluate(rows, [changed(rows[0], h)], LETTERS)
            )
            self.assertEqual(
                result,
                [
                    (
                        4,
                        0,
                        1 | 2 | 4 | 32 | 64,
                        2,
                        3,
                        1,
                        1,
                        2,
                        27,
                        0,
                        27,
                        49,
                        2,
                        3,
                        1,
                        1,
                        1,
                        38,
                        0,
                        38,
                        49,
                    )
                ],
            )

    def test_same_page_only(self) -> None:
        """A single article supplies no outside witness even in a second paragraph."""
        rows = fixtures((8, KEY + OLD, True), (8, KEY + NEW, True))
        view = View(6, five=True)
        result = list(view.evaluate(rows, [changed(r, 6) for r in rows], LETTERS))
        self.assertEqual(result[0][3:], (0,) * 18)
        self.assertEqual(result[1][3:], (0,) * 18)
        self.assertEqual(result[0][2], 1 | 2 | 4 | 8 | 32)
        self.assertEqual(result[1][2], 2 | 4 | 16 | 32)

    def test_sharing_a_first_position(self) -> None:
        """A different sixth Mass can lose support without changing the first."""
        rows = fixtures(
            (5, KEY + AUTHOR, True),
            (6, KEY + OLD[:-1] + (1,), True),
            (7, KEY + NEW[:1], True),
            (8, KEY, True),
        )
        one = list(View(1, five=True).evaluate(rows, [changed(rows[0], 1)], LETTERS))
        six = list(View(6, five=True).evaluate(rows, [changed(rows[0], 6)], LETTERS))
        self.assertEqual(one[0][3:8], (3, 3, 0, 1, 1))
        self.assertEqual(six[0][3:8], (1, 1, 0, 0, 0))

    def test_short_first(self) -> None:
        """An earlier unscored change consumes first change and leaves first miss."""
        rows = fixtures(
            (0, KEY, True), (0, KEY + AUTHOR, False), (0, KEY + AUTHOR, True)
        )
        six = View(6, five=False)
        result = list(six.evaluate(rows, [changed(r, 6) for r in rows], LETTERS))
        self.assertEqual([r[2] for r in result], [2 | 4 | 64, 2 | 4 | 32])
        one = View(1, five=False)
        first = next(one.evaluate(rows, [changed(rows[0], 1)], LETTERS))
        self.assertEqual(first[2], 1 | 2 | 32 | 64)

    def test_left_boundary(self) -> None:
        """A five-position witness can be absent after a complete opening."""
        rows = fixtures(
            (0, (9, *KEY, *AUTHOR), True),
            (1, (10, *KEY, *OLD), True),
            (2, (9, *KEY, *NEW), False),
        )
        trial = changed(rows[0], 6, 6)
        last = next(View(6, five=True).evaluate(rows, [trial], LETTERS))
        full = next(View(6, five=False).evaluate(rows, [trial], LETTERS))
        self.assertEqual(last[3:8], (2, 2, 0, 1, 1))
        self.assertEqual(last[12:17], (1, 1, 0, 1, 0))
        self.assertEqual(full[3:8], (1, 1, 0, 0, 1))
        self.assertEqual(full[12:17], (0, 0, 0, 0, 0))

    def test_first_occurrence_is_per_view(self) -> None:
        """Insufficient preceding positions consume only the complete view."""
        rows = fixtures((2, KEY + AUTHOR, True))
        trials = [changed(rows[0], 1, used) for used in (1, 5)]
        whole = list(View(1, five=False).evaluate(rows, trials, LETTERS))
        five = list(View(1, five=True).evaluate(rows, trials, LETTERS))
        self.assertEqual([r[2] & 65 for r in whole], [65, 0])
        self.assertEqual([r[2] & 65 for r in five], [65])

    def test_opening_invariant(self) -> None:
        """A missed assignment or a changed proposal on the same opening fails."""
        rows = fixtures((0, KEY + NEW, True), (1, KEY + OLD, False), (2, KEY, True))
        six = View(6, five=False)
        first, second, _ = [changed(r, 6) for r in rows]
        cuts = [Cut(r, n) for r in rows for n in range(1, len(r.words) + 1)]
        self.assertEqual(invariant(cuts, [first, second], six), 1)
        with self.assertRaises(ValueError):
            invariant(cuts, [first], six)
        with self.assertRaises(ValueError):
            invariant(cuts, [first, second._replace(proposed=AUTHOR)], six)


class ControlTest(unittest.TestCase):
    """Test the signed displacement rule with distinct and matching contexts."""

    @staticmethod
    def moving(*positions: int, size: int = 90, same: int = 0) -> Cut:
        """Only the specified endpoint Mass recurs."""
        values = list(range(100, 100 + size))
        for p in (45, *positions):
            values[p - 1] = 7
        if same:
            values[same - 5 : same] = values[40:45]
        return Cut(Paragraph(1, 10, tuple(values), clear=True), 45)

    def test_tie(self) -> None:
        """Distance 10 is too close. At equal distances the earlier position wins."""
        self.assertEqual(self.moving(35, 34, 56).control(6), 44)
        self.assertEqual(self.moving(35, 34, 56, same=34).control(6), 66)

    def test_far_and_late(self) -> None:
        """Distance 32 is allowed and the complete six must still fit."""
        self.assertEqual(self.moving(12, 78).control(1), 0)
        self.assertEqual(self.moving(13, 78).control(1), 23)
        self.assertEqual(self.moving(56, size=60).control(1), 66)
        self.assertEqual(self.moving(56, size=60).control(6), 0)


if __name__ == "__main__":
    unittest.main()
