"""Compare the compiled counts with literal finite sets and all subsets."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import subprocess
import unittest
from array import array
from collections import defaultdict
from itertools import combinations
from math import prod
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, override

from .prepare import HOME, TASKS
from .test_views import expected, prepare

if TYPE_CHECKING:
    from typing import ClassVar

    from .prepare import Row
    from .test_views import Query


def enumerate_subsets(q: Query, refs: list[Query]) -> list[int]:
    """Look at each subset separately, and award an outcome only on unanimity."""
    right = q[-1]
    rows = [x for x in refs if x[:2] == q[:2]]
    answer = []
    best, ways = 9, 0
    for t in range(9):
        sets = [
            {x[-1] for x in rows if all(x[i] == q[i] for i in columns)}
            for columns in combinations(range(2, 10), t)
        ]
        found = set.intersection(*sets)
        answer.extend((len(found), int(right in found)))
        if best == 9 and {right} in sets:
            best = t
            ways = sets.count({right})
    if found != {right}:
        best, ways = 9, 0
    return [*answer, best, ways]


def counts(groups: dict[Query, list[Query]], k: int) -> list[int]:
    """Count distinct projections and their products directly."""
    out = [0] * 10
    for rows in groups.values():
        left = {x[2 : 2 + k] for x in rows}
        right = {x[6 : 6 + k] for x in rows}
        joint = {(x[2 : 2 + k], x[6 : 6 + k]) for x in rows}
        sides = len(left) * len(right)
        pooled = prod(
            len(set(col)) for col in zip(*(a + b for a, b in joint), strict=True)
        )
        values = [
            1,
            len(rows),
            int(sides == len(joint)),
            int(pooled == len(joint)),
            int(pooled == sides),
        ]
        for i, value in enumerate(values):
            out[i] += value
            if min(len(left), len(right)) > 1:
                out[i + 5] += value
    return out


class Subsets(unittest.TestCase):
    """Test chunk boundaries, repeated inputs, unseen centers and all projections."""

    temp: ClassVar[TemporaryDirectory[str]]
    root: ClassVar[Path]
    samples: ClassVar[list[tuple[int, Row]]]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile in an isolated copy of the synthetic text layout."""
        cls.temp = TemporaryDirectory()
        cls.root = Path(cls.temp.name)
        cls.samples = prepare(cls.root)
        for name in ("factor", "order"):
            subprocess.run(
                [
                    "g++",
                    "-O2",
                    "-std=c++20",
                    HOME / f"{name}.cpp",
                    "-o",
                    cls.root / name,
                ],
                check=True,
            )

    @classmethod
    @override
    def tearDownClass(cls) -> None:
        """Remove only the private test files."""
        cls.temp.cleanup()

    def observations(self, i: int) -> list[tuple[int, Query]]:
        """Expand each candidate placement of the requested kind."""
        return [
            (s, r.extract(i, j)) for s, r in self.samples for j in range(r.sizes()[i])
        ]

    def test_orders(self) -> None:
        """Every subset, with and without several sweeps of the same query."""
        for i, task in enumerate(TASKS):
            refs = self.observations(i)
            questions = [q for _, q in refs[:: max(1, len(refs) // 15)]]
            questions += [(1000, *([0] * 9), 4), (*questions[0][:-1], 500)]
            file = self.root / "queries"
            file.write_text(
                "".join(
                    " ".join(map(str, (p, 0, 0, *q))) + "\n"
                    for p, q in enumerate(questions)
                ),
                encoding="ascii",
            )
            for scale in (0, 2):
                answers = [x for s, x in refs if s <= scale]
                want = [
                    [p, *enumerate_subsets(q, answers)] for p, q in enumerate(questions)
                ]
                projected = [
                    row
                    for p, q in enumerate(questions)
                    for row in expected(p, q, refs, 3)
                    if row[1] == scale
                ]
                for budget in ("128", "1000000"):
                    out = self.root / "sides"
                    result = subprocess.run(
                        [
                            self.root / "order",
                            task,
                            str(scale),
                            file,
                            self.root,
                            out,
                            budget,
                        ],
                        capture_output=True,
                        text=True,
                        check=True,
                    )
                    self.assertEqual(
                        [list(map(int, x.split())) for x in result.stdout.splitlines()],
                        want,
                    )
                    self.assertEqual(
                        [
                            list(map(int, x.split()))
                            for x in out.read_text(encoding="ascii").splitlines()
                        ],
                        projected,
                    )

    def test_factor(self) -> None:
        """Require support from distinct pages, including the edge-free subgroup."""
        pages = array("I")
        pages.frombytes((self.root / "prose/train/pages").read_bytes())
        for i, name in enumerate(TASKS):
            s = 2 if i == 2 else 0
            run = subprocess.run(
                [self.root / "factor", name, str(s), "2", self.root],
                check=True,
                text=True,
                capture_output=True,
            )
            lines = run.stdout.splitlines()
            for interior in range(2):
                by: dict[Query, list[Query]] = defaultdict(list)
                seen: dict[Query, set[int]] = defaultdict(set)
                for level, row in self.samples:
                    if level > s:
                        continue
                    for t in range(row.sizes()[i]):
                        x = row.extract(i, t)
                        if interior and not all(x[2:10]):
                            continue
                        key = (*x[:2], x[-1])
                        by[key].append(x)
                        seen[key].add(pages[row.number])
                groups = {k: v for k, v in by.items() if len(seen[k]) >= 2}
                for k in range(1, 5):
                    line = lines[4 * interior + k - 1].split()
                    self.assertEqual(list(map(int, line[5:])), counts(groups, k))
