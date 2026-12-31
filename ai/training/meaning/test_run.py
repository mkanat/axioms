"""Check signed alignments, joint observations, controls and probe balance."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import unittest
from collections import Counter
from fractions import Fraction
from itertools import combinations, product

from .open_transfer import Result, nearest
from .run import Control, Corpus, decisions, equal_overlap, overlap, probes, scores
from .transfer import Tally, frames, ranked, recombine


class MeaningTests(unittest.TestCase):
    """Exercise every measurement on explicit short sentences."""

    def test_origin(self) -> None:
        """Repeated Masses give distinct observations with opposite signs."""
        corpus = Corpus(["A x a .", "y x ."], {"x", "a"})
        x, a = corpus.rows(["x", "a"], Control())
        self.assertEqual(
            x.full.keys(), {("a", -1), ("a", 1), (".", -2), ("y", 1), (".", -1)}
        )
        self.assertEqual(x.origins["a"], 1)
        self.assertEqual(x.neighbors["a"], 1)
        self.assertEqual(scores(x, a)["Direct"], 2)
        self.assertEqual(scores(x, a), scores(a, x))
        self.assertEqual(corpus.rows(["x", "a"], Control(apart=True))[0].count, 1)

    def test_joint(self) -> None:
        """The same left and right sets can share no actual frames."""
        corpus = Corpus(["a x b", "c x d", "a y d", "c y b"], {"x", "y"})
        x, y = corpus.rows(["x", "y"], Control())
        self.assertEqual(x.narrow, x.adjacent.keys())
        self.assertEqual(scores(x, y)["Product"], 1)
        self.assertEqual(scores(x, y)["Frame"], 0)

    def test_product(self) -> None:
        """Check implied pairs by explicitly enumerating them."""
        corpus = Corpus(["x b", "a x c", "a y b", "d y b"], {"x", "y"})
        x, y = corpus.rows(["x", "y"], Control())
        expected = overlap(set(product("a", "bc")), set(product("ad", "b")))
        self.assertEqual(scores(x, y)["Product"], expected)

    def test_controls(self) -> None:
        """Re-pairing neighbors retains single origins and sample sizes."""
        obs = ["a x b", "c x d", "d x b", "a y b"]
        corpus = Corpus(obs, {"x", "y"})
        base = corpus.rows(["x", "y"], Control())[0]
        matched = corpus.rows(["x", "y"], Control(rematch=7))[0]
        sampled = corpus.rows(["x", "y"], Control(equal=3))
        self.assertEqual(base.full, matched.full)
        self.assertEqual([r.count for r in sampled], [1, 1])

    def test_common_frames(self) -> None:
        """Exclude all and only occurrences shared across the entire quartet."""
        words: list[str] = list("xyzw")
        obs = [f"a {w} b" for w in words] + ["a x b", "c x d", "c y d", "a z", "w b"]
        corpus = Corpus(obs, set(words))
        self.assertEqual(corpus.common_frames(words), {("a", "b")})
        x, y, z, w = corpus.rows(words, Control(shared=True))
        self.assertEqual([x.count, y.count, z.count, w.count], [1] * 4)
        self.assertEqual(x.frames, Counter({("c", "d"): 1}))
        self.assertEqual(z.adjacent, Counter({("a", 1): 1}))
        self.assertEqual(corpus.rows([*words, "missing"], Control(shared=True)), [])

    def test_subsets(self) -> None:
        """Check exact column counts against every pair of equal-size subsets."""
        a = ["ay", "b", "", "az"]
        b = ["az", "y", "yz"]
        for k in range(4):
            shared = 0
            union = 0
            for x, y in product(combinations(a, k), combinations(b, k)):
                left, right = set("".join(x)), set("".join(y))
                shared += len(left & right)
                union += len(left | right)
            score = equal_overlap(
                Counter(list("".join(a))), len(a), Counter(list("".join(b))), len(b), k
            )
            self.assertEqual(score, Fraction(shared, union or 1))

    def test_balance(self) -> None:
        """Check the probe inventory, both dyads, and missing-word handling."""
        tasks = probes()
        self.assertEqual(
            Counter(g for g, _ in tasks),
            dict.fromkeys(["kind", "near", "linked", "opposite"], 32),
        )
        for _, words in tasks:
            self.assertEqual(len(set(words)), 4)
        words: list[str] = list("xyzw")
        for n in range(1, 5):
            data = Corpus(["a x b", "a y b", "c z d", "c w d"][:n], set(words))
            results = [
                (hard, outcome)
                for name, hard, outcome in decisions(data.rows(words, Control()))
                if name == "Frame"
            ]
            self.assertEqual(
                Counter(results), {(True, int(n == 4)): 4, (False, int(n == 4)): 4}
            )

    def test_replication(self) -> None:
        """Check no replication line could repeat an original three-word query."""
        original = probes()
        new = probes("replication.txt")
        self.assertEqual(
            Counter(g for g, _ in new),
            dict.fromkeys(["kind", "near", "linked", "opposite"], 16),
        )
        self.assertEqual(len({w for _, words in new for w in words}), 256)
        self.assertLessEqual(
            max(len(set(a) & set(b)) for _, a in original for _, b in new), 2
        )

    def test_transfer(self) -> None:
        """Only new signed positions qualify for the stricter frame test."""
        corpus = Corpus(
            ["a t b", "p t q", "a x q", "p x z", "r x b", "a x b"], {"t", "x"}
        )
        target, source = corpus.rows(["t", "x"], Control())
        self.assertEqual(frames(source, target), {("p", "z"), ("r", "b")})
        self.assertEqual(frames(target, target), set())

    def test_proposals(self) -> None:
        """One comparison budget applies to all sources, including ties and abstention."""
        test = Tally()
        offered = [{"a", "b", "c"}, {"a", "d"}, {"e", "f", "g", "h"}]
        test.add({"Any": [0, 1, 2], "First": [0]}, offered, {"a", "f", "q"})
        self.assertEqual(
            (test.active, test.budget, test.novel, test.reachable), (1, 2, 3, 2)
        )
        self.assertEqual(test.hits["Any"], Fraction(13, 18))
        self.assertEqual(test.hits["First"], Fraction(2, 3))
        test.add({"Any": [0, 1, 2]}, [set(), *offered[1:]], {"a"})
        self.assertEqual(
            (test.active, test.budget, test.novel, test.reachable), (1, 2, 4, 3)
        )
        self.assertEqual(test.hits["Any"], Fraction(13, 18))

    def test_one_proposal(self) -> None:
        """When requested, prefer both known positions before source counts."""
        target = Corpus(["a x b", "c x d"], {"x"}).rows(["x"], Control())[0]
        candidates = Counter(
            {("a", "d"): 1, ("c", "b"): 1, ("a", "z"): 2, ("y", "w"): 3}
        )
        best = ranked(candidates, target)
        self.assertEqual(best["Count"], {("y", "w")})
        self.assertEqual(best["Sides then count"], {("a", "d"), ("c", "b")})
        self.assertEqual(best["Any"], candidates.keys())
        self.assertEqual(recombine(target), {("a", "d"), ("c", "b")})
        self.assertEqual(
            recombine(target, {("a", "d"), ("a", "z"), ("a", "b")}), {("a", "d")}
        )
        self.assertEqual(recombine(target, set()), set())

    def test_all_pairs(self) -> None:
        """Check the inverted index against direct comparisons and cutoff ties."""
        rows: list[Counter[str]] = [
            Counter(list(s)) for s in ["ab", "ac", "ad", "ae", "af", "abb", "bb", ""]
        ]
        counts = [2, 3, 4, 5, 6, 3, 4, 2]
        regular, balanced = nearest(rows, counts, 2)
        for i, row in enumerate(rows):
            direct: dict[int, Fraction] = {}
            equal: dict[int, Fraction] = {}
            for j, other in enumerate(rows):
                if i != j and row.keys() & other.keys():
                    direct[j] = overlap(row.keys(), other.keys())
                    equal[j] = equal_overlap(row, counts[i], other, counts[j], 2)
            for computed, expected in [(regular[i], direct), (balanced[i], equal)]:
                cut = min(
                    sorted(expected.values(), reverse=True)[:3], default=Fraction()
                )
                self.assertEqual(
                    set(computed), {j for j, v in expected.items() if v >= cut}
                )

    def test_prediction_credit(self) -> None:
        """Score tied words and punctuation against exact unseen frames."""
        report = Result()
        prior = {("a", "b")}
        test = {("a", "d")}
        report.add({("a", "d"), ("the", ",")}, prior, prior, test)
        report.add(set(), prior, prior, test)
        self.assertEqual(report.available, 1)
        self.assertEqual(report.improved, 1)
        self.assertEqual(report.dev, 1)
        self.assertEqual(report.test, Fraction(1, 2))
        self.assertEqual(report.alphabetic, Fraction(3, 2))
        self.assertEqual(report.lexical_hits, Fraction(1, 2))
