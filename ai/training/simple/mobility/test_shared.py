# ruff: file-ignore[pytest-unittest-assertion]
"""Independent sets of frames after common exclusions, and denominators for rivals."""

from __future__ import annotations

import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.simple.mobility.corroborate import Rival
from ai.training.simple.mobility.direct import direct, flanks, uses
from ai.training.simple.mobility.positions import compile_reader, entries, issue
from ai.training.simple.mobility.rivals import ORIGINS, ballots
from ai.training.simple.mobility.shared import (
    PAIRS,
    ask,
    compile_counter,
    rank,
    unused_vocabulary,
)
from ai.training.simple.mobility.test_elsewhere import context
from ai.training.simple.mobility.train import encode

if TYPE_CHECKING:
    from ai.training.simple.mobility.test_elsewhere import Neighbor
    from ai.training.simple.mobility.train import Paired, Row


def frames(
    pages: list[Paired], terms: list[Row], distance: int, mode: int
) -> list[int]:
    """Measure all four assignments from independently assembled idiomatic sets."""
    inventories: list[set[Neighbor]] = [set() for _ in terms]
    unavailable: set[Neighbor] = set()
    for page in pages:
        seen = [i for i, p in enumerate(terms) if any(uses(text, p) for text in page)]
        if len(seen) == 1:
            i = seen[0]
            inventories[i].update(context(page[(i + mode) % 2], terms[i], distance))
        if len(seen) > 1:
            for i in seen:
                for text in page:
                    unavailable.update(context(text, terms[i], distance))
    counts = [len(row) for row in inventories]
    for reversed_sides in (False, True):
        for erase in (False, True):
            for x, y in PAIRS:
                left = inventories[x]
                right = inventories[y]
                if erase:
                    left = left.difference(unavailable)
                    right = right.difference(unavailable)
                if reversed_sides:
                    right = {(b, a) for a, b in right}
                counts.append(len(left & right))
    return counts


class TestShared(unittest.TestCase):
    """Confirm that no article or changed frame can count only against one pairing."""

    def test_common(self) -> None:
        """A direct frame census includes exclusions due to the fourth spelling."""
        folder = Path(self.enterContext(TemporaryDirectory()))
        raw = [
            ("i a z", "j a z"),
            ("i b z", "j b z"),
            ("z c i", "j c z"),
            ("z d i", "i d z"),
            ("i d z", "i b z"),
            ("i a z", "i c z"),
            ("x x", "j b z"),
            ("w j a z q", "w z a j q"),
            ("t j d z q", "t z b j q"),
            ("c c c", "q"),
        ]
        data = [(tuple(a.split()), tuple(b.split())) for a, b in raw]
        encode(data, folder)
        tests = [
            Rival("plain", ("a", "b"), ("c", "d")),
            Rival("plain", ("b", "a"), ("d", "c")),
            Rival("plain", ("d", "unseen"), ("a", "b")),
        ]
        ask(folder / "queries", tests)
        unused_vocabulary(folder, tests)
        subprocess.run(
            [compile_counter(folder), folder, folder / "queries", folder / "out"],
            check=True,
        )
        results = (folder / "out").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(results), len(tests) * 4)
        for raw_result in results:
            i, d, register, *values = map(int, raw_result.split("\t"))
            terms = [tuple(t.split()) for t in (*tests[i].a, *tests[i].b)]
            self.assertEqual(values, frames(data, terms, d, register))

    def test_changed_order(self) -> None:
        """Absolute and relative preference can point to different pairings."""
        self.assertEqual(rank([1, 1, 1, 1], [3, 3, 4, 4]), (0, 1))
        self.assertEqual(rank([0, 0, 0, 0], [0, 0, 0, 0]), (0, 0))

    def test_alternative_readings(self) -> None:
        """Read each compact ballot directly from an identical set of source pages."""
        folder = Path(self.enterContext(TemporaryDirectory()))
        source = [
            ("the x here", "a"),
            ("the x now", "x"),
            ("a x now", "b"),
            ("a x here", "c"),
            ("the x in a", "b"),
            ("the x here", "a x"),
            ("x x now", "a"),
            ("x now", "z"),
        ]
        pairs = [(tuple(a.split()), tuple(b.split())) for a, b in source]
        encode(pairs, folder)
        text = folder / "ordinary"
        prompts = ["the x here", "the x here a", "x", "x x", "a x b"]
        text.write_text("\n".join(prompts) + "\n", encoding="utf-8")
        lex = folder / "terms"
        lex.write_text(
            "x\ta\t1\t4\nx\tb\t2\t3\nx\tc\t1\t3\nx x\tc\t1\t3\n", encoding="utf-8"
        )
        proposal = entries(lex)
        program = compile_reader(folder)
        result = folder / "choices"
        issue(program, folder, lex, (text, result), rivals=True)
        votes = list(ballots(result))
        self.assertEqual(len(votes), 8)
        for v in votes:
            e = proposal[v.k]
            self.assertEqual(e.x, ("x",))
            observed = [
                (
                    flanks(a, a.index("x"), e),
                    bool(uses(b, e.x)) + 2 * bool(uses(b, e.y)),
                )
                for a, b in pairs
                if a.count("x") == 1 and set(a).isdisjoint({"a", "b", "c"})
            ]
            query = tuple(prompts[v.row].split())
            expected = direct(flanks(query, v.i, e), observed)
            for j, method in enumerate(ORIGINS):
                s = expected[method]
                self.assertEqual(
                    v.counts[3 * j : 3 * j + 3], (s.y, s.y + s.neither, s.total)
                )
