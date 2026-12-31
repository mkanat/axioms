"""Generated prefixes with additional fixed Xs and Ys."""

from __future__ import annotations

import subprocess
import unittest

from ai.training.prose.joint.run import program


class Positions(unittest.TestCase):
    """Keep independent ballots through two additional placements of Y."""

    @staticmethod
    def test_ambiguity() -> None:
        """Test alternate positions, fixed spellings and changing support."""
        subprocess.run([program("carry/synthetic")], check=True)
