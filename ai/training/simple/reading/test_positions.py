# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Synthetic checks for position decisions and four-word construction."""

from __future__ import annotations

import unittest
from fractions import Fraction

from ai.training.simple.reading import (
    carry,
    competition,
    complete,
    construct,
    construction,
    decisions,
    gaps,
    number,
    placement,
    roles,
    unshared,
)
from ai.training.simple.reading.corpus import Key, Reply, fold, words

SITE = number.Exchange(
    Key("dev", "same", 0),
    words("era ash gold north 1984 amid 2000 ."),
    words("era gold ash , 1984 then 2000 ."),
    number.Site(4, 4, 6),
    "both",
)


def prepared() -> tuple[construct.Training, construct.Question]:
    """Give one source and one observed change from -2 to -3."""
    q = SITE
    displayed = construct.Question.ask(q.who.row, q.source, q.simple[:1])
    source = construct.window(q.source, q.site.original, target=False)
    first = construct.Target.observe(q.simple, q.site.pivot)
    item = construct.Training(
        first_half=True,
        actual=0,
        proposed=None,
        sources=(source, ()),
        targets=(first, construct.Target((), ())),
    )
    return item, displayed


def repeated() -> construct.Witnesses:
    """Treat the same observation on two pages as independently witnessed."""
    page, _ = prepared()
    corpus = construct.Observed()
    for _ in range(2):
        corpus.add(page, "move")
    return construct.Witnesses.create(corpus, 2)


class Questions(unittest.TestCase):
    """Test exchangeability of visible evidence and non-equivalence of targets."""

    def test_bounds(self) -> None:
        """Only a unique offered spelling and an eligible first use can become x."""
        self.assertEqual(number.positions(SITE.source, SITE.simple), [SITE.site])
        self.assertEqual(number.positions((*SITE.source, "1984"), SITE.simple), [])
        self.assertEqual(number.positions(SITE.source, ("a",) * 36 + SITE.simple), [])
        self.assertFalse(number.number("١٢٣٤"))
        self.assertFalse(number.number("a123"))
        self.assertTrue(number.number("0000"))
        self.assertEqual(number.frame(("0000",), 0), ("", "0000", ""))

    def test_knowledge(self) -> None:
        """A joint witness differs from two separate one-sided observations."""
        proof = number.Witnesses.build(["a 1000 b", "a 2000 c", "c 2000 b", "a 3000 b"])
        self.assertEqual(proof.strength(("a", "1000", "b"), "2000"), "separate")
        self.assertEqual(proof.strength(("a", "1000", "b"), "3000"), "both")

    def test_levels(self) -> None:
        """Check that the balanced selection preserves the four margins."""
        items = []
        for i, (earlier, smaller) in enumerate(
            ((True, True), (True, False), (False, True), (False, False))
        ):
            pair = ("1000", "2000") if earlier == smaller else ("2000", "1000")
            index = int(not earlier)
            items.append(
                number.Exchange(
                    Key("dev", "same", i),
                    pair,
                    (pair[index],),
                    number.Site(0, index, 1 - index),
                    "both",
                )
            )
        self.assertEqual(len(set(map(number.cell, number.balanced(items)))), 4)
        self.assertEqual(number.balanced(items, exclude=frozenset({items[0].who})), [])

    def test_hidden_prefix(self) -> None:
        """Changing a hidden value changes no visible request for position evidence."""
        q = SITE
        source = q.change("exchange")
        self.assertEqual(sorted(source), sorted(q.source))
        self.assertEqual(q.change("withhold").count("□"), 2)
        self.assertFalse("2000" in q.show("1984"))
        shown = construct.Question.ask(0, q.source, q.simple[:1])
        self.assertEqual(shown, construct.Question.ask(0, source, q.simple[:1]))
        self.assertEqual(shown.before, ((-4, "era"),))
        self.assertEqual([p for p, _ in shown.options], [4, 6])
        self.assertNotIn("1984", str(shown))
        self.assertNotIn("2000", str(shown))
        self.assertEqual(len(q.trial().distinct()), 6)
        self.assertTrue(carry.unseen_run(q, 3))

    def test_live(self) -> None:
        """Accept the exact phrase twice and distinguish merely hitting the position."""
        a, b, c = (
            Reply.reference(words(x))
            for x in ("gold ash , 1984", "gold ash , 2000", "gold ash , □")
        )
        result = carry.Outcome(SITE, 3, "paired", (a, b, c))
        self.assertTrue(result.follows())
        wrong = result._replace(
            attempts=(a, Reply.reference(words("ash ash , 2000")), c)
        )
        self.assertFalse(wrong.follows())
        self.assertTrue(wrong.flags()[5])
        self.assertEqual(len(carry.prepare([SITE])), 6)
        self.assertEqual(len(result.flags()), len(carry.COUNTS.split()))


class Alignment(unittest.TestCase):
    """Keep signs and counts separate, including a gap-only witness."""

    def test_counts(self) -> None:
        """One page with two identical roles counts once."""
        row = ((-1, "one"),)
        page = roles.Article(SITE.who, (row, row), (row, row), 0, (1, 2, 1, 2))
        data = roles.Inventory()
        data.add(page, 0)
        self.assertEqual(data.signed[((-1, "one"), (-1, "one"))], 1)
        self.assertEqual(data.count(row, row).total, 0)
        data.add(page._replace(who=Key("dev", "same", 1)), 0)
        self.assertEqual(data.count(row, row).total, 2)
        self.assertEqual(
            roles.context(words("a 4 2a x t"), 3, prefix=True), ((-3, "a"),)
        )
        self.assertEqual(decisions.literal(row, ((1, "one"),))["mirror"], 1)
        self.assertEqual(decisions.literal(row, ((1, "one"),))["unordered"], 0)

    def test_order(self) -> None:
        """Requiring all four preferences can force an abstention despite a sum."""
        x = (5, 4, 0, 1)
        self.assertEqual(placement.decide("sum", x), 0)
        self.assertIsNone(placement.decide("strict", x))
        self.assertEqual(placement.decide("strict", (2, 7, 6, 0)), 1)
        self.assertEqual(placement.mean_balance([1] * 90, [-1] * 2), "0.500000")
        self.assertEqual(placement.mean_balance([1], []), "-")
        self.assertAlmostEqual(placement.variance([-1, 1]), 1.0)
        self.assertEqual(placement.stats([1, 0, -1]), (1, 1, 1, "0.500000"))

    def test_controls(self) -> None:
        """Retain the original gaps and count support from empty windows."""
        first = ((-2, "dog"), (-1, "ash"))
        other = ((-1, "."),)
        ordinary = ((1, "dog"),)
        extra = ((2, "tea"),)
        item = roles.Article(
            SITE.who, (first, other), (ordinary, extra), 0, (1, 2, 1, 2)
        )
        masked = unshared.project(item)
        self.assertEqual(masked.prompts, (((-1, "ash"),), ()))
        self.assertEqual(masked.sources, ((), extra))
        self.assertEqual(masked.removed, 2)
        result = gaps.Pattern("counts")
        result.add(masked, 0)
        result.add(masked, 0)
        result.add(masked, 1)
        self.assertEqual(result.compare((), extra, "relative"), Fraction(1, 3))
        self.assertEqual(
            gaps.integers(result.matrix(masked, "relative")), (1, -1, -1, 1)
        )

    def test_partner(self) -> None:
        """Remove shared spellings even if the alignment is deliberately wrong."""
        x = roles.Article(SITE.who, (((-1, "dog"),), ()), ((), ()), 0, (0, 1, 0, 1))
        y = x._replace(
            who=Key("dev", "same", 8), prompts=((), ()), sources=(((1, "dog"),), ())
        )
        self.assertEqual(unshared.project(x).nonempty, 1)
        self.assertEqual(gaps.pair(x, y).left.nonempty, 0)
        self.assertEqual(gaps.pair(x, y).right.nonempty, 0)
        with self.assertRaises(ValueError):
            gaps.pair(x, y._replace(crossed=1))


class FourPositions(unittest.TestCase):
    """Test a movement that wins, a repeated observation and a true tie."""

    def test_motion(self) -> None:
        """Reuse the positions rather than a memorized three-word answer."""
        page, q = prepared()
        self.assertEqual(
            construct.plan(page.targets[0].words, page.sources[0], "move"),
            (-2, -3, ","),
        )
        outcome = repeated().supply(q, "move")
        chosen = outcome["move"]
        self.assertEqual(chosen.proposal, construct.Proposal(4, ("gold", "ash", ",")))
        self.assertTrue(chosen.moved)
        first = construction.Decision("ok", 4, moved=True, text=("gold", "ash", ","))
        self.assertTrue(first.success(SITE))
        check = competition.offers(q, repeated())
        self.assertEqual(check.original.result(), chosen.result())
        self.assertEqual(check.moving.result(), chosen.result())
        self.assertEqual(
            competition.assess(SITE, "move", check, chosen.result())[1:7],
            (0, 0, 0, 1, 1, 1),
        )

    def test_licensed(self) -> None:
        """A moved word in an unwitnessed place needs an observation."""
        _, q = prepared()
        changed = construct.Question.ask(
            0, words("era ash salt north 1984 amid 2000 ."), ("era",)
        )
        self.assertNotEqual(changed, q)
        results = repeated().supply(changed, "move")
        self.assertEqual(results["move"].result()[0], "pass")
        self.assertEqual(results["unlicensed"].result()[-1], "salt ash ,")
        self.assertFalse(
            construct.Target.observe(fold(words("can 2000 pass 1999")), 3).words
        )

    def test_article_support(self) -> None:
        """Two origins on the very same article remain one witnessing page."""
        page, example = prepared()
        twice = page._replace(
            sources=(page.sources[0], page.sources[0]),
            targets=(page.targets[0], page.targets[0]),
        )
        observed = construct.Observed()
        observed.add(twice, "move")
        data = construct.Witnesses.create(observed, 2)
        self.assertEqual(data.supply(example, "move")["move"].result()[0], "pass")

    def test_invented(self) -> None:
        """Combine July and seven despite every observed July accompanying nine."""
        records = complete.invented()
        learned = complete.learned(records, "move")
        source = complete.tokens("Hall 1050 opened on 7 July 1921.")
        q = construct.Question.ask(0, source, complete.tokens("Hall 1050 opened on"))
        chosen = competition.offers(q, learned).original
        self.assertEqual(chosen.result(), ("ok", 6, 9, 1, "july 7 ,"))
        self.assertEqual(complete.traces(learned, q, chosen), [(-1, -2, ",")])
        self.assertTrue(
            competition.offers(q, complete.learned(records, "fixed")).original.tied
        )

    def test_exact_tie(self) -> None:
        """Different derivations may lead to one output, or to two different outputs."""
        question = construct.Choice()
        a = construct.Proposal(3, ("a", "b", "c"))
        b = construct.Proposal(4, a.words)
        question.offer(7, a, moved=True)
        question.offer(7, a, moved=False)
        self.assertEqual(question.result(), ("ok", 3, 7, 0, "a b c"))
        question.offer(7, b, moved=False)
        self.assertEqual(question.result(), ("tie", -1, 7, 0, ""))
        question.offer(8, a, moved=True)
        self.assertEqual(question.result(), ("ok", 3, 8, 1, "a b c"))


if __name__ == "__main__":
    unittest.main()
