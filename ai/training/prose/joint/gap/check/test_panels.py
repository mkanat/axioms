"""Check author screens and paired counts without an external corpus."""

# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from .panels import Event, Panel, Pilot
from .replay import SCRATCH


class ScoreCases(unittest.TestCase):
    """Separate page diversity, repeated votes and first-position outcomes."""

    def test_pages(self) -> None:
        """Include tied articles and signed totals against zero."""
        panel = Panel()
        for page, old, new in (
            (1, False, True),
            (1, False, True),
            (2, True, False),
            (3, True, False),
            (3, False, True),
            (4, True, True),
        ):
            panel.add(Event(page, old, new, old != new))
        population = Panel(n=100, before=60)
        self.assertEqual(
            panel.values(population), [6, 4, 5, 3, 4, 3, 2, 1, 1, 2, -1, 100, 60, 61]
        )

    def test_raw_controls(self) -> None:
        """Repeated rows on a single article still provide only one article."""
        SCRATCH.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=SCRATCH) as temp:
            path = Path(temp)
            common = " ".join(f"t{i}" for i in range(32))
            (path / "train.txt").write_text(
                f"A z x\na z x\na z y\nb z y\nc z y\n{common} finish\n",
                encoding="utf-8",
            )
            (path / "train.ids").write_text("1\n1\n2\n3\n4\n5\n", encoding="ascii")
            (path / "dev.txt").write_text(
                f"a z x\n{common} other\nnew\n", encoding="utf-8"
            )
            (path / "dev.ids").write_text("6\n7\n8\n", encoding="ascii")
            pilot = Pilot(path)
        openings = list(pilot.openings())
        first = openings[1]
        self.assertEqual((first.one.length, first.three.length), (2, 1))
        self.assertEqual((first.one.n, first.three.n), (3, 5))
        self.assertEqual(pilot.choice(first.one, 1)[0], pilot.ids["x"])
        self.assertEqual(pilot.choice(first.three, 1)[0], pilot.ids["y"])
        self.assertFalse(first.clear)
        self.assertFalse(openings[3].fresh)
        self.assertFalse(openings[3].clear)
        self.assertTrue(openings[-3].joined)
        last = openings[-1]
        self.assertTrue(last.clear)
        self.assertFalse(last.joined)
        self.assertEqual(last.truth, (0,) * 6)
        self.assertNotEqual(pilot.choice(last.one, 1), last.truth)


if __name__ == "__main__":
    unittest.main()
