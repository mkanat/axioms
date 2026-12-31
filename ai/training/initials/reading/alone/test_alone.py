"""Exercise the independent readings made without a proposed continuation."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]  # Use only unittest.

from __future__ import annotations

import unittest

from ai.training.initials.inventory import project
from ai.training.initials.reading.alone.compare import Match, compare, proposals, run
from ai.training.initials.reading.alone.pack import packets, read, render, tag
from ai.training.initials.reading.alone.verify import Choice, parse
from ai.training.initials.reading.packet import Case, Display
from ai.training.initials.reading.rate import Votes
from ai.training.initials.reading.span import relation
from ai.training.initials.reading.verify import Mark
from ai.training.initials.write import Choice as Pattern


def case(page: str, name: str, actual: str = "HS )") -> Case:
    """Construct two identical hints with unrelated answers by varying actual."""
    left = ("near", "the", name, "High", "School")
    ends = {
        "prefer": name[0] + "HS )",
        "equal": "HS )",
        "skip": name[0] + "HS )",
        "literal": "in the",
        "author": actual,
    }
    return Case(
        page,
        1,
        5,
        3,
        clear=True,
        choices={k: Display(left, value) for k, value in ends.items()},
    )


class Alone(unittest.TestCase):
    """Check concealment, spelling, positions and handling of missing responses."""

    def test_design(self) -> None:
        """Never show the same opening twice or include candidate letters."""
        rows = [case(str(i), f"North{i}") for i in range(73)]
        repeated = case("73", "North22", "a village")
        tasks = list(packets(rows))
        self.assertEqual(tasks, list(packets([repeated, *reversed(rows)])))
        orders = [
            [hint for code, hints in tasks if code.startswith(k) for hint in hints]
            for k in "ab"
        ]
        self.assertNotEqual(*orders)
        for order in orders:
            self.assertEqual(len(order), 73)
            self.assertEqual(len(set(order)), 73)
        self.assertEqual(
            render([repeated.choices["author"].left]),
            "001\t[1]near [2]the [3]North22 [4]High [5]School (\n",
        )

    def test_position(self) -> None:
        """Admit a name without a spelling, but never a spelling without a name."""
        prompt = render([("East", "Side")])
        for v in (Choice(0, "-"), Choice(1, "-"), Choice(1, "ES"), Choice(2, "XY")):
            self.assertEqual(parse(prompt, f"001\t{v.start}\t{v.spelling}"), [v])
        for bad in (
            "0 ES",
            "3 ES",
            "-1 -",
            "1 ABc",
            "1 ÄB",
            "1 2B",
            "1 E",
            "1 ABCDEFGH",
        ):
            with self.assertRaises(ValueError):
                parse(prompt, "001\t" + bad.replace(" ", "\t"))

    def test_saved(self) -> None:
        """Validate assignment independently of response contents."""
        rows = [case("1", "North"), case("2", "South")]
        text = "".join(
            f"{code}\t{i:03}\t{tag(hint)}\t3\t-\n"
            for code, hints in packets(rows)
            for i, hint in enumerate(hints, 1)
        )
        self.assertEqual(len(read(rows, text)), 2)
        for bad in ("X" + text, text[1:], text + text, text[text.index("\n") + 1 :]):
            with self.assertRaises(ValueError):
                read(rows, bad)

    def test_consecutive(self) -> None:
        """Skips can include punctuation, capitalized words or other Masses."""
        words = ("of", "North", "And", "West", ",", "Hall")
        self.assertEqual(run(words, set()), Choice(0, "-"))
        self.assertEqual(run(words, {","}), Choice(2, "NAWH"))
        self.assertEqual(run(words, {",", "And", "of", "Hall"}), Choice(2, "NWH"))
        self.assertEqual(run(("North",) * 8, set()), Choice(0, "-"))
        self.assertEqual(
            run(("North",) + (",",) * 9 + ("Hall",), {","}), Choice(0, "-")
        )

    def test_agreement(self) -> None:
        """Keep a start disagreement even if the readers suggest identical letters."""
        row = case("1", "North")
        pattern = project(row.choices["prefer"].left, set()).simple
        guesses = proposals(row, set(), {pattern: Pattern(2, 1, "11")})
        self.assertEqual(guesses["skip"], Choice(3, "NHS"))
        self.assertEqual(guesses["equal"], Choice(4, "HS"))
        self.assertEqual(guesses["author"], Choice(0, "HS"))
        shown = Votes(Mark("A", 3), Mark("A", 3))
        r = Match(row, shown, (Choice(3, "HS"), Choice(4, "HS")), guesses)
        self.assertEqual(r.reference(), Choice(0, "HS"))
        self.assertEqual(compare(guesses["equal"], r.reference()), (False, True, False))
        blank = Choice(0, "-")
        self.assertEqual(compare(blank, blank), (False, False, False))
        self.assertEqual(compare(Choice(3, "-"), Choice(3, "-")), (True, False, False))

    def test_empty(self) -> None:
        """A literal fallback has no position-based abbreviation credit."""
        row = case("1", "North")
        c = row.choices
        c["equal"] = c["literal"]
        self.assertEqual(proposals(row, set(), {})["equal"], Choice(0, "-"))
        c["skip"] = c["literal"]
        with self.assertRaises(ValueError):
            proposals(row, set(), {})

    def test_span(self) -> None:
        """A later positive start chooses a shorter name with the same end."""
        self.assertEqual(relation(4, 2), "shorter")
        self.assertEqual(relation(2, 4), "longer")
        self.assertEqual(relation(2, 2), "equal")
        self.assertEqual(relation(2, 0), "unknown")
