"""Check the observed positions, book boundaries and voting procedure."""
# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import unittest

from ai.training.parallel.revision.errata.collect import Mention, notes, quoted, study
from ai.training.parallel.revision.errata.run import Evidence, Trial, offsets, unique


class NotesTests(unittest.TestCase):
    """Use invented spelling pairs to keep the tests independent of PG-19."""

    def test_blocks(self) -> None:
        """The first and last 75 rows include their inner boundary."""
        rows = [b"."] * 303
        for i in (74, 75, 227, 228):
            rows[i] = b"ERRATA"
        self.assertEqual(notes(rows), set(range(74, 149)) | set(range(228, 303)))

    def test_labels(self) -> None:
        """An apparent occurrence in the note itself gives no evidence."""
        x = b"Transcriber's note. ' lost ' changed to ' found '"
        y = b"the ship was found ."
        self.assertEqual(study("book", [x, y])[1][0].seen, 0)
        n, result = study("book", [x, *([b"."] * 74), y])
        self.assertEqual(n, 75)
        self.assertEqual(
            result, [Mention("book", 0, 2, "lost", "found", 2, ("changed", "to"))]
        )
        self.assertEqual(study("book", [y, x])[1][0].seen, 2)
        self.assertEqual(study("book", [b"lost", y, x])[1][0].seen, 3)

    def test_width(self) -> None:
        """Use a phrase of one through six Masses between the quotes."""
        for n in range(9):
            row = ("'", "a", "'", *("gap",) * n, "'", "b", "'")
            self.assertEqual(len(list(quoted(row))), int(1 <= n <= 6))
        self.assertEqual(list(quoted(("'", "a", "'", "a", "'", "a", "'"))), [])

    def test_offsets(self) -> None:
        """Measure from the quoted words in both directions."""
        self.assertEqual(
            offsets(("is", "now")), {(2, "is"), (3, "now"), (-3, "is"), (-2, "now")}
        )

    def test_vote(self) -> None:
        """A book can contribute once on each side but repetitions cannot win."""
        a = Mention("a", 0, 0, "lost", "found", 2, ("changed", "to"))
        b = Mention("b", 0, 0, "found", "lost", 1, ("changed", "to"))
        c = Mention("c", 0, 0, "other", "text", 1, ("changed", "from"))
        evidence = Evidence([a, a, a, b, c])
        self.assertEqual(evidence.predict(("changed", "to"))["whole"], 0)
        self.assertEqual(evidence.predict(("changed", "from"))["whole"], 1)
        self.assertEqual(evidence.predict(("now", "changed", "from"))["whole"], 0)
        self.assertEqual(evidence.predict(("now", "changed", "from"))["closest"], 1)
        self.assertEqual(evidence.predict(("nobody",))["closest"], 0)
        self.assertEqual(evidence.predict(("nobody",))["signed"], 0)
        self.assertEqual(evidence.predict(("nobody",))["bag"], 0)

    def test_unique(self) -> None:
        """Drop a repeated observation even if the observed side changed."""
        q = Mention("a", 0, 0, "lost", "found", 2, ("changed", "to"))
        t = Trial(q, {}, 0, 0, seen=False)
        u = t._replace(given=q._replace(book="b", seen=1))
        self.assertEqual(unique([t, u]), [t])
        self.assertEqual(unique([t._replace(seen=True)]), [])
