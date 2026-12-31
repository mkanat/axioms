"""Check consensus exit, End and exactly one replaced position."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library only.

from __future__ import annotations

import unittest

from ai.training.prose.opening.interior.live.rollout.batch import Answer, Choice
from ai.training.prose.opening.interior.live.rollout.exit.write import Experiment
from ai.training.prose.opening.interior.live.rollout.follow import Route


def example(expected: tuple[int, ...], start: tuple[int, ...]) -> Experiment:
    """Arrange for the only useful change to be just after two words."""

    def read(i: int) -> Answer:
        choices = {
            "pair": Choice(start, 2) if not i else Choice((expected[i], 13, 0)),
            "one_col": Choice(()),
            "opening_col": Choice((expected[i], 55, 0) if i == 2 else (77, 0)),
        }
        return Answer(4 + i, 1, i == 0, choices)

    return Experiment(Route(read, 0, expected), "pair")


class Test(unittest.TestCase):
    """Keep the next decision independent of a modified position's source."""

    def test_boundary(self) -> None:
        """The fresh choice contributes exactly one word before resuming."""
        experiment = example((1, 2, 3, 4, 13, 0), (1, 2, 9, 8, 0))
        scores = experiment.scores()
        self.assertEqual(scores["at_opening_col"], (6, 3))
        self.assertEqual(scores["at_stay"], (2, 3))
        self.assertEqual(scores["early_opening_col"], (1, 2))
        self.assertEqual(scores["late_opening_col"], (2, 4))
        self.assertEqual(scores["at_one_col"], (2, 3))

    def test_end(self) -> None:
        """An End that was already committed leaves no choice to revisit."""
        experiment = example((1, 2, 0), (1, 2, 0))
        self.assertEqual(experiment.choose(3, "opening_col"), (3, 4))
        self.assertEqual(experiment.choose(2, "stay"), (3, 3))
        self.assertEqual(experiment.choose(2, "opening_col"), (3, 3))

    def test_earlier_end(self) -> None:
        """Stop on the first miss to a shorter author continuation."""
        experiment = example((0,), (1, 2, 0))
        self.assertEqual(experiment.choose(3, "opening_col"), (0, 4))


if __name__ == "__main__":
    unittest.main()
