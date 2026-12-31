# ruff: file-ignore[pytest-unittest-assertion]
"""Check two separated changes with reversed order and all four width pairs."""

from __future__ import annotations

import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.descriptions.checks.ledger import Answer, Page
from ai.training.descriptions.checks.move.both import (
    composition,
    items,
    linked,
    observe,
)
from ai.training.descriptions.checks.move.two import (
    JOINT,
    MODES,
    Two,
    positions,
    release,
)
from ai.training.descriptions.checks.requests import verify

P = Page(
    0,
    ("tarlwood", "has", "letters", "from", "marlitha"),
    ("marlitha", "writes", "tarlwood", "today"),
    "present",
    "clear",
)
Q = Two(0, 0, 2, 4, 0, "abzhyviz", "abzh", "yviz", "nkivyutq", "nkiv", "yutq")


class TestTwo(unittest.TestCase):
    """Require simultaneous movement and the implied shift of later positions."""

    def test_order(self) -> None:
        """Check alignment relative to both the source and the short row."""
        self.assertEqual(list(positions(P)), [(0, 2, 4, 0)])
        same = P._replace(paragraph=P.paragraph[::-1])
        self.assertEqual(list(positions(same)), [(0, 2, 0, 4)])
        repeated = P._replace(label=(*P.label, P.label[0]))
        touching = P._replace(label=(P.label[0], P.label[2], "end"))
        self.assertEqual(list(positions(repeated)), [])
        self.assertEqual(list(positions(touching)), [])
        self.assertEqual(
            Q.prompt("aB", P.paragraph),
            (Q.b, "has", "letters", "from", Q.a1, Q.a2),
        )
        for key in ("AB", "ab", "XZ"):
            self.assertEqual(
                Counter(Q.prompt(key, P.paragraph)),
                Counter(Q.prompt(key[::-1], P.paragraph)),
            )

    def test_placement(self) -> None:
        """The second expected position moves only when the first word expands."""
        events = {}
        for mode in MODES:
            a, b = Q.substitutions(mode, P.paragraph)
            result = Answer("end", (*a, "writes", *b, "today"))
            v = observe(Q, P, mode, result)
            self.assertTrue(v.exact and v.both and v.ordered)
            self.assertFalse(v.reverse_order)
            self.assertEqual(v.former_second, len(a) == 1)
            events[mode] = v
        self.assertTrue(all(linked(events).values()))
        for key in JOINT:
            self.assertTrue(composition(events, key)["both_exact"])
        wrong_order = Answer("end", (Q.b, Q.a))
        events["AB"] = observe(Q, P, "AB", wrong_order)
        self.assertTrue(events["AB"].reverse_order)
        self.assertFalse(events["AB"].ordered)
        self.assertFalse(linked(events)["cross_exact"])
        self.assertTrue(composition(events, "AB")["only_separate"])
        off = observe(Q, P, "aB", Answer("end", (Q.a1, Q.a2, Q.b)))
        self.assertTrue(off.former_second)
        self.assertFalse(off.second)

    def test_files(self) -> None:
        """Expose all twelve modified paragraphs without labels or position hints."""
        folder = Path(self.enterContext(TemporaryDirectory()))
        release(folder, "dev", [P], [Q])
        keys = folder / "dev.questions.tsv"
        asks = folder / "dev.inputs.tsv"
        verify(folder / "dev.inputs.sha256", keys, asks)
        self.assertEqual(items(keys), [Q])
        lines = asks.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 12)
        for n, line in enumerate(lines):
            i, k, text, last = line.split("\t")
            self.assertEqual((i, k, last), (str(n), "0", ""))
            self.assertNotIn("writes", text)
