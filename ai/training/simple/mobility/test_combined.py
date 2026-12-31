# ruff: file-ignore[pytest-unittest-assertion]
"""Check joint changes and the wide literal control with an invented miniature pair."""

from __future__ import annotations

import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.simple.mobility.admit import Edit
from ai.training.simple.mobility.combined import Node, census, judge
from ai.training.simple.mobility.positions import Entry
from ai.training.simple.mobility.test_controls import example
from ai.training.simple.mobility.touching import (
    Joint,
    Origin,
    Writer,
    offers,
    published,
)

LESSON = Entry(("is", "native"), ("lives",), 3, 4)
ORIGIN = Origin(1, ("to",), ("in",))
LEXICON = [LESSON, Entry(("to",), ("in",), 1, 3), Entry(("to",), ("at",), 1, 4)]
CLAIM = Edit(0, 0, 1, 12, 1, 3, 5, 0)
PAGE = ("it", "is", "native", "to", "asia")


class TestCompound(unittest.TestCase):
    """Probe both sides of an altered interval and its preservation."""

    def test_compose(self) -> None:
        """Both learned and independent changes can agree at the same shared site."""
        q = Edit(1, 0, 3, 12, 0, 1, 3, 0)
        writer = Writer(LEXICON, {0: Counter({ORIGIN: 4})})
        items = list(writer.propose([PAGE], {0: [CLAIM, q]}, {(0, 0)}))
        self.assertEqual([a.kind for a in items], ["lesson", "independent"])
        proposal = items[0]
        self.assertEqual(proposal.rival, ("at",))
        article = example("it is native to asia", "it lives in asia")
        result = judge(article, proposal, LESSON)
        self.assertTrue(result["both"].entire)
        self.assertTrue(result["both"].wide)
        self.assertFalse(any(v.present for name, v in result.items() if name != "both"))
        self.assertFalse(list(writer.pair(CLAIM, (*PAGE, "in"), [])))
        f = Path(self.enterContext(TemporaryDirectory())) / "records"
        f.write_text(
            "".join("\t".join(map(str, a.fields())) + "\n" for a in items),
            encoding="utf-8",
        )
        self.assertEqual(list(offers(f)), items)

    def test_edge(self) -> None:
        """Write a left-side origin in the correct order even with unequal widths."""
        side = Origin(-1, ("it",), ("this", "animal"))
        self.assertTrue(side.matches(PAGE, CLAIM, LESSON))
        self.assertEqual(side.start(CLAIM.i), 0)
        action = Joint(
            kind="lesson",
            chosen=True,
            row=0,
            k=0,
            i=1,
            adjacent=side,
            support=4,
            rival=(),
        )
        changed = action.alternatives(LESSON)["both"]
        self.assertEqual(changed, ("this", "animal", "lives"))

    def test_direct(self) -> None:
        """One template can recur without meeting the independent diversity check."""
        words = ("is", "native", "to")
        replacement = ("lives", "in")
        pair = (words, replacement)
        data: list[tuple[tuple[str, ...], tuple[str, ...]]] = [
            (PAGE, ("it", *replacement, "asia"))
        ] * 3
        record = census({pair}, data)[pair]
        self.assertEqual(record.direct, 3)
        self.assertFalse(record.published)
        data.extend(
            [
                (("that", *words), ("that", *replacement)),
                ((*words, *words), replacement),
                ((*words, *replacement), replacement),
                (("they", *words), ("it", *replacement)),
                (("nothing",), replacement),
            ]
        )
        record = census({pair}, data)[pair]
        self.assertTrue(record.published)
        self.assertEqual(
            (record.source, record.target, record.joint, record.unique, record.direct),
            (7, 8, 7, 5, 4),
        )

    def test_trie(self) -> None:
        """Do not double count overlapping first words in longer Collections."""
        tree = Node()
        tree.register(("a",))
        tree.register(("a", "a"))
        tree.register(("a", "a", "a"))
        result = tree.positions(("x", "a", "a", "a"))
        self.assertEqual(result, {("a",): -1, ("a", "a"): -1, ("a", "a", "a"): 1})

    def test_paths(self) -> None:
        """Select the correct fold, count a page once, and keep distinct origins."""
        path = Path(self.enterContext(TemporaryDirectory())) / "paths"
        path.write_text(
            "0\tis native\tlives\t0\t1\t1\t2\t1\t1\t1\tto\tin\n"
            "0\tis native\tlives\t0\t1\t1\t3\t1\t1\t1\tto\tin\n"
            "0\tis native\tlives\t0\t1\t1\t3\t-1\t1\t1\tit\tthat\n"
            "0\tis native\tlives\t1\t1\t1\t2\t1\t1\t1\tto\tin\n"
            "1\tto\tin\t1\t1\t1\t2\t1\t1\t1\tone\ta\n",
            encoding="utf-8",
        )
        self.assertEqual(
            published(path, LEXICON),
            {0: Counter({ORIGIN: 1, Origin(-1, ("it",), ("that",)): 1})},
        )
