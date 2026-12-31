"""Independent checks on matching and the supplied evidence."""
# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import unittest
from collections import Counter

from ai.training.parallel.align import tokenize
from ai.training.parallel.revision.choose import (
    decide,
    events,
    propose,
    score,
    unrelated,
)
from ai.training.parallel.revision.designed import Design, designs


class RevisionTests(unittest.TestCase):
    """Check exact outputs under every designed intervention."""

    def test_signed(self) -> None:
        """Occurrences never cross a boundary. Repeated items contribute twice."""
        rows = (tokenize("a b c a b c"), tokenize("a b c"), tokenize("b a"))
        self.assertEqual(
            events(rows, ("a", "b")),
            Counter(
                {
                    (1, "c"): 3,
                    (2, "a"): 1,
                    (3, "b"): 1,
                    (4, "c"): 1,
                    (-3, "a"): 1,
                    (-2, "b"): 1,
                    (-1, "c"): 1,
                }
            ),
        )

    def test_independence(self) -> None:
        """When the first origin is present, the second cannot claim a new witness."""
        rows = tuple(map(tokenize, ["u a b", "x y z", "u w", "a z", "c d"]))
        self.assertEqual(unrelated(rows, {(("u",), ("z",))}), (("c", "d"),))

    def test_positions(self) -> None:
        """Side is insufficient to distinguish words on the same side."""
        rows = (("a", "m", "n"), ("b", "n", "m"))
        scores = score(rows, {(("a",), ("b",))}, {("m", "n"): 4})
        self.assertEqual(
            (scores.signed, scores.side, scores.bag, scores.frames), (0, 2, 2, 8)
        )

    def test_design(self) -> None:
        """Reverse the outcomes in the solved rows as well as the examples' order."""
        for choice in designs():
            x, _, _ = choice.prompt(approved=True)
            y, _, _ = choice.prompt(approved=False)
            self.assertEqual(
                Counter(t for row in x for t in row),
                Counter(t for row in y for t in row),
            )
            for turn in (False, True):
                for rev in (False, True):
                    rows, prefix, answer = choice.prompt(approved=turn, reverse=rev)
                    choices = decide(propose(rows, prefix, {}))
                    self.assertEqual(choices["whole"], [answer])
                    if choice.switch:
                        self.assertEqual(len(choices["whole_bag"]), 2)
                    if choice.alias:
                        self.assertEqual(len(choices["intact"]), 2)

    def test_renaming(self) -> None:
        """An arbitrary one-to-one relabeling preserves the ordered answer."""
        for choice in designs():
            for status in (False, True):
                rows, prefix, answer = choice.prompt(approved=status)
                names = {
                    w: f"Z{i}"
                    for i, w in enumerate(
                        sorted({w for r in rows for w in r}, reverse=True)
                    )
                }
                material = [tuple(names[w] for w in r) for r in rows]
                query = tuple(names[w] for w in prefix)
                self.assertEqual(
                    decide(propose(material, query, {}))["whole"],
                    [tuple(names[w] for w in answer)],
                )

    def test_take_away_decision(self) -> None:
        """Erase both rulings and the intact comparison cannot decide."""
        d = Design(
            alias=True,
            switch=True,
            long=True,
            order=False,
            first_changed=True,
            old_first=True,
        )
        rows, prefix, _ = d.prompt(approved=True)
        no_rulings = [r for r in rows if "defeated" not in r]
        self.assertEqual(len(decide(propose(no_rulings, prefix, {}))["whole"]), 2)
