# ruff: file-ignore[pytest-unittest-assertion]
"""Test the census, article exclusions and literal and exchanged writers."""

from __future__ import annotations

import tempfile
import unittest
from array import array
from pathlib import Path

from ai.training.alternates.prepare import encode, inventory
from ai.training.alternates.reversal.check import present
from ai.training.alternates.reversal.choices import (
    Answer,
    Direct,
    answers,
    build,
    groups,
)
from ai.training.alternates.reversal.collect import Openings, collect, select
from ai.training.alternates.reversal.evaluate import Score, evaluate
from ai.training.alternates.reversal.overlap import record
from ai.training.alternates.reversal.prepare import count, fold
from ai.training.alternates.terms import Term, registry
from ai.training.completion.index import Index
from ai.training.completion.index import build as index
from ai.training.corpus.links.merge import ROW

SOURCE = [
    "Maple ( Grove )",
    "Grove ( Stone ) and Grove ( Stone )",
    "Grove ( Stone )",
    "High Grove ( Maple )",
    "grove ( MAPLE )",
    "Grove (",
    "Tall Cedar ( River )",
]
NEW = [
    "River ( Tall Cedar )",
    "Maple and Grove ( Maple )",
    "Grove ( Stone )",
    "Maple and Grove ( Maple )",
    "Grove (",
    "High Grove ( Forest )",
    "River ( Tall Cedar ) and Grove ( Forest )",
    "Some unmarked words",
]


def fixture(p: Path) -> None:
    """Give the first page in the second corpus an old ID for removal."""
    path = p / "locations/train"
    path.mkdir(parents=True)
    (path / "rows").write_bytes(array("I", range(len(SOURCE) + 1)).tobytes())
    (path / "ids").write_bytes(array("I", range(1, len(SOURCE) + 1)).tobytes())
    for name in ("dev", "test"):
        q = p / "locations" / name
        q.mkdir()
        (q / "ids").write_bytes(array("I", [10]).tobytes())
    (p / "train.txt").write_text("".join(t + "\n" for t in SOURCE), encoding="utf-8")
    links = p / "links"
    links.mkdir()
    (links / "train.ids").write_text("1\n" + "15\n" * (len(NEW) - 1), encoding="ascii")
    with (
        (links / "train.txt").open("wb") as text,
        (links / "train.rows").open("wb") as rows,
    ):
        for line in NEW:
            rows.write(ROW.pack(text.tell(), 0, 0))
            text.write((line + "\n").encode())
        rows.write(ROW.pack(text.tell(), 0, 0))
    index(links / "train.txt", links / "index")


def prepare(root: Path) -> dict[str, int]:
    """Use the real training census with two supplied backwards lookups."""
    encode(root, root)
    inventory(root, root, 1)
    words = (root / "words").read_text(encoding="utf-8").splitlines()
    ids = {term.text: i for i, term in enumerate(registry(root))}
    layout = root / "layout"
    layout.mkdir()
    (layout / "layouts").write_text(
        f"0 1 {words.index('(')} {words.index(')')} 2 2\n1 1 1 1 1 1\n",
        encoding="ascii",
    )
    (layout / "opposite").write_text(
        f"1 {ids['Grove']} {ids['Maple']} 1 0 0 -1\n"
        f"1 {ids['River']} {ids['Tall Cedar']} 1 0 0 -1\n",
        encoding="ascii",
    )
    fold(root)
    count(root, root)
    build(root)
    return ids


class Exchange(unittest.TestCase):
    """Run tiny examples through the production paths."""

    def test_census(self) -> None:
        """Check suffixes, casing, article counters and repeated observations."""
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            fixture(root)
            lookup = Index(root / "links/index")
            self.assertTrue(present(lookup, "RIVER", "Tall CEDAR"))
            self.assertTrue(present(lookup, "High Grove", "Forest"))
            self.assertFalse(present(lookup, "Tall Cedar", "River"))
            self.assertFalse(present(lookup, "River", "Tall"))
            ids = prepare(root)
            folder = root / "reversal"
            offers = answers(folder)
            d = offers[ids["Grove"]].direct
            self.assertEqual(
                (d.openings, d.any_opening, d.exact, d.folded), (4, 5, 1, 2)
            )
            self.assertEqual((d.count, d.ties), (2, 1))
            self.assertEqual(offers[ids["River"]].direct.any_opening, 0)
            select(root, root / "links", folder)
            record([root / "train.txt"], folder / "prior")
            collect(root / "links", folder, Openings(registry(root), offers))
            lines = (folder / "uses").read_text(encoding="utf-8").splitlines()
            self.assertEqual(
                lines,
                [
                    f"1 15 3 {ids['Grove']} 1 Maple )",
                    f"6 15 1 {ids['River']} 0 Tall Cedar ) and",
                    f"6 15 7 {ids['Grove']} 0 Forest )",
                ],
            )

    def test_replies(self) -> None:
        """Distinguish the full answer, its two-token start, End and swaps."""
        forms = [
            Term(t, 128, 128) for t in ("River", "Tall Cedar", "Howl Creek", "ABC")
        ]
        lookup = {term.text: i for i, term in enumerate(forms)}
        direct = Direct(1, 1, 0, 0, 0, 0, 1, 1)
        a = Answer(0, 1, 3, 0, 2, direct)
        names = {0: ""}
        self.assertIn("matched", list(groups(a, forms)))
        self.assertIn("capitals", list(groups(a._replace(y=3), forms)))
        first = evaluate(a, forms, names, lookup, "Tall Cedar ) and")
        self.assertTrue(first.full and first.pair and first.possible)
        self.assertFalse(first.full_swap or first.pair_direct)
        partial = evaluate(a, forms, names, lookup, "Tall Cedar near )")
        self.assertTrue(partial.pair and not partial.full)
        end = evaluate(a, forms, names, lookup, "")
        self.assertTrue(end.pair_direct)
        self.assertFalse(end.pair)
        swapped = evaluate(a, forms, names, lookup, "Howl Creek )")
        self.assertTrue(swapped.full_swap)
        s = Score()
        for response in (first, partial, end, swapped):
            s.observe(0, 10, response)
        self.assertEqual((s.gain, s.loss, s.n), (2, 1, 4))
        self.assertEqual(s.report()[-3:], (1, 1, 1))
