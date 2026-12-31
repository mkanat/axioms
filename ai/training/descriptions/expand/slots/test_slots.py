# ruff: file-ignore[pytest-unittest-assertion]
"""Independently enumerate small observation tables and check both inferred axes."""

from __future__ import annotations

import subprocess
import unittest
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.descriptions.expand import cards, judge, run
from ai.training.descriptions.expand.replay.test_replay import invented_index
from ai.training.descriptions.expand.slots import issue, score, votes

if TYPE_CHECKING:
    from ai.training.descriptions.expand.inputs import Ids


def observed(d: Ids, target: Ids, z: Ids, key: str, location: tuple[int, int]) -> int:
    """Count supports by comparing unindexed short and long rows."""
    at, w = location
    phrase = target[at : at + w]
    if key == "inside":
        return sum(d[j : j + w] == phrase for j in range(len(d)))
    if key == "end":
        return int(at + w == len(target) and d[-w:] == phrase)
    if at:
        return 0
    if key == "head":
        return int(d[:w] == phrase)
    if key == "prose":
        return int(z[:w] == phrase)
    return int(d[:w] == phrase == z[:w])


def enumerate_sites(
    lines: list[tuple[Ids, Ids]], target: Ids, key: str, *, fixed: bool
) -> votes.Observed:
    """Reconstruct every possible Collection and both positional restrictions."""
    samples = []
    counts = [0] * 12
    for d, p in lines:
        j = next((j for j in range(1, min(len(p), 25)) if p[j] in {1, 2, 3, 4}), None)
        if j is None or (fixed and j != 2):
            continue
        b = p[j + 1] - 4 if j + 1 < len(p) and p[j + 1] in {5, 6} else 0
        z = p[j + 1 + int(b > 0) :]
        c = 3 * (p[j] - 1) + b
        samples.append((c, d, z))
        counts[c] += 1
    winner = votes.Observed(0, 0, tuple(counts))
    rank = (0, 0, 0)
    for w in range(1, 5):
        for i in range(len(target) + 1 - w):
            row = [0] * 12
            for c, d, z in samples:
                row[c] += observed(d, target, z, key, (i, w))
            order = (w, -len({t // 3 for t, v in enumerate(row) if v}), sum(row))
            if sum(row) >= 3 and order > rank:
                rank = order
                winner = votes.Observed(w, i, tuple(row))
    return winner


class TestSlots(unittest.TestCase):
    """Check the two coordinates, missing observations, cut limits and score definitions."""

    def test_enumerate(self) -> None:
        """Exercise repeated Collections, End, unsupported terms and strict apertures."""
        rows: list[tuple[Ids, Ids]] = []
        for token in range(1, 5):
            rows.extend(
                [
                    ((7, 7, 7, 9), (8, 9, token, 5, 7, 7, 7, 9)),
                    ((7, 7, 7, 9), (8, 9, token, 6, 7, 7, 8, 9)),
                    ((10, 9, 7, 9), (7, token, 2, 3, 1)),
                    ((8, 7, 8, 9), (7, 9, token, 7, 8)),
                    ((10, 10, 8, 7), (7, 9, token)),
                    ((9,), (*((7,) * 24), token, 1, 1, 2, 3, 4)),
                    ((11,), (*((7,) * 25), token, 1, 2)),
                    ((11,), ()),
                    ((), ()),
                ]
            )
        queries = [
            (7, 7, 7, 9),
            (11, 8, 7),
            (9,),
            (7, 8, 9, 10, 10),
            (123,),
            (10, 10, 8, 7),
        ]
        with TemporaryDirectory() as name:
            folder = Path(name)
            (folder / "slots").mkdir()
            tool = run.build("slots/observe", folder)
            invented_index(folder / "short", [d for d, _ in rows], 11)
            invented_index(folder / "source", [p for _, p in rows], 11)
            (folder / "ids").write_text("1 2 3 4 5 6", encoding="ascii")
            with (folder / "input").open("w", encoding="ascii") as f:
                for i, q in enumerate(queries):
                    print(i, len(q), 0, *q, file=f)
            subprocess.run(
                [tool, folder, folder / "ids", folder / "input", folder / "out"],
                check=True,
            )
            with (folder / "out").open("rb") as f:
                header = votes.header(f)
                self.assertEqual(sum(header.overall), 24)
                self.assertEqual(sum(header.fixed), 16)
                for q, proposal in zip(queries, votes.records(f), strict=True):
                    for axis in votes.NAMES:
                        self.assertEqual(
                            proposal.overall[axis],
                            enumerate_sites(rows, q, axis, fixed=False),
                        )
                        self.assertEqual(
                            proposal.fixed[axis],
                            enumerate_sites(rows, q, axis, fixed=True),
                        )

    def test_axes(self) -> None:
        """Use a row and a pair that independently select distinct possibilities."""
        initial = (1, 5, 4, 1, 4, 4, 9, 1, 0, 7, 1, 0)
        links = (0, 0, 10, 1, 0, 0, 2, 8, 1, 1, 0, 0, 1, 1, 0, 0)
        geometry = votes.Grid(votes.Cohort(initial, initial, links))
        self.assertEqual(
            {frozenset(g) for g in geometry.groups},
            {frozenset({0, 1}), frozenset({2, 3})},
        )
        self.assertEqual(
            {frozenset(g) for g in geometry.pairs},
            {frozenset({0, 2}), frozenset({1, 3})},
        )
        z = (0, 0, 0, 0, 0, 0, 6, 0, 0, 2, 0, 0)
        d = (0, 0, 0, 0, 8, 0, 0, 0, 0, 0, 0, 0)
        self.assertEqual(votes.crossed(geometry, (z, d, z), initial), (3, 0))
        self.assertEqual(
            votes.crossed(geometry, (z, d, z), initial, opposite=True), (2, 0)
        )

    def test_stop(self) -> None:
        """A fixed first position keeps the author's subsequent End and other words."""
        s = issue.Symbols(("w", "x", "y", "z"), ("i", "j"), ".")
        for c in range(12):
            self.assertEqual(s.encode(s.decode(c)), c)
        self.assertEqual(s.actual(("w", "k")), ("w",))
        q = score.Problem("x", ("a", "b"), ("topic",), ("x",), ["eligible"])
        original = cards.Answer("x", 2, "end", ("w",))
        sink = judge.Panels()
        score.complete(sink, q, s, defaultdict(lambda: ("x",)), original)
        self.assertEqual(sink.cells[("all", "cross", "reciprocal")].gain_end, 1)

    def test_boundary(self) -> None:
        """An article supplied by the author is not a missing connector."""
        s = issue.Symbols(("w", "x", "y", "z"), ("i", "j"), ".")
        q = score.Problem("x", ("a", "b"), ("i", "t"), ("x", "i", "t", "."), ["clear"])
        votes_: score.Summary = defaultdict(score.Totals)
        slate: score.Answers = defaultdict(
            lambda: ("x",), {"cross": ("x",), "prose": ("x",)}
        )
        score.restricted(votes_, q, s, slate, authored=True)
        self.assertEqual(votes_[("clear", "cross", "prose")].pair, 1)


if __name__ == "__main__":
    unittest.main()
