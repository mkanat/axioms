"""Exercise actual adjacent, interrupted and borrowed continuations."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]  # Use only unittest.

from __future__ import annotations

import json
import tempfile
import unittest
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import override

from ai.training.bridges.prefix.align import Archive, Origin
from ai.training.bridges.prefix.columns import change, direct
from ai.training.bridges.prefix.requests import Request
from ai.training.bridges.prefix.score import verify
from ai.training.bridges.prefix.write import Prompt, complete
from ai.training.bridges.sets import Words
from ai.training.completion.index import Index, build

GROUP = Words(("read", "saw", "watched", "found"), 2, 0, 0, Fraction(1, 6))
OPENING = ("the", "old", "few", "read")
SAMPLE = """the old men read it now .
the old women read it then .
the old friends read books now .
young people read books .
my sisters read books .
the old few saw books there .
the old few saw books here .
the old few watched birds .
they found
read
"""


class TestPrefix(unittest.TestCase):
    """Check an absent two-word placement with several observable alternatives."""

    @override
    def setUp(self) -> None:
        """Give each line its own source book."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        base = Path(folder.name)
        source = base / "rows"
        source.write_text(SAMPLE, encoding="utf-8")
        build(source, base)
        self.t = Index(base)
        self.a = Archive(self.t, list(self.t.starts))
        self.o = Origin(self.a, self.t.ids["read"])
        self.addCleanup(self.o.close)
        self.p = Prompt.make(self.a, GROUP, 0, OPENING)

    def test_prior(self) -> None:
        """Use only the earlier positions where a column is corroborated."""
        step = self.o.extend(self.p.visible[:-2], ())
        self.assertEqual(step.length, 2)
        self.assertEqual(self.t.words[step.first], "it")
        self.assertEqual(self.t.words[step.last], "books")
        self.assertEqual(step.plain[0], 1)
        self.assertEqual(step.keep(), step.last)
        same = Origin(Archive(self.t, [2, len(self.t.text)]), self.o.x)
        self.addCleanup(same.close)
        self.assertEqual(same.extend(self.p.visible[:-2], ()).length, 0)

    def test_held(self) -> None:
        """Agree at a distance or transfer an entire ending as one Collection."""
        made = complete(self.o, self.p, 6)
        first = {k: self.t.words[w[0]] for k, w in made.items()}
        self.assertEqual(first["last"], "books")
        self.assertEqual(first["earlier"], "it")
        self.assertEqual(first["backward"], "books")
        self.assertEqual(first["align0"], "books")
        self.assertEqual(first["align1"], "it")
        self.assertEqual(first["swap1"], "birds")
        self.assertEqual(made["swap2"], made["earlier"])
        for method, tail in made.items():
            self.assertEqual(tail[-1], 0)
            if not method.startswith("swap"):
                self.assertTrue(self.t.contains((self.o.x, *tail[:-1])))
            self.assertFalse(self.t.contains((*self.p.visible[-2:], *tail[:-1])))

    def test_edges(self) -> None:
        """Don't allow End or an unseen spelling to serve as a connecting Mass."""
        x, y = self.t.ids["found"], self.o.x
        self.assertFalse(self.a.borrowed(x, y, (), ()))
        self.assertFalse(self.a.borrowed(-1, y, (), ()))
        self.assertFalse(self.o.gap(x, ()))
        self.assertFalse(self.o.gap(-1, ()))
        self.assertFalse(self.o.gap(self.t.ids["they"], ()))
        self.assertEqual(self.o.gap(self.t.ids["old"], (self.t.ids["it"],)), [5, 13])

    def test_known(self) -> None:
        """Check ties, signed support and the direct two-column controls."""
        x = Counter({2: 3, 6: 5, 9: 1})
        u = Counter({9: 29, 2: 3, 6: 1, 7: 3})
        self.assertEqual(direct(x, u), (6, 9, 9))
        self.assertEqual(direct(x, Counter()), (6, 6, 6))
        proposal = change(x, u, Counter({7: 11, 2: 9, 6: 1}), 9)
        self.assertEqual(proposal, {"borrow": 7, "joint": 2, "common": 6, "lift": 2})

    def test_scoring(self) -> None:
        """A changed reference changes only scoring, never the output ledger."""
        q = Request("abc", 8, 3, OPENING, 0, 0, "few", (0, 2, 1, 0), ("birds",))
        attempts = complete(self.o, self.p, 6)
        line = json.dumps([q.row, q.cut, self.p, 2, attempts])
        width, target, given = verify(self.a, q, self.p, line)
        self.assertEqual(width, 2)
        self.assertEqual(target, (self.t.ids["birds"], 0))
        self.assertEqual(given, attempts)
        _, unknown, unchanged = verify(
            self.a, q._replace(actual=("new",)), self.p, line
        )
        self.assertEqual(unknown, (-1, 0))
        self.assertEqual(unchanged, attempts)
        with self.assertRaisesRegex(ValueError, "Changed prompt"):
            verify(self.a, q._replace(row=4), self.p, line)
        attempts["last"] = (1, 0, 1)
        with self.assertRaisesRegex(ValueError, "truncated"):
            verify(self.a, q, self.p, json.dumps([q.row, q.cut, self.p, 2, attempts]))
