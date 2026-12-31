# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Exercise literal, learned and simultaneous article reconstructions."""

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.simple.mobility.admit import (
    Choices,
    Edit,
    compatible,
    placements,
    strong,
    write_lines,
    written,
)
from ai.training.simple.mobility.majority import export, joint_records
from ai.training.simple.mobility.positions import (
    METHODS,
    RECORD,
    Claim,
    Entry,
    Support,
    claims,
)

DICTIONARY = [
    Entry(("big",), ("large",), 1, 5),
    Entry(("port",), ("bay",), 2, 4),
    Entry(("far", "inland"), ("elsewhere",), 3, 3),
    Entry(("within",), ("in", "the"), 3, 3),
]
TEXT = ("big", "port", "within", "regions", "far", "inland")


def question(k: int, s: Support, i: int) -> Claim:
    """Create one selected context with an unhelpful whole-article count."""
    ballot = dict.fromkeys(METHODS, Support(0, 0, 0, 0, 0))
    ballot["all"] = Support(0, 7, 2, 1, 2)
    ballot["joint"] = s
    return Claim(k, 0, i, ballot)


class TestEdits(unittest.TestCase):
    """Check complete proposals independent of the second account."""

    def test_majority(self) -> None:
        """A single page or a majority of only the distinct answers is insufficient."""
        self.assertFalse(strong(Support(12, 0, 1, 0, 0)))
        self.assertFalse(strong(Support(12, 1, 3, 1, 1)))
        self.assertTrue(strong(Support(12, 1, 4, 1, 1)))

    def test_choices(self) -> None:
        """The same conditional and absolute choices admit different proposals."""
        result = Choices(DICTIONARY, {2: ["strongest"]})
        result.visit(question(0, Support(1, 0, 1, 0, 0), 0), TEXT)
        result.visit(question(1, Support(2, 1, 4, 1, 0), 1), TEXT)
        result.visit(question(2, Support(1, 1, 3, 0, 0), 4), TEXT)
        self.assertEqual(result.selected["favored"][0].k, 0)
        self.assertEqual(result.selected["strongest"][0].k, 2)
        self.assertEqual(result.selected["joint"][0].k, 2)
        self.assertEqual(result.selected["through-2"][0].k, 1)
        self.assertNotIn("through-1", result.selected)
        self.assertNotIn("all", result.selected)
        p = [edit for _, edit in result.several()]
        self.assertEqual(
            written(TEXT, p, DICTIONARY),
            ("big", "bay", "within", "regions", "elsewhere"),
        )

    def test_neighbors(self) -> None:
        """Each simultaneous change must keep both immediate neighbors."""
        ordered = [
            Edit(k, 0, i, 12, 0, 3, 3, 0) for k, i in [(0, 0), (1, 1), (3, 2), (2, 4)]
        ]
        use = list(compatible(ordered, DICTIONARY))
        self.assertEqual([p.k for p in use], [0, 3, 2])
        self.assertEqual(
            written(TEXT, use, DICTIONARY),
            ("large", "port", "in", "the", "regions", "elsewhere"),
        )
        with self.assertRaises(ValueError):
            written(TEXT, [*use, use[-1]], DICTIONARY)
        target = Path(self.enterContext(TemporaryDirectory())) / "actions"
        data = [("together", p) for p in use]
        write_lines(data, target)
        self.assertEqual(list(placements(target)), data)

    def test_share(self) -> None:
        """Give other writers identical joint ballots, without unrelated counts."""
        folder = Path(self.enterContext(TemporaryDirectory()))
        lex = folder / "pairs"
        lex.write_text("far inland\telsewhere\t3\t3\n", encoding="utf-8")
        offers = folder / "choices"
        a = question(0, Support(13, 1, 2, 3, 4), 4)
        b = question(0, Support(12, 2, 2, 0, 0), 4)
        with offers.open("wb") as out:
            for c in (a, b):
                out.write(
                    RECORD.pack(
                        c.k, c.row, c.i, *(v for m in METHODS for v in c.counts[m])
                    )
                )
        self.assertEqual(list(claims(offers)), [a, b])
        self.assertEqual(
            list(joint_records(offers)),
            [(c.k, c.row, c.i, c.counts["joint"]) for c in (a, b)],
        )
        self.assertEqual(
            export(offers, lex).read_text(encoding="utf-8"),
            "0\t4\tfar inland\telsewhere\t13\t2\t1\t10\n",
        )
