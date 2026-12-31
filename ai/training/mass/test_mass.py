"""Small checks independent of the external corpora."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import unittest
from collections import Counter
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.mass import generate, run


class MassTests(unittest.TestCase):
    """Check letter alignment, signed rows, and symmetry of the two probes."""

    def test_endings(self) -> None:
        """Keep only the longest prefix and bound both remaining strings."""
        vocab = {"move", "moves", "moving", "movement", "me"}
        self.assertEqual(
            set(run.spellings(vocab, "endings")),
            {
                (("", "s"), ("move", "moves")),
                (("e", "ing"), ("move", "moving")),
                (("es", "ing"), ("moves", "moving")),
            },
        )

    def test_case(self) -> None:
        """Skip the first alphabetic Mass and fold only the neighboring anchors."""
        with TemporaryDirectory() as directory:
            path = Path(directory) / "data"
            path.write_text('" Bob May .\n', encoding="utf-8")
            self.assertEqual(
                list(run.occurrences(path, "case")),
                [("May", 0, {(1, "Bob"), (-1, ".")})],
            )
            self.assertEqual(
                list(run.occurrences(path, "folded")),
                [("May", 0, {(1, "bob"), (-1, ".")})],
            )

    def test_cross_pairs(self) -> None:
        """Counting columns equals the vote over the full Cartesian product."""
        votes = [(1, 0), (0, -1), (-1, 1), (1, -1), (1, -1)]
        mixed = Counter((a, b) for (a, _), (_, b) in product(votes, repeat=2))
        for across in (False, True):
            self.assertEqual(
                run.align(Counter(votes), across=across)[1],
                run.align(mixed, across=across)[0],
            )

    def test_swap(self) -> None:
        """Slot order never decides a tie, even for two unseen Masses."""
        left = {(1, "we")}
        right = {(1, "she")}
        matrix = {"walk": left, "walks": right, "read": left, "run": right}
        examples = [("walk", "walks")]
        for across, sources in [(False, ("jump", "jumps")), (True, ("read", "run"))]:
            forward, _ = run.compare(
                matrix, examples, sources, (left, right), across=across
            )
            backward, _ = run.compare(
                matrix, examples, sources, (right, left), across=across
            )
            self.assertEqual(forward["direct"], 2 if across else 0)
            # Walk favors "we", but walks favors "she". That supports opposite
            # forms and contradicts copying the source's preference unchanged.
            self.assertEqual(forward["paired"], -1 if across else 1)
            self.assertEqual(backward, {k: -v for k, v in forward.items()})

    def test_generate(self) -> None:
        """Reconstruct an unseen spelling from a prefix and a signed position."""
        matrix: run.Matrix = {
            "walk": set(),
            "talk": set(),
            "talking": {(1, "was")},
            "talks": {(-1, "was")},
            "walker": {(1, "the")},
        }
        changes = {("", "s"): [("talk", "talks")], ("", "ing"): [("talk", "talking")]}
        endings = generate.Endings(matrix, Counter(matrix.keys()), changes)
        self.assertEqual(generate.prefix("walkers", matrix), "walk")
        self.assertEqual(generate.prefix("walk", matrix), "")
        guesses = endings.predict("walk", {(1, "was")})
        self.assertEqual(guesses["signed"], "walking")
        self.assertEqual(guesses["reversed"], "walks")
        self.assertEqual(guesses["combined"], "walking")
        self.assertEqual(guesses["fallback"], "walker")
        self.assertEqual(guesses["letter"], "")
