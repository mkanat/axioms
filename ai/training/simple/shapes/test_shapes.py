# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Run the complete placement procedure on small hand-checked observations."""

from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.simple.shapes.align import Move, choose
from ai.training.simple.shapes.audit import direct, exact_matches
from ai.training.simple.shapes.ballot import Bank, Site
from ai.training.simple.shapes.extend import learn, sites
from ai.training.simple.shapes.observe import load, scan
from ai.training.simple.shapes.rows import bodies, opening, supplied
from ai.training.simple.shapes.write import Writer, compact, movement, visible

ONE = ("lorin", "is", "a", "village", "in", "the", "hills")
TWO = ("lorin", "is", "a", "village", ".", "it", "lies", "in", "the", "hills")


def populate(folder: Path) -> None:
    """Use five rows. Two supply a valid unpaired observation, one a false lead."""
    records = [
        (" ".join(ONE) + " .", " ".join(TWO) + " ."),
        ("terra is a city near the sea .", ""),
        ("", "biran is a city . it lies near the shore ."),
        (
            "a pretty fort stands by a river . some pretty fort stands . it lies by a little lake .",
            "",
        ),
        ("a locked gate stood in their path .", "a gate was locked ."),
    ]
    for k, side in enumerate(("en", "simple")):
        path = folder / f"train.{side}.txt"
        path.write_text("".join(row[k] + "\n" for row in records), encoding="utf-8")


class TestIntervals(unittest.TestCase):
    """Observe how much text is licensed on either side of a movable ending."""

    def test_flanks(self) -> None:
        """Check every allowed width and mark offset against an exhaustive scan."""
        for i, later, n in product(range(4), range(6), range(6)):
            single = ("one",) * n
            target = (*("before",) * i, ".", *("after",) * later)
            a = ("this", "river", "flows", *single, "through", "tiny", "valleys")
            b = ("the", "river", "flows", *target, "through", "tiny", "gardens")
            expected = exact_matches(a, b, ".")
            self.assertEqual(choose(a, b, b.index(".")), expected)
            self.assertEqual(len(expected), 1)
            (anchor,) = expected
            self.assertEqual((anchor.left, anchor.right), (2, 2))
            self.assertEqual(anchor.exchange(a, b, split=True), Move(3, 3 + n, target))
            self.assertFalse(anchor.complete(a, b))

    def test_width(self) -> None:
        """An unobserved width cannot be added to an agreement."""
        for m, n in ((6, 0), (0, 6)):
            a = ("tiny", "river", *("foo",) * m, "strong", "wind")
            b = ("tiny", "river", ".", *("bar",) * n, "strong", "wind")
            self.assertFalse(choose(a, b, 2))

    def test_inverse(self) -> None:
        """A nonempty change of width has different endpoints on the return trip."""
        change = Move(4, 4, (".", "it", "lies"))
        self.assertEqual(change.apply(ONE), TWO)
        self.assertEqual(change.inverse(ONE), Move(4, 7, ()))
        self.assertEqual(change.inverse(ONE).apply(TWO), ONE)
        for m in (None, change, change.inverse(ONE)):
            self.assertEqual(movement(compact(m)), m)
        with self.assertRaises(ValueError):
            Move(2, 1, ()).apply(TWO)

    def test_repeated(self) -> None:
        """Two identical source sites can tie on every available clue."""
        source = ("aa", "bb", "cc", "dd") * 2
        second = ("aa", "bb", ".", "cc", "dd")
        self.assertEqual(len(choose(source, second, 2)), 2)

    def test_segments(self) -> None:
        """Observe the actual final mark and leave an incomplete tail alone."""
        self.assertEqual(bodies(("a", "!", "!", "b"), "!"), (("a",), ()))
        self.assertFalse(opening((ONE,), "!", split=False))
        self.assertFalse(opening(((), ONE), "!", split=True))
        self.assertEqual(opening((TWO[:4], TWO[5:]), ".", split=False), TWO)

    def test_prompt(self) -> None:
        """Use only one complete input and fail on an incorrect number of boundaries."""
        answer = next(
            supplied([("Q0", "Lorin is a village in the hills.")], ".", split=True)
        )
        self.assertEqual(answer.text, ONE)
        with self.assertRaises(ValueError):
            next(supplied([("Q0", "Lorin is a village.")], ".", split=False))


class TestCounts(unittest.TestCase):
    """Keep page identity, independent witnesses and flank signs separate."""

    def test_direction(self) -> None:
        """Changing only the signs changes which insertion the new row requests."""
        a = Site(0, ("village", "a"), ("in", "the"), (), (".", "it", "lies"))
        b = Site(1, ("in", "the"), ("village", "a"), (), (".", "it", "grew"))
        bank = Bank([a, b], ".", split=True)
        self.assertEqual(visible(bank.pick(ONE), ONE), TWO)
        self.assertEqual(bank.compare(ONE, mirror=True).ordered()[0].insert, b.after)
        self.assertEqual(bank.pick(ONE), direct(ONE, [a, b]))

    def test_duplicate(self) -> None:
        """Two copies of the same site cannot beat two independent articles."""
        a = Site(0, ("village", "a"), ("in", "the"), (), (".", "it", "grew"))
        b = a._replace(page=1, after=(".", "it", "lies"))
        rows = [a, a, a, b, b._replace(page=3)]
        bank = Bank(rows, ".", split=True)
        self.assertEqual(visible(bank.pick(ONE), ONE), TWO)
        self.assertEqual(bank.pick(ONE), direct(ONE, rows))

    def test_joint(self) -> None:
        """Marginal agreements on both sides can conceal the absence of a joint site."""
        v = (".", "it", "lies")
        rows = [
            Site(0, ("village", "a"), ("behind",), (), v),
            Site(1, ("mill",), ("in", "the"), (), v),
            Site(2, ("village",), ("in",), (), (".",)),
        ]
        choices = Bank(rows, ".", split=True).compare(ONE)
        self.assertEqual(choices.ordered()[0].insert, (".",))
        self.assertEqual(choices.ordered("across")[0].insert, v)
        self.assertEqual(choices.ordered("prior")[0].insert, v)
        self.assertEqual(choices.ordered("later")[0].insert, v)

    def test_stages(self) -> None:
        """Exclude the seed and require a new, independently observed context."""
        with TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
            folder = Path(temp)
            populate(folder)
            scan(folder, folder)
            data = load(folder)
            self.assertEqual(data.end, ".")
            self.assertEqual(len(data.rows), 1)
            learn(folder, folder)
            extra = list(sites(folder / "extended.tsv", split=True))
            self.assertEqual(
                [(s.page, s.left[0], s.right[0]) for s in extra], [(1, "city", "near")]
            )
            writer = Writer(data, folder, split=True)
            other = ("monte", "is", "a", "city", "near", "the", "beach")
            answers = writer.write(other)
            self.assertIsNone(answers["both"])
            self.assertEqual(answers["extend_both"], Move(4, 4, (".", "it", "lies")))
            restored = Writer(data, folder, split=False).write(TWO)
            self.assertEqual(visible(restored["joint"], TWO), ONE)
            self.assertEqual(restored["cycle"], restored["joint"])
