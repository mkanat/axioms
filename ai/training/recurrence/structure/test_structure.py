"""Check the interval geometry, proposal controls and exhaustive text screen."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library.

from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from array import array
from functools import cached_property
from itertools import product
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.completion.index import Index, build
from ai.training.recurrence.ledger import numbers, records
from ai.training.recurrence.structure.collect import Pattern, span
from ai.training.recurrence.structure.prefix import locate
from ai.training.recurrence.structure.search import Location, run_part
from ai.training.recurrence.survey import prepare

if TYPE_CHECKING:
    from ai.training.recurrence.ledger import Seq
    from ai.training.recurrence.structure.search import Marks


def index(rows: list[str], folder: Path) -> Index:
    """Index exactly the supplied fixture lines."""
    text = folder / "source"
    text.write_text("\n".join(rows) + "\n", encoding="utf-8")
    build(text, folder)
    return Index(folder)


def exhaustive(a: Seq, b: Seq) -> int:
    """Try every pair of flanks without assuming which is longer."""
    return min(
        max(len(a), len(b)) - i - j
        for i in range(min(len(a), len(b)) + 1)
        for j in range(min(len(a), len(b)) + 1 - i)
        if a[:i] == b[:i] and a[len(a) - j :] == b[len(b) - j :]
    )


class Intervals(unittest.TestCase):
    """Test overlap and changing lengths on all short binary strings."""

    def test_all(self) -> None:
        """Check the fast span calculation against unconstrained enumeration."""
        items = [s for n in range(6) for s in product((1, 2), repeat=n)]
        for a, b in product(items, repeat=2):
            self.assertEqual(span(a, b), exhaustive(a, b))


class Reuse(unittest.TestCase):
    """A small corpus with a repeated Collection at and away from Start."""

    @cached_property
    def t(self) -> Index:
        """Prepare the raw index in a temporary directory."""
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        return index(
            [
                "irrelevant red a b c d e red tail",
                "blue green a b c d e blue green tail",
                "blue green a b c d e blue",
                "a b c d e",
                "y y y y y y a b c d e y y y y y y six",
                "blue green a b c d e blue green",
                "x a b c d e",
                "x never",
                "z a b c d f z",
                "red green a b c d f red tail",
            ],
            Path(temp.name),
        )

    @cached_property
    def words(self) -> list[str]:
        """Include one previously unobserved Mass."""
        return [*self.t.words, "unknown"]

    @cached_property
    def ids(self) -> dict[str, int]:
        """Look up query spellings in the extended vocabulary."""
        return {w: i for i, w in enumerate(self.words)}

    def code(self, s: str) -> Seq:
        """Return fixture IDs, allowing an explicit empty End spelling."""
        return tuple(self.ids[w] for w in s.split(" "))

    def probe(self, x: str, suffix: str, shown: int = 1) -> Marks:
        """Declare every training paragraph except the first to be a lead."""
        pattern = Pattern(
            self.code(x),
            self.code("a b c d e"),
            self.code(suffix) if suffix else (),
            shown,
        )
        self.assertEqual(Pattern.parse(pattern.line()), pattern)
        result: Marks = {}
        run_part(self.t, 10, range(11, 19), self.words, [(pattern, result)])
        return result

    def test_wider(self) -> None:
        """Allow a return with extra tokens, still requiring the same tail."""
        r = self.probe("unknown", "tail")
        self.assertEqual(r["whole"], Location(10, 1, 1))
        self.assertEqual(r["lead_short"], Location(11, 0, 2))
        self.assertNotIn("lead_fixed", r)
        self.assertNotIn("literal", r)
        self.assertIn("changed", r)
        r = self.probe("blue green", "tail", 2)
        self.assertEqual(r["same"], Location(11, 0, 2))
        self.assertEqual(r["lead_fixed"], r["same"])

    def test_no_width_limit(self) -> None:
        """Check an otherwise matching passage with a six-token Y."""
        r = self.probe("x", "six")
        self.assertEqual(r["whole"], Location(14, 0, 6))
        self.assertNotIn("short", r)

    def test_end(self) -> None:
        """Match exact End and guard against claiming the first token of the next row."""
        t = Pattern(self.code("blue green"), self.code("a b c d e"), (0,), 2)
        found: Marks = {}
        run_part(self.t, 0, [0], self.words, [(t, found)])
        self.assertEqual(found["same"], Location(5, 0, 2))
        self.assertNotIn("changed", found)
        self.assertNotIn("whole", self.probe("x", "never"))

    def test_truncated(self) -> None:
        """A one-token fragment of X can have a literal witness without a full Y."""
        p = Pattern(self.code("z unknown"), self.code("a b c d f"), (), 1)
        q = Pattern(self.code("red green"), self.code("a b c d f"), (), 1)
        absent: Marks = {}
        partial: Marks = {}
        run_part(self.t, 0, [0], self.words, [(p, absent), (q, partial)])
        self.assertNotIn("literal", absent)
        self.assertEqual(partial["literal"], Location(9, 0, 2))
        self.assertNotIn("same", partial)

    def test_prefix(self) -> None:
        """Find a repeated prefix away from the first word and skip absent extensions."""
        known = self.code("a b c d e red")
        items = {
            known,
            self.code("a b c d e never"),
            self.code("a b c d e never tail"),
            self.code("z a b c d unknown"),
        }
        self.assertEqual(locate(self.t, 20, self.words, items), {known: (20, 2)})


@unittest.skipUnless(shutil.which("g++"), "C++ compiler unavailable")
class Writer(unittest.TestCase):
    """Exercise all nearest controls on overlapping and disjoint supporting sets."""

    def test_nearest(self) -> None:
        """A closer negative site blocks a farther return, regardless of frequency."""
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            t = index(
                [
                    "red a b v c d e red tail",
                    "green a b v c d e green tail",
                    "blue a b w c d e absent tail",
                    "big black a b w c d e absent tail",
                ],
                folder,
            )
            prepare(folder, folder)
            (folder / "frames").write_text("1 2 3 4 5 0 4 2\n", encoding="utf-8")
            arr = array("I", [0, 7, 1, 0, 1, 7, 1, 0, 2, 7, 1, 6, 3, 8, 2, 6])
            (folder / "sites").write_bytes(arr.tobytes())
            with (folder / "dev.requests").open("w", encoding="utf-8") as f:
                for i, word in enumerate(("w", "v", "absent")):
                    print(
                        i,
                        8,
                        *t.encode(f"big red a b {word} c d e".split()),
                        1,
                        2,
                        0,
                        file=f,
                    )
            (folder / "dev.tsv").write_text(
                "header\n" + "".join(f"{i} 8 0 2 2 3 4\n" for i in range(3)),
                encoding="utf-8",
            )
            exe = folder / "writer"
            output = folder / "output"
            subprocess.run(
                [
                    "g++",
                    "-std=c++20",
                    Path(__file__).with_name("nearest.cpp"),
                    "-o",
                    exe,
                ],
                check=True,
            )
            subprocess.run([exe, folder, folder, "dev", output], check=True)
            a, b, c = records(output)
            self.assertEqual(a["step"], "6")
            self.assertEqual(a["move"], a["raw"])
            self.assertEqual(numbers(a["move"]), (*t.encode(["absent", "tail"]), 0))
            self.assertEqual(numbers(b["move"]), (*t.encode(["big", "red", "tail"]), 0))
            self.assertEqual(b["votes"], "2")
            self.assertEqual((c["gap"], c["count"], c["tied"]), ("1", "4", "1"))
            self.assertEqual(c["move"], b["move"])
            self.assertEqual(c["ends"], c["length"])
            self.assertEqual(c["raw"], a["move"])
