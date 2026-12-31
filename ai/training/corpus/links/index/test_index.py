# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Compare the external order with in-memory rows and check the verifier itself."""

from __future__ import annotations

import hashlib
import io
import subprocess
import unittest
from array import array
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.completion import build_large, index
from ai.training.corpus.links.index.build import (
    BASE,
    compile_helper,
    decode,
    fingerprint,
    sort,
    spread,
    verify,
)
from ai.training.corpus.links.index.matrix import MASSES, Matrix
from ai.training.corpus.links.index.sample import contexts, lookup, report

TEXT = "a b x\nB x\nA B x\n\nx\nStraße STRASSE . x\nB X\nA b x\nA B x"


def numbers(path: Path) -> list[int]:
    """Read the small native integer fixtures."""
    return list(memoryview(path.read_bytes()).cast("I"))


def replace(path: Path, values: list[int]) -> None:
    """Write an intentional corruption to an isolated test file."""
    path.write_bytes(array("I", values).tobytes())


class CheckMatrix(unittest.TestCase):
    """Use the six illustrative rows only in tests."""

    def test_paper(self) -> None:
        """Confirm the two original sets before changing the corpus."""
        rows = [
            "the brown fox jumped over the low wall .",
            "the cat jumped onto the wall .",
            "the boy jumped into the cold water .",
            "the frog jumped into the water .",
            "a horse jumped over the wooden fence .",
            "the little dog jumped over the fence .",
        ]
        m = Matrix()
        for row in rows:
            m.observe(row.split())
        output = io.StringIO()
        with redirect_stdout(output):
            m.report()
        for word in MASSES[:3]:
            self.assertIn(f"{word} 1 0 1 0 1 0\n", output.getvalue())
            self.assertIn(f"{word} 1 0 0 0\n", output.getvalue())
        for word in MASSES[3:]:
            self.assertIn(f"{word} 1 1 1 1 0 2\n", output.getvalue())
            self.assertIn(f"{word} 0 1 0 1\n", output.getvalue())
        m.reverse[("jumped", "low", -3)] -= 1
        with self.assertRaises(ValueError):
            m.report()

    def test_origin_order(self) -> None:
        """An initial 'the' cannot serve as the later origin."""
        m = Matrix()
        m.observe(["the", "wall", ".", "jumped", "over", "the", "fence", "."])
        self.assertEqual(m.cells[("wall", "the", 1)], 0)
        self.assertEqual(m.cells[("wall", ".", -1)], 1)
        self.assertEqual(m.cells[("fence", "the", 1)], 1)
        self.assertEqual(m.shared[("fence", 3, -1)], 1)

    def test_repetition(self) -> None:
        """Keep repeated occurrences distinct from exact written Collections."""
        m = Matrix()
        for prefix in ("she", "he", "they"):
            m.observe([prefix, "jumped", "over", "the", "wall", "."])
        m.observe(["they", "jumped", "onto", "the", "wall", "."])
        key = ("wall", 3, -1)
        self.assertEqual(m.shared[key], 4)
        self.assertEqual(len(m.strings[key]), 2)


class CheckIndex(unittest.TestCase):
    """Include first and second Masses, empty lines and wide spelling lists."""

    tmp: Path = Path()
    source: Path = Path()
    root: Path = Path()
    positions: Path = Path()
    order: ClassVar[Path]
    verify: ClassVar[Path]
    decoder: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Share only the three C++20 programs across fixtures."""
        folder = TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        root = Path(folder.name)
        cls.order = compile_helper("order", root)
        cls.verify = compile_helper("verify", root)
        cls.decoder = compile_helper("decode", root)

    @override
    def setUp(self) -> None:
        """Create a distinct miniature integer corpus for each check."""
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tmp = Path(folder.name)
        self.source = self.tmp / "source"
        self.source.write_text(TEXT, encoding="utf-8")
        self.root = self.tmp / "index"
        self.positions = self.root / "positions"
        build_large.prepare(self.source, self.root)

    def test_equal(self) -> None:
        """Compare every byte, forcing extra runs for frequent words."""
        expected = self.tmp / "expected"
        with redirect_stdout(io.StringIO()):
            index.build(self.source, expected)
        for name in BASE:
            self.assertEqual(
                (expected / name).read_bytes(), (self.root / name).read_bytes()
            )
        for batch, window in ((3, 2), (6, 7), (100, 100)):
            with self.subTest(batch=batch, window=window):
                sort(self.order, self.root, self.tmp, self.positions, batch)
                verify(self.verify, self.root, self.tmp, self.positions, window)
                self.assertEqual(
                    (expected / "positions").read_bytes(), self.positions.read_bytes()
                )
        with redirect_stdout(io.StringIO()):
            spread(self.root)

    def test_multiple_bytes(self) -> None:
        """Check independent ordering of predecessor IDs above byte boundaries."""
        rows = [
            " ".join(f"w{i}" for i in range(66_000)),
            "w65535 w0 target",
            "w1 w65536 target",
            "w1 w0 target",
            "w255 w0 target",
            "w0 target",
            "target",
        ]
        self.source.write_text("\n".join(rows), encoding="utf-8")
        build_large.prepare(self.source, self.root)
        sort(self.order, self.root, self.tmp, self.positions, 70_000)
        verify(self.verify, self.root, self.tmp, self.positions, 10_000)
        t = index.Index(self.root)
        seen = t.witnesses(t.encode(["target"]), 1)
        self.assertEqual([t.row(p) for p in seen], [6, 5, 3, 4, 1, 2])

    def test_paper(self) -> None:
        """Compare raw and indexed occurrences through punctuation and End."""
        self.source.write_text(
            "She jumped over the wooden fence .\nJumped over the\n"
            "Jumped over me . He jumped\nover the fence .\n",
            encoding="utf-8",
        )
        build_large.prepare(self.source, self.root)
        sort(self.order, self.root, self.tmp, self.positions)
        t = index.Index(self.root)
        self.assertEqual(lookup(t, 3), [(0, 3), (1, 2)])
        out = io.StringIO()
        with redirect_stdout(out):
            report(self.source, t)
        self.assertIn("jumped 4\njumped over 3\njumped over the 2", out.getvalue())
        self.assertIn("Next 2 distinct [('wooden', 1), ('[End]', 1)]", out.getvalue())
        self.assertIn("Before fence and a period [('wooden', 1)]", out.getvalue())
        self.assertIn("After four together [('wooden', 1)]", out.getvalue())

    def test_separate(self) -> None:
        """Independent displacements can agree without a shared occurrence."""
        self.source.write_text(
            "jumped into a long pool . the long fence .\n",
            encoding="utf-8",
        )
        out = io.StringIO()
        with redirect_stdout(out):
            report(self.source)
        self.assertIn("Paragraphs 1\nSeparate 1 1 1 1 0 0 0", out.getvalue())
        self.assertIn("Together 1 0 0 0 0 0 0", out.getvalue())
        self.assertIn("At periods 1\nSeparate 1 0 0 0 0 0 0", out.getvalue())

    def test_prefix(self) -> None:
        """Words to the right cannot qualify a prefix for the first column."""
        self.source.write_text(
            "They jumped over the horse .\n"
            "A horse once jumped over the fence .\n"
            "The cow jumped over the\n",
            encoding="utf-8",
        )
        build_large.prepare(self.source, self.root)
        sort(self.order, self.root, self.tmp, self.positions)
        out = io.StringIO()
        with redirect_stdout(out):
            contexts(index.Index(self.root))
        self.assertIn("horse earlier 1 [('fence', 1)]", out.getvalue())
        self.assertIn("horse adjacent 0 []", out.getvalue())
        self.assertIn("cow with the 1 [('[End]', 1)]", out.getvalue())

    def test_decode(self) -> None:
        """Recover normalized Unicode, row boundaries and the last newline."""
        raw, folded = fingerprint(self.source)
        self.assertEqual(raw, hashlib.sha256(TEXT.encode()).hexdigest())
        self.assertEqual(
            folded, hashlib.sha256((TEXT.casefold() + "\n").encode()).hexdigest()
        )
        with redirect_stdout(io.StringIO()):
            decode(self.decoder, self.root, folded)
        with self.assertRaises(ValueError):
            decode(self.decoder, self.root, raw)

    def test_query(self) -> None:
        """Check a repeated triple and reject spurious cross-row matches."""
        sort(self.order, self.root, self.tmp, self.positions, 5)
        table = index.Index(self.root)
        self.assertTrue(table.contains(table.encode(["STRASSE", "Straße", ".", "x"])))
        self.assertFalse(table.contains(table.encode(["x", "a"])))
        seen = table.witnesses(table.encode(["a", "b", "x"]), 3)
        self.assertEqual([table.row(p) for p in seen], [0, 2, 7, 8])
        self.assertEqual(table.witnesses(table.encode(["x"]), 1)[0], table.starts[4])

    def test_corrupt_postings(self) -> None:
        """Check rejection of wrong ties, omissions, duplicates and wrong rows."""
        sort(self.order, self.root, self.tmp, self.positions, 4)
        order = numbers(self.positions)
        for i, j in ((0, 1), (1, 2), (0, -1), (-1, -2)):
            bad = order.copy()
            bad[i], bad[j] = bad[j], bad[i]
            self.reject(bad)
        self.reject(order[:-1])
        self.reject([order[1], *order[1:]])
        self.reject([0, *order[1:]])
        self.reject([numbers(self.root / "starts")[1] - 1, *order[1:]])

    def reject(self, bad: list[int]) -> None:
        """Force positions in different chunks and compare their merged order."""
        replace(self.positions, bad)
        with TemporaryDirectory(dir=self.tmp) as tmp:
            r = subprocess.run(
                [self.verify, self.root, tmp, self.positions, "3"],
                capture_output=True,
                check=False,
            )
        self.assertNotEqual(r.returncode, 0)

    def test_corrupt_source(self) -> None:
        """Check row, count and spelling validation before publishing."""
        for name, i in (("text", 0), ("text", 2), ("starts", 2), ("counts", -2)):
            path = self.root / name
            real = numbers(path)
            bad = real.copy()
            bad[i] += 1
            replace(path, bad)
            result = subprocess.run(
                [self.decoder, self.root], capture_output=True, check=False
            )
            self.assertNotEqual(result.returncode, 0)
            replace(path, real)
        words = self.root / "words"
        words.write_text(
            words.read_text(encoding="utf-8").replace("\na\n", "\nb\n"),
            encoding="utf-8",
        )
        result = subprocess.run(
            [self.decoder, self.root], capture_output=True, check=False
        )
        self.assertNotEqual(result.returncode, 0)
