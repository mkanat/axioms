"""Check actual two-writer and three-way comparisons on known training rows."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]

from __future__ import annotations

import subprocess
import unittest
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.overlap.pairs.audit import FIELDS
from ai.training.prose.overlap.pairs.prepare import CUT, SIX, TAGS
from ai.training.prose.overlap.replies.exposure import Ledger
from ai.training.prose.overlap.replies.joint.audit import audit, check
from ai.training.prose.overlap.replies.joint.report import (
    Comparison,
    Observation,
    assignments,
)
from ai.training.prose.overlap.replies.joint.run import (
    Reply,
    case,
    prepare,
    records,
)
from ai.training.prose.overlap.run import compile_scan
from ai.training.prose.overlap.test_overlap import encode, oracle, save

if TYPE_CHECKING:
    from ai.training.prose.overlap.replies.joint.run import Opening
    from ai.training.prose.overlap.test_overlap import Book

LEFT = (1, 2, 3, 4, 5)
AUTHOR = (6, 7, 8, 9, 10, 11)
EMITTED = (6, 12, 13, 14, 15, 16)
DEFAULT = (17, 18, 19, 20, 21, 22)
ALPHA = b"\1" * 100


def training() -> Book:
    """Provide all interior triples and pairs, varying only distant crossings."""
    rows: Book = [DEFAULT]
    for reply in (AUTHOR, EMITTED, DEFAULT):
        words = LEFT + reply
        for size in (2, 3):
            for locations in combinations(range(11), size):
                i, j = locations[0], locations[-1]
                if i < 5 and j - i > 5:
                    continue
                if i < 5 <= j and size == 3 and j - i > 2 and reply != EMITTED:
                    continue
                rows.append(
                    tuple(words[k] if k in locations else 99 for k in range(i, j + 1))
                )
    return rows


def fixture(work: Path) -> list[tuple[Ledger, Path]]:
    """Construct a single cut with independently calculated offsets and widths."""
    rows = training()
    encode(work, rows)
    seen = oracle(rows, set(range(1, 12)))
    observed: dict[tuple[int, int], int] = defaultdict(int)
    for row in rows:
        for i, j in combinations(range(len(row)), 2):
            if j - i <= 5:
                observed[(row[i], row[j])] |= 1 << (j - i - 1)
                observed[(row[j], row[i])] |= 1 << (j - i + 4)
    source = work / "example"
    source.mkdir()
    (source / "cuts").write_bytes(CUT.pack(4, 0, 0, 1, *LEFT))
    (source / "tags").write_bytes(TAGS.pack(1, 1, 1, 0))
    save(source / "emitted.six", [seen.get(EMITTED, 0)])
    original = LEFT + AUTHOR
    save(
        source / "one.widths",
        (
            max(k for k in range(1, end + 1) if original[end - k : end] in seen)
            for end in range(5, 12)
        ),
    )
    for name, q in (("author", AUTHOR), ("emitted", EMITTED), ("one_whole", DEFAULT)):
        (source / name).write_bytes(SIX.pack(*q))
        inside = [observed[(a, b)] for a, b in combinations(q, 2)]
        crossing = [observed[(a, b)] for i, a in enumerate(LEFT) for b in q[: i + 1]]
        (source / (name + ".cells")).write_bytes(FIELDS.pack(*inside, *crossing))
    return [(Ledger("example", source, "one_whole"), source)]


def change(q: Opening, x: Reply) -> Opening:
    """Replace only the tested proposal in a controlled trial."""
    return q._replace(emitted=x)


class JointTests(unittest.TestCase):
    """Verify full alignment, subset conditions and preference orientation."""

    def test_groups(self) -> None:
        """Vary each signed cell and distinguish first from full eligibility."""
        with TemporaryDirectory() as temp:
            root = Path(temp)
            fixture(root)
            q = next(records(root / "example", "one_whole"))
            self.assertIsNone(case(0, 0, change(q, q.fallback), ALPHA))
            partial = Reply((1, 2, 3, 4, 5, 0), q.emitted.cells)
            self.assertIsNone(case(0, 0, change(q, partial), ALPHA))
            for i in range(30):
                cells = list(q.emitted.cells)
                cells[i] = 0
                emitted = Reply(EMITTED, tuple(cells))
                group = case(0, 0, change(q, emitted), ALPHA)
                if i in {15, 16, 18, 21, 25}:
                    self.assertIsNone(group)
                elif group is not None:
                    self.assertEqual(
                        (group.first, group.full, group.comparison), (1, i < 15, 0)
                    )
                else:
                    self.fail("Unexpectedly excluded trial")

    def test_assignment(self) -> None:
        """Exercise the exact same scanner, audit and candidate decisions."""
        with TemporaryDirectory() as temp:
            root = Path(temp)
            methods = fixture(root)
            prepare(methods, ALPHA, root)
            (root / "collections").mkdir()
            subprocess.run(
                [compile_scan("collections/observe", root), root / "text", root],
                check=True,
            )
            audit(root / "text", root, pilot=True)
            check(methods, ALPHA, root)
            [(q, rows)] = list(assignments(root))
            self.assertEqual(
                (q.first, q.lexical, q.full, q.comparison, q.own, q.other),
                (1, 1, 1, 1, 1, 0),
            )
            self.assertEqual(
                [item.scores(first=False) for item in rows],
                [(2, 38, 40), (2, 0, 2), (2, 9, 11)],
            )
            summary = Comparison()
            summary.record(q, rows)
            self.assertEqual(
                summary.rows[("first_lexical_tight", "word")].wins, [0, 1, 1]
            )
            self.assertEqual(
                summary.rows[("whole_tight_inside", "prefix")].wins, [0, 1, 1]
            )
            self.assertEqual(
                summary.rows[("author_new_tight", "vs_reply")].losses, [0, 1, 1]
            )
            self.assertEqual(
                summary.rows[("author_new_tight", "vs_fallback")].wins, [0, 1, 1]
            )
            self.assertNotIn(("whole_all", "exact"), summary.rows)
            raw = root / "groups"
            data = bytearray(raw.read_bytes())
            data[0] = 1
            raw.write_bytes(data)
            with self.assertRaises(ValueError):
                check(methods, ALPHA, root)

    def test_fallback_wins(self) -> None:
        """Check reversed reference orientation and ties when the fallback is exact."""
        with TemporaryDirectory() as temp:
            root = Path(temp)
            fixture(root)
            q = next(records(root / "example", "one_whole"))
            result = case(0, 0, q._replace(author=q.fallback), ALPHA)
            if result is None:
                self.fail("Missing first-position trial")
            rows = (Observation((1 << 40) - 1, 0), Observation(0, 0))
            summary = Comparison()
            summary.record(result, rows)
            self.assertEqual(summary.rows[("whole_all", "preference")].wins, [1, 1, 1])
            self.assertEqual(summary.rows[("whole_all", "exact")].losses, [1, 1, 1])
            self.assertEqual(summary.rows[("first_all", "word")].forward, 0)
