"""Check span queries by direct calculation and the independence of the second test."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]

from __future__ import annotations

import json
import unittest
from itertools import combinations, product
from math import comb
from pathlib import Path

from ai.inference.experiments.behavior.failed.sequences.endings import (
    ALL,
    LOCAL,
    SINGLES,
    verify,
)
from ai.inference.experiments.behavior.failed.sequences.estimate import (
    estimates,
    evaluate,
)
from ai.inference.experiments.behavior.failed.sequences.explain import explain, locate
from ai.inference.experiments.behavior.failed.sequences.gain import Question, Scores
from ai.inference.experiments.behavior.failed.sequences.order import (
    Order,
    Span,
    Step,
    discover,
    triples,
)
from ai.inference.experiments.behavior.failed.sequences.texts import EXAMPLES, FOX
from ai.inference.experiments.behavior.failed.sequences.trial import (
    check,
    exact,
    interaction,
    mask,
    predict,
    sign,
    trial,
)


def letter(i: int) -> Span:
    """Make a single word into a span."""
    return Span(i, i + 1)


class TestOrder(unittest.TestCase):
    """Check every weak order on up to five cuts."""

    def test_all_orders(self) -> None:
        """Compare all inferred answers and replay just the adjacent links."""
        for n, count in ((2, 3), (3, 13), (4, 75), (5, 541)):
            seen = 0
            for ranks in product(range(n), repeat=n):
                if len(set(ranks)) != max(ranks) + 1:
                    continue
                seen += 1

                def ask(s: Span, values: tuple[int, ...] = ranks) -> int:
                    return sign(values[s.stop] - values[s.start])

                order, asked = discover(Span(0, n - 1), ask)
                self.assertLessEqual(asked, comb(n, 2))
                self.assertGreaterEqual(asked, n - 1)
                retained = list(order.premises())
                self.assertEqual(len(retained), n - 1)
                for i, j in combinations(range(n), 2):
                    x = Span(i, j)
                    proof = order.proof(x)
                    self.assertTrue(proof)
                    self.assertEqual(order.answer(x), ask(x))
                    for step in proof:
                        self.assertIn(step, retained)
                        self.assertEqual(step.answer, ask(step.span))
                    # Walk the chain from i. Every strict step in the direction
                    # of the walk has the same sign as the final answer.
                    if i not in proof[0].span:
                        proof.reverse()
                    at = i
                    for s, answer in proof:
                        self.assertIn(at, s)
                        if answer:
                            self.assertEqual(
                                answer if at == s.start else -answer, ask(x)
                            )
                        at = s.stop if at == s.start else s.start
                    self.assertEqual(at, j)
                self.assertEqual(len(order.groups), len(set(ranks)))
            self.assertEqual(seen, count)

    def test_fox(self) -> None:
        """Replay a choice that uses both retained judgments in SmolLM2."""
        record = json.loads(
            Path(__file__).with_name("orders.json").read_text(encoding="utf-8")
        )
        self.assertEqual(record["texts"], {k: v[0] for k, v in EXAMPLES.items()})
        for model, orders in record["models"].items():
            for key, (text, left, right) in EXAMPLES.items():
                order = Order(tuple(tuple(g) for g in orders[key]))
                self.assertEqual(
                    sorted(order.ranks),
                    list(range(left, len(text.split()) - right + 1)),
                )
                if key == "fox":
                    self.assertEqual(
                        order.answer(Span(1, 3)), 1 if model == "smol" else -1
                    )
                    if model == "smol":
                        self.assertEqual(
                            order.proof(letter(1)),
                            [Step(Span(1, 3), 1), Step(letter(2), -1)],
                        )

    def test_invalid(self) -> None:
        """Reject gaps and repeated cuts."""
        for groups in [((2,), (4,)), ((1, 2), ()), ((1,), (1,)), ((0,),)]:
            with self.assertRaises(ValueError):
                Order(groups)
        with self.assertRaises(ValueError):
            discover(Span(0, 2), lambda _: 2)
        with self.assertRaises(ValueError):
            Order(((1, 2),)).answer(letter(0))


class TestGain(unittest.TestCase):
    """Start with unrelated conditional likelihoods, including negative gains."""

    def test_exact(self) -> None:
        """Check the formula for every disjoint ordered pair and every middle span."""
        n = 8
        logs = [
            [
                -(3 * i + j * j + 2 * i * j + 1) % 17 / -(2 ** (i + j + 1))
                for j in range(i, n)
            ]
            for i in range(n)
        ]
        scores = Scores.measured(logs)
        for a, b, c, d in combinations(range(n + 2), 4):
            x, y = Span(a, b), Span(c - 1, d - 1)
            direct = sum(logs[a][j - a] - logs[b][j - b] for j in y.members())
            words = sum(
                scores.gain(letter(i), letter(j))
                for i in x.members()
                for j in y.members()
            )
            self.assertEqual(scores.gain(x, y), scores.gain(y, x))
            self.assertEqual(words, scores.gain(x, y))
            self.assertEqual(direct, words / scores.scale)
            if b < c - 1:
                q = Question(scores, x, y)
                m = q.middle.size()
                result = q.verify()
                self.assertEqual(result.checked, m * (m + 1) // 2)
                for i, j in combinations(range(b, c), 2):
                    phrase = Span(i, j)
                    expected = scores.strength(x, phrase) - scores.strength(phrase, y)
                    self.assertEqual(q.ask(phrase), sign(expected.numerator))

    def test_bounds(self) -> None:
        """Reject incomplete tables, empty spans and overlaps."""
        with self.assertRaises(ValueError):
            Scores.measured([[-1.0], [-2.0]])
        scores = Scores.measured([[-1.0, -2.0], [-1.0]])
        with self.assertRaises(ValueError):
            scores.gain(Span(0, 2), letter(1))
        with self.assertRaises(ValueError):
            scores.gain(letter(0), letter(2))
        with self.assertRaises(ValueError):
            Span(0, 0).size()


class TestTrial(unittest.TestCase):
    """Check the experiment in which phrase scores may disagree with predictions."""

    def test_one_changed_judgment(self) -> None:
        """Check the rankings and both exact drawings for each measured witness."""
        self.assertEqual((len(SINGLES), len(LOCAL), len(ALL)), (30, 45, 75))
        for model in ("smol", "pythia"):
            path = Path(__file__).with_name(model + "-fox.json")
            verify(model, json.loads(path.read_text(encoding="utf-8")))

    def test_replay(self) -> None:
        """Read actual likelihoods and separate the proof from the observation."""
        records = json.loads(
            Path(__file__).with_name("smol-fox.json").read_text(encoding="utf-8")
        )
        for t in (FOX, FOX + " jumped"):
            lines = explain(t, records[t], "quick brown", "the", "fox")
            if t == FOX:
                self.assertIn("(the, quick) < (quick, fox)", lines)
                self.assertIn("(the, brown) < (brown, fox)", lines)
                self.assertIn("9.617877 and 9.418421 -> the", lines[-1])
                # A single-word query must not have its own answer as a premise.
                self.assertIn("Open", explain(t, records[t], "quick", "the", "fox")[2])
            else:
                self.assertIn("Open", lines[2])
                self.assertIn("11.941180 and 13.058345 -> fox", lines[-1])
                pair = explain(t, records[t], "brown", "the quick", "fox jumped")
                self.assertTrue(pair[-2].endswith("-> the quick"))
                self.assertTrue(pair[-1].endswith("-> the quick"))

    def test_occurrences(self) -> None:
        """A repeated word requires a position to identify the occurrence."""
        words = ["the", "end", "of", "the", "day"]
        with self.assertRaises(ValueError):
            locate(words, "the")
        self.assertEqual(locate(words, "@3"), Span(3, 4))
        self.assertEqual(locate(words, "@3+2"), locate(words, "the day"))

    def test_final_word(self) -> None:
        """Attribute the change exactly to four log probabilities of the next word."""
        rows = json.loads(
            Path(__file__).with_name("smol-fox.json").read_text(encoding="utf-8")
        )
        plain = rows[FOX]
        gap = plain["7"] + plain["8"] - plain["1"] - plain["14"]
        self.assertAlmostEqual(gap, 0.199456, places=6)
        for t, row in rows.items():
            delta = {k: row[k] - plain[k] for k in ("7", "8", "1", "14")}
            extra = delta["7"] + delta["8"] - delta["1"] - delta["14"]
            if t.endswith("jumped"):
                self.assertAlmostEqual(extra, -1.316621, places=6)
            result = exact(row)
            unit = max(v.as_integer_ratio()[1] for v in row.values())
            self.assertAlmostEqual(
                gap + extra,
                (interaction(result, 6, 1) - interaction(result, 6, 8)) / unit,
                places=11,
            )

    def test_independent(self) -> None:
        """Reverse an answer after prediction by changing only a three-word deletion."""
        # Only the first two words and the third have any interaction.
        small = {m: -10 + int(m in {5, 6}) for m in range(16) if m.bit_count() <= 2}
        guesses = list(predict(4, small, 1))
        p = next(p for p in guesses if p.x == Span(0, 2))
        self.assertEqual(p.rule, "agreement")
        self.assertEqual(p.answer, 1)
        self.assertEqual(check(p, {**small, 7: -8, 11: -10}), 1)
        self.assertEqual(check(p, {**small, 7: -12, 11: -10}), -1)
        with self.assertRaises(ValueError):
            list(predict(4, {**small, 7: -12}, 1))

    def test_counts(self) -> None:
        """Enumerate every legal triple, including anchors on either side."""
        for n in range(6, 11):
            pairs = list(triples(n, 2))
            singles = list(triples(n, 1))
            self.assertEqual(len(pairs), 3 * comb(n - 3, 3))
            self.assertEqual(len(singles), 3 * comb(n - 1, 3))
            for row in [pairs, singles]:
                self.assertEqual(len(row), len(set(row)))
                for x, y, z in row:
                    self.assertEqual(mask(x) & (mask(y) | mask(z)), 0)
                    self.assertLessEqual(y.stop, z.start)
        with self.assertRaises(ValueError):
            interaction({}, 3, 1)

    def test_partial_correction(self) -> None:
        """Recover the two endpoints and check that estimates use only small masks."""
        n = 8
        scores = {i: -1000 + i**2 % 107 for i in range(1 << n)}
        small = {i: v for i, v in scores.items() if i.bit_count() <= 2}
        values = estimates(n, small)
        for p in predict(n, small, 2):
            options = values[mask(p.x)]
            a, b = options[mask(p.y)], options[mask(p.z)]
            self.assertEqual(sign(a.score(0) - b.score(0)), p.summed)
            self.assertEqual(sign(a.score(10) - b.score(10)), p.adjusted)
            self.assertEqual(a.score(), 7 * a.cross + 3 * (a.cross - a.internal))
        with self.assertRaises(ValueError):
            estimates(n, scores)
        text = "we can then compare that collection with others"
        row = {str(i): float(v) for i, v in small.items()}
        reply = explain(text, row, "then compare", "we can", "with others")
        self.assertIn("Estimated", reply[-2])
        self.assertIn("No joint", reply[-1])

    def test_all_pair_choices(self) -> None:
        """Partition all disjoint triples by whether all three pairs are adjacent."""
        for n in range(6, 10):
            text = " ".join(map(str, range(n)))
            row = {str(m): -1.0 for m in range(1 << n) if m.bit_count() in {0, 1, 2, 4}}
            local = evaluate(text, row, nonadjacent=False, grid=False)
            nonlocal_pairs = evaluate(text, row, nonadjacent=True, grid=False)
            self.assertEqual(local[-1], 3 * comb(n - 3, 3))
            self.assertEqual(local[-1] + nonlocal_pairs[-1], 45 * comb(n, 6))
            for counts in (local, nonlocal_pairs):
                for i in (0, 3, 10):
                    self.assertEqual(counts[i], counts[-1])

    def test_all_tied(self) -> None:
        """Allow true ties and preserve them as predictions."""
        counts = trial(
            "one two three four five six", {i: -i.bit_count() for i in range(64)}
        )
        for size, rule, total in [(1, "agreement", 30), (2, "chains", 3)]:
            self.assertEqual(counts[(size, rule, "n")], total)
            self.assertEqual(counts[(size, rule, "correct")], total)
            self.assertEqual(counts[(size, rule, "tied")], total)
