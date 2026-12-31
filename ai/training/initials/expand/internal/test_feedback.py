"""Check every two-name, two-follower possibility under the feedback rule."""

# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import unittest
from collections import Counter
from itertools import product

from ai.training.initials.expand.align import Origins
from ai.training.initials.expand.context import Example, Prompt
from ai.training.initials.expand.continuation import Inherited, Support, best
from ai.training.initials.expand.internal.feedback import Columns, stable


class TestFeedback(unittest.TestCase):
    """One appearance differs from both absence and two appearances."""

    def test_fixed_point(self) -> None:
        """Verify the predicted behavior exhaustively on two possible names."""
        q = Prompt("AL", ("to", "the"), 2)
        names = ("air line", "all lakes")
        declarations = [
            Example(q, i, 1, 2, "contract", n, "", seen=False)
            for i, n in enumerate(names)
        ]
        roles = Inherited([], [])
        columns = Columns(Origins(declarations, [q]), roles)
        for a, b, c, d in product(range(3), repeat=4):
            roles.by_name[names[0]] = Counter(x=a, y=b)
            roles.by_name[names[1]] = Counter(x=c, y=d)
            for name in names:
                for x, y in ((1, 2), (2, 1), (1, 1)):
                    direct = Counter(x=x, y=y)
                    source = Support(direct, best(direct, ""))
                    token = source.check(roles.by_name[name])
                    revised = stable(columns, q, name, token, source)
                    self.assertEqual(token, source.check(roles.by_name[revised]))
                    if revised != name:
                        self.assertEqual(token, source.plain)
                        self.assertEqual(roles.by_name[revised][token], 2)
                        self.assertEqual(roles.by_name[name][token], 0)


if __name__ == "__main__":
    unittest.main()
