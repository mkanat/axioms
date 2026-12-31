"""Test blinded assignment, reading, donor substitution and later-page comparisons."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]  # Keep unittest standalone.

from __future__ import annotations

import unittest
from fractions import Fraction

from ai.training.recurrence.ledger import Trial
from ai.training.recurrence.reading.deal import Display, assign, packets, phrase, views
from ai.training.recurrence.reading.panel import Item, choose, confirm, majority, shape
from ai.training.recurrence.reading.ratings import Judgment, replay
from ai.training.recurrence.reading.reuse import Evidence, comparison, following


def sample() -> Trial:
    """Construct a two-word opening returning at offset one."""
    return Trial(
        0,
        7,
        (1, 2, 3, 4, 5, 6, 7),
        (2, 3, 4, 0),
        clear=True,
        data={"w": "2", "sites": "4", "move_vote": "2 1 123 1"},
        fixed={},
        replies={"move": (8, 1, 2, 9, 0)},
    )


class Readings(unittest.TestCase):
    """Exercise controls on a complete and a cut-off return."""

    def test_title(self) -> None:
        """Keep a partial name distinct from the whole title."""
        t = ("moss", "bay")
        self.assertEqual(shape(t, t), "title")
        self.assertEqual(shape(t, (*t, ",", "canada")), "part")
        self.assertEqual(shape((*t, "district"), t), "long")
        self.assertEqual(shape(("bay",), t), "other")

    def test_selection(self) -> None:
        """Reject unsupported slots and keep one position per article regardless of answer."""
        t = sample()
        self.assertFalse(majority(t))
        rows = [
            t,
            t._replace(cut=8),
            t._replace(row=1),
            t._replace(row=2, data={"move_vote": "1 0 1 1"}),
            t._replace(row=3, data={"move_vote": "3 0 3 6"}),
        ]
        ids = ["24", "15", "62", "357"]
        first = choose(rows, ids, "dev", every=True)
        second = choose(
            [r._replace(answer=(1, 2, 0)) for r in reversed(rows)],
            ids,
            "dev",
            every=True,
        )
        self.assertEqual(sorted(i.row for i in first), [0, 1])
        self.assertEqual([i.cut for i in first], [i.cut for i in second])
        with self.assertRaises(ValueError):
            choose(rows, ["a"] * 4, "dev", every=True)

    def test_donor(self) -> None:
        """Allow a shorter donor X and retain its own End."""
        t = sample()
        original = (4, 3, 4, 5, 6, 7, 8, 4, 9)
        self.assertEqual(confirm(t, original, (0, 6, 1, 1)), (8, 4, 9, 0))
        with self.assertRaises(ValueError):
            confirm(t, original, (0, 6, 2, 1))
        with self.assertRaises(ValueError):
            confirm(t, (*original, 3), (0, 6, 1, 1))

    def test_display(self) -> None:
        """Omit a partial return from the marked task even if a full return occurs in the reference."""
        t = sample()
        v = [
            "zero",
            "moss",
            "bay",
            "is",
            "an",
            "enchanting",
            "place",
            "near",
            "northern",
            "lands",
        ]
        item = Item("1", t, 1, {**t.replies, "author": t.answer})
        m = views(item, v, "role")["move"]
        q = views(item, v, "fit")["move"]
        self.assertEqual(m.group(), q.opening)
        self.assertEqual(m.continuation, "northern ⟦ moss bay ⟧ lands <paragraph-end>")
        self.assertEqual(q.continuation, "northern moss bay lands <paragraph-end>")
        short = t._replace(data={"w": "2", "move_vote": "2 0 0 5"})
        part = Item("2", short, 1, {"move": (8, 7, 6, 5, 4, 1), "author": (1, 2, 0)})
        self.assertEqual(list(part.roles()), [("author", 0)])
        with self.assertRaises(ValueError):
            phrase(v, part.proposals["move"], 5, 2)

    def test_packets(self) -> None:
        """Prevent a reader from seeing the same opening twice."""
        displays = {
            Display(f"open {i}", f"option {j}") for j in range(6) for i in range(4)
        }
        batches = assign(displays, "fita", 6)
        for b in batches.values():
            self.assertEqual(len({d.opening for d in b}), 4)
        order = sorted(displays, reverse=True)
        self.assertEqual(batches, assign(set(order), "fita", 6))
        self.assertNotEqual(batches["fita00"], assign(displays, "fitb", 6)["fitb00"])
        with self.assertRaises(ValueError):
            assign(displays, "fita", 5)

    def test_shared(self) -> None:
        """Assign duplicate text exactly two readings and reject altered ledgers."""
        d = Display("open", "proposal")
        rows = [{"move": d, "donor": d}, {"author": d}]
        entries = "".join(
            f"{b}\t001\t{t.key()}\tA\n"
            for b, tasks in packets(rows, "dev", "fit")
            for t in tasks
        )
        vote = replay(rows, "dev", "fit", entries)[d]
        self.assertTrue(vote.accepts())
        self.assertTrue(vote.formed())
        mixed = Judgment(vote.codes, "MA")
        self.assertTrue(mixed.formed())
        self.assertFalse(mixed.accepts())
        self.assertEqual(mixed.common(), "?")
        for error in (
            "",
            entries * 2,
            entries.replace("001", "002"),
            entries.replace("\tA", "\tZ"),
            entries.replace(d.key(), "wrong"),
        ):
            with self.assertRaises(ValueError):
                replay(rows, "dev", "fit", error)


class Later(unittest.TestCase):
    """Compare later occurrences with and without matched origins."""

    def test_neighbors(self) -> None:
        """Keep overlapping occurrences and reject partial matches."""
        self.assertEqual(following(("a", "a", "a", "b"), ("a", "a")), {"a", "b"})
        self.assertEqual(following(("ba", "c", "a"), ("a",)), set())

    def test_expectation(self) -> None:
        """Use each recipient once and retain repeated votes from different pages."""
        t = sample()
        i = Item("24", t, 2, t.replies)
        j = i._replace(page="25", t=t._replace(visible=(1, 2, 7, 4, 5, 6, 7)))
        a = Evidence(i, set(), set(), 2, "lake", set(), {"hill"}, {"lake"})
        b = a._replace(item=j, lead=set(), y="hill", body={"lake"})
        c = b._replace(item=j._replace(page="26"), body={"hill"})
        self.assertEqual(
            comparison([a, b, c], whole=False, joined=False),
            (3, 2, 3, 2, Fraction(1)),
        )
        self.assertEqual(
            comparison([a, b, c], whole=True, joined=False), (3, 2, 2, 1, Fraction(1))
        )
        self.assertEqual(
            comparison([a, b, c], whole=False, joined=True), (3, 2, 2, 1, Fraction(1))
        )


if __name__ == "__main__":
    unittest.main()
