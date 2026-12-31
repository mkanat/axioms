"""Check signed bit sets and compare the reciprocal vote to explicit sets."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library tests.

from __future__ import annotations

import unittest
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from itertools import permutations, product

from ai.training.meaning.run import overlap
from ai.training.seeded.controls import Study, inspect, observe
from ai.training.seeded.follow import against_one, choose, support
from ai.training.seeded.run import (
    Case,
    Training,
    cases,
    direct,
    evaluate,
    hash_checks,
    indirect,
    matched,
    paired,
    score,
    widths,
)
from ai.training.seeded.witness import variants


class TestSeeds(unittest.TestCase):
    """Keep the tiny evidence and supplied frequencies separate for clarity."""

    def test_frequent(self) -> None:
        """Omit quartets, preserving direction and withholding all origin words."""
        labels = ["b" * i for i in range(1, 513)]
        counts = Counter(dict.fromkeys(labels, 129)) + Counter(x=128, y=128)
        train = Training([], counts, [["b", "x"], ["y", labels[-1]]])
        self.assertEqual(widths(train), {"x": (1, 0), "y": (0, 1)})
        self.assertEqual(train.choices(), {})
        self.assertEqual(set(train.after), {"x", "y"})
        self.assertEqual(set(train.seeds), set(labels))

        counts.update(dict.fromkeys("pzqt", 128))
        train = Training(
            [],
            counts,
            [
                ["b", "x"],
                ["b", "z"],
                ["y", labels[-1]],
                ["t", labels[-1]],
                ["p", "z"],
                ["q", "t"],
            ],
        )
        results = evaluate(train, [Case("f", "p", "x", "q", "y")], seeded=False)
        self.assertEqual(results["First 1"], [1])
        self.assertEqual(results["Last 1"], [1])
        self.assertEqual(results["Mirror"], [0])
        self.assertEqual(results["Shift"], [0])

    def test_open(self) -> None:
        """Check the full sum, omission of witnesses and exact tie credit."""
        table = {"a": [1, 2], "b": [1], "u": [0, 1], "v": [2], "w": [2], "p": [1]}
        rankings = support(table, {"a", "b"}, "p")
        self.assertEqual(
            rankings, {"u": Fraction(2, 5), "v": Fraction(1, 4), "w": Fraction(1, 4)}
        )
        self.assertEqual(
            choose(rankings, 2), {"u": 1, "v": Fraction(1, 2), "w": Fraction(1, 2)}
        )
        self.assertEqual(choose({}, 1), {})
        self.assertEqual(support(table, set(), "p"), {})
        # u beats both v and w. Each v loses to u, ties with w and ignores
        # the more frequent b. A missing score counts as zero.
        counts = Counter(u=128, v=200, w=150, b=256)
        gold = Counter(u=1, v=2)
        self.assertEqual(
            against_one(rankings, counts, set(counts), gold), Fraction(3, 2)
        )
        self.assertEqual(against_one({}, counts, set(counts), gold), Fraction(3, 2))

    def test_changing_origin(self) -> None:
        """The second alignment succeeds without any seed in the question."""
        train = Training(
            [list("abcd")],
            Counter(dict.fromkeys("pqxyzt", 128)),
            [list(s) for s in ("az", "bx", "ct", "dy", "pz", "qt")],
        )
        self.assertEqual(direct(train, [1])("a", "x", "y"), (1, 1))
        self.assertEqual(direct(train, [1], reverse=True)("a", "x", "y"), (0, 1))
        self.assertEqual(direct(train, [2])("a", "x", "y"), (0, 1))
        mass = train.literal
        linked = paired(mass, [1])
        either = {w: row | linked[w] for w, row in mass.items()}
        queries = [Case("f", "p", "x", "q", "y"), Case("f", "q", "x", "p", "y")]
        self.assertEqual(score(queries, indirect(train, mass, mass)), [0, 0])
        self.assertEqual(score(queries, indirect(train, mass, linked)), [1, -1])
        self.assertEqual(score(queries, indirect(train, either, either)), [1, -1])
        alternatives = variants(train, "b", "a")
        self.assertEqual(alternatives["Mass"], mass)
        self.assertEqual(alternatives["Only"]["x"], mass["z"])
        self.assertEqual(alternatives["Without"]["x"], mass["x"])
        self.assertEqual(alternatives["Only"]["y"], mass["y"])

    def test_literal_sets(self) -> None:
        """Verify every matching, including repeated seeds, signs and empty sets."""
        groups: list[list[str]] = [list("abcd"), list("aefg")]
        lines = [
            "ax",
            "xa",
            "ay",
            "cz",
            "yd",
            "zf",
            "xb",
            "yd",
            "ge",
            "ep",
            "ap",
            "ag",
            "px",
            "py",
            "pt",
        ]
        train = Training(groups, Counter(dict.fromkeys("pxyzt", 128)), map(list, lines))
        for a, b in product((1, 2, 3), repeat=2):
            codes = [a, b]
            sets = {
                w: {
                    (i, min(j, j ^ codes[i]), sign)
                    for i, quartet in enumerate(groups)
                    for j, seed in enumerate(quartet)
                    for sign, pair in enumerate((w + seed, seed + w))
                    if pair in lines
                }
                for w in train.literal
            }
            moved = paired(train.literal, codes)
            self.assertEqual(paired(moved, codes), train.literal)
            joined = {w: row | moved[w] for w, row in train.literal.items()}
            vote = indirect(train, joined, joined)
            collapsed = variants(train, "a", "b")["All"]
            for x, y in permutations(sets, 2):
                n = 0
                for z in "xyt":
                    sx, sy = overlap(sets[z], sets[x]), overlap(sets[z], sets[y])
                    n += (sx > sy) - (sx < sy)
                self.assertEqual(vote("p", x, y), (n, 3))
                if codes == [1, 1]:
                    self.assertEqual(
                        indirect(train, collapsed, collapsed)("p", x, y), (n, 3)
                    )

    def test_control_ties(self) -> None:
        """A permutation of the four spellings cannot tell a control the answers."""
        group: list[str] = list("cbda")
        train = Training([group], Counter(), [])
        for order in permutations(group):
            for positions in (True, False):
                code = train.match(list(order), positions=positions)
                self.assertEqual(order[order.index("a") ^ code], "b")

    def test_eligibility(self) -> None:
        """Reserve both orders, the count band and the originating document."""
        train = Training(
            [list("abcd")],
            Counter(dict.fromkeys("pqxyz", 128)) + Counter(t=256),
            [list("az"), list("pz")],
        )
        docs = ["ax", "by", "px", "qy"]
        valid = [("f", list(s)) for s in docs]
        with redirect_stdout(StringIO()):
            first, second = cases(train, valid * 2)
            self.assertEqual(len(first), 1)
            self.assertEqual(len(second), 1)
            for s in ("bz", "bt", "ay", "bx"):
                self.assertEqual(cases(train, [valid[0], ("f", list(s))]), ([], []))
            self.assertEqual(cases(train, [valid[0], ("g", list("by"))]), ([], []))

    def test_independent_draws(self) -> None:
        """Renaming all words keeps the draws. Rejecting one never rematches it."""
        words = "abcdefghijkm"
        counts: Counter[str] = Counter(dict.fromkeys(words, 128))
        for names in (words, words[::-1]):
            rows: list[tuple[str, list[str]]] = [
                ("f", list(names[i : i + 2])) for i in range(0, 12, 2)
            ]
            train = Training([list("nopq")], counts, [])
            with redirect_stdout(StringIO()):
                _, picked = cases(train, rows)
            # Python's Random(0) permutes six indices to 4, 2, 1, 0, 5, 3.
            self.assertEqual(
                picked,
                [
                    Case("f", *rows[i][1], *rows[j][1])
                    for i, j in ((4, 2), (1, 0), (5, 3))
                ],
            )
            train.after[names[8]].add(names[5])
            with redirect_stdout(StringIO()):
                self.assertEqual(cases(train, rows), ([], picked[1:]))

    def test_hash_checks(self) -> None:
        """The ordered shortcut exploits origin order. The absolute one cannot."""
        original = [Case("f", "raining", "incessantly", "doubly", "mournful")]
        ordered, absolute = hash_checks(original)
        self.assertEqual((abs(ordered), abs(absolute)), (1, 1))
        self.assertEqual(
            hash_checks([Case("f", "doubly", "mournful", "raining", "incessantly")]),
            (-ordered, absolute),
        )
        self.assertEqual(
            hash_checks([Case("f", "raining", "mournful", "doubly", "incessantly")]),
            (-ordered, -absolute),
        )

    def test_matching_answers(self) -> None:
        """Restriction uses answer labels alone. Keep the old decision at its index."""
        trials = [Case("f", "a", "x", "b", "y"), Case("g", "a", "x", "b", "z")]
        report = StringIO()
        with redirect_stdout(report):
            matched(trials, {"Example": [1, -1]}, {"x": 4, "y": 2, "z": 4})
        self.assertIn("Largest contributor g 1", report.getvalue())
        self.assertIn("Example 0 1 0 0.00%", report.getvalue())

    def test_paragraph_controls(self) -> None:
        """Count a paragraph once. Scan later rows only for actual adjacencies."""
        first = Case("d", "p", "x", "q", "y")
        second = Case("d", "a", "b", "c", "d")
        text = ["x x . P p", "q . y", "p", "x . q x", "a . b"]
        with redirect_stdout(StringIO()):
            together, later = observe([first, second], text, full=True, limit=6)
            self.assertEqual(
                observe([first, second], text, full=False, limit=6), (together, set())
            )
        self.assertEqual(together, {("p", "x"): 1, ("q", "y"): 1})
        self.assertEqual(later, {("q", "x")})
        with self.assertRaises(ValueError):
            observe([first], ["p y"], full=True)
        report = StringIO()
        with redirect_stdout(report):
            inspect(
                Study("Toy", [first, second], {"Mass": [-1, 1]}),
                together,
                later,
                full=True,
                trace=True,
            )
        self.assertIn("Toy\td\tp\tx\tq\ty\t1\t1\t0\t0\t0\t-1", report.getvalue())
        self.assertIn("Toy\td\ta\tb\tc\td\t0\t0\t0\t0\t1\t1", report.getvalue())
        self.assertIn("Product 1 0 1 75.00%", report.getvalue())
        self.assertIn("Both restrictions 1\nMass 1 0 0 100.00%", report.getvalue())
