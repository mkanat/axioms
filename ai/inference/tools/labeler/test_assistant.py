"""Check inference against complete rankings and exercise the CSV workflow."""

# Standard library only.
# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]

from __future__ import annotations

from io import StringIO
from itertools import combinations, permutations, product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from ai.inference.tools.labeler.assistant import Assistant, load, run
from ai.inference.tools.labeler.benchmark import trial


class AssistantTests(TestCase):
    """Require consistent answers, including on resume."""

    def test_cross_anchor(self) -> None:
        """AB < BC = AC forces A to prefer B."""
        session = Assistant(list("ABC"))
        session.add("B", "A", "C", "left")
        session.add("C", "A", "B", "equal")
        self.assertEqual(session.infer("A", "C", "B"), "right")
        with self.assertRaisesRegex(ValueError, "Contradiction"):
            session.add("A", "B", "C", "equal")
        self.assertIsNone(session.next_question())
        self.assertEqual(session.rankings()["C"], [["A", "B"]])

    def test_four_entities(self) -> None:
        """All strict orders, and all assignments from three rank levels."""
        items: list[str] = list("ABCD")
        edges = list(combinations(items, 2))
        for cases in (permutations(range(6)), product(range(3), repeat=6)):
            for labels in cases:
                truth = dict(zip(edges, labels, strict=True))
                self.assertLessEqual(trial(items, truth, [], "assistant", None), 12)

    def test_validation(self) -> None:
        """Reject invalid input without guessing answers."""
        with self.assertRaises(ValueError):
            Assistant(list("ABC"), anchor="B")
        session = Assistant(list("ABC"), anchor="X")
        for question in [("X", "A", "A"), ("A", "B", "C"), ("X", "B", "D")]:
            with self.assertRaises(ValueError):
                session.infer(*question)
        with self.assertRaises(ValueError):
            session.add("X", "A", "B", "yes")
        with self.assertRaises(ValueError):
            session.rankings()

    def test_resume(self) -> None:
        """Imported CSV lacks a final newline and includes a quoted comma."""
        with TemporaryDirectory() as directory:
            path = Path(directory) / "labels.csv"
            path.write_text(
                'anchor,left,right,answer\nX,"A,B",C,left', encoding="utf-8"
            )
            items = ["A,B", "C", "D"]
            with patch("sys.stdin", StringIO("q\n")), patch("sys.stderr", StringIO()):
                run(Assistant(items, anchor="X"), path, preview=False)
            with (
                patch("sys.stdin", StringIO("e\n")),
                patch("sys.stderr", StringIO()),
                patch("sys.stdout", StringIO()),
            ):
                run(Assistant(items, anchor="X"), path, preview=False)
            resumed = Assistant(items, anchor="X")
            load(resumed, path)
            self.assertIsNone(resumed.next_question())
            self.assertEqual(resumed.infer("X", "A,B", "C"), "left")
            with path.open("a", encoding="utf-8") as output:
                output.write('X,"A,B",C,right\n')
            with self.assertRaisesRegex(ValueError, "labels.csv:4: Contradiction"):
                load(Assistant(items, anchor="X"), path)
