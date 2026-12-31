"""Check disjoint article roles, the rotation within frames and strict coverage."""

# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import unittest
from collections import Counter
from itertools import product

from ai.training.initials.expand.context import Prompt
from ai.training.initials.expand.internal.collect import Permissions
from ai.training.initials.expand.internal.report import compare
from ai.training.initials.expand.internal.source import origin


class TestInternal(unittest.TestCase):
    """Test the controls specific to this second partition."""

    def test_origin(self) -> None:
        """Use numeric IDs from the articles, without a title or topic."""
        self.assertEqual(
            [origin(i) for i in range(5)], [True, False, False, True, False]
        )

    def test_balanced(self) -> None:
        """Check row and column coverage separately on all sixteen possibilities."""
        for a, b, c, d in product(range(2), repeat=4):
            u, v = Counter(x=a, y=b), Counter(x=c, y=d)
            result = compare(u, v, "x", "y")
            self.assertEqual(result.balanced, a + b == c + d == a + c == b + d == 1)
            self.assertEqual(result.score, -compare(u, v, "y", "x").score)
            self.assertEqual(result.score, -compare(v, u, "x", "y").score)

    def test_groups(self) -> None:
        """Cycle only among the same immediate left neighbors for one spelling."""
        p = Permissions([Prompt("AL", (), 0)])
        p.add(0, "a", ("the",), "x")
        p.add(1, "b", ("after",), "x")
        p.add(2, "a", ("after",), "z")
        p.add(3, "c", (), "kept")
        p.add(4, "b", ("of", "the"), "y")
        p.finish()
        self.assertEqual(p.n, 5)
        self.assertEqual(p.changed, 4)
        self.assertEqual(p.after()["a"], Counter(x=1, z=1))
        self.assertEqual(p.shifted["a"], Counter(y=1, x=1))
        self.assertEqual(p.shifted["b"], Counter(z=1, x=1))
        self.assertEqual(p.shifted["c"], Counter(kept=1))
        self.assertEqual(p.previous["c"], Counter({"": 1}))


if __name__ == "__main__":
    unittest.main()
