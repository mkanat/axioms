"""Checks on the evidence, reciprocal choices, and paired examination."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import unittest
from collections import Counter
from hashlib import sha256
from itertools import combinations, permutations, product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.voynich.construct import data, similarity
from ai.training.voynich.construct.conditional import corpus
from ai.training.voynich.construct.english.samples import BROWN

from .align import Stage, compare, exchange, frames, mutual, paired
from .books import batches
from .exam import choices, evaluate, novel, separate
from .run import split

if TYPE_CHECKING:
    from ai.training.voynich.construct.data import Edge, Rows


class TestAlignment(unittest.TestCase):
    """Check provenance and cardinality against direct observations."""

    def test_joint(self) -> None:
        """Neither multiple occurrences nor independent sides license a new frame."""
        rows: Rows = [
            ("p", "x", "q"),
            ("p", "x", "q"),
            ("r", "x", "s"),
            ("p", "y", "s"),
            ("r", "y", "q"),
            ("p", "x", "p"),
        ]
        group = frames(rows, {"x", "y"})
        self.assertEqual(group["x"], {("p", "q"), ("r", "s")})
        self.assertEqual(compare(group, {}).literal[("x", "y")], 0)
        self.assertEqual(separate(group)[("x", "y")], 1)

    def test_all_pairs_of_subsets(self) -> None:
        """Exhaust all 256 pairs of frame subsets and all one-to-one assignments."""
        links = paired({("a", "b"), ("c", "d")})
        square: list[Edge] = list(product("ab", "cd"))
        options = [set(row) for n in range(5) for row in combinations(square, n)]
        for a, b in product(options, repeat=2):
            common = a & b
            left, right = a - common, b - common
            if len(left) > len(right):
                left, right = right, left
            best = max(
                sum(
                    x == u or y == v for (x, y), (u, v) in zip(left, order, strict=True)
                )
                for order in permutations(right, len(left))
            )
            found = compare({"x": a, "y": b}, links)
            self.assertEqual(found.extra["one"], best)
            self.assertEqual(found.extra["two"], len(left) - best)
            self.assertEqual(
                found.full[("x", "y")], min(len(a), len(b)) / max(1, len(a), len(b))
            )

    def test_same_pair_cannot_match_twice(self) -> None:
        """Reversing one alignment gives no independent second link."""
        groups = {"x": {("a", "b")}, "y": {("b", "a")}}
        self.assertEqual(compare(groups, paired({("a", "b")})).full[("x", "y")], 0)

    def test_competitors(self) -> None:
        """An unsupported equal or stronger rival still prevents transfer."""
        for rival in (0.5, 0.75):
            scores = {("x", "y"): 0.5, ("x", "z"): rival}
            self.assertFalse(mutual(scores, {("x", "y")}))

    def test_unanimity(self) -> None:
        """A new link needs two-sided diversity and both disjoint votes."""
        rows: Rows = [
            (a, w, b)
            for w in ("x", "y")
            for a, b in (("p", "q"), ("r", "s"), ("a", "b"), ("c", "d"))
        ]
        halves = rows[:2] + rows[4:6], rows[2:4] + rows[6:]
        self.assertEqual(
            Stage.build(halves, set()).qualify({})[0], paired({("x", "y")})
        )
        self.assertFalse(Stage.build((rows, []), set()).qualify({})[0])
        self.assertFalse(Stage.build(halves, {"x"}).qualify({})[0])
        one_sided: Rows = [("p", x, s) for _, x, s in rows]
        self.assertFalse(Stage.build((one_sided, one_sided), set()).qualify({})[0])

    def test_control(self) -> None:
        """Keep all participants and move only when another pair exists."""
        anchors = paired({("a", "b"), ("c", "d")})
        self.assertEqual(
            exchange(anchors, Counter(a=1, b=2, c=3, d=4)),
            paired({("a", "d"), ("c", "b")}),
        )
        self.assertEqual(
            exchange(paired({("a", "b")}), Counter()), paired({("a", "b")})
        )


class TestExamination(unittest.TestCase):
    """Check document separation and what each outcome counts."""

    def test_foldout(self) -> None:
        """All three folios stay on one side of the inner check."""
        a, b = split({doc: [(doc,)] for doc in ("f85", "f86", "fRos", "f70")})
        self.assertEqual(sorted((len(a), len(b))), [1, 3])
        self.assertIn([("f70",)], (a, b))

    def test_fresh(self) -> None:
        """Both placements must be missing from the full training set."""
        labels = novel(
            [("x", "a")],
            [("x", "a"), ("y", "a"), ("b", "x"), ("b", "y")],
            {"x", "y", "z"},
        )
        self.assertEqual(labels, {"x": {"-b"}, "y": {"-b", "+a"}})

    def test_question(self) -> None:
        """One matched choice per query, with held frequency controlling eligibility."""
        stage = Stage(
            Counter(x=1, y=1, z=1), {"x": set(), "y": set(), "z": set()}, ([], [])
        )
        labels = {"x": {"a"}, "y": {"a"}, "z": {"b"}}
        self.assertEqual(len(list(choices(stage, labels, Counter()))), 2)
        self.assertFalse(list(choices(stage, labels, Counter(x=1, y=1, z=2))))

    def test_changes(self) -> None:
        """Credit every withdrawal, tie break and reversal once."""
        pos, neg = ("x", "y"), ("x", "z")
        scores = {
            "literal": {pos: 1.0, neg: 1.0},
            "A": {pos: 1.0, neg: 0.0},
            "separate": {pos: 0.0, neg: 1.0},
        }
        rows = list(
            evaluate(
                iter([(pos, neg), (neg, pos)]),
                scores,
                [("literal", "A"), ("A", "separate"), ("A", "literal")],
            )
        )
        self.assertEqual(sum(rows[0][2]), 0)
        self.assertEqual(rows[1][2], (0, 0, 0, 1, 0, 1, 0, 0, 0))
        self.assertEqual(rows[2][2], (0, 0, 1, 0, 0, 0, 1, 0, 0))
        self.assertEqual(rows[3][2], (0, 1, 0, 0, 0, 0, 0, 1, 0))

    def test_books(self) -> None:
        """Read complete books even after reaching the token budget."""
        with TemporaryDirectory() as temp:
            root = Path(temp)
            data = b"A 5 b\nC d\n"
            digest = sha256(data).hexdigest()
            (root / "train.txt").write_bytes(data)
            (root / "train.ids").write_bytes(b"pg5\npg5\n")
            (root / "books.tsv").write_text(
                "split\tid\trows\tsha256\n" + f"train\tpg5\t2\t{digest}\n",
                encoding="utf8",
            )
            self.assertEqual(
                list(batches(root, 1)),
                [([("a", "b"), ("c", "d")], ("pg5", "pg5", 1, 2, 4))],
            )


@unittest.skipUnless(
    data.SOURCE.is_file()
    and (BROWN / "train.txt").is_file()
    and data.SOURCE.with_name("wordnet.zip").is_file(),
    "Requires the prepared Brown panels and WordNet",
)
class TestExamples(unittest.TestCase):
    """Find the two reported decisions directly from their source documents."""

    def test_two_changes(self) -> None:
        """Check the isolated frames, scores and labels for the worked examples."""
        halves = (
            corpus.rows(corpus.load("large", "s1")[1]),
            corpus.rows(corpus.load("large", "s2")[1]),
        )
        anchors, _ = Stage.build(halves, set()).qualify({})
        group = Stage.build(split(corpus.load("large", "s3")[1]), set(anchors))
        result = compare(group.groups, anchors)
        checks = set(choices(group, similarity.dictionary()["first"], Counter()))
        for x, y in (("her", "his"), ("on", "in"), ("a", "the")):
            self.assertEqual(anchors[x], y)
        for x, left, right in (
            ("work", "his", "in"),
            ("job", "her", "on"),
            ("future", "a", "in"),
            ("policy", "the", "on"),
        ):
            self.assertIn((left, right), group.groups[x])
            self.assertNotIn((anchors[left], right), group.groups[x])
            self.assertNotIn((left, anchors[right]), group.groups[x])
        self.assertIn((("job", "work"), ("mind", "work")), checks)
        self.assertIn((("future", "present"), ("future", "policy")), checks)
        for pair in (("job", "work"), ("mind", "work")):
            self.assertEqual(result.literal[pair], 5 / 221)
            self.assertEqual(result.single[pair], 6 / 220)
        self.assertEqual(result.full[("job", "work")], 7 / 219)
        self.assertEqual(result.full[("mind", "work")], 6 / 220)
        for pair in (("future", "present"), ("future", "policy")):
            self.assertEqual(result.single[pair], 0)
        self.assertEqual(result.full[("future", "present")], 0)
        self.assertEqual(result.full[("future", "policy")], 1 / 95)
