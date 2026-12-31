"""Exercise the raw and normalized comparisons on small independent cases."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library tests.

from __future__ import annotations

import tempfile
import unittest
from collections import Counter
from pathlib import Path

from ai.training.bridges.checks.disagreement import (
    Item,
    classify,
    confirmations,
    links,
    sample,
    sensitivity,
    tally,
)
from ai.training.bridges.sets import Evidence
from ai.training.bridges.tables import Books
from ai.training.completion.index import Index, build


class Disagreements(unittest.TestCase):
    """Distinguish decisions, ties, repeated keys and separate book witnesses."""

    def test_choices(self) -> None:
        """Count only two distinct unique choices as a clear disagreement."""
        group = ("able", "brave", "calm", "deft")
        a, b, c, d = group
        sets = {group: (2, 11)}
        e = Evidence({a: 20, b: 20, c: 200, d: 200}, set(group), Counter())
        e.narrow[(a, b)] = 3
        self.assertEqual(classify(e, sets)[0]["no_complete_pairing"], 1)
        e.narrow[(c, d)] = 3
        self.assertEqual(classify(e, sets)[0]["same"], 1)
        e.narrow[(a, c)] = e.narrow[(b, d)] = 2
        counts, cases = classify(e, sets)
        self.assertEqual(counts, {"different": 1})
        self.assertEqual((cases[0].raw, cases[0].group.winner), (0, 1))
        self.assertEqual(
            links(cases), [Item(0, "", (a, b), (a, c)), Item(0, "", (c, d), (b, d))]
        )
        another = cases[0].group._replace(words=(a, b, c, "green"))
        self.assertEqual(len(sample([*cases, cases[0]._replace(group=another)])), 1)
        e.narrow[(a, c)] = e.narrow[(b, d)] = 3
        self.assertEqual(classify(e, sets)[0], {"raw_tie_includes": 1})
        e.freq.update({a: 20, b: 60, c: 70, d: 200})
        e.narrow[(a, d)] = 8
        e.narrow[(b, c)] = 2
        self.assertEqual(classify(e, sets)[0], {"raw_tie_excludes": 1})

    def test_tally(self) -> None:
        """One distinct hit can occur several times across reused words."""
        a, b, c = ("red", "fox"), ("blue", "fox"), ("gray", "fox")
        items = [Item(0, "y", a, b), Item(1, "y", a, b), Item(2, "z", b, c)]
        results = tally(items, {b})
        self.assertEqual((results["raw"], results["normalized"]), (1, 2))
        self.assertEqual(results["confirmed_common"], 1)
        self.assertEqual(results["confirmed_normalized"], 1)
        self.assertEqual(results["unique_normalized"], 2)
        rates = sensitivity(items, {b}, [{0, 2}, {1}, {2}])
        self.assertEqual(rates["won"], 1)
        self.assertEqual(rates["tied"], 1)
        self.assertEqual(rates["lost"], 1)
        self.assertEqual(rates["median_pp"], 0)

    def test_positions(self) -> None:
        """Exclude A and B witnesses and repeated paragraphs of one C book."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            a = root / "utterances"
            a.write_text("old place\n", encoding="utf-8")
            pg = root / "paragraphs"
            pg.write_text(
                "seen before\ntwo books\none book\none book\ntwo books\n",
                encoding="utf-8",
            )
            build(a, root / "a")
            build(pg, root / "pg")
            first, second = Index(root / "a"), Index(root / "pg")
            books = Books(list("abc"), [second.starts[i] for i in (0, 1, 4, 5)], 1)
            case = Item(0, "a", ("one", "book"), ("two", "books"))
            self.assertEqual(
                confirmations([case], first, second, books), {case.normalized}
            )
            for pair in (("old", "place"), ("seen", "before")):
                with self.assertRaisesRegex(ValueError, "already observed"):
                    confirmations([case._replace(raw=pair)], first, second, books)
