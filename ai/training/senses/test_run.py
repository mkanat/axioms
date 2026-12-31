"""Check what pair counts preserve, masking, uncertain choices and document boundaries."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
from __future__ import annotations

from collections import Counter
from fractions import Fraction
from itertools import pairwise, product
from typing import TYPE_CHECKING
from unittest import TestCase

from ai.training.senses.recenter import Index, evaluate
from ai.training.senses.run import Example, Fills, Matrix, decisions, row
from ai.training.senses.scale import Stream, break_ties, compare

if TYPE_CHECKING:
    from ai.training.senses.run import Scores


def corpus(parity: int) -> list[list[str]]:
    """Choose four sentences with the specified parity of three binary choices."""
    return [
        [
            "START",
            ("Jane", "John")[a],
            "left",
            ("a", "the")[b],
            ("book", "bag")[c],
            ".",
            "END",
        ]
        for a, b, c in product(range(2), repeat=3)
        if (a + b + c) % 2 == parity
    ]


def pairs(sentences: list[list[str]]) -> Counter[tuple[str, str, int]]:
    """Count every ordered pair of symbols and its signed separation."""
    return Counter(
        (x, y, i - j)
        for s in sentences
        for i, x in enumerate(s)
        for j, y in enumerate(s)
    )


class SenseTests(TestCase):
    """Use small matrices where every admissible answer can be inspected."""

    def test_identifiability(self) -> None:
        """Identical pair counts can require opposite observed completions."""
        first, second = corpus(0), corpus(1)
        self.assertEqual(pairs(first), pairs(second))
        # Feeding one proposed row back changes counts but leaves M unchanged.
        augmented = [*first, second[1]]
        self.assertEqual(set(pairs(first)), set(pairs(augmented)))
        self.assertNotEqual(pairs(first), pairs(augmented))
        visible = {-1: "Jane", 2: "book"}
        for sentences, expected in (
            (first, {"a"}),
            (second, {"the"}),
            (augmented, {"a", "the"}),
        ):
            rows = [row(s, 2) for s in sentences]
            self.assertEqual(
                {r[1] for r in rows if visible.items() <= r.items()}, expected
            )

    def test_transfer(self) -> None:
        """Combine equally similar origins and omit the pivot from alternatives."""
        origins = {(-1, cue): {"left", "found"} for cue in ("he", "she", "we")}
        matrix = Matrix(
            "left", [{-1: "he", 1: "today"}, {-1: "she", 1: "early"}], origins
        )
        self.assertEqual(matrix.alternatives(-1, "we"), {"found"})
        with self.assertRaises(ValueError):
            matrix.complete({-1: "we", 1: "early"}, 1)
        counts = matrix.complete({-1: "we"}, 1)
        self.assertFalse(counts["opposite"])
        self.assertEqual(counts["transfer"], Counter(["early", "today"]))
        result = Fills()
        result.add("early", counts["transfer"], counts["pool"])
        self.assertEqual(result.credit, Fraction(1, 2))

    def test_origins(self) -> None:
        """Retain both positions when a Mass repeats and count a row once."""
        matrix = Matrix(
            "left",
            [
                row(s.split(), 1)
                for s in (
                    "he left the house",
                    "he left her keys",
                    "she left that house",
                )
            ],
            {},
        )
        visible = row(["he", "left", "he", "house"], 1)
        self.assertEqual(visible, {-1: "he", 1: "he", 2: "house"})
        visible.pop(1)
        counts = matrix.complete(visible, 1)
        self.assertEqual(counts["any"], Counter(["the", "her", "that"]))
        self.assertEqual(counts["near"], Counter(["the", "that"]))
        self.assertEqual(counts["far"], Counter(["the", "her"]))

    def test_documents(self) -> None:
        """Require both directions and three different source documents."""
        matrix = Matrix("left", [], {})
        cases = [
            Example(doc, i, {-1: "we", 1: "early"}, label, label)
            for i, (doc, label) in enumerate(zip("1234", "aabb", strict=True))
        ]
        evidence = [matrix.evidence(t.context) for t in cases]
        results = decisions(cases, evidence, [{} for _ in cases])
        self.assertEqual([d.n for d in results["agreed"]], [4, 4])
        cases[0].doc = cases[1].doc
        self.assertNotIn("agreed", decisions(cases, evidence, [{} for _ in cases]))

    def test_disjoint(self) -> None:
        """An overlapping Mass on opposite sides excludes only the relevant focals."""
        cases = [
            Example(str(i), i, {-1: a, 1: b}, label, label)
            for i, (a, b, label) in enumerate(("xpa", "rsa", "fxb", "yqb"))
        ]
        matrix = Matrix("left", [], {})
        evidence = [matrix.evidence(t.context) for t in cases]
        decision = decisions(cases, evidence, [{} for _ in cases])
        self.assertEqual([d.n for d in decision["no_signed_match"]], [4, 4])
        self.assertEqual([d.n for d in decision["disjoint"]], [3, 3])
        pairs = {
            (i, j): a.compare(b)
            for i, a in enumerate(evidence)
            for j, b in enumerate(evidence)
        }
        full, apart = evaluate(cases, pairs)
        self.assertEqual(full, decision["agreed"])
        self.assertEqual(apart, decision["disjoint"])

    def test_recenter(self) -> None:
        """Distinguish direct offsets from a two-step substitution in either direction."""
        sentences = ("wzp", "vzy", "uxq", "vxq", "tzp", "sfy")
        ids = {x: i for i, x in enumerate(sorted(set("".join(sentences))))}
        for d in (-1, 1):
            index = Index({}, ids)
            for sentence in sentences:
                for i, x in enumerate(sentence):
                    for j, y in enumerate(sentence):
                        index.origins.setdefault(((j - i) * d, y), set()).add(x)
            first, second = index.layers(["w", "x", "y"], d)
            u, v, t, s = (1 << ids[x] for x in "uvts")
            self.assertEqual(first[0], u | v)
            # z follows w and precedes y, though wzy never occurred.
            self.assertEqual(second[:5], (v | t, u | v | t, v, v | s, v))

    def test_stream(self) -> None:
        """Check compact columns against the direct sets, including row edges."""
        stream = Stream({("he", "the"), ("she", "early")})
        matrix = Matrix("left", [], {})
        for sentence in (
            "he left the café",
            "she left early",
            "she opened the gate",
            "he opened early",
            "early yesterday she woke the children",
        ):
            stream.observe(sentence.encode().split())
            for left, right in pairwise(sentence.split()):
                matrix.origins.setdefault((-1, left), set()).add(right)
                matrix.origins.setdefault((1, right), set()).add(left)
        a, b = {-1: "he", 1: "the"}, {-1: "she", 1: "early"}
        explicit = matrix.evidence(a).compare(matrix.evidence(b))
        compact = compare(stream.profile("left", a), stream.profile("left", b))
        self.assertEqual(
            compact[:4], (explicit[4], explicit[5], explicit[6], explicit[3])
        )

    def test_joint(self) -> None:
        """Require a common row when two origins must support the same occurrence."""
        stream = Stream({("a", "b")})
        for sentence in ("axc", "cxb", "ayb", "bza", "awb"):
            stream.observe([c.encode() for c in sentence])
        profile = stream.profile("w", {-1: "a", 1: "b"})
        x, y, z = (1 << stream.ids[c.encode()] for c in "xyz")
        self.assertEqual(profile.left & profile.right, x | y)
        self.assertEqual(profile.joint, y)
        self.assertEqual(profile.reversed_joint, z)

    def test_stream_boundaries(self) -> None:
        """Refuse cross-row matches. Unknown columns give zero shared evidence."""
        stream = Stream({("a", "b")})
        stream.observe([b"a", b"x"])
        stream.observe([b"b"])
        profile = stream.profile("unseen", {-1: "a", 1: "b"})
        self.assertEqual(profile.left.bit_count(), 1)
        self.assertEqual((profile.right, profile.joint), (0, 0))
        self.assertEqual(compare(profile, profile)[3:], (0,) * 6)

    def test_break_ties(self) -> None:
        """A strict same-row decision always wins, even with very weak overlap."""
        pairs: dict[tuple[int, int], Scores] = {
            (0, 1): (0, 0, 0, 1, 0, 0, 0),
            (0, 2): (0, 0, 0, 0, 0, 0, Fraction(1, 1000)),
            (0, 3): (0, 0, 0, Fraction(1, 2), 0, 0, 0),
        }
        break_ties(pairs)
        self.assertLess(pairs[(0, 3)][-1], pairs[(0, 1)][-1])
        self.assertLess(pairs[(0, 1)][-1], pairs[(0, 2)][-1])
