# ruff: file-ignore[pytest-unittest-assertion]
"""Test signed positions without supplying English neighbor choices."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from typing import ClassVar, override

from ai.training.revisions.movement.data import Observation, Pair, Pieces, Reference
from ai.training.revisions.movement.frames import END, START
from ai.training.revisions.movement.neighbor.check import compare
from ai.training.revisions.movement.neighbor.construct import arrange
from ai.training.revisions.movement.neighbor.moving import Changes, Source
from ai.training.revisions.movement.neighbor.positions import (
    Answers,
    Letters,
    Positions,
    collect,
    marks,
)
from ai.training.revisions.movement.neighbor.scope import Request, truthful
from ai.training.revisions.movement.neighbor.width import WIDTHS, Matrix, Openings, Site

PAIR = ("red", "blue")
OLD = ("a", "red", "little", "Copper", "Town", "bird")
REF = Reference(1, 2, 3, 4)


def sample(folder: Path) -> Changes:
    """Repeat one competing pair on many sites of a single page."""
    source = folder / "observations"
    with source.open("w", encoding="utf-8") as f:
        for i, name in enumerate(("Hollow", "Pine", "Mint", "Hollow")):
            print(
                f"{i + 1}\t1\t{i}\t{i}\t1\t1\ta\tbird\tred\tlittle\t\t{name}\t\tblue\t\t",
                file=f,
            )
        print("1\t1\t1\t1\t2\t2\ta red\tbird\t\tlittle\t\tOak\t\t\t\t", file=f)
        for i in range(7):
            print(
                f"5\t1\t1\t1\t{i}\t{i}\t\t\tgreen\ttiny\t\t{name}\t\tblack\t\t",
                file=f,
            )
        print("6\t1\t1\t1\t0\t0\t\t\t\teast\tby\twest\t\t\tin\t", file=f)
    return Changes(source)


class Displacement(unittest.TestCase):
    """Generate old-only questions and show which pages informed each later decision."""

    folder: ClassVar[Path]
    changes: ClassVar[Changes]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Generate a tiny training corpus without supplying the two colors as answers."""
        cls.folder = Path(cls.enterClassContext(tempfile.TemporaryDirectory()))
        cls.changes = sample(cls.folder)

    def test_discover(self) -> None:
        """A repeated temptation on one page cannot win over four different pages."""
        c = self.changes
        self.assertEqual(c.label, PAIR)
        self.assertEqual(c.excluded, set(range(1, 7)))
        self.assertEqual(c.task.active, {("little",)})
        (s,) = c.ask(OLD)
        self.assertEqual((s.at, s.x, s.y), (1, ("little",), ("Copper",)))
        self.assertEqual((s.votes, s.total, s.same, s.seen_y), (4, 5, 0, False))
        self.assertEqual((s.prior, s.exact), (1, 1))
        (s,) = c.ask((*OLD[:3], "Oak", *OLD[4:]))
        self.assertEqual((s.prior, s.exact), (1, 0))
        self.assertFalse(list(c.ask(("red", "little", "copper"))))
        self.assertFalse(list(c.ask(("red", "little"))))

    def test_stable(self) -> None:
        """Unchanged neighboring Masses remain visible to the observer."""
        p = Pieces((), ("X",), (), ("Y",), (), (), (), ())
        e = Observation(REF, 2, 2, ("a", "red"), (), p)
        self.assertEqual(
            Source.from_event(e),
            Source(1, ("X",), ("Y",), (START, "a"), (END,), "red", "red"),
        )
        self.assertIsNone(Source.from_event(e._replace(left=())))
        self.assertIsNone(Source.from_event(e._replace(parts=p._replace(n=("X",)))))

    def test_independent(self) -> None:
        """A page contributes once for a given signed position, even with repetition."""
        rows = {
            1: "blue Will",
            6: "blue Missing",
            7: "blue Friend little",
            8: "blue Copper red Copper red Copper",
            9: "blue Tree COPPER red ",
            10: "red Apple",
        }
        file = self.folder / "rows"
        file.write_text(
            "".join(f"{n}\t1\t0\t0\t{x}\tblue Held\n" for n, x in rows.items()),
            encoding="utf-8",
        )
        out = self.folder / "reported"
        collect(file, self.changes, out)
        t = Positions(out)
        for w in ("will", "missing", "friend", "held"):
            self.assertNotIn(w, t.rows)
        self.assertEqual(t.rows["copper"], (1, 1, 2, 0, 0, 1))
        self.assertEqual(t.ask("Copper").mirror, 0)
        self.assertEqual(t.ask("Copper").older, 1)
        self.assertEqual(t.ask("Tree").direct, 1)

    def test_order(self) -> None:
        """Exact neighbor choice and exact width can succeed and fail separately."""
        (s,) = self.changes.ask(OLD)
        reply = Answers(*([1] * 8))
        r = Request(0, 1, 1, 1, (1, 2))
        for n in (1, 2):
            for i, w in enumerate(PAIR):
                new = ("a", w, *OLD[3 : 3 + n], "little", *OLD[3 + n :])
                pair = Pair(REF, OLD, new)
                trial = compare(0, pair, s, self.changes, reply)
                self.assertEqual(trial.hits[i], n == 1)
                self.assertEqual(trial.hits, trial.full)
                self.assertFalse(trial.kept)
                answer = truthful(pair, r, PAIR)
                self.assertEqual(answer.both, {n})
                self.assertEqual(answer.chosen, {n} if i else set())
                self.assertEqual(answer.chosen, answer.exact)


class Parts(unittest.TestCase):
    """Cross spelling and word boundaries in predictable directions."""

    def test_prefix(self) -> None:
        """Prefix evidence excludes the exact spelling, even at a longer width."""
        self.assertEqual(marks("ha-lt"), "ha")
        self.assertEqual(marks("äßen"), "äßen")
        t = Letters()
        t.add("cloud", 1)
        t.add("clout", 1)
        t.add("clove", -1)
        self.assertEqual(t.decide("close", 0), (1, 3))
        self.assertEqual(t.decide("clout", 1), (0, 0))
        t.add("clay", -1)
        self.assertEqual(t.decide("cloud", 1), (-1, 2))
        t.add("coast", 1)
        self.assertEqual(t.decide("cloud", 1, width=1), (0, 0))

    def test_starts(self) -> None:
        """Require the same right anchor. Only the final word may grow by prefix."""
        probe = ("Little", "Rock", "Runner", "Today")
        o = Openings([Site(0, 1, ("x",), probe, 1, 1)])
        o.add(("Little", "Rock", "Runner", "Today", "maybe"), {"yes"})
        self.assertEqual(o.widths(probe), (4, 1, 1))
        o.add(("Their", "Little", "Rock", "yes"), {"yes"})
        self.assertEqual(o.widths(probe), (4, 2, 2))
        o.add(("Little", "Rock", "Runn", "yes"), {"yes"})
        self.assertEqual(o.widths(probe), (4, 2, 3))

    def test_return(self) -> None:
        """Moving X changes what follows it. Compare exact direction and unbound Z."""
        s = Site(0, 1, ("little",), ("Copper", "Town", "bird", "nest"), 1, 0)
        t = Matrix([s])
        t.opening.add(("Copper", "Town", "above"), {"above"})
        t.meeting.add(["a", "little", "bird", "nest"])
        t.meeting.add(["Town", "bird", "little"])
        for _ in range(3):
            t.add(["a", "Town", "bird", "nest"], PAIR)
        t.add(["a", "Town", "bird", "lane"], PAIR)
        scores = dict(zip(WIDTHS, t.lengths(s), strict=True))
        self.assertEqual(scores["learned"], 1)
        self.assertEqual(scores["cap_related"], 2)
        self.assertEqual(scores["next_pair"], 2)
        self.assertEqual(scores["only_witness"], 2)
        self.assertEqual(scores["prior_pair"], 1)
        self.assertEqual(scores["loose_pair"], 1)
        self.assertEqual(scores["relative_pair"], 2)
        t.meeting.add(["little", "Town", "bird"])
        t.meeting.add(["little", "Town", "bird"])
        prior = dict(zip(WIDTHS, t.lengths(s), strict=True))
        self.assertEqual(prior["next_pair"], 1)
        self.assertEqual(prior["only_witness"], 1)
        self.assertEqual(prior["prior_pair"], 1)
        self.assertEqual(prior["relative_pair"], 1)

    def test_widths(self) -> None:
        """An unrelated query cannot change any count entering our own query."""
        site = Site(0, 1, ("little",), OLD[3:], 1, 1)
        distractor = site._replace(tail=("Town", "Banana", "Copper"))
        self.assertEqual(
            arrange(OLD, site, "blue", 2),
            ("a", "blue", "Copper", "Town", "little", "bird"),
        )
        first, both = Matrix([site]), Matrix([site, distractor])
        rows = [("blue", "Copper", "Town")] * 3 + [
            ("red", "Copper", "River"),
            ("Copper", "Low"),
            ("Copper", "Pond"),
            ("My", "Town"),
            ("Their", "Town"),
            ("A", "Town"),
            ("Town",),
        ]
        for row in rows:
            for t in (first, both):
                t.add(row, PAIR)
        self.assertEqual(first.lengths(site), both.lengths(site))
        before = dict(zip(WIDTHS, first.lengths(site), strict=True))
        self.assertEqual(before["capitals"], 2)
        self.assertEqual(before["relative"], 2)
        self.assertEqual(before["other"], 1)
        self.assertEqual(before["either"], 1)
        self.assertEqual(before["reversed"], 1)
        self.assertEqual(before["expanded"], 2)
        reverse = site._replace(letter=0)
        after = dict(zip(WIDTHS, first.lengths(reverse), strict=True))
        self.assertEqual(after["relative"], before["other"])
        self.assertEqual(after["other"], before["relative"])
