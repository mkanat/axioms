# ruff: file-ignore[pytest-unittest-assertion]
"""Reproduce blind questions and check the public writer wrapper without any corpus."""

from __future__ import annotations

import hashlib
import unittest
from collections import Counter
from itertools import product
from typing import TYPE_CHECKING, Self, override

from ai.training.prose.live.engine import Decision, Evidence, Literal, Reader
from ai.training.prose.live.names import Names
from ai.training.prose.prompts import extra, labels
from ai.training.prose.prompts.audit import contact, standard
from ai.training.prose.prompts.controls import cue_opportunities, recognized
from ai.training.prose.prompts.issue import CONTACT, STUDIES, Rules, Trial, copy
from ai.training.prose.prompts.masked import original
from ai.training.prose.prompts.natural import contains, duplicate, outcome, run
from ai.training.prose.prompts.prepare import TestCase as Case
from ai.training.prose.prompts.prepare import cases, natural
from ai.training.prose.prompts.reading import HORIZONS, METHODS, assign, views
from ai.training.prose.prompts.source import validate
from ai.training.prose.prompts.stream import Answer, Opening, Response

if TYPE_CHECKING:
    from ai.training.prose.live.names import Words


class Numbers(Names):
    """Synthetic IDs for ordinary words and punctuation."""

    symbols = (
        "zero",
        "start",
        "repeat",
        "stop",
        "end",
        "wait",
        "here",
        "next",
        "few",
        "out",
        "last",
        ".",
    )

    @override
    def spelling(self, w: int) -> str:
        """Read a toy ID."""
        return self.symbols[w]

    @override
    def number(self, word: str) -> int:
        """Read a toy word."""
        return self.symbols.index(word)


class Dummy(Reader):
    """Toy decisions with variable lengths and two kinds of stop."""

    @classmethod
    def toy(cls) -> Self:
        """Use the two toy interfaces without opening any training files."""
        toy = object.__new__(cls)
        toy.names = object.__new__(Numbers)
        return toy

    @override
    def inspect(self, prompt: Words) -> Evidence:
        """Produce just enough evidence for a scripted answer."""
        empty = Literal(0, 0, 0, 0, 0, 0, 0, 0)
        return Evidence(prompt, {}, empty, empty, {}, ())

    @override
    def decide(
        self, e: Evidence, rule: str, earlier: tuple[Words, ...] = ()
    ) -> Decision:
        """Check whether advancing by one and six can give different endings."""
        last = self.names.spelling(e.prompt[-1])
        answers: dict[str, Words] = {
            "start": (6, 7, 8, 9, 10, 11),
            "repeat": (2,) * 6,
            "stop": (),
            "end": (0,),
            "wait": (6, 11, 0),
            "here": (3, 0),
        }
        if earlier:
            return Decision(earlier[0][:4], "test", 1)
        return Decision(answers.get(last, (0,)), rule, 2)


class TestInputs(unittest.TestCase):
    """Before release these checks require no open writing."""

    def test_data(self) -> None:
        """Pin the complete set of visible questions, including withheld variants."""
        validate()
        extra.validate()
        text = ["\t".join(q.text.fields()) + "\n" for q in cases()]
        self.assertEqual(len(text), 38597)
        self.assertEqual(len(set(text)), len(text))
        self.assertEqual(
            hashlib.sha256("".join(sorted(text)).encode()).hexdigest(),
            "a6c798db8e9baa924f25159f51136c2a02d69e018c873fbef00cd3b210d14bc7",
        )

    def test_checks(self) -> None:
        """Check which original labels were supported, including disagreements."""
        self.assertEqual(len(labels.vote(labels.PAIRS).families), 72)
        self.assertEqual(len(labels.vote(labels.RECORDS).families), 72)
        support = extra.vote()
        self.assertEqual(len(support.prompts), 572)
        self.assertEqual(
            {t.key for t in extra.items()} - support.families,
            {"letter2-02", "letter3-08", "order4-09", "sense3-10"},
        )
        self.assertEqual(
            Counter(cue_opportunities().values()),
            {"absent": 102, "other": 47, "unique": 31, "shared": 9, "elsewhere": 27},
        )

    def test_additional(self) -> None:
        """Blind ordering preserves paired assignments without exposing the key."""
        data = list(original())
        self.assertEqual(len({m.problem.code() for m in data}), 360)
        for m in data:
            m.problem.validate()
        self.assertEqual(
            Counter(len(m.problem.changed()) for m in data if m.track == "more"),
            {1: 144, 2: 144},
        )

    def test_packet(self) -> None:
        """Check the maximum packet size and intentional sharing of identical displays."""
        art = [q for q in natural() if q.text.track in {"free", "control"}]
        fake = {
            x.text.code(): {m: Response((x.tag + m,) * 36, "limit") for m in METHODS}
            for x in art
        }
        for h in HORIZONS:
            options = views(fake, h)
            seated = assign(options, h)
            for people in seated:
                families = [s for v in people for s in v.uses()]
                self.assertEqual(len(families), len(set(families)))
            self.assertEqual(
                Counter(v.code() for p in seated for v in p),
                {v.code(): 2 for v in options},
            )
        for q in art:
            fake[q.text.code()]["combined"] = fake[q.text.code()]["history"]
        self.assertEqual(
            sum(
                "combined" in v.sources and "history" in v.sources
                for v in views(fake, 6)
            ),
            96,
        )


class TestToy(unittest.TestCase):
    """No live writer or training data in these fixtures."""

    def test_copy(self) -> None:
        """Compare incremental search to enumeration for repeated words and boundaries."""
        rows = [" ".join(x) for n in range(1, 5) for x in product("ab", repeat=n)]
        for text, past, m in product(rows, rows, CONTACT):
            q = Opening("roles", text, ("b a b a", past))
            self.assertEqual(copy(q, m), contact(q, m))
        p = Opening("free", "last one", ("last one",))
        self.assertEqual(copy(p, "copy_last").response, Response((), "End"))
        no = Opening("free", "last one", ())
        self.assertEqual(copy(no, "copy_last").response, Response((), "abstain"))

    def test_wrapper(self) -> None:
        """Replay the wrapper through the public writing loop on toy decisions."""
        toy = Dummy.toy()
        rules = Rules("one", "one_col", "combined", "combined_col")
        for last, earlier in product(
            ("start", "stop", "end", "repeat", "wait"), ((), ("few out",))
        ):
            q = Opening("free", last, earlier)
            trial = Trial(toy, q)
            for m in STUDIES["free"]:
                if m in CONTACT:
                    continue
                recorded = trial.write(m, rules)
                self.assertEqual(recorded, standard(toy, rules, q, m))
                self.assertEqual(Answer.parse(recorded.fields()), recorded)
        trial = Trial(toy, Opening("free", "start", ()))
        self.assertEqual(
            trial.write("combined", rules).response,
            Response(("here", "next", "few", "out", "last", "."), "End"),
        )
        self.assertEqual(
            trial.write("word_combined", rules).response,
            Response(("here", "stop"), "abstain"),
        )

    def test_scores(self) -> None:
        """Separate immediate End, missing evidence, real sixes and complete names."""
        p = Opening("sweep", "a", ())
        end = Response((), "End")
        missing = Response((), "abstain")
        future = Response(tuple("abcdef"), "End")
        q = Case("mock-01", "1", p, end)
        self.assertTrue(outcome(q, end, set())["through6"])
        self.assertFalse(outcome(q, missing, set())["through6"])
        q = q._replace(expected=future)
        self.assertTrue(outcome(q, future.first(6), {"a"})["real6"])
        self.assertFalse(
            outcome(q, future.first(5)._replace(stop="End"), set())["real6"]
        )
        q = q._replace(options=(("a", "b"), ("a", "c")), correct=0)
        self.assertEqual(recognized(q, future), 0)
        self.assertEqual(recognized(q, future.first(1)), -1)
        self.assertTrue(run(tuple("abcabbabbabb")))
        self.assertFalse(run(tuple("abcdefabcdef")))
        self.assertTrue(duplicate(tuple("abcdefabcdef")))
        self.assertFalse(contains(("a",), ()))


if __name__ == "__main__":
    unittest.main()
