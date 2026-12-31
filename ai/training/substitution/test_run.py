"""Check the distinction between signed and simultaneous evidence."""

# ruff: file-ignore[pytest-unittest-assertion]  # Use standard library tests.

from __future__ import annotations

import io
import unittest
from collections import Counter
from contextlib import redirect_stdout
from unittest.mock import patch

from ai.training.substitution import edges, expand, families, matching, run
from ai.training.substitution.audit import inspect_training


class Rewrites(unittest.TestCase):
    """Exercise signed positions, ties, paragraph breaks and repeated symbols."""

    def test_evidence(self) -> None:
        """Matching both independent positions does not imply joint occupancy."""
        rows = [
            ["a", "alpha", "b"],
            ["a", "gamma", "b"],
            ["a", "omega", "b"],
            ["b", "bravo", "a"],
            ["a", "never", "c"],
            ["c", "never", "b"],
        ] * 200
        q = run.Request(("a", "alpha", "b"), 1)
        with patch.object(run, "paragraphs", return_value=rows):
            index = run.observe([q])
        self.assertEqual(set(index.slots[q.slot()]), {"alpha", "gamma", "omega"})
        original = index.positions["alpha"]
        self.assertTrue(original.signed.isdisjoint(index.positions["bravo"].signed))
        self.assertTrue(original.signed.issubset(index.positions["never"].signed))
        self.assertTrue(original.joint.isdisjoint(index.positions["never"].joint))
        rewrite = run.propose(index, q)
        if rewrite is None:
            self.fail("Expected two alternatives")
        self.assertTrue(all(rewrite.tied))
        self.assertFalse(rewrite.nominated())

    def test_extended(self) -> None:
        """Verify a further origin even when the entire rewrite is new."""
        q = run.Request(("new", "a", "alpha", "b", "ending"), 2)
        case = run.Rewrite(q, "gamma", "gamma", "delta", 0.1, (False, False, False))
        rows = [["new", "a", "gamma", "b", "else"], ["a", "delta", "b", "else"]]
        with redirect_stdout(io.StringIO()) as report:
            _, supported = inspect_training(
                [case], Counter(alpha=4, gamma=5, delta=2), iter(rows)
            )
        self.assertEqual(supported, {(case, "gamma")})
        self.assertIn("0 distinct", report.getvalue())

    def test_rates(self) -> None:
        """Two nearby matches still count only once for the rarer occurrence."""
        q = run.Request(("a", "alpha", "b"), 1)
        case = run.Rewrite(q, "gamma", "gamma", "gamma", 0.5, (False,) * 3)
        rows = [
            ["gamma", ".", "alpha", ".", "gamma"],
            ["alpha", "."],
            ["gamma"],
            ["alpha"],
            ["a", "gamma", "b"],
        ]
        with redirect_stdout(io.StringIO()) as report:
            rate, supported = inspect_training(
                [case], Counter(alpha=3, gamma=4), iter(rows)
            )
        self.assertEqual(rate[case], 1 / 3)
        self.assertFalse(supported)
        self.assertIn("1 distinct", report.getvalue())


class Collections(unittest.TestCase):
    """Check that the neighbors refer to the two outside edges."""

    def test_dictionary(self) -> None:
        """A rare token may occur before a frequent token in the ID ordering."""
        rows = [["alpha", "tiny", "beta", "gamma"]] + [["beta", "gamma"]] * 199
        counts = Counter(w for row in rows for w in row)
        with patch.object(expand, "paragraphs", return_value=rows):
            vocabulary = expand.collections(counts)
        self.assertEqual(vocabulary, {("beta", "gamma"): "beta gamma"})

    def test_reverse(self) -> None:
        """A new rival can break reverse uniqueness without changing the slot."""
        slots = [["a", "alpha", "b"], ["c", "alpha", "d"], ["e", "rival", "f"]]
        pairs = {("two", "words"): "two words", ("left", "over"): "left over"}
        index = expand.Evidence(
            {w: i for i, w in enumerate("abcdef", 1)},
            {w: set() for w in ("alpha", "rival", *pairs.values())},
            {"alpha": set(), "rival": set()},
        )
        index.record(iter(slots), index.other, pairs)
        rows = [
            *slots,
            ["a", "two", "words", "b"],
            ["c", "two", "words", "d"],
            ["a", "left", "over", "b"],
            ["c", "left", "over", "d"],
            ["e", "left", "over", "f"],
        ]
        index.record(iter(rows), index.wiki, pairs)
        (result,) = expand.propose(index)
        self.assertEqual(result.phrase, "two words")
        self.assertTrue(result.reciprocal(index))
        index.wiki["rival"] = index.wiki["alpha"].copy()
        self.assertFalse(result.reciprocal(index))

    def test_unseen(self) -> None:
        """Any one of the three literal witnesses blocks a transfer case."""
        row = ["a", "alpha", "b", *(["."] * 16)]
        names = ("alpha", "two words", "left over")
        index = expand.Evidence(
            {"a": 1, "b": 2}, {w: set() for w in names}, {w: set() for w in names}
        )
        pair = expand.Pair(
            "alpha", "two words", "left over", 3, tied=False, lead=0.2, score=0.5
        )
        for evidence in (index.wiki, index.other):
            for key in names:
                evidence[key].add(index.frame("a", "b"))
                with patch.object(expand, "other_rows", return_value=[row]):
                    self.assertFalse(expand.fresh(index, [pair], "test"))
                evidence[key].clear()
        with patch.object(expand, "other_rows", return_value=[row]):
            self.assertEqual(len(expand.fresh(index, [pair], "test")["alpha"]), 1)

    def test_familiar(self) -> None:
        """Two edges can be attested separately without a joint position."""
        positions = {("a", "b"), ("c", "d")}
        self.assertEqual(edges.familiar(("a", "d"), positions), 2)
        self.assertEqual(edges.familiar(("a", "c"), positions), 1)
        self.assertEqual(edges.familiar(("d", "a"), positions), 0)

    def test_hidden_form(self) -> None:
        """Changing the proposed answer cannot supply its own corroboration."""
        mapping: families.Mapping = {
            "alpha": ("one", "x"),
            "alphas": ("two", "x"),
            "alphaz": ("three", "x"),
            "alphab": ("four", "x"),
            "bravo": ("one", "y"),
            "bravoz": ("three", "y"),
            "bravob": ("four", "y"),
        }
        for incumbent in (("unknown", "other"), ("two", "y")):
            mapping["bravos"] = incumbent
            self.assertEqual(families.proposals(mapping)[("bravos", "two y")], 3)
        mapping["bravos"] = "unknown", "other"
        original = families.proposals(mapping)
        self.assertEqual(sum(k >= 3 for k in original.values()), 1)
        with redirect_stdout(io.StringIO()) as report:
            families.feedback(mapping, original, {("bravos", "two y")})
        self.assertIn("8 with three or more forms", report.getvalue())
        self.assertEqual(mapping["bravos"], ("unknown", "other"))

    def test_matched(self) -> None:
        """An available one-way rewrite must match corpus, lead and support."""
        index = expand.Evidence({}, {"alpha": {1}, "two words": {1}}, {})
        options = [
            ("alpha", 5, 0.1),
            ("old", 5, 0.1),
            ("another", 5, 0.1),
            ("less", 4, 0.1),
            ("outside", 5, 0.079),
            ("match", 5, 0.08),
        ]
        pairs = [
            expand.Pair(w, "two words", "left over", n, tied=False, lead=d, score=1.0)
            for w, n, d in options
        ]
        examples = {p.word: [run.Request(("a", p.word, "b"), 1)] for p in pairs}
        brown = {q[0].words for w, q in examples.items() if w != "another"}
        initial = {"one-way": [(pairs[1], examples["old"][0])]}
        panel = matching.match(index, pairs, examples, initial, brown)
        self.assertEqual(panel["reciprocal"], [(pairs[0], examples["alpha"][0])])
        self.assertEqual(panel["one-way"], [(pairs[-1], examples["match"][0])])

    def test_uncapped(self) -> None:
        """Count every occurrence but measure only complete two-origin positions."""
        rows = [["a", "x", "b"], ["a", "u", "v", "b"], ["u", "v"]]
        frames, counts = families.observe(iter(rows), {"x"}, {"u v"})
        self.assertEqual(counts["u v"], 2)
        self.assertEqual(frames["u v"], frames["x"])

    def test_alternatives(self) -> None:
        """Repeated observations with a single pair of origins cannot qualify."""
        rows = [
            ["a", "u", "v", "b"],
            ["c", "u", "v", "b"],
            ["a", "u", "x", "b"],
            ["c", "u", "x", "b"],
            ["c", "u", "z", "b"],
            ["a", "u", "z", "d"],
        ] * 3
        choices = families.alternatives(iter(rows), "x", {("a", "b"), ("c", "b")})
        self.assertEqual(choices, {"u v"})
