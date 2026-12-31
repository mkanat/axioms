"""Check that later agreement cannot reintroduce a discarded first position."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests only.

from __future__ import annotations

import subprocess
import tempfile
import unittest
from array import array
from pathlib import Path

from ai.training.prose.opening.interior.mutual.columns.audit import direct, match
from ai.training.prose.opening.interior.mutual.columns.run import HERE, RECORD
from ai.training.prose.opening.interior.mutual.ledger import menus
from ai.training.prose.opening.interior.mutual.test_mutual import examples
from ai.training.prose.opening.run import compile_cpp


def more(p: Path) -> None:
    """Append a pair of unequal sets where a perfect match loses at position one."""
    a = ((5, 6, 1), (5, 7, 2), (9, 2, 3), (9, 3, 4), (9, 4, 5))
    g = ((5, 7, 4), (5, 6, 1), (9, 2, 3))
    data = array("I", [900, 0, 12, len(a), len(g), len(a), 5, 7])
    for i, reply in enumerate(a):
        data.extend((i + 1, i + 1, *reply, 0, 0, 0))
    for i, reply in enumerate(g):
        data.extend((i + 5, i + 2, 0, 0, i + 5, 1, *reply, 0, 0, 0))
    with (p / "offers").open("ab") as f:
        data.tofile(f)


class Tests(unittest.TestCase):
    """Require all chosen labels to agree with explicit pair enumeration."""

    def test_branch(self) -> None:
        """A two-by-two first column outranks a one-by-three column."""
        a = {0: (5, 6, 0), 1: (5, 7, 0), 2: (9, 2, 3), 3: (9, 3, 4), 4: (9, 5, 6)}
        g = {0: (5, 7, 1), 1: (5, 6, 1), 2: (9, 2, 3)}
        r = match(a, g)
        self.assertEqual((r.first, r.top, r.depth), (2, 1, 2))
        self.assertEqual((r.d, r.g), ({0, 1}, {0, 1}))
        self.assertEqual(match(a, g, "d").g, {2})
        self.assertEqual(match({}, g).depth, 0)
        self.assertEqual(match({}, g).g, set(g))

    def test_binary(self) -> None:
        """Exercise opposed rankings, repeated words, tied maxima and early End."""
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            examples(p)
            more(p)
            out = p / "votes"
            exe = compile_cpp(HERE / "columns.cpp", p)
            subprocess.run([exe, p / "offers", out], check=True, capture_output=True)
            rows = RECORD.iter_unpack(out.read_bytes())
            for m, row in zip(menus(p / "offers"), rows, strict=True):
                wanted = direct(m)
                self.assertEqual((*wanted[:6], *wanted.labels), row)
                if m.h.number == 900:
                    self.assertEqual(wanted.depth, 6)
                    self.assertEqual(wanted.labels[3], 6)
                    self.assertEqual(wanted.labels[4], 0)
                    self.assertEqual(wanted.labels[7], 7)


if __name__ == "__main__":
    unittest.main()
