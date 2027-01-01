"""Test independent label matching, placement discrimination and tie handling."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import unittest
from itertools import permutations

from ai.training.senses.scale import Stream
from ai.training.voynich.construct.conditional.corpus import load
from ai.training.voynich.construct.data import MAIN
from ai.training.voynich.construct.data import SOURCE as ZL
from ai.training.voynich.construct.english.samples import BROWN

from .questions import SOURCE, Question, Use, aligned, balance, questions
from .repeat import supports
from .run import RULES, sixths, solve


class TestUses(unittest.TestCase):
    """Check examples for which an explicit answer is available."""

    def test_labels(self) -> None:
        """An ambiguous index, missing sense or duplicate window must be ignored."""
        text = b'<s><wf>the</wf><wf>tall</wf><wf pos="NN" lemma="tree" wnsn="2">trees</wf><wf>can</wf><wf>grow</wf></s>'
        row = ("the", "tall", "trees", "can", "grow")
        self.assertEqual(
            list(aligned("doc", [row], text)),
            [(("trees", "tree", "NN"), "2", Use("doc", "trees", ("tall", "can")))],
        )
        for number in (b"0", b"1;2"):
            self.assertFalse(list(aligned("doc", [row], text.replace(b"2", number))))
        self.assertFalse(list(aligned("doc", [row, row], text)))

    def test_four_documents(self) -> None:
        """A shared document may be used only once within one comparison."""
        doc = {k: Use(k, "w", ("a", "b")) for k in "abcde"}
        picks = list(balance(doc, {k: doc[k] for k in "ab"}))
        self.assertEqual(len(picks), 1)
        self.assertEqual(len({u.doc for u in picks[0]}), 4)

    def test_multiple_assignments(self) -> None:
        """Joint witnesses distinguish a known partition in every input order."""
        games = [
            Use(str(i), "w", (a, b))
            for i, (a, b) in enumerate((("a", "b"), ("c", "d"), ("e", "f"), ("g", "h")))
        ]
        stream = Stream({u.frame for u in games})
        for u in games:
            left, right = u.frame
            stream.observe([left.encode(), b"w", right.encode()])
        tied = solve(Question("s0", (games[0], games[1], games[2], games[3])), stream)
        self.assertTrue(all(sixths(v) == 2 for v in tied))
        for u in games:
            left, right = u.frame
            stream.observe(
                [left.encode(), b"x" if u.doc in {"0", "1"} else b"y", right.encode()]
            )
        for a, b, c, d in permutations(games):
            q = Question("s0", (a, b, c, d))
            winner = solve(q, stream)[RULES.index("joint")]
            self.assertEqual(len(winner), 1)
            mate = (b, c, d)[winner[0]]
            self.assertEqual(int(mate.doc) // 2, int(a.doc) // 2)
            self.assertTrue(supports(stream, q, winner))
            self.assertTrue(q.apart)

    @unittest.skipUnless(
        SOURCE.is_file() and ZL.is_file() and (BROWN / "train.txt").exists(),
        "Local Brown, ZL3b and SemCor",
    )
    def test_sources(self) -> None:
        """Each comparison is drawn from four distinct documents of the held fold."""
        held = {fold: set(load("large", fold)[1]) for fold in MAIN}
        tests = questions()
        self.assertEqual(len(tests), 9661)
        self.assertEqual(sum(q.apart for q in tests), 3859)
        self.assertEqual(len({q.uses[0].word for q in tests}), 885)
        for q in tests:
            self.assertEqual(len({u.word for u in q.uses}), 1)
            docs = {u.doc for u in q.uses}
            self.assertEqual(len(docs), 4)
            self.assertTrue(docs <= held[q.fold])
