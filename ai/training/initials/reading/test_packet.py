"""Check selection, concealment, independent reading and strict input validation."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]  # Use only unittest.

from __future__ import annotations

import unittest

from ai.training.initials.novel import Location
from ai.training.initials.reading.packet import Display, choose, divide, packets
from ai.training.initials.reading.rate import Votes, read
from ai.training.initials.reading.verify import Mark, parse
from ai.training.initials.scan import Example
from ai.training.initials.score import Row


def opportunity(
    page: str, row: int, after: str, short: str = "NSW", flag: str = "1"
) -> Row:
    """Put an arbitrary continuation behind the same visible opening."""
    return Row(
        Example(row, 3, ("North", "Sea", "Whales"), (after, ")")),
        Location(page, row, 3, ()),
        {"pair.#prefer": flag, "revised": short},
    )


class BlindReading(unittest.TestCase):
    """Use tiny packets with overlapping proposals."""

    def test_selection(self) -> None:
        """A reference cannot affect admission or which position a page contributes."""
        rows = [opportunity("page", i, "actual") for i in range(7)]
        rows.extend(
            [
                opportunity("skip", 7, "ABC", flag="0"),
                opportunity("old", 8, "BC", short="AAA"),
                opportunity("other", 9, "DD"),
            ]
        )
        count, final = choose(rows, {"AAA"})
        self.assertEqual(count, 8)
        self.assertEqual({r.location.page for r in final}, {"page", "other"})
        self.assertEqual(len(final), 2)
        other = choose(
            [
                r._replace(example=r.example._replace(later=("NSW", ")")))
                for r in reversed(rows)
            ],
            {"AAA"},
        )
        self.assertEqual([r.location for r in final], [r.location for r in other[1]])

    def test_assignment(self) -> None:
        """Even a repeated opening with eight alternatives reaches separate sessions."""
        items = {
            Display((w, "Bay"), str(i))
            for i in range(8)
            for w in ("Gold", "Good", "Old")
        }
        a = divide(items, "a", 8)
        ordered = sorted(items, reverse=True)
        independent = set(ordered)
        self.assertEqual(a, divide(independent, "a", 8))
        b = divide(items, "b", 8)
        self.assertNotEqual(list(a.values()), list(b.values()))
        self.assertEqual({d for packet in a.values() for d in packet}, items)
        for packet in a.values():
            self.assertEqual(len(packet), len({d.left for d in packet}))
        with self.assertRaises(ValueError):
            divide(items, "a", 7)

    def test_plaintext(self) -> None:
        """Each quote and apostrophe must retain its own position."""
        d = Display(("'", "'", "Blue", "Ship"), "BS )")
        self.assertEqual(d.line(1), "001\t[1]' [2]' [3]Blue [4]Ship (\tBS )\n")
        self.assertEqual(parse(d.line(1), "001\tA\t3\n"), [Mark("A", 3)])
        for bad in ("", "001\tA\t5", "002\tA\t3", "001\tY\t3", "001\tA\t3\n001\tA\t3"):
            with self.assertRaises(ValueError):
                parse(d.line(1), bad)
        for ending in (
            '" in',
            "bs )",
            "A )",
            "B8 )",
            "BS ,",
            "BSQERTYU )",
            "ÄÉ )",
            "<paragraph-end>",
        ):
            probe = Display(d.left, ending)
            self.assertFalse(probe.short())
            with self.assertRaises(ValueError):
                parse(probe.line(1), "001\tA\t3")

    def test_two_votes(self) -> None:
        """Distinguish local acceptance from agreement on a named unit."""
        x = Votes(Mark("A", 2), Mark("M", 2))
        self.assertFalse(x.accepted())
        self.assertEqual(x.start(), 2)
        self.assertFalse(x.named())
        y = Votes(Mark("A", 2), Mark("A", 1))
        self.assertTrue(y.accepted())
        self.assertFalse(y.named())
        self.assertTrue(Votes(Mark("A", 1), Mark("A", 1)).named())

    def test_assignment_digest(self) -> None:
        """Reject missing, changed and duplicate assignments before scoring."""
        items = {
            Display(("Sea", "Whales"), "SW )"),
            Display(("Sea", "Whales"), "the old"),
        }
        text = "".join(
            f"{code}\t{j:03}\t{d.digest()}\tA\t0\n"
            for code, part in packets(items, "dev")
            for j, d in enumerate(part, 1)
        )
        self.assertEqual(len(read(items, "dev", text)), 2)
        for changed in ("X" + text, text + text, text[text.index("\n") + 1 :]):
            with self.assertRaises(ValueError):
                read(items, "dev", changed)
