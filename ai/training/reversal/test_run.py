"""Check the transformation and the case boundaries on small observed rows."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library test suite.

from __future__ import annotations

import itertools
import tempfile
import unittest
from pathlib import Path

from ai.training.reversal.boundary import find, tokens
from ai.training.reversal.discover import Evidence, Rule, discover
from ai.training.reversal.edge import edges
from ai.training.reversal.panel import edits, sentence
from ai.training.reversal.prefix import Marker, Observations, prompts
from ai.training.reversal.run import (
    Shift,
    attest,
    candidates,
    exposure,
    rewrite,
    sources,
    variants,
)

RULE = Rule("m", "n", "p")


class ReversalTests(unittest.TestCase):
    """Use invented markers in place of the learned connecting words."""

    def test_discover(self) -> None:
        """Give each pair one vote even if a competing pair occurs repeatedly."""
        rows = [
            "p wide m Zebra e",
            "y Zebra n wide j",
            "p small m Coil r",
            "g Coil n small t",
        ]
        rows.extend(["a fun i Jay z", "g Jay q fun p"] * 8)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "text"
            path.write_text("\n".join(rows), encoding="utf-8")
            self.assertEqual(discover(path, {"p", "n", "m", "q", "i"}), RULE)

    def test_reciprocal(self) -> None:
        """Recover the original when applying the reverse transformation."""
        for width in range(1, 4):
            parts = ("Red", "Green", "Gold")[:width]
            for forward in (True, False):
                shift = Shift("abc", parts, forward)
                first = list(shift.original(RULE))
                observed = list(sources(first, RULE, set()))
                self.assertEqual(observed, [(shift, 0, True)])
                moved = list(shift.alternatives(RULE)[0])
                reverse = Shift("abc", parts, not forward)
                self.assertEqual(
                    list(sources(moved, RULE, set())), [(reverse, 0, True)]
                )
                self.assertEqual(list(reverse.alternatives(RULE)[0]), first)
        self.assertFalse(
            list(
                sources(["p", "abc", "m", "Red", "Green", "Gold", "Blue"], RULE, set())
            )
        )

    def test_attest(self) -> None:
        """Compare the targeted search to a brute-force search on all proposed spans."""
        options = set()
        for forward, width in itertools.product((True, False), (1, 2, 3)):
            for y in itertools.product(("A", "B"), repeat=width):
                item = Shift("x", y, forward)
                options.update(item.alternatives(RULE))
                options.add(item.original(RULE))
                options.add(item.one(RULE))
        proposed = sorted(options)[::3]
        observed = [("q", *words, "Z") for words in proposed]
        observed.extend([("p", "x", "m"), ("A", "A", "Q")])
        actual = {
            words[i:j]
            for words in observed
            for j in range(1, len(words) + 1)
            for i in range(j)
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "text"
            path.write_text(
                "\n".join(" ".join(row) for row in observed), encoding="utf-8"
            )
            self.assertEqual(attest(path, options, RULE), actual & options)

    def test_source_priority(self) -> None:
        """Count joint paragraph membership exactly once and distinguish controls."""
        rows = ["p x j Alpha x", "p x m Alpha Beta", "p x m Alpha", "p x j Tau"]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "text"
            path.write_text("\n".join(rows), encoding="utf-8")
            cases = candidates(path, RULE, {"j"})
            single = Shift("x", ("Alpha",), forward=True)
            control = Shift("x", ("Tau",), forward=True)
            self.assertTrue(cases[single])
            self.assertFalse(cases[control])
            evidence = exposure(path, cases, RULE, {"j"})
            self.assertEqual(evidence.left["x"], 4)
            self.assertEqual(evidence.both[("x", ("Alpha",))], 3)
            self.assertEqual(evidence.band(single), (3, 2, 2))

    def test_sentence(self) -> None:
        """Do not take a later stop or move only part of the selected run by accident."""
        text = ["z", ".", "we", "need", "p", "x", "m", "Blue", "Jay", ".", "r"]
        self.assertEqual(sentence(text, 4), (text[2:10], 2))
        self.assertIsNone(sentence(text[:9], 4))
        item = Shift("x", ("Blue", "Jay"), forward=True)
        proposed = edits(item, RULE)
        self.assertEqual(proposed["both"], ("Blue", "Jay", "n", "x"))
        self.assertEqual(proposed["one"], ("Blue", "n", "x", "Jay"))

    def test_inside_mass(self) -> None:
        """Only a final match splits and the threshold is inclusive."""
        self.assertEqual(
            tokens(["Mal", "Mi", "Mo", "l", "ll"], "l"),
            ["Ma", "l", "Mi", "Mo", "l", "l", "l"],
        )
        table = Evidence()
        self.assertFalse(table.choices("X")["switch"])
        table.count["X"] = 10
        table.before["X"] = 1
        self.assertTrue(table.choices("X")["switch"])
        self.assertFalse(table.choices("X")["reflected"])
        table.count["X"] = 11
        self.assertFalse(table.choices("X")["switch"])

    def test_case(self) -> None:
        """Compare case-sensitive and folded five-Mass queries on both boundaries."""
        words = Shift("box", ("Fox", "Hill"), forward=False)
        outside = Shift("song", ("New", "Fall"), forward=False)
        lines = [
            "p box m fox hill is fine",
            "New p song m Fall",
            "p song m",
            "New Fall",
            "q New p song m fall .",
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "phrases"
            path.write_text("\n".join(lines), encoding="utf-8")
            folded, exact = find(path, RULE, {words, outside})
            self.assertEqual(
                folded, {words.alternatives(RULE)[0]: 0, outside.one(RULE): 1}
            )
            self.assertEqual(exact, {outside.one(RULE)})

    def test_novelty_variants(self) -> None:
        """A case change or missing outer Mass can hide earlier words."""
        core = ("box", "m", "Fox")
        full = ("p", *core)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "rows"
            path.write_text(
                "box m Fox .\nP box m FOX\np\nbox m Fox\n", encoding="utf-8"
            )
            exact, folded = variants(path, {full, core})
            self.assertEqual(exact, {core})
            self.assertEqual(folded, {("p", "box", "m", "fox"), ("box", "m", "fox")})

    def test_boundary_transfer(self) -> None:
        """A new observation of a signed position can change the span to move."""
        table = Evidence()
        test = "Alpha Wing n desk ."
        self.assertEqual(
            list(rewrite(test, RULE, set(), table)), ["p desk m Alpha Wing ."]
        )
        table.count["Alpha"] = 5
        table.before["Alpha"] = 1
        self.assertEqual(
            list(rewrite(test, RULE, set(), table)), ["Alpha p desk m Wing ."]
        )
        self.assertFalse(list(rewrite("a desk m Wing .", RULE, set(), table)))

    def test_edges(self) -> None:
        """The same right origin can follow both shapes without the pair agreeing."""
        observations = [
            "p desk m Red !",
            "Red n desk !",
            "p lamp m Blue ?",
            "Blue n table ?",
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "rows"
            path.write_text("\n".join(observations), encoding="utf-8")
            table = edges(RULE, set(), path)
            self.assertEqual(table["Same pair"], {"!"})
            self.assertEqual(table["Any pair"], {"!", "?"})

    def test_observed_and_transferred(self) -> None:
        """Require the whole apparent suffix to be new, and break direct ties only."""
        table = Observations()
        for text in [
            "p bell m Orange Rod p bell m Orange Rod",
            "Gray Blue n drum",
            "Blue n bell",
            "p bell m Blue",
            "p rose m Blue",
            "p drum k Orange Rod",
        ]:
            table.observe(text.split(), RULE, {"k"})
        self.assertEqual(table.exchange[("Orange", "Rod")]["bell"], 1)
        new = table.answers(("Orange", "Rod"))
        self.assertEqual(new["Direct"], set())
        self.assertEqual(new["Direct then exchange"], {"bell"})
        self.assertEqual(new["Other"], {"drum"})
        known = table.answers(("Blue",))
        self.assertEqual(known["Direct"], {"drum", "bell"})
        self.assertEqual(known["Direct then exchange"], {"bell"})
        self.assertEqual(known["Unseen exchange"], {"rose"})

    def test_hidden_suffix(self) -> None:
        """Neither a future token nor its absence should change a selected origin."""
        tails: list[list[str]] = [[], ["X"], ["drum"], [".", "!"]]
        for suffix in tails:
            row = ["old", "Blue", "Rod", "n", *suffix]
            self.assertEqual(list(prompts(row, RULE, set())), [(("Blue", "Rod"), 4)])

    def test_marker_controls(self) -> None:
        """Vary the ranking alone, then vary the eligible words at the same Y."""
        table = Observations()
        common = {"often"}
        for row, copies in [
            ("Cloud n often", 8),
            ("Cloud n Upper", 7),
            ("Cloud n .", 6),
            ("Cloud n drum", 4),
            ("Blue n drum", 1),
            ("Blue n bell", 1),
            ("Cloud n pond", 3),
            ("Cloud n apple", 3),
            ("Cloud n lamp", 2),
            ("p bell m Blue", 4),
            ("p desk m Blue", 3),
            ("p lamp m Blue", 1),
        ]:
            for _ in range(copies):
                table.observe(row.split(), RULE, common)
        marker = Marker(table.marker, common)
        answers = table.answers(("Blue",), marker)
        self.assertEqual(answers["Direct"], {"bell", "drum"})
        self.assertEqual(answers["Direct then exchange"], {"bell"})
        self.assertEqual(answers["Marker tie or fallback"], {"drum"})
        self.assertEqual(answers["Unseen exchange"], {"desk"})
        self.assertEqual(answers["Unseen exchange candidates by marker"], {"lamp"})
        self.assertEqual(answers["Unseen eligible marker"], {"pond", "apple"})
        unknown = table.answers(("Fox",), marker)
        self.assertEqual(unknown["Marker tie or fallback"], {"often"})
        self.assertEqual(unknown["Unseen eligible marker"], {"drum"})
        self.assertEqual(unknown["Unseen exchange candidates by marker"], set())
