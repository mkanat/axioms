"""Check the alignment, evidence flow and evaluation without a downloaded corpus."""

# ruff: file-ignore[pytest-unittest-assertion]  # Run with the standard library.

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from typing import ClassVar, override

from ai.training.completion.index import Index, build
from ai.training.demonstrated.alignment import (
    OUT,
    Corpus,
    Sentence,
    align,
    ancestors,
    crossed,
    derive,
    distinct,
    extract,
    narrow,
    ordered,
)
from ai.training.demonstrated.choice import (
    Context,
    Option,
    Placement,
    Positions,
    choose,
    order,
    rewrite,
)
from ai.training.demonstrated.motion import Move, matching, moves
from ai.training.demonstrated.reciprocal import bridged, neighbors, no_parallel, resolve
from ai.training.demonstrated.study import panel
from ai.training.demonstrated.transfer import (
    Adjacent,
    Inventory,
    actions,
    controls,
    questions,
    subsets,
)
from ai.training.demonstrated.transfer import choose as move_word
from ai.training.demonstrated.withheld import budget, withhold


def pair(a: str, b: str) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Build one unordered pair of intervals."""
    return ordered(tuple(a.split()), tuple(b.split()))


class Learning(unittest.TestCase):
    """Use only the supplied English associations in each fixture."""

    def test_alignment(self) -> None:
        """Take the longest shared prefix first and never consume it again."""
        self.assertEqual(align(("a", "a", "z"), ("a", "z")), (1, ("a",), ()))
        self.assertEqual(align(("a",), ("a",)), (1, (), ()))
        self.assertEqual(align(("a", "x", "z"), ("a", "y", "z")), (1, ("x",), ("y",)))
        self.assertFalse(narrow(*pair("", "x")))
        self.assertTrue(narrow(*pair("he is", "he's")))
        self.assertFalse(distinct(*pair("he is", "he's")))
        self.assertFalse(distinct(*pair("bright", "light")))
        self.assertTrue(distinct(*pair("bright", "pale")))

    def test_synchronous(self) -> None:
        """Require a new anchor from an earlier pass before its second use."""
        seed = {
            pair("red hot", "gold cold"): [(1, 2)],
            pair("old red", "new gold"): [(3, 4)],
            pair("old", "new"): [(5, 6)],
        }
        target = pair("hot", "cold")
        self.assertNotIn(target, derive(seed, 1))
        table = derive(seed, 2)
        self.assertEqual(table[target].depth, 2)
        self.assertEqual(set(ancestors(target, table)), set(seed))
        self.assertEqual(
            crossed(table, 37),
            crossed(derive(dict(reversed(list(seed.items()))), 2), 37),
        )

    def test_end(self) -> None:
        """Allow the two anchors to have different widths and to occur at End."""
        seed = {
            pair("hot over there", "cold here"): [(1, 2)],
            pair("over there", "here"): [(3, 4)],
        }
        table = derive(seed, 1)
        self.assertEqual(table[pair("hot", "cold")].depth, 1)
        self.assertNotIn(pair("hot", "cold"), derive(seed, 1, "mirror"))

    def test_joint_pass(self) -> None:
        """An equal Mass can reveal a pair usable as an alternate origin."""
        seed = {
            pair("old the red", "new the gold"): [(1, 2)],
            pair("red big", "gold tiny"): [(3, 4)],
        }
        target = pair("big", "tiny")
        self.assertNotIn(target, derive(seed, 2, "mass") | derive(seed, 2))
        joint = derive(seed, 2, "combined")
        self.assertEqual(joint[target].depth, 2)
        self.assertEqual(set(ancestors(target, joint)), set(seed))
        extra = {pair("red", "gold")}
        self.assertEqual(derive(seed, 1, extra=extra)[target].reason, "external")
        self.assertNotIn(target, derive(seed, 0, extra=extra))

    def test_repeats(self) -> None:
        """Count repeated roots but count a distinct parent once in a later vote."""
        rows = {
            1: Sentence(("blue", "big"), "a", 1),
            2: Sentence(("red", "tiny"), "b", 1),
        }
        seed = extract(rows, [(1, 2), (2, 1)])
        seed[pair("blue", "red")] = [(3, 4)]
        table = derive(seed, 1)
        self.assertEqual(table[pair("blue big", "red tiny")].supports, 2)
        self.assertEqual(table[pair("big", "tiny")].supports, 1)

    def test_exclusion(self) -> None:
        """Remove all examples touching either endpoint, even indirectly."""
        a, b, c = [pair("hot", "cold"), pair("i am", "i'm"), pair("he is", "he's")]
        samples = {c: [(3, 4), (10, 11)], b: [(2, 3)], a: [(1, 2)]}
        self.assertEqual(withhold(samples, disjoint=True), {c: [(10, 11)]})
        self.assertNotIn(a, withhold(samples, disjoint=False))
        evidence = derive({a: [(1, 2)], b: [(3, 4)]}, 0)
        self.assertEqual(budget(evidence, {a, b}, {a}, 1), (0, 0.5, 1))

    def test_reference_separation(self) -> None:
        """Two alternatives create two marked directions but only one open prompt."""
        rows = {
            i: Sentence(("wear", x, "shoes", "."), "author", 1)
            for i, x in enumerate(("red", "gold", "tan"), 1)
        }
        corpus = Corpus(rows, [(1, 2), (1, 3)], [])
        test = panel(corpus, corpus.direct, clean=True)
        self.assertEqual(len(test.queries), 4)
        self.assertEqual(len(test.answers), 3)
        self.assertEqual(test.queries[0].span, test.queries[2].span)
        self.assertNotEqual(test.queries[0].desired, test.queries[2].desired)


class Observations(unittest.TestCase):
    """Build a small training index with distinct rows and multiple origins."""

    t: ClassVar[Index]
    pos: ClassVar[Positions]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Keep the test files separate from the shared training observations."""
        OUT.mkdir(parents=True, exist_ok=True)
        tmp = tempfile.TemporaryDirectory(dir=OUT)
        cls.addClassCleanup(tmp.cleanup)
        work = Path(tmp.name)
        source = work / "examples.txt"
        source.write_text(
            "thin blue shoe .\nthin pink shoe .\nthin red star .\nfat red shoe .\n"
            "shoe red thin .\nblue red\nthin little blue shoe .\n"
            "we now check four lines .\nwe check four lines now .\n",
            encoding="utf-8",
        )
        build(source, work / "index")
        cls.t = Index(work / "index")
        cls.pos = Positions(cls.t)

    def test_word_positions(self) -> None:
        """Separate two observed positions from their joint use."""
        self.assertEqual(
            self.pos.place(Context("thin", ("red",), "shoe")),
            Placement(2, together=False),
        )
        self.assertEqual(
            self.pos.place(Context("thin", ("blue",), "shoe")),
            Placement(2, together=True),
        )
        self.assertEqual(
            self.pos.place(Context("", ("blue", "red"), "")),
            Placement(2, together=True),
        )
        self.assertEqual(
            self.pos.place(Context("missing", ("blue", "red"), "")),
            Placement(1, together=False),
        )
        self.assertEqual(
            self.pos.place(Context("", ("absent",), "")), Placement(0, together=False)
        )
        self.assertEqual(
            self.pos.place(Context("thin", ("little", "blue"), "shoe")),
            Placement(2, together=True),
        )

    def test_ranking(self) -> None:
        """An observed joint row outranks a more strongly supported option."""
        visible = Context("thin", ("bright",), "shoe")
        options = order(
            {visible.old: [Option(("blue",), 2, 1), Option(("red",), 0, 20)]}
        )
        self.assertEqual(choose(visible, options, self.pos, "count"), ("red",))
        self.assertEqual(choose(visible, options, self.pos, "signed"), ("blue",))
        self.assertEqual(choose(visible, options, self.pos, "reverse"), ("red",))
        self.assertEqual(
            rewrite(("thin", "bright", "shoe"), options, self.pos, "signed"),
            (1, ("bright",), ("blue",)),
        )
        self.assertEqual(
            resolve({visible}, options, self.pos, {}, early=False).pending, set()
        )

    def test_parallel(self) -> None:
        """Require whole rows for the stringent unseen relation screen."""
        seen = pair("pink", "blue")
        missing = pair("red", "blue")
        self.assertEqual(no_parallel(self.pos, {seen, missing}), {missing})

    def test_alternative_origin(self) -> None:
        """Allow an alternate neighbor on either side of a Collection."""
        alternatives = neighbors(self.pos, [pair("fat", "thin"), pair("star", "shoe")])
        query = Context("thin", ("red",), "shoe")
        self.assertTrue(bridged(self.pos, query, alternatives))
        self.assertFalse(bridged(self.pos, query, {}))

    def test_movement(self) -> None:
        """Project an exhibited placement across different interior Masses."""
        original = ("we", "now", "check", "four", "lines", ".")
        alternative = ("we", "check", "four", "lines", "now", ".")
        learned = set(moves(original, alternative))
        self.assertEqual(learned, set(matching({original, alternative})))
        self.assertEqual(learned, {Move("we", "now", ("check", "four", "lines"), ".")})
        source = ("we", "now", "check", "three", "lines", ".")
        target = ("we", "check", "three", "lines", "now", ".")
        adjacent = Adjacent(self.t)
        self.assertTrue(adjacent.seen(("", "we")))
        self.assertFalse(adjacent.seen(("", "check")))
        guess = move_word(source, Inventory(learned), adjacent)
        self.assertEqual(guess["origins"].result, target)
        self.assertNotIn("copy", guess)
        self.assertIn(source, {action.result for action in actions(target)})
        dataset = Corpus(
            {1: Sentence(source, "a", 1), 2: Sentence(target, "b", 1)}, [(1, 2)], []
        )
        test = questions(dataset, dataset.direct)
        screens = subsets(test, learned, {"now"})
        self.assertEqual(screens["new"], {1, 2})
        self.assertNotIn("new_frame", screens)
        for _, material in controls(learned, learned):
            self.assertEqual(material, learned)

    def test_movement_limits(self) -> None:
        """Keep alternative analyses and reject punctuation or nonminimal changes."""
        self.assertEqual(len(set(moves(("a", "b"), ("b", "a")))), 2)
        self.assertEqual(list(moves(("a", ","), (",", "a"))), [])
        self.assertEqual(list(actions(("a", "a"))), [])
