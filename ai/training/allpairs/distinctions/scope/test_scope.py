"""Check the collision counts and the article comparisons by enumeration."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import subprocess
import unittest
from array import array
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from tempfile import TemporaryDirectory

from .coordinates import families
from .other import HOME, alternatives, make_columns, measure

type Words = tuple[int, ...]
type Doc = tuple[Words, ...]
type Fixed = tuple[int, Words, int, int, int]
A = (1, 2, 3, 2)
DOCS: tuple[Doc, ...] = (
    (A, (4, 5)),
    (A, (4, 5)),
    (A, (7,)),
    ((7,), A),
    (A, A),
    ((8, 1, 2, 3, 2),),
    ((1, 2),),
    ((1, 2, 3, 2, 9),),
    ((8, 8),),
)


def fixture(path: Path) -> list[Fixed]:
    """Include duplicate articles, changing locations and conflicting labels."""
    a = path / "links/index"
    b = path / "prose/train"
    a.mkdir(parents=True)
    b.mkdir(parents=True)
    words = [0, 0]
    starts = []
    pages: list[int] = []
    links = []
    observations = []
    for page, doc in enumerate(DOCS):
        first = len(words)
        for row in doc:
            k = 0 if 1 not in row else row.index(1) + 1
            label = 1 + len(pages) % 3
            links.append(f"{len(pages)}\t{k}\t{k + 1}\t{label}\t1")
            observations.append((page, row, k, len(words) + k - first, label))
            starts.append(len(words))
            pages.append(page)
            words.extend((*row, 0))
    for name, values in (
        (a / "starts", [*starts, len(words)]),
        (a / "text", words),
        (b / "pages", pages),
    ):
        name.write_bytes(array("I", values).tobytes())
    (path / "links/train.links.tsv").write_text(
        "\n".join(links) + "\n", encoding="ascii"
    )
    return observations


def summary(data: list[Fixed], scope: str) -> list[int]:
    """Group from scratch at each width, without relying on earlier partitions."""
    groups: dict[tuple[Words, Words], list[tuple[int, int]]] = defaultdict(list)
    for page, words, col, pos, y in data:
        row, idx = words, col
        if scope == "article":
            row = tuple(w for sentence in DOCS[page] for w in (*sentence, 0))[:-1]
            idx = pos
        n = int(scope) if scope.isdigit() else len(row)
        key = (row[max(0, idx - n) : idx], row[idx : idx + 1 + n])
        groups[key].append((page, y))
    result = [len(data), sum(len(items) == 1 for items in groups.values())]
    for need_pages in (1, 2):
        values = [0] * 5
        for items in groups.values():
            if len(items) < 2 or len({p for p, _ in items}) < need_pages:
                continue
            n = len(items)
            diff = n - max(Counter(y for _, y in items).values())
            for i, x in enumerate((1, n, int(diff > 0), n if diff else 0, diff)):
                values[i] += x
        result.extend(values)
    return result


def literal(columns: set[int], labels: list[int]) -> tuple[int, int]:
    """Actually hide one article and read every other article individually."""
    good = bad = 0
    for i, y in enumerate(labels):
        for w in columns:
            if not w & (1 << i):
                continue
            others = [z for j, z in enumerate(labels) if i != j and w & (1 << j)]
            if len(others) >= 2 and len(set(others)) == 1:
                if others[0] == y:
                    good |= 1 << i
                else:
                    bad |= 1 << i
    return good, bad


class Scope(unittest.TestCase):
    """Test the complete calculations and the stronger zero observations."""

    def test_census(self) -> None:
        """Changing paragraph boundaries, full clashes and an exact article repeat."""
        with TemporaryDirectory() as d:
            path = Path(d)
            data = fixture(path)
            subprocess.run(
                ["g++", "-O2", "-std=c++20", HOME / "scope.cpp", "-o", path / "scope"],
                check=True,
            )
            run = subprocess.run(
                [path / "scope", path, path / "members"],
                check=True,
                capture_output=True,
                text=True,
            )
            lines = run.stdout.splitlines()
            self.assertEqual(len(lines), 11)
            for line in lines[1:]:
                scope, *numbers = line.split()
                self.assertEqual(list(map(int, numbers)), summary(data, scope))

    def test_agreement(self) -> None:
        """All labelings of six observations with at most three labels."""
        columns = make_columns([{1, 2}, {1, 2}, {1, 2, 3}, {1, 3}, {2, 3}, {3, 4}])
        for truth in product(range(3), repeat=6):
            labels = list(truth)
            _, good, bad = alternatives(columns, labels)
            self.assertEqual((good, bad), literal(columns, labels))

    def test_exact(self) -> None:
        """Every conjunction allowed by a small inventory."""
        cols = {15, 23, 56, 60}
        all_sets = {63}
        for w in cols:
            all_sets |= {w & x for x in all_sets}
        for pos in combinations(range(6), 3):
            y = sum(1 << i for i in pos)
            c: Counter[str] = Counter()
            measure(cols, [int(i in pos) for i in range(6)], c)
            self.assertEqual(c["classes3"], 2)
            self.assertEqual(c["one3"], sum(x in cols for x in (y, y ^ 63)))
            self.assertEqual(c["joint3"], sum(x in all_sets for x in (y, y ^ 63)))

    def test_coordinates(self) -> None:
        """Presence, a sign, offsets, and the complement of a rare word."""
        obs = [
            (i, 1, d, t)
            for i, (d, t) in enumerate(
                [(-1, -2), (-1, -2), (-1, -3), (-2, -3), (1, 4), (1, 4), (1, 4)]
            )
        ]
        obs.extend([(0, 2, -1, -3), (1, 2, -1, -3), (2, 2, 1, 2), (3, 3, 2, 8)])
        kinds = families(obs, 7)
        self.assertEqual(kinds["article"], {127, 7})
        self.assertEqual(kinds["direction"], {15, 112})
        self.assertEqual(kinds["paragraph"], {7, 112})
        self.assertEqual(kinds["token"], {112})
        self.assertEqual(kinds["combined"], {7, 15, 112, 127})
        self.assertEqual(kinds["balanced"], {7, 120})
        self.assertEqual(kinds["zero"], {7, 120, 127, 119})
