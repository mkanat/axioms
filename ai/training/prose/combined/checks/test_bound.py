# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Check the one-exchange bound using explicit positive and negative examples."""

from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override
from unittest.mock import patch

from ai.training.prose.combined.checks import bound, bound_pilot, fixture
from ai.training.prose.combined.checks.report import rows
from ai.training.prose.combined.checks.run import Trial

PROPOSAL = (8, 21, 5, 6, 7, 11)
OPENINGS = (
    (8, 21, 5, 21, 1, 2, 3),
    (8, 21, 5, 1, 2, 3),
    (4, 8, 21, 5, 21, 1, 2, 3),
    (8, 20, 5, 21, 21, 1, 2, 3),
)


class Reachable(unittest.TestCase):
    """Only one new article contains a correctly witnessed article slot."""

    trial: ClassVar[Trial]
    numbers: ClassVar[list[int]]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Keep the original exchange cases and add four slot challenges."""
        root = Path(cls.enterClassContext(TemporaryDirectory()))
        extra = tuple(before + PROPOSAL for before in OPENINGS)
        targets = fixture.TARGETS + extra
        pages = (*fixture.PAGES, 7, 8, 9, 10)
        with (
            patch.object(fixture, "TARGETS", targets),
            patch.object(fixture, "PAGES", pages),
        ):
            fixture.prepare(root)
        cls.numbers = []
        start = sum(map(len, fixture.TARGETS))
        for before in OPENINGS:
            cls.numbers.append(start + len(before) - 1)
            start += len(before) + len(PROPOSAL)
        cls.trial = Trial("dev", base=root)
        fixture.save(cls.trial.work / "replay.six", (cls.numbers[0], *PROPOSAL))
        with redirect_stdout(io.StringIO()):
            bound.calculate(cls.trial, "all")

    def test_slots(self) -> None:
        """Remove a repeat, expose Y, or remove the matching immediate neighbors."""
        cases = {int(r["cut"]): r for r in rows(self.trial.work / "bound_cases.tsv")}
        self.assertEqual([int(cases[i]["slot"]) for i in self.numbers], [2, 0, 0, 0])
        cut = self.numbers[0]
        actual = {"source": "rest", "cut": str(cut), "h": "1", "w": "1", "v": "1"}
        bound.witness(cases[cut], actual)
        with self.assertRaises(ValueError):
            bound.witness(cases[cut], {**actual, "h": "3"})

    def test_enumeration(self) -> None:
        """Require every width and membership class to agree on every withheld six."""
        with redirect_stdout(io.StringIO()):
            bound_pilot.verify(self.trial)
