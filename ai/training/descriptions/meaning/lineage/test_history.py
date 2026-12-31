# ruff: file-ignore[pytest-unittest-assertion]
"""A later election can be caused by observations of this pair or of its rival."""

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, ClassVar, override

from ai.training.descriptions.meaning.discover import build, run
from ai.training.descriptions.meaning.lineage.history import read_history
from ai.training.descriptions.meaning.prepare import encode
from ai.training.descriptions.meaning.replay import EXPOSURE, HIT, PICK, STATS

if TYPE_CHECKING:
    from ai.training.descriptions.meaning.lineage.history import Details


def setup(root: Path) -> None:
    """Make a count-level example to test all removal decisions independently."""
    rows = [("", "")] * 40
    rows[1] = ("alpha dog fish horse", "beta cat eel goat")
    for page in range(7):
        rows[5 * page] = "shared source", "shared target"
        rows[5 * page + 2] = "earlier", "later"
    encode(rows, root)
    names = (root / "words").read_text(encoding="utf-8").splitlines()
    for j in range(64):
        for k in (1, 2, 3):
            (root / f"hits{k}.{j}").touch()
    for j in (1, 2, 3):
        (root / f"p{j}.fraction").touch()
    records = bytearray()
    exposure = bytearray()
    direct = bytearray()
    changed = bytearray()
    elected = bytearray()

    def pair(x: str, y: str) -> tuple[int, ...]:
        return names.index(x), 0, 0, names.index(y), 0, 0

    def literal(k: tuple[int, ...], n: int) -> None:
        for i in range(n):
            direct.extend(HIT.pack(*k, 5 * i, 11 + i % 3, 0))

    def winner(k: tuple[int, ...], n: int) -> None:
        records.extend(STATS.pack(*k, n, n, n, 0, 1, n))
        elected.extend(PICK.pack(*k, n, n, n, 0))
        exposure.extend(EXPOSURE.pack(10, 10, n))

    # A former rival of alpha gains a fourth origin in another arrangement.
    # Its new arrangement covers only two pages and it loses to an unchanged pair.
    ab = pair("alpha", "beta")
    ac = pair("alpha", "cat")
    literal(ab, 3)
    winner(ab, 3)
    literal(ac, 4)
    for i in range(4):
        changed.extend(HIT.pack(*ac, 5 * (i % 2) + 2, 14 + i, 2))
    records.extend(STATS.pack(*ac, 6, 7, 4, 2, 2, 2))
    exposure.extend(EXPOSURE.pack(10, 10, 6))

    # Dog needs an extra disjoint placement to pass the article threshold.
    de = pair("dog", "eel")
    literal(de, 2)
    changed.extend(HIT.pack(*de, 2, 13, 0))
    winner(de, 3)

    # Fish needs an additional placement to beat another source for goat.
    fg = pair("fish", "goat")
    hg = pair("horse", "goat")
    literal(fg, 3)
    changed.extend(HIT.pack(*fg, 2, 14, 0))
    winner(fg, 4)
    literal(hg, 3)
    records.extend(STATS.pack(*hg, 3, 3, 3, 0, 1, 3))
    exposure.extend(EXPOSURE.pack(10, 10, 3))
    (root / "p3").write_bytes(records)
    (root / "p3.f").write_bytes(exposure)
    (root / "hits1.0").write_bytes(direct)
    (root / "hits2.0").write_bytes(changed)
    (root / "p2.fraction").write_bytes(elected)
    (root / "p3.fraction").write_bytes(elected)


class TestLineage(unittest.TestCase):
    """Use synthetic records with one reason for each of three changed decisions."""

    rows: ClassVar[Details]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Run the recount on known opportunities and placements."""
        root = Path(cls.enterClassContext(TemporaryDirectory()))
        setup(root)
        (root / "lineage").mkdir()
        run(build("lineage/trace", root), root, root / "history.tsv")
        cls.rows = read_history(root)

    def test_rival(self) -> None:
        """No new evidence is needed for the winner itself."""
        item = self.rows[("alpha", "beta")]
        self.assertTrue({"later_rivals", "later_no_new_hit"} <= set(item.scopes()))
        self.assertEqual(item.observed(1, 1), (True, True))
        self.assertEqual(item.observed(-1, -1), (False, False))

    def test_needed(self) -> None:
        """One more article is necessary to meet the minimum."""
        item = self.rows[("dog", "eel")]
        self.assertTrue({"needs_separate", "later_needs_own"} <= set(item.scopes()))
        self.assertEqual(item.number("direct_threshold"), 0)
        self.assertEqual(item.number("literal"), 2)
        self.assertEqual(item.number("new_second"), 1)

    def test_rank(self) -> None:
        """The minimum remains satisfied but an unresolved tie would prevent election."""
        item = self.rows[("fish", "goat")]
        self.assertIn("later_needs_own_rank", set(item.scopes()))
        self.assertEqual(item.number("direct_threshold"), 1)
        self.assertEqual(item.number("keep_direct"), 0)
        self.assertEqual(item.number("keep_earlier"), 1)


if __name__ == "__main__":
    unittest.main()
