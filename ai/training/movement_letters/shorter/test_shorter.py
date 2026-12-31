"""Check discovery, competing positions and held-out links on tiny examples."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library.

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import override
from unittest.mock import patch

from ai.training.movement_letters.motions import Inventory
from ai.training.movement_letters.shorter import discover, matrix, validate
from ai.training.movement_letters.shorter.discover import Pair
from ai.training.movement_letters.shorter.matrix import Matrix, Reading
from ai.training.movement_letters.shorter.validate import Statement


class TestDiscovery(unittest.TestCase):
    """Try both orders and require the entire remainder of the body."""

    def test_same_tail(self) -> None:
        """An exchange and a direct spelling variant give independent witnesses."""
        known = Inventory(frozenset({"qu"}), frozenset({"naz"}))
        pairs = list(
            discover.direct(
                {"quzru": "1", "qunazru": "2", "qunazah": "3"}, {"nazquru": "4"}, known
            )
        )
        self.assertEqual(
            pairs,
            [
                Pair("qu", "naz", "z", "ru", ".", "1", "2"),
                Pair("qu", "naz", "z", "ru", "?", "1", "4"),
            ],
        )

    def test_movement(self) -> None:
        """An additional candidate must also occur before two different openings."""
        record = Pair("qu", "naz", "z", "ru", ".", "1", "2")
        starts = {"q": ["qu"], "r": ["ru"]}
        both = {"nazquza": "3", "nazruza": "4"}
        self.assertFalse(discover.place([record], {"nazquza": "3"}, starts))
        self.assertEqual(discover.place([record], both, starts), [record])


class TestMatrix(unittest.TestCase):
    """Keep possible readings apart when a new following unit distinguishes them."""

    @override
    def setUp(self) -> None:
        """Build three readings of a common shorter Mass."""
        records = [
            Pair("qu", h, "z", str(i), ".", "1", "2")
            for h in ("maz", "maz", "maz", "naz", "naz", "raz")
            for i in range(2)
        ]
        self.book = Matrix(records, frozenset({"maz", "naz"}))
        self.book.witness["z maz"].update(("ta", "wu", "ho"))
        self.book.witness["z naz"].update(("ta", "wu", "hu"))
        self.book.witness["z raz"].update(("ta", "ye", "ki"))
        self.book.separate()
        self.book.observe(("qu", "raz", "ye"), frozenset({"qu"}), frozenset({"raz"}))

    def test_positional_choice(self) -> None:
        """Seeing an alternative after the same opening can change the output."""
        row = ("quz", "ye")
        self.assertEqual(
            self.book.answer(row, "pool", question=True), ("maz", "qu", "ye", "?")
        )
        self.assertEqual(
            self.book.answer(row, "matrix", question=False), ("qu", "raz", "ye", ".")
        )
        self.assertEqual(
            self.book.answer(row, "direct", question=False), ("qu", "maz", "ye", ".")
        )
        self.assertEqual(self.book.allowed["z"], {"maz", "raz"})

    def test_edges(self) -> None:
        """Reject the second interior cut when it crosses a known opening."""
        for row in (("quzye",), ("q", "uzye"), ("q", "uz", "ye"), ("qu", "z", "ye")):
            self.assertEqual(
                self.book.answer(row, "matrix", question=True), ("raz", "qu", "ye", "?")
            )
        self.assertFalse(self.book.answer(("qu", "zye"), "matrix", question=True))
        self.assertFalse(self.book.answer(("quzwi",), "matrix", question=True))
        self.assertFalse(self.book.answer(("quz",), "matrix", question=True))

    def test_retention(self) -> None:
        """Both AX and the trailing position must support leaving the form alone."""
        item = Reading.at(("quz", "ye"), "qu", "z")
        self.book.held["quz"] = self.book.forms["quz"].total()
        self.assertFalse(self.book.retain(item, "guard"))
        self.book.before["ye"] += 2
        self.assertTrue(self.book.retain(item, "guard"))
        self.assertFalse(self.book.retain(item, "opposite"))
        self.book.held["quz"] = 0
        self.assertFalse(self.book.retain(item, "guard"))

    def test_roundtrip(self) -> None:
        """Persist counts without changing either projection."""
        with (
            TemporaryDirectory() as path,
            patch.object(matrix, "WORK", Path(path)),
            patch.object(matrix, "read", return_value=[]),
            patch.object(
                matrix, "roles", return_value=Inventory(frozenset(), frozenset())
            ),
        ):
            self.book.save()
            restored = Matrix.load()
            self.assertEqual(self.book.tables(), restored.tables())


class TestLinks(unittest.TestCase):
    """Keep multiple linked answers without consulting the inventory."""

    def test_targets(self) -> None:
        """Require the same remaining tokens and distinguish strong links."""
        inputs = {
            "1": Statement(("qu'z", "ye", "."), ("quz", "ye")),
            "2": Statement(("qu", "naz", "ye", "."), ("qu", "naz", "ye")),
            "3": Statement(("qu", "re", "ye", "."), ("qu", "re", "ye")),
            "4": Statement(("qu", "naz", "ho", "."), ("qu", "naz", "ho")),
        }
        with TemporaryDirectory() as root, patch.object(validate, "DEST", Path(root)):
            (Path(root) / "local.links").write_text(
                "1 2 0 1\n3 1 0 2\n4 1 1 0\n", encoding="ascii"
            )
            linked = validate.linked("local", inputs)
        self.assertEqual(
            linked["quzye"].targets, {inputs["2"].tokens, inputs["3"].tokens}
        )
        self.assertEqual(linked["quzye"].strong, {inputs["3"].tokens})
