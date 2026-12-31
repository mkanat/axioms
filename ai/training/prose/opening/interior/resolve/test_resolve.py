"""Keep the two kinds of tie distinct in compact, directly inspectable examples."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from ai.training.prose.opening.interior.resolve.report import (
    Reference,
    Summary,
    panels,
    total,
    verify_files,
)
from ai.training.prose.opening.interior.resolve.run import (
    Entry,
    Start,
    pad,
    publish,
    starts,
)
from ai.training.prose.opening.ledger import WRITTEN

ONE = (31, 32, 33, 34, 35, 36)
EDGE = (11, 12, 13, 14, 15, 16)
TIE = (21, 22, 23, 24, 25, 26)
SHORT = (21, 22, 0, 0, 0, 0)


def row(index: int, *, tied: bool) -> Start:
    """Two returns for the alignment and one or two literal winners."""
    x = Entry(index, 3, index, 7, 4, 2, 0, (EDGE, TIE, SHORT, ONE))
    return Start(x, 5, 8, 2, int(tied), ONE)


class Tests(unittest.TestCase):
    """Compare active denominators and exactly which overrides disappear."""

    def test_publish(self) -> None:
        """Both tied and only the alignment tied must defer on different cuts."""
        a, b = row(40, tied=True), row(50, tied=False)
        keep = WRITTEN.pack(60, *EDGE)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "dev.table").write_bytes(a.encode() + b.encode())
            written = WRITTEN.pack(40, *EDGE) + WRITTEN.pack(50, *EDGE) + keep
            (root / "dev.primary").write_bytes(written)
            self.assertEqual(list(starts(root / "dev.table")), [a, b])
            publish(root, root, "dev")
            self.assertEqual((root / "dev.keep").read_bytes(), keep)
            shifted = root / "dev.both_tie"
            self.assertEqual(shifted.read_bytes(), WRITTEN.pack(40, *TIE) + keep)
            self.assertEqual(
                (root / "dev.both_mass").read_bytes(), WRITTEN.pack(40, *SHORT) + keep
            )
            verify_files("dev", root, root)
            shifted.write_bytes(written)
            self.assertRaisesRegex(
                ValueError, "Override mismatch", verify_files, "dev", root, root
            )

    def test_reports(self) -> None:
        """First positions before End differ from exact six-position opportunities."""
        a, b = row(40, tied=True), row(50, tied=False)
        s = Summary()
        early = Reference(1, 2, SHORT, first=True, clear=True, unseen=False)
        full = Reference(1, 8, ONE, first=False, clear=True, unseen=False)
        self.assertIn("first_both", set(panels(a, early, -1, -1, earlier=False)))
        self.assertNotIn("first_page", set(panels(b, full, 1, 1, earlier=False)))
        self.assertEqual(pad((21, 22, 0, 123, 2, 3)), SHORT)
        s.add(early, a.choices(), full=True)
        s.add(full, b.choices(), full=True)
        self.assertEqual(
            (s.n, s.six, s.counts["both_tie"].one, s.counts["both_tie"].six),
            (2, 1, 2, 1),
        )
        self.assertEqual(s.counts["both_mass"].full, 2)
        self.assertEqual(s.counts["tie"].losses, 1)
        projected = total(
            (2, 2, 4, 4, 3, 3, 1, 1, 1, 1, 1), s.counts["both_tie"], s.counts["edge"]
        )
        self.assertEqual(projected[-5:], (3, 3, 2, 2, 2))


if __name__ == "__main__":
    unittest.main()
