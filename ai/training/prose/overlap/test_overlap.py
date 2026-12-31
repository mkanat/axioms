"""Compare the streaming search with exhaustive exact placements in tiny rows."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]

from __future__ import annotations

import subprocess
import unittest
from array import array
from itertools import chain
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, ClassVar, override

from ai.training.prose.overlap.audit import UNAVAILABLE, Records, numbers
from ai.training.prose.overlap.pieces import observed
from ai.training.prose.overlap.run import compile_scan

if TYPE_CHECKING:
    from collections.abc import Iterable

type Row = tuple[int, ...]
type Book = list[Row]


def save(file: Path, values: Iterable[int]) -> None:
    """Write a tiny stream of unsigned token IDs."""
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_bytes(array("I", values).tobytes())


def encode(folder: Path, rows: Book) -> None:
    """Create row offsets independently of the training index."""
    positions = [0, 0]
    starts = [2]
    for w in rows:
        positions.extend(w)
        positions.append(0)
        starts.append(len(positions))
    save(folder / "text", positions)
    save(folder / "starts", starts)


def oracle(train: Book, sizes: set[int]) -> dict[Row, int]:
    """Record the very first occurrence of each span without crossing a row."""
    known: dict[Row, int] = {}
    base = 2
    for text in train:
        for width in sizes:
            for at in range(len(text) - width + 1):
                known.setdefault(text[at : at + width], base + at)
        base += len(text) + 1
    return known


def literal(path: Path, train: Book, held: Book) -> None:
    """Write an exhaustive one-site width ledger, omitting unused fields."""
    known = oracle(train, set(range(1, max(map(len, held)) + 1)))

    def entries() -> Iterable[int]:
        for words in held:
            for cut in range(1, len(words) + 1):
                widths = (cut - j for j in range(cut) if words[j:cut] in known)
                yield max(widths, default=0)
                yield from (0,) * 7

    save(path, entries())


class Search(unittest.TestCase):
    """Check witness offsets, short positions, threshold edges and arbitrary queries."""

    exe: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Build the production search once."""
        temporary = TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        cls.exe = compile_scan("scan", Path(temporary.name))

    def check(self, train: Book, held: Book) -> Records:
        """Require every compact output to agree with exhaustive enumeration."""
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        table = root / "links" / "index"
        trial = root / "prose" / "dev"
        out = root / "prose" / "overlap"
        out.mkdir(parents=True)
        encode(table, train)
        encode(trial, held)
        subprocess.run(
            [self.exe, table, trial, out / "dev"], capture_output=True, check=True
        )
        cases = Records(root, "dev")
        known = oracle(train, {6, 32, *map(len, held)})
        expected = []
        for r, words in enumerate(held):
            whole, span = cases.rows[r * 2 : r * 2 + 2]
            self.assertEqual(whole, known.get(words, 0))
            starts = [j for j in range(len(words) - 31) if words[j : j + 32] in known]
            self.assertEqual(bool(span), bool(starts))
            offset = cases.runs[r]
            if span:
                self.assertIn(offset, starts)
                part = words[offset : offset + 32]
                pos = tuple(numbers(table / "text")[span : span + 32])
                self.assertEqual(pos, part)
            else:
                self.assertEqual(offset, UNAVAILABLE)
            for cut in range(1, len(words) + 1):
                answer = words[cut : cut + 6]
                expected.append(
                    known.get(answer, 0) if len(answer) == 6 else UNAVAILABLE
                )
        self.assertEqual(list(cases.six), expected)
        return cases

    def test_partial(self) -> None:
        """A short paragraph can be embedded or split into unrelated observations."""
        line = tuple(range(1, 65))
        train: Book = [(101, *line, 101), line[:3], line[5:10]]
        held: Book = [
            line[3 : 3 + n] for n in (1, 2, 5, 6, 7, 15, 16, 17, 31, 32, 33, 60)
        ]
        # These can be assembled only by crossing a paragraph boundary.
        held.extend([(*line[:3], *line[5:10]), (3, 6), (2, 3, 6)])
        held.extend([(110, *line, 111), (1,), (110,)])
        cases = self.check(train, held)
        literal(cases.root / "prose" / "literal" / "dev.one", train, held)
        self.assertEqual(cases.literal(), len(cases.six))

    def test_every_offset(self) -> None:
        """An exactly 32-token match can start on either side of an anchor."""
        line = tuple(range(1, 36))
        train: Book = [line, line[2:], line]
        held: Book = [(101,) * j + line[2:34] + (102,) * (36 - j) for j in range(37)]
        held.extend((101,) * j + line[2:33] for j in range(37))
        self.check(train, held)

    def test_unresolved(self) -> None:
        """A long match may precede a later whole match, including a repeated anchor."""
        train: Book = [(1,) * 31, (1,) * 32, (1,) * 45, (2,) * 48]
        held: Book = [(1,) * 16, (1,) * 44, (1,) * 49, (1,) * 44, (2,) * 48]
        cases = self.check(train, held)
        self.assertLess(cases.rows[3], cases.rows[2])

    def test_queries(self) -> None:
        """Independent proposed replies may repeat, be absent or contain unseen IDs."""
        train: Book = [tuple(range(10, 24)), tuple(range(10, 18))]
        cases = self.check(train, [(1,), (2,)])
        data = cases.root / "items"
        output = cases.root / "sites"
        q = train[0][3:9]
        unseen = (1, 2, 3, 4, 5, UNAVAILABLE - 1)
        split = (*train[0][-3:], *train[1][:3])
        save(data, chain(q, unseen, split, q))
        command = [self.exe, cases.train, data, output, "--queries"]
        subprocess.run(command, capture_output=True, check=True)
        self.assertEqual(list(numbers(output)), [5, 0, 0, 5])
        for invalid in (q[:5], (0, *q[1:])):
            save(data, invalid)
            with self.assertRaises(subprocess.CalledProcessError):
                subprocess.run(command, capture_output=True, check=True)

    def test_pieces(self) -> None:
        """Both length-five spans can be familiar while all six remain absent."""
        words = tuple(range(1, 7))
        for k in range(7):
            train: Book = [words[i : i + k] for i in range(7 - k)] if k else [(1,)]
            held: Book = [(7, *words)]
            cases = self.check(train, held)
            base = cases.root / "prose"
            literal(base / "literal" / "dev.one", train, held)
            save(base / "dev" / "pages", [0])
            (base / "dev" / "letters").write_bytes(bytes([0] + [1] * 7))
            save(cases.train / "counts", [0] * (8 if k else 3))
            expected = [int(i == k) for i in range(7)]
            self.assertEqual(
                observed(cases),
                dict.fromkeys(("all", "clear", "alphabetic", "first_page"), expected),
            )

    def test_repeated_words(self) -> None:
        """Small vocabularies produce many matching subintervals and duplicates."""
        rng = Random(936258)  # ruff: ignore[suspicious-non-cryptographic-random-usage]  Fixed fixture.
        train: Book = [
            tuple(rng.randrange(1, 4) for _ in range(rng.randrange(1, 75)))
            for _ in range(150)
        ]
        held: Book = [
            tuple(rng.randrange(1, 4) for _ in range(rng.randrange(1, 75)))
            for _ in range(130)
        ]
        held.extend(train[::5])
        self.check(train, held)
