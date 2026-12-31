# ruff: file-ignore[pytest-unittest-assertion]
"""Check the independent position-by-position explanation on the tiny examples."""

from __future__ import annotations

import unittest

from ai.training.descriptions.write.again.trace import trace


class TestTrace(unittest.TestCase):
    """The intermediate character strings should reflect each new alignment."""

    def test_repeated(self) -> None:
        """Let the first exchange shift a second and then a third."""
        first, second, third = trace(
            "The morning boat went from Bay Town to Isle then Utopia by night .",
            "The morning boat went from Cale to Jean then Oru by day .",
            "Oru via Jean from Cale",
        )
        self.assertEqual(first.description, "oru via jean from bay town")
        self.assertEqual(second.description, "oru via isle from bay town")
        self.assertEqual(third.description, "utopia via isle from bay town")
        self.assertEqual(third.changes[0][1:], ("oru", "utopia"))

    def test_helper(self) -> None:
        """An unchanged description can acquire a useful origin in its companion."""
        start, bridge, end = trace(
            "Eight ships moved out past Durn near Porto at the start of the day .",
            "Eight ships moved out past Borka near Shale at dusk .",
            "Shale port",
            bridge=True,
        )
        self.assertEqual(start.description, bridge.description)
        self.assertNotEqual(start.paragraph, bridge.paragraph)
        self.assertEqual(end.description, "porto port")
