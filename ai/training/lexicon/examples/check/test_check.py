# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Check split selection over every presentation and direct ties independently."""

from __future__ import annotations

import unittest
from itertools import permutations
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from ai.training.lexicon.examples import panels
from ai.training.lexicon.examples.check import propose, tally
from ai.training.lexicon.examples.test_examples import book_data


class Assignment(unittest.TestCase):
    """Verify that offers, case order and scores cannot select the layout."""

    def test_layout(self) -> None:
        """Two valid layouts always exist. Pick the first, independent of orientation."""
        for labels in permutations((2, 2, 3, 3)):
            for order in permutations((0, 1, 2)):
                records = tuple((k + 1, 4, k) for k in order)
                chosen, truth = tally.preferred(labels, records)
                valid = [
                    k
                    for k in order
                    if labels[propose.ORDERS[k][0]] != labels[propose.ORDERS[k][1]]
                ]
                self.assertEqual(len(valid), 2)
                self.assertEqual(chosen, valid[0] + 1)
                a, b, c, d = (labels[i] for i in propose.ORDERS[valid[0]])
                self.assertEqual((a, b), (c, d) if truth == 1 else (d, c))

    def test_transfer(self) -> None:
        """Compute all layouts before creating the keys. Use a fictional book sample."""
        with TemporaryDirectory() as directory:
            root = Path(directory)
            book_data(root)
            (root / "contexts.tsv").write_text(
                "1 0 omit".replace(" ", "\t") + "\n", encoding="ascii"
            )
            for name in ("full.tsv", "prefix.tsv"):
                (root / name).write_bytes(b"")
            words = {"x": 1, "a": 2, "b": 3, "c": 4, "d": 5, "p": 6, "q": 7, "s": 10}
            with (root / "test.0.text").open("w", encoding="ascii") as f:
                for u, y in (("a", "p"), ("b", "q"), ("c", "p"), ("d", "q")):
                    print(*((["s"] * 5) + [u, "x", y] + (["s"] * 5)), file=f)
            work = root / "check"
            with (
                patch.object(propose, "OUT", root),
                patch.object(propose, "READINGS", root),
                patch.object(propose, "WORK", work),
                patch.object(tally, "READINGS", root),
                patch.object(tally, "WORK", work),
                patch.object(panels, "ids", return_value=words),
            ):
                propose.propose()
                self.assertEqual(len(tally.saved("match.matrix.tsv")), 3)
                with (root / "test.0.keys").open("w", encoding="ascii") as f:
                    for n, label in enumerate((11, 12, 11, 12), 1):
                        print(n, 0, 6, 13, label, file=f)
                (case,) = tally.linked()
                self.assertEqual(case.match["signed"], (1, 1))
                self.assertEqual(case.match["opposite"], (0, 0))
                self.assertEqual(case.end["own"], (1, 1))
                self.assertEqual(case.info["common"], 1)

    def test_priority(self) -> None:
        """Leave a decisive literal or direct answer unchanged in either direction."""
        for value in (-1, 0, 1):
            scores = {"direct": (value, value), "other": (-1, 1)}
            result = tally.combine(scores, "direct", ("other",))
            self.assertEqual(result["then_other"], (value, value) if value else (-1, 1))

    def test_ambiguous(self) -> None:
        """No layout may be assigned in a malformed panel."""
        with self.assertRaises(ValueError):
            tally.preferred((2, 2, 2, 3), ((1, 1, 0), (2, 1, 1), (3, 1, 2)))


if __name__ == "__main__":
    unittest.main()
