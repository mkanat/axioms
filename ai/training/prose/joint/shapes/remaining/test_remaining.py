# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Exercise the restrictions, the renewed count vote and paired changes."""

from __future__ import annotations

import unittest
from collections import defaultdict
from io import BytesIO
from typing import TYPE_CHECKING

from ai.training.prose.joint.shapes.check.cells import Counts, choose
from ai.training.prose.joint.shapes.check.replay import Comparison
from ai.training.prose.joint.shapes.check.sample import Tie
from ai.training.prose.joint.shapes.remaining.issue import CHANGE, Coverage, Exchange
from ai.training.prose.joint.shapes.remaining.rules import (
    PRIMARY,
    Forecast,
    elect,
    survivors,
)
from ai.training.prose.joint.shapes.remaining.score import (
    add,
    groups,
    order,
    overall,
)

if TYPE_CHECKING:
    from ai.training.prose.joint.shapes.remaining.score import (
        Scores,
    )


def cells(final: int, adjacent: int, *remaining: int) -> Counts:
    """Construct a sparse table with given matching counts."""
    single = (final, 8, 8, 8, 8)
    joint = (adjacent, *remaining, *([0] * (9 - len(remaining))))
    return Counts(single, joint, (0,) * 5, (0,) * 10, single, joint)


def trial(observations: list[Counts]) -> Forecast:
    """Give the last original candidate the End position."""
    kept = survivors(2, observations, 1)
    frequencies = (30, 24, 40)
    t = Tie(
        76,
        (1, 2, 3, 4, 5),
        (10, 9, 0),
        (103, 83, 21),
        frequencies,
        observations,
        choose(observations, frequencies),
    )
    return elect(t, 2, kept, strong=0)


class Remaining(unittest.TestCase):
    """Confirm the selection does not depend on an author's next choice."""

    def test_survive(self) -> None:
        """At width three a higher final count cannot override the previous ballot."""
        self.assertEqual(survivors(1, [cells(3, 0), cells(3, 0)], 3), (0, 1))
        self.assertEqual(
            survivors(2, [cells(2, 2), cells(6, 2), cells(6, 2)], 2), (1, 2)
        )
        self.assertEqual(
            survivors(3, [cells(5, 4), cells(8, 3), cells(6, 4), cells(6, 4)], 2),
            (2, 3),
        )
        with self.assertRaisesRegex(ValueError, "width"):
            survivors(4, [cells(3, 2)], 1)
        with self.assertRaisesRegex(ValueError, "unseen"):
            survivors(1, [cells(2, 1)], 2)
        with self.assertRaisesRegex(ValueError, "two-word"):
            survivors(2, [cells(4, 3)], 2)

    def test_renew(self) -> None:
        """The original joint winner loses the direct count and leaves the ballot."""
        f = trial(
            [cells(4, 1, 2, 2), cells(4, 1, 0, 0, 2, 2, 2), cells(3, 1, *([3] * 9))]
        )
        self.assertEqual(f.retained, (10, 9))
        self.assertEqual((f.original, f.answers[PRIMARY]), (0, 9))
        self.assertEqual((f.early, f.late, f.leaders), (3, 4, 1))
        self.assertEqual(order(f), "two_late")
        self.assertEqual(Forecast.decode(f.encode()), f)

    def test_last_tie(self) -> None:
        """Zero columns do not vote. The latest tied winner need not be last."""
        f = trial([cells(4, 1, 2), cells(4, 1, 2), cells(4, 1)])
        self.assertEqual((f.early, f.late, f.leaders), (2, 1, 2))
        self.assertEqual((f.answers[PRIMARY], f.answers[-1]), (10, 9))
        self.assertEqual(order(f), "many_early")

    def test_changes(self) -> None:
        """An answer outside the survivors can beat every remaining choice."""
        f = trial([cells(4, 1), cells(4, 1, 2), cells(3, 1)])
        results: Scores = defaultdict(Comparison)
        add(results, f, 3, 0, groups(f, clear=True, lexical=True, first=True))
        self.assertEqual(results[("strong_outside", "strong")].losses, 1)
        self.assertEqual(results[("remaining", "short")].losses, 0)
        self.assertEqual(
            overall(results[("remaining", "strong")], (4, 10), 5),
            (4, 10, 4, 5, 4, 1, 0, 1, 0, 1, 0, -1),
        )

    def test_sparse(self) -> None:
        """Recognize an explicit End independently of a missing exchange."""
        stream = BytesIO(
            CHANGE.pack(2, 7, 9, 0, 0, 0, 0) + CHANGE.pack(5, 0, 0, 0, 0, 0, 0)
        )
        reader = Exchange(stream)
        self.assertEqual(
            [reader.answer(i, 4) for i in (1, 2, 4, 5, 8)], [4, 7, 4, 0, 4]
        )

    def test_coverage(self) -> None:
        """Distinguish a resolved opening from an excluded width."""
        x = Coverage()
        for kept in [0, 1, 2, 3]:
            x.add(3, kept)
        self.assertEqual(x, Coverage(4, 12, 1, 6, 1, 2, 5))
