"""Check signed positions, article boundaries and independence of held-out words."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import unittest
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from ai.training.completion.index import Index, build
from ai.training.homographs import evidence
from ai.training.homographs.evidence import Contrast, Deck, Matrix, frame, visible
from ai.training.homographs.panel import Pair, Use
from ai.training.homographs.shift import preceding, propose
from ai.training.homographs.study import (
    Choice,
    Evidence,
    Report,
    Trial,
    crossing,
    new_context,
)


class TestStudy(unittest.TestCase):
    """Small enough to inspect the observations directly."""

    def test_groups(self) -> None:
        """Select spellings before requiring both readings and averaging equally."""
        report = Report()
        for word, score in [
            ("AB", 1),
            ("BA", 1),
            ("BB", 0),
            ("BB", 0),
            ("CA", 0),
            ("CB", 0),
        ]:
            report.add(word, {"signed": float(score)})
        out = StringIO()
        with redirect_stdout(out):
            report.show("clean", minimum=1, spellings={"A", "B"})
        self.assertIn("2 groups 3 items 4 before balancing", out.getvalue())
        self.assertIn("50.00% total 1.00/3", out.getvalue())
        out = StringIO()
        with redirect_stdout(out):
            report.show("word", spellings={"BA", "BB"})
        self.assertIn("2 groups 3 items 3 before balancing", out.getvalue())
        self.assertIn("50.00% total 1.00/3", out.getvalue())

    def test_positions(self) -> None:
        """A reflection preserves the bag and exchanges the two signed preferences."""
        a, b = Matrix(), Matrix()
        a.record(frame([5], [6]))
        b.record(frame([6], [5]))
        ab = Contrast(a, b)
        self.assertEqual(ab.margin(((-1, 5),)), 1)
        self.assertEqual(ab.margin(((-1, 5),), "reverse"), -1)
        self.assertEqual(ab.margin(((-2, 5),), "side"), 1)
        self.assertEqual(ab.margin(((-2, 5),), "opposite"), -1)
        self.assertEqual(ab.margin(((-1, 5),), "bag"), 0)
        self.assertEqual(
            visible(frame([7, 8], [9, 10]), frozenset([7])), ((-1, 8), (2, 10))
        )

    def test_fraction(self) -> None:
        """Comparison uses shares even when absolute counts point elsewhere."""
        a, b = Matrix(), Matrix()
        for n in (7, 7, 8, 8):
            a.record(frame([n], [1]))
        b.record(frame([7], [1]))
        self.assertEqual(Contrast(a, b).margin(((-1, 7),)), -1)
        options = Choice(frozenset({7, 8}))
        self.assertEqual(options.credit(7), 0.5)
        self.assertEqual(options.prefer(Counter({8: 2, 4: 3})).words, {8})

    def test_articles(self) -> None:
        """Assign by distant evidence, then change the origin to a different title."""
        entries = [
            ("Mercury ( A )", "Mercury is a planet ."),
            ("Mercury ( B )", "Mercury is a metal ."),
            ("Mercury ( other )", "bright Mercury owned ."),
            ("Saturn", "Saturn is a planet ."),
            ("Iron", "Iron is a metal ."),
            (
                "Example one",
                "planet one two three four five six bright Mercury glows softly .",
            ),
            (
                "Example two",
                "metal one two three four five six liquid Mercury spills slowly .",
            ),
            ("Example three", "near Mercury ignored planet ."),
            ("Example four", "bright Saturn shines softly ."),
            ("Example five", "liquid iron flows slowly ."),
        ]
        pair = Pair("Mercury", "A", "B", "planet", "metal")
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            for i, suffix in enumerate(["titles", "txt"]):
                (base / f"train.{suffix}").write_text(
                    "".join(x[i] + "\n" for x in entries), encoding="utf-8"
                )
            build(base / "train.txt", base / "index")
            index = Index(base / "index")
            with (
                patch.object(evidence, "ROOT", base),
                patch.object(evidence, "names", return_value=[pair]),
                patch.object(evidence, "EXAMPLES", 2),
            ):
                e = Evidence(Deck(index), pair)
        self.assertEqual(e.pool.count, 3)
        self.assertEqual((e.local.a.count, e.local.b.count), (1, 1))
        self.assertEqual((e.external.a.count, e.external.b.count), (1, 1))
        self.assertEqual([c.mass for c in e.peers_a], index.encode(["Saturn"]))
        use = Use("x", 1, 1, "Mercury", ["bright"], ["glows", "softly"])
        a = Trial(e, use, 1)
        b = Trial(e, use._replace(right=["spills", "softly"]), -1)
        self.assertEqual(a.scores, b.scores)
        self.assertEqual(a.answers, b.answers)
        self.assertEqual(a.answers["other"].words, set(index.encode(["shines"])))
        self.assertEqual(a.answers["same"].words, set(index.encode(["glows"])))
        self.assertGreater(crossing(e.local, a, b), 0)
        self.assertEqual(crossing(e.local, a, b), -crossing(e.local, b, a))
        self.assertFalse(a.novel)
        self.assertTrue(new_context(index, e.mass, a.before, index.ids["slowly"]))
        redacted = e.a.without({index.ids["planet"]})
        self.assertNotIn(index.ids["planet"], redacted.origins)
        self.assertFalse(any(index.ids["planet"] in pair for pair in redacted.adjacent))
        right = index.encode(["softly", "."])
        counts = preceding(index, right, set())
        self.assertEqual(set(counts), set(index.encode(["glows", "shines"])))
        self.assertEqual(propose(counts, e.pool.unordered).words, {index.ids["glows"]})
        self.assertEqual(
            preceding(index, right, {index.ids["glows"]}), {index.ids["shines"]: 1}
        )


if __name__ == "__main__":
    unittest.main()
