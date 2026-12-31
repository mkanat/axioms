# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Check grouped comparisons on the same small example as the stronger fallback."""

from __future__ import annotations

import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.joint.check.branches import Replies, measure, verify
from ai.training.prose.joint.check.confirm import SILENT
from ai.training.prose.joint.check.replay import SCRATCH
from ai.training.prose.joint.check.secondary import build, read
from ai.training.prose.joint.check.test_secondary import fixture, ledger


class Branches(unittest.TestCase):
    """Separate present but unchanged replies and the first change per page."""

    def test_same(self) -> None:
        """A recorded End and an explicit abstention each suppress the other choice."""
        decisions = Replies({0: 0}, {0: 3, 1: 2}, {0: 0, 1: SILENT}, {0: 0, 1: SILENT})
        self.assertEqual(decisions.outcome(0, 1), (0, 0, ("gap",)))
        self.assertEqual(decisions.outcome(1, 1), (1, SILENT, ("gap",)))
        self.assertEqual(decisions.outcome(2, 0), (0, 0, ("silent", "neither")))
        decisions.combined[0] = 3
        with self.assertRaises(ValueError):
            decisions.outcome(0, 1)
        decisions.combined[2] = 0
        with self.assertRaises(ValueError):
            decisions.outcome(2, 0)

    def test_groups(self) -> None:
        """Preserve every total and first change in an independent C++ replay."""
        SCRATCH.mkdir(exist_ok=True, parents=True)
        with TemporaryDirectory(dir=SCRATCH) as folder:
            root = Path(folder)
            fixture(root)
            ledger(root / "joint/unit.rare_next", {0: 2, 1: 3, 7: 0})
            ledger(root / "joint/unit.next", {0: 2, 1: 4, 6: 8, 7: 0})
            original = read(
                subprocess.check_output([build(root), root, root, "unit"], text=True)
            )
            groups = measure(root, root, "unit")
            verify(groups, original)
            self.assertEqual(groups[("changes", "cells", "gap", "all")].n, 2)
            self.assertEqual(groups[("changes", "cells", "earlier", "all")].n, 2)
            self.assertEqual(groups[("changes", "cells", "neither", "all")].n, 4)
            self.assertNotIn(("first_changes", "cells", "gap", "all"), groups)
            self.assertEqual(groups[("first_changes", "cells", "earlier", "all")].n, 1)
            ledger(root / "joint/unit.next", {0: 2, 1: 3, 6: 8, 7: 0})
            with self.assertRaises(ValueError):
                measure(root, root, "unit")
