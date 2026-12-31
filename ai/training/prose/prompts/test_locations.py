# ruff: file-ignore[pytest-unittest-assertion]
"""Control location recovery, candidate order and mutual selection with small fixtures."""

from __future__ import annotations

import unittest
from itertools import permutations

from ai.training.prose.prompts.assign import (
    Pair,
    ballots,
    fixed,
    letters,
    local,
    solve,
)
from ai.training.prose.prompts.locations import (
    Locations,
    keys,
    label_hash,
    pairs,
)
from ai.training.prose.prompts.source import SLOTS


def tiny() -> Locations:
    """Write an anonymous question in three alternative forms."""
    return Locations(
        (tuple("lm"), tuple("no"), tuple("pq")),
        (tuple("s"), tuple("t"), tuple("u")),
    )


class TestLocations(unittest.TestCase):
    """Use actual authored material only to validate shape and masking."""

    def test_registry(self) -> None:
        """Check stable original slots and the number of masked pairs."""
        trials = list(keys())
        self.assertEqual(len({g.problem.code() for g in trials}), 144)
        self.assertEqual(len(pairs(entry.problem for entry in trials)), 20838)
        self.assertEqual(
            label_hash().strip(),
            "80a20210e8c452e8e5daab12ba228c824756288d33d0e52daa148ab2aaf00f50",
        )
        for trial in trials:
            self.assertEqual(sorted(trial.assignment), list(SLOTS))

    def test_words(self) -> None:
        """Reversing relative placement preserves the visible set."""
        info = fixed(tuple("abc"), tuple("cba"))
        self.assertEqual(info["shared"], 3)
        self.assertEqual(info["signed"], 0)
        self.assertEqual(info["absolute"], 3)
        self.assertEqual(info["reflected"], 3)
        self.assertEqual(info["column"], 1)
        self.assertEqual(info["reverse"], 3)
        self.assertEqual(
            letters("corn", "corns"), {"edit": 1, "prefix": 4, "ending": 0, "pieces": 4}
        )

    def test_scores(self) -> None:
        """The term with most meetings can differ from the most consistent one."""
        problem = tiny()
        values: dict[tuple[str, str], Pair] = {
            (x, y): Pair(50, 0, 0, 0) for x in "stu" for y in "lmnopq"
        }
        values[("s", "l")] = Pair(50, 20, 4, 1)
        values[("s", "q")] = Pair(8, 6, 1, 0)
        terms = local(problem, tuple("s"), values)
        self.assertEqual([r["raw"] for r in terms], [1, 0, 0])
        self.assertEqual([r["article"] for r in terms], [0, 0, 1])
        self.assertEqual([r["paragraph"] for r in terms], [0, 0, 1])
        values[("s", "m")] = Pair(24, 18, 3, 0)
        terms = local(problem, tuple("s"), values)
        self.assertEqual([r["paragraph"] for r in terms], [0, 0, 0])
        self.assertEqual([r["article"] for r in terms], [0, 0, 0])

    def test_iteration(self) -> None:
        """Only one link is certain in the first pass. Others follow by elimination."""
        grid = (((4,), (3,), (0,)), ((3,), (2,), (0,)), ((0,), (1,), (0,)))
        direct, mutual, iterate, joint = solve(grid)
        self.assertEqual(direct, ({0}, {0}, {1}))
        self.assertEqual(mutual, ({0}, {0, 1, 2}, {0, 1, 2}))
        self.assertEqual(iterate, ({0}, {1}, {2}))
        self.assertEqual(joint, ({0, 1}, {0, 1}, {2}))

    def test_orders(self) -> None:
        """Permuting an input must carry only its identities into the output."""
        p = tiny()
        values: dict[tuple[str, str], Pair] = {
            (x, y): Pair(50, 2, 1, 0) for x in "stu" for y in "lmnopq"
        }
        for x, y in zip("stu", "npl", strict=True):
            values[(x, y)] = Pair(50, 20, 6, 2)
        for order in permutations(SLOTS):
            q = p._replace(statements=tuple(p.statements[j] for j in order))
            result = dict(ballots(q, values))
            for answer in solve(result["article"]):
                self.assertEqual(answer, tuple({order.index(j)} for j in (1, 2, 0)))
            for answer in solve(result["shared"]):
                self.assertEqual(answer, ({0, 1, 2},) * 3)


if __name__ == "__main__":
    unittest.main()
