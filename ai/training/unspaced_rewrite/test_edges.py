"""Check the nested letter counts and exact scoring of simultaneous divisions."""
# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library tests.

from __future__ import annotations

import unittest
from collections import Counter
from fractions import Fraction
from itertools import pairwise

from ai.training.corpus.prepare import number
from ai.training.unspaced_rewrite.cuts import edges, revised
from ai.training.unspaced_rewrite.edge_explain import first, origin
from ai.training.unspaced_rewrite.edge_next import credit, divide, new_opening, predict
from ai.training.unspaced_rewrite.edge_ranks import ranks, select
from ai.training.unspaced_rewrite.edge_right import choose, closest
from ai.training.unspaced_rewrite.edge_scores import Comparison, Effect, Result
from ai.training.unspaced_rewrite.edge_span import followers
from ai.training.unspaced_rewrite.edges import Evidence, filter_cuts, split
from ai.training.wordspaces import run


class ComparisonTest(unittest.TestCase):
    """Exercise both orientations and the decisions they can reverse."""

    def test_nested(self) -> None:
        """Keep proper fragments only. Omit both copies of the current unit."""
        observed = Counter({"a": 5, "b": 7, "ab": 2, "abb": 4, "ba": 9})
        evidence = Evidence.observe(observed)
        self.assertEqual(evidence.compare("ab", 1), (12, 8, 18))
        with self.assertRaises(ValueError):
            evidence.compare("ab", 0)
        with self.assertRaises(ValueError):
            evidence.compare("abb", 1)
        repeated = Evidence.observe(Counter({"aa": 100, "a": 6}))
        self.assertEqual(repeated.compare("aa", 1), (12, 0, 0))

    def test_separate(self) -> None:
        """Allow the same number of frequent proposals even when the words differ."""
        observed = Counter(
            {"a": 5, "b": 7, "ab": 1, "abb": 20, "cd": 1, "c": 4, "d": 4}
        )
        keep = filter_cuts(Evidence.observe(observed), {"ab": 1, "cd": 1})
        self.assertEqual(keep["same"], {"cd": 1})
        self.assertEqual(keep["frequent"], {"ab": 1})
        self.assertEqual(keep["opposite"], keep["all"])
        self.assertEqual(keep["pooled"], keep["all"])

    def test_panels(self) -> None:
        """Exclude earlier evaluation components before making new assignments."""
        groups = [str(i) for i in range(100)]
        self.assertEqual({split(g) for g in groups}, {"", "train", "test", "dev"})
        for group in groups:
            self.assertEqual(
                split(group) == "", number(f"paired-cuts-{group}") % 10 < 2
            )


class ScoringTest(unittest.TestCase):
    """Compare the local changes with reconstructing rows and scoring them anew."""

    def test_intervals(self) -> None:
        """Include a true internal cut with one external boundary incorrect."""
        rules = {
            "initial": {},
            "again.all": {"abc": 1, "thing": 2, "goat": 2},
            "adjacent.all": {"abc": 2, "thing": 2},
            "unrelated": {"abc": 1},
        }
        scores = Comparison(rules)
        rows = [
            ("abc thing goat", "a bc thing go at"),
            ("abc d", "a bcd"),
            ("abc abc", "ab c ab c"),
            ("", ""),
        ]
        for row, target in rows:
            scores.assess(tuple(row.split()), tuple(target.split()))
        self.assertEqual(scores.groups[("again.all", "different.right")], 2)
        self.assertEqual(scores.groups[("adjacent.all", "different.right")], 2)
        for method, choices in rules.items():
            for protect in (False, True):
                hits = count = exact = total = 0
                for original, reference in rows:
                    old = tuple(original.split())
                    answer = tuple(reference.split())
                    cuts = {
                        w: i
                        for w, i in choices.items()
                        if not protect or not w.endswith("ing")
                    }
                    new = tuple(revised(old, cuts))
                    total += len(answer)
                    count += len(new)
                    exact += new == answer
                    hits += len(
                        set(pairwise(edges(new))) & set(pairwise(edges(answer)))
                    )
                result = scores.results[method]
                self.assertEqual(
                    result.f1(protect=protect), 200 * hits / (count + total)
                )
                if not protect:
                    self.assertEqual(result.exact, exact)

    def test_bad_inputs(self) -> None:
        """Reject cuts at the edge and a misaligned reference."""
        with self.assertRaises(ValueError):
            Comparison({"one": {"ab": 2}})
        with self.assertRaises(ValueError):
            Comparison({"start": {}}).assess(("a",), ("b",))

    def test_group(self) -> None:
        """A book contains only its own rows even when the decisions are shared."""
        scores = Comparison({"one": {"xy": 1}})
        first = {"one": Result()}
        second = {"one": Result()}
        scores.assess(("xy",), ("x", "y"), first)
        scores.assess(("xy",), ("xy",), second)
        self.assertEqual(first["one"].f1(), 100)
        self.assertEqual(second["one"].f1(), 0)
        self.assertEqual(scores.results["one"].f1(), 400 / 7)

    def test_ties(self) -> None:
        """Uniformly sample the final tied set, including negative changes."""
        values = {Fraction(1): Effect(2, 1, 1), Fraction(2): Effect(-2, 3, 1)}
        self.assertEqual(select(values, 0), (0, 0))
        self.assertEqual(select(values, 2), (Fraction(4, 3), Fraction(4, 3)))
        self.assertEqual(select(values, 4), (0, 2))
        with self.assertRaises(ValueError):
            select(values, 5)

    def test_orientations(self) -> None:
        """Only the left part is frequent at the corresponding edge."""
        observed = Counter({"a": 4, "b": 2, "ab": 1, "ay": 60, "bz": 7})
        order = ranks(Evidence.observe(observed), "ab", 1)
        self.assertEqual(order["same"], 10)
        self.assertEqual(order["opposite"], Fraction(7, 6))
        self.assertEqual(order["left"], 15)
        self.assertEqual(order["right"], 0)
        self.assertEqual(order["right.start"], Fraction(7, 2))

    def test_budget(self) -> None:
        """Round to a whole group of tied ratio values, never split one."""
        counts = Counter({Fraction(2): 4, Fraction(7): 5})
        self.assertEqual(closest(counts, 2), -1)
        self.assertEqual(closest(counts, 6), 2)
        self.assertEqual(closest(counts, 7), 7)
        with self.assertRaises(ValueError):
            closest(counts, 10)
        evidence = Evidence.observe(
            Counter({"x": 6, "b": 7, "c": 7, "xb": 2, "xc": 1, "ac": 22})
        )
        cuts, limit = choose(evidence, {"xb": 1, "xc": 1}, 2)
        self.assertEqual(cuts, {"xb": 1})
        self.assertEqual(limit, 0)


class FollowingWordTest(unittest.TestCase):
    """Check the new use of the original wordspaces continuation rules."""

    def test_collections(self) -> None:
        """A wider origin can separate following units tied at a shorter origin."""
        rows = [
            (b"we", b"go", b"to", b"the", b"park"),
            (b"i", b"go", b"to", b"the", b"shop"),
            (b"go", b"to", b"the"),
            (b"station",),
        ]
        short = (b"go", b"to", b"the")
        long = (b"we", *short)
        absent = (b"they", *short)
        found = followers(rows, {short, long, absent})
        self.assertEqual(found[short], {b"park": 1, b"shop": 1})
        self.assertEqual(found[long], {b"park": 1})
        self.assertEqual(found[absent], {})
        with self.assertRaises(ValueError):
            followers(rows, {short[-2:]})

    def test_ends(self) -> None:
        """Only the final two inferred units determine the continuation."""
        ref = (b"a", b"b", b"c", b"d")
        cases = {
            (b"ab", b"c", b"d"): "unchanged",
            (b"a", b"bc", b"d"): "penultimate",
            (b"a", b"b", b"cd"): "final.exact",
            (b"ab", b"cd"): "final.exact",
        }
        for prev, expected in cases.items():
            self.assertEqual(origin(prev, ref, ref), expected)
        self.assertEqual(origin((b"abc",), (b"ab", b"c"), ref[:3]), "final.other")

    def test_changed_answer(self) -> None:
        """Two initial units may supply the same first piece after a split."""
        options = [b"ab", b"ac", b"d"]
        policy = {"ab": 1, "ac": 1}
        self.assertEqual(first(options, b"a", policy), 2 / 3)
        self.assertEqual(first(options, b"ab", policy), 0)
        self.assertEqual(first(options, b"d", policy), 1 / 3)

    def test_new(self) -> None:
        """A prefix with a longer witness is repeated even without a full match."""
        train = [b"a", b"abc", b"abroad", b"bat"]
        self.assertFalse(new_opening(train, b"ab"))
        self.assertFalse(new_opening(train, b"abc"))
        self.assertTrue(new_opening(train, b"road"))
        self.assertTrue(new_opening(train, b"abba"))

    def test_single_pass(self) -> None:
        """Avoid recursively splitting a part created during the same pass."""
        rows = [(b"abc", b"ab"), ()]
        changed = list(divide(rows, {"abc": 2, "ab": 1}))
        self.assertEqual(changed, [(b"ab", b"c", b"a", b"b"), ()])
        self.assertEqual(list(divide(rows, {})), rows)

    def test_prompts(self) -> None:
        """Compare five decisions including unseen origins and a tie."""
        rows = [(b"a", b"b", b"c"), (b"a", b"b", b"d"), (b"a", b"z")]
        prompts: list[run.Row] = [(b"a", b"b"), (b"e", b"b"), (b"unseen",)]
        answers = [b"d", b"c", b"a"]
        decisions = list(predict(rows, prompts))
        self.assertEqual(decisions[0][-1], {b"c", b"d"})
        self.assertEqual(decisions[1][-1], {b"c", b"d"})
        self.assertEqual(decisions[2][-1], {b"a"})
        points = []
        for prediction, answer in zip(decisions, answers, strict=True):
            line = b"\t".join(b" ".join(sorted(field)) for field in prediction)
            points.append(credit(line, answer))
        self.assertEqual(
            [sum(column) for column in zip(*points, strict=True)],
            run.continue_rows(rows, prompts, answers),
        )
        with self.assertRaises(ValueError):
            credit(b"a\t\tb\tc\td", b"d")
