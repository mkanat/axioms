# ruff: file-ignore[pytest-unittest-assertion]
"""Exercise width changes, new votes and generated-prefix restarts on tiny corpora."""

from __future__ import annotations

import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, ClassVar, override

from ai.training.prose.opening import test_opening as opening
from ai.training.prose.opening.following.records import generated
from ai.training.prose.opening.following.run import HERE, VIEWS, write
from ai.training.prose.opening.following.score import Trial, observed
from ai.training.prose.opening.ledger import DATA
from ai.training.prose.opening.run import compile_cpp

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.prose.opening.following.records import Case
    from ai.training.prose.opening.ledger import Tokens


def direct(prompt: Tokens, training: Sequence[Tokens]) -> tuple[int, Tokens]:
    """Count every literal suffix occurrence by straightforward enumeration."""
    for n in range(len(prompt), 0, -1):
        votes = Counter(
            (*row[j : j + 6], 0)[:6]
            for row in training
            for j in range(n, len(row) + 1)
            if row[j - n : j] == prompt[-n:]
        )
        if votes:
            return n, votes.most_common(1)[0][0]
    return 0, ()


def training() -> list[str]:
    """Build three distinct supporting openings in each competing group."""
    rows = []
    for i, y in enumerate(("Red", "Blue Hill", "Green")):
        mid = "alpha" if not i else "beta"
        rows.append(
            f"{y} uses a neat frame here {y} first second third fourth {mid} fifth sixth seventh eighth ninth"
        )
    for y in ("Pine Tree Oak", "Lime", "Poplar Park"):
        rows.append(
            f"{y} another group has this shape a b c d e {y} follows beyond the horizon as planned"
        )
    for y in ("Raven", "Jay", "Finch"):
        rows.append(f"{y} third frame stops quite early {y} yes")
    return rows


class Extended(unittest.TestCase):
    """Obtain the original opening votes independently before testing the next block."""

    replies: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Build the original study once, then compile only the new pass."""
        opening.Suite.setUpClass()
        cls.addClassCleanup(opening.Suite.doClassCleanups)
        t = TemporaryDirectory(dir=DATA if DATA.exists() else None)
        cls.addClassCleanup(t.cleanup)
        cls.replies = compile_cpp(HERE / "replies.cpp", Path(t.name))

    def exercise(
        self, first: str = ""
    ) -> tuple[opening.Fixture, dict[tuple[int, str], Case]]:
        """Verify ordinary and partial returns against a direct literal enumeration."""
        s = opening.Suite()
        s.setUp()
        self.addCleanup(s.doCleanups)
        rows = training()
        x = [
            f"New City uses a neat frame here {first}",
            "Novel Child another group has this shape",
            "Falcon third frame stops quite early",
        ]
        case = s.prepare(rows, list(range(len(rows))), x)
        s.verify(case)
        folder = s.out / "following"
        folder.mkdir()
        write(s.root, s.out, "dev", folder, (self.replies, s.programs["live"]))
        found = {}
        for view in VIEWS:
            for result in generated(folder, view):
                d = result.d
                p = tuple(case.dev.row(d.row, d.cut))
                self.assertEqual(result.block[d.h : d.anchor()], p[: d.width])
                if not d.terminal:
                    self.assertEqual(
                        direct(p + result.block, case.rows),
                        (d.literal, result.replies["one"]),
                    )
                    self.assertEqual(
                        direct(result.block[d.h :], case.rows),
                        (d.shortened, result.replies["short"]),
                    )
                    y = case.rows[case.matrix.site(d.site).row][: d.y]
                    alternate = p + result.block[: d.h] + y + result.block[d.anchor() :]
                    self.assertEqual(
                        direct(alternate, case.rows),
                        (d.placeholder, result.replies["placeholder"]),
                    )
                if d.cut == d.width + 5:
                    found[(d.row, view)] = result
        return case, found

    def test_move(self) -> None:
        """Keep the newly returned words and move the subsequent positions too."""
        case, found = self.exercise()
        edge = found[(0, "edge")]
        after = found[(0, "beyond")]
        self.assertEqual((after.d.support, after.d.votes), (3, 2))
        self.assertEqual(after.block, tuple(case.dev.row(0, 2)) + case.rows[0][7:11])
        self.assertEqual(edge.replies["one"], ())
        self.assertEqual(edge.replies["edge"], case.rows[0][7:13])
        self.assertEqual(edge.replies["fixed"], case.rows[0][8:14])
        self.assertEqual(after.replies["edge"], case.rows[0][11:17])
        self.assertEqual(after.replies["pool"], case.rows[1][13:19])
        self.assertNotEqual(after.replies["edge"], after.replies["pool"])
        short = found[(1, "beyond")]
        self.assertEqual(short, found[(1, "edge")])
        self.assertEqual((short.d.h, short.d.width, short.d.y, short.d.g), (5, 2, 3, 7))
        self.assertEqual(short.replies["fixed"][0], case.rows[3][2])
        self.assertEqual(short.replies["edge"], case.rows[3][-6:])
        self.assertEqual(found[(2, "beyond")].d.terminal, 1)
        self.assertEqual(found[(2, "edge")].d.terminal, 0)

    def test_hidden(self) -> None:
        """Changing all the words after the first cut has no effect at that cut."""
        _, a = self.exercise("Red City goes just as well")
        _, b = self.exercise("New City first second third fourth")
        self.assertEqual(a[(0, "edge")], b[(0, "edge")])
        self.assertEqual(a[(0, "beyond")], b[(0, "beyond")])

    def test_chain(self) -> None:
        """A correct local continuation cannot redeem an incorrect first block."""
        _, found = self.exercise()
        case = found[(0, "beyond")]
        tail = case.replies["pool"]
        trial = Trial(
            case,
            1,
            first=True,
            placed=True,
            correct=False,
            six=True,
            truth=tail,
            clear=True,
            unknown=True,
            unseen=False,
        )
        self.assertEqual(observed(trial, tail), (False, False, False, True))
        self.assertEqual(
            observed(trial._replace(correct=True), tail), (True, True, True, True)
        )
        stopped = trial._replace(correct=True, six=False, truth=(0,))
        self.assertEqual(observed(stopped, (0,)), (True, False, True, False))
        self.assertEqual(observed(stopped, ()), (False, False, False, False))
