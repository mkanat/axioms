"""Compare every projection and candidate against literal observation sets."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import subprocess
import tempfile
import unittest
from array import array
from itertools import product
from pathlib import Path
from typing import TYPE_CHECKING, override

from .audit import layer
from .prepare import HOME, TASKS, Row, raw, select
from .report import report

if TYPE_CHECKING:
    from collections.abc import Iterable
    from typing import ClassVar

type Query = tuple[int, ...]
type Reference = tuple[int, Query]
type Views = tuple[set[int], set[int], set[int]]


def literal(q: Query, data: list[Query], k: int) -> Views:
    """Choose the same position in all relevant columns before reading labels."""
    left = list(range(2, 2 + k))
    right = list(range(6, 6 + k))

    def read(index: list[int]) -> set[int]:
        return {
            x[-1] for x in data if x[:2] == q[:2] and all(x[i] == q[i] for i in index)
        }

    pooled = read([])
    for i in [*left, *right]:
        pooled.intersection_update(read([i]))
    return pooled, read(left) & read(right), read(left + right)


def expected(
    page: int, q: Query, ref: list[Reference], levels: int
) -> Iterable[list[int]]:
    """Count the results without indexing or memoization."""
    for s in range(levels):
        rows = [x for level, x in ref if level <= s]
        prev: set[int] = set()
        for k in range(5):
            views = literal(q, rows, k)
            pairs = [n for v in views for n in (len(v), int(q[-1] in v))]
            yield [
                page,
                s,
                k,
                *pairs,
                len(views[0] - prev) if k else 0,
                len(prev - views[0]),
            ]
            prev = views[2]


def prepare(folder: Path) -> list[tuple[int, Row]]:
    """Make text, metadata and examples spanning edges, gaps and homographs."""
    words = ["", "a", "b", "aB", "b-a", "!", "a?", "97", "r"]
    index = folder / "links/index"
    prose = folder / "prose/train"
    index.mkdir(parents=True)
    prose.mkdir(parents=True)
    (index / "words").write_text(
        "\n".join(w.casefold() for w in words) + "\n", encoding="ascii"
    )
    text = [0, 0]
    starts = []
    pages = []
    links = []
    samples = []
    examples: list[tuple[int, ...]] = [
        (1,),
        (8, 1),
        (5, 8, 7, 5),
        (3, 4, 1, 2, 1, 2, 3, 1, 4),
        (1, 2, 2, 1, 3, 8, 1, 1, 2, 1, 2),
    ]
    examples.extend(
        (*x, 5, 1, 2, *y) for x, y in product(product((1, 2), repeat=2), repeat=2)
    )
    for j, r in enumerate(examples):
        starts.append(len(text))
        text.extend([*r, 0])
        target = j % 5 + 1
        at = min(len(r) - 1, 3)
        pages.append(
            next(p for p in range(j * 500, (j + 1) * 5000) if layer(p) == j % 3)
        )
        links.append(f"{j}\t{at}\t{at + 1}\t{target}\t0\t1\t0")
        if j == 4:
            links.append(f"{j}\t0\t2\t100\t0\t2\t1")
        letters, cuts = raw(" ".join(words[i] for i in r))
        samples.append(
            (layer(pages[-1]), Row(j, list(r), letters, cuts, [(at, target)]))
        )
    (folder / "links/train.links.tsv").write_text(
        "\n".join(links) + "\n", encoding="ascii"
    )
    for name, values in [
        (index / "text", text),
        (index / "starts", [*starts, len(text)]),
        (prose / "pages", pages),
    ]:
        name.write_bytes(array("I", values).tobytes())
    return samples


class MatrixViews(unittest.TestCase):
    """Inspect all answers including nonmatches and repeated placements."""

    space: ClassVar[tempfile.TemporaryDirectory[str]]
    root: ClassVar[Path]
    exe: ClassVar[Path]
    samples: ClassVar[list[tuple[int, Row]]]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile in a temporary directory."""
        cls.space = tempfile.TemporaryDirectory()
        cls.root = Path(cls.space.name)
        cls.exe = cls.root / "views"
        subprocess.run(
            ["g++", "-std=c++20", "-O2", str(HOME / "views.cpp"), "-o", str(cls.exe)],
            check=True,
        )
        cls.samples = prepare(cls.root)

    @classmethod
    @override
    def tearDownClass(cls) -> None:
        """Clean up the private test root."""
        cls.space.cleanup()

    def test_every_case(self) -> None:
        """Test all slots, two or three samples and every nesting level."""
        for task, name in enumerate(TASKS):
            levels = 3 if name == "meaning" else 2
            data = [
                (s, row.extract(task, i))
                for s, row in self.samples
                for i in range(row.sizes()[task])
            ]
            queries = [q for _, q in data]
            queries.append((99, *([0] * 9), 1))
            lines = [" ".join(map(str, (n, 0, 0, *q))) for n, q in enumerate(queries)]
            file = self.root / "questions"
            file.write_text("\n".join(lines) + "\n", encoding="utf-8")
            run = subprocess.run(
                [str(self.exe), name, str(file), str(self.root)],
                capture_output=True,
                text=True,
                check=True,
            )
            sizes = [int(line.split()[-1]) for line in run.stderr.splitlines()]
            self.assertEqual(
                sizes, [sum(t <= s for t, _ in data) for s in range(levels)]
            )
            predictions = [
                list(map(int, line.split())) for line in run.stdout.splitlines()
            ]
            measured = [
                m
                for page, q in enumerate(queries)
                for m in expected(page, q, data, levels)
            ]
            self.assertEqual(predictions, measured)
            saved = self.root / "observations"
            saved.write_text(run.stdout, encoding="utf-8")
            self.assertTrue(report(saved, levels))

    def test_letters(self) -> None:
        """Word edges remain outcomes after discarding nonletters."""
        self.assertEqual(raw("a 99 . A-B"), (b"aab", {1}))
        self.assertEqual(raw("! ?"), (b"", set()))
        _, row = self.samples[0]
        self.assertIsNone(select([row], 0, 0))
        self.assertIsNone(select([row], 0, 1))
        self.assertIsNotNone(select([row], 0, 2))

    def test_incomparable(self) -> None:
        """A narrower placement and additional pooled offsets can each win."""
        q = (7, 0, 1, 2, 0, 0, 3, 4, 0, 0, 9)
        inventory: list[Query] = [
            (7, 0, 1, 8, 0, 0, 3, 8, 0, 0, 9),
            (7, 0, 1, 2, 0, 0, 8, 8, 0, 0, 5),
            (7, 0, 8, 8, 0, 0, 3, 4, 0, 0, 5),
        ]
        self.assertEqual(literal(q, inventory, 1)[2], {9})
        self.assertEqual(literal(q, inventory, 2)[0], {5})
        self.assertEqual(literal(q, inventory, 2)[2], set())
