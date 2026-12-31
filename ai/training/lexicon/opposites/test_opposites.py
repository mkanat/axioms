# ruff: file-ignore[pytest-unittest-assertion]
"""Exercise every binary table on isolated rows and audit the judgments independently."""

from __future__ import annotations

import io
import subprocess
import tempfile
import unittest
from collections import defaultdict
from contextlib import redirect_stdout
from pathlib import Path
from typing import ClassVar, override

from ai.training.completion.index import Index, build
from ai.training.lexicon.opposites.blind import Case, batch, independent
from ai.training.lexicon.opposites.derive import compile_program, divisions
from ai.training.lexicon.opposites.dictionary import A, Link, S, Series
from ai.training.lexicon.opposites.discover import Anchor, Witness
from ai.training.lexicon.opposites.exclude import EVENT, Expansions
from ai.training.lexicon.opposites.forms import Sign
from ai.training.lexicon.opposites.inventory import Exchange, additions
from ai.training.lexicon.opposites.measure import Pair, means
from ai.training.lexicon.opposites.recursive import Neighbors
from ai.training.lexicon.opposites.write import METHODS

LINES = (
    "between east and west",
    "east and north",
    "between west and east",
    "between east had north",
    "east and north between",
    "east and",
    "between east and east",
    "near between east and west",
    "between east and north",
    "between east and north",
    "between east and north",
)


def fixture(path: Path) -> Index:
    """Use one book per paragraph, omitting the final three."""
    rows = path / "raw"
    rows.write_text("\n".join(LINES) + "\n", encoding="ascii")
    with redirect_stdout(io.StringIO()):
        build(rows, path / "index")
    table = Index(path / "index")
    selected = [int(i < len(LINES) - 3) for i in range(len(LINES))]
    divisions(path / "ends", list(table.starts), selected)
    (path / "keep").write_text(" ".join(map(str, selected)), encoding="ascii")
    (path / "starts").write_text(" ".join(map(str, table.starts)), encoding="ascii")
    (path / "alpha").write_bytes(bytes(w.isalpha() for w in table.words))
    v = table.ids
    (path / "words").write_text(
        "".join(f"{w} {v[w]}\n" for w in ("east", "west", "north")), encoding="ascii"
    )
    (path / "pairs").write_text(
        f"{v['east']} {v['north']}\n{v['east']} {v['west']}\n", encoding="ascii"
    )
    (path / "occupants").write_text(
        "1 east north 1 0\n2 east west 1 0\n", encoding="ascii"
    )
    signs = f"30 1 1 1 {v['between']} {v['and']}\n40 1 2 1 {v['near']} {v['between']} {v['and']}\n"
    (path / "rules").write_text(signs, encoding="ascii")
    (path / "channels").write_text(signs, encoding="ascii")
    return table


def forecasts(path: Path, table: Index) -> None:
    """Predict the visible endpoint as the test word, regardless of the true one."""
    with (path / "forecast").open("w", encoding="ascii") as f:
        print(
            "channel gap x exact eligible earlier joint_support other_support",
            *METHODS,
            file=f,
        )
        for c in (2, 61, 81):
            for x in table.encode(("east", "west", "north")):
                print(c, 2, x, 1, 1, 1, 2, 1, *[x for _ in METHODS], file=f)


class Binary(unittest.TestCase):
    """Read the same held positions by separate counters and by direct inspection."""

    path: ClassVar[Path]
    table: ClassVar[Index]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile each command in a disposable directory."""
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        p = Path(folder.name)
        cls.path = p
        cls.table = fixture(p)
        forecasts(p, cls.table)
        text = p / "index" / "text"
        for name, args in (
            ("scan", [text, p / "starts", p / "pairs", p / "intervals", p / "keep"]),
            ("count", [p]),
            ("gather", [p, text, p / "ends", p / "pg.events"]),
            ("literal", [p]),
            ("score", [p, p / "actual", p / "pg.events"]),
        ):
            subprocess.run(
                [compile_program(name, p), *args], capture_output=True, check=True
            )

    def test_sites(self) -> None:
        """Check literal versus earlier support, all observed orders, and skipped books."""
        with (self.path / "counts").open() as f:
            names = next(f).split()
            a, b = [dict(zip(names, map(int, row.split()), strict=True)) for row in f]
        self.assertEqual((a["joint"], a["inside"], a["left"], a["after"]), (0, 2, 1, 1))
        self.assertEqual((b["joint"], b["inside"], b["left"], b["after"]), (3, 3, 3, 0))
        self.assertEqual((a["reversed"], b["reversed"]), (0, 1))
        self.assertEqual((b["before_books"], b["back_books"]), (2, 1))

    def test_gather(self) -> None:
        """Choose the longest earlier marker, keeping End and literal out-of-set words."""
        records = list(EVENT.iter_unpack((self.path / "pg.events").read_bytes()))
        self.assertEqual([r[4] for r in records], [30, 0, 30, 0, 0, 30, 40])
        self.assertEqual(records[4][-1], 0)
        v = self.table.ids
        offered = [
            tuple(map(int, line.split()))
            for line in (self.path / "offered").read_text().splitlines()
        ]
        self.assertIn((61, v["east"], v["west"], 2, self.table.starts[0] + 1), offered)
        self.assertIn((81, v["east"], v["west"], 1, self.table.starts[7] + 2), offered)

    def test_open(self) -> None:
        """Do not condition on target membership when measuring open answers."""
        rows = (self.path / "actual.txt").read_text().splitlines()
        result = {
            f[0]: (int(f[2]), int(f[4]))
            for line in rows[1:]
            if (f := line.split())[1] == "visible"
        }
        self.assertEqual(result["all"], (4, 1))
        self.assertEqual(result["possible"], (3, 0))
        self.assertNotIn("new", result)


class Procedure(unittest.TestCase):
    """Check support, blinding, aggregation and contradiction handling."""

    def test_positions(self) -> None:
        """Require nonoverlapping words and distinct eligible pairs."""
        words = {"lucky", "unlucky", "luck", "luckily"}
        self.assertIn(
            Exchange("lucky", "unlucky", "initial", "un"), list(additions(words))
        )
        t = Witness(18, 2, 11, 4, 0, 8, 9, 3, 0, 0, 0, 0)
        anchors = list(t.anchors(["", "a", "b", "or", "whether"]))
        self.assertEqual(
            anchors, [Anchor((), (3,)), Anchor((4,), (3,)), Anchor((0, 4), (3,))]
        )
        sign = Sign(1, anchors[1], 60, 20, 0, 0, 20, 0, 0)
        self.assertTrue(sign.supports(20, 3))
        self.assertFalse(sign._replace(books=19).supports(20, 3))
        self.assertFalse(sign._replace(total=61).supports(20, 3))

    def test_drop(self) -> None:
        """Retain a book with another interior after excluding the current one."""
        e = Expansions()
        e.enter(4, 1)
        e.enter(4, 1)
        e.finish()
        e.enter(4, 1)
        e.enter(4, 2)
        e.finish()
        self.assertEqual(e.total[4], 4)
        self.assertEqual(e.count[4], 2)
        self.assertEqual(e.only[(4, 1)], 1)
        self.assertEqual(e.only[(4, 2)], 0)

    def test_recursive(self) -> None:
        """Exclude common marked links from mixed evidence even if narrow as well."""
        links: list[dict[str, set[str]]] = [
            defaultdict[(str, set[str])](set) for _ in range(5)
        ]
        graph = Neighbors(*links)
        graph.narrow["y"] = {"a", "b"}
        graph.joint["x"] = {"a", "b"}
        graph.joint["y"] = {"b"}
        d = graph.evidence("x", "y")
        self.assertEqual((d["same"], d["mixed"]), (1, 1))

    def test_readers(self) -> None:
        """Separate the two cases with a common carrier and all shared spellings."""
        a = Case("joint", 2, "full", "empty", 4, 13)
        b = Case("control", 2, "full", "deep", 4, 13)
        self.assertFalse(independent("happy", "unhappy"))
        for reader in (0, 1):
            self.assertNotEqual(batch(a, reader), batch(b, reader))

    def test_ambiguity(self) -> None:
        """Discard direct contradictions and retain the reported sense IDs."""
        link = Link()
        link.observe(("x", 1, 1), A, native=True)
        link.observe(("y", 2, 1), S, native=False)
        self.assertEqual(link.label("local"), A)
        self.assertEqual(link.label("expanded"), "")
        link.observe(("y", 3, -1), S, native=True)
        self.assertEqual(link.label("local"), "")

    def test_weight(self) -> None:
        """Weight each lexical anchor once, then match controls by active counts."""
        series = Series()
        for x in ("x", "x", "x", "y"):
            series.add(x, {"joint": 2 * int(x == "x"), "gap": 1})
        self.assertEqual(next(series.rows("all")).split()[6], "50.0000")
        result = means([Pair(1, 3, 2, 2, 1), Pair(2, 5, 10, 1, 3)])
        self.assertEqual(result[:6], (2, 2, 8, 12, 3, 3.0))


if __name__ == "__main__":
    unittest.main()
