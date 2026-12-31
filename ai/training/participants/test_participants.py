"""Small tests for literal discovery, transfer, continuation and blinded readings."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library tests.

from __future__ import annotations

import re
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.participants import (
    complete,
    cross,
    discover,
    panel,
    recheck,
    scope,
    variation,
    vary_read,
)
from ai.training.participants.extract import OUT, intervals
from ai.training.participants.positions import (
    START,
    Edges,
    Positions,
    flanks,
    unordered,
)
from ai.training.participants.rewrite import example, sentence
from ai.training.participants.trace import Hit


def fixture() -> Positions:
    """Use invented spellings in all the positions, including both markers."""
    order = discover.Order(b"la", b"po", Counter({b"viz": 1}), Counter())
    p = Positions(order, b"iz", Edges(), Edges())
    p.before.add(START, START)
    p.before.add(b".", b".")
    p.after.add(b".", b".")
    p.after.add(b"fu", b"fu")
    p.observe((b"U", b"viz", b"V"))
    p.observe((b"V", b"la viz po", b"U"))
    p.observe((b"E", b"tam", b"F"))
    p.observe((b"G", b"la tam po", b"H"))
    return p


class Alignments(unittest.TestCase):
    """Test the exact intervals, directions and distinct-support counts."""

    def test_collection(self) -> None:
        """Measure byte offsets, including after multibyte symbols."""
        line = "É . North One la viz po South Two .".encode()
        (part,) = intervals(line)
        self.assertEqual(part.left, b"North One")
        self.assertEqual(part.right, b"South Two")
        self.assertEqual(line[part.start : part.stop], part.show())
        self.assertEqual(flanks(line, part), (b".", b"."))
        self.assertEqual(len(list(intervals(b"A one two three four five B and C"))), 2)
        for rejected in (
            b"A . foo B",
            b"A one two three four five six B",
            b"A B C D E abc F",
            b"X ab X",
            b"x ab Y",
        ):
            self.assertEqual(list(intervals(rejected)), [])

    def test_join(self) -> None:
        """A repeated pair cannot overwhelm two different middles."""
        lines = [
            b"A viz B",
            b"B la viz po A",
            b"B la viz po A",
            b"A la viz po B",
            b"C tam D",
            b"D la tam po C",
            b"B viz extra A",
            b"D viz extra C",
            b"C viz D",
            b"E viz F",
            b"F viz extra E",
        ]
        OUT.mkdir(exist_ok=True, parents=True)
        with TemporaryDirectory(dir=OUT) as d:
            source, output = Path(d) / "in.tsv", Path(d) / "out.tsv"
            with source.open("wb") as dest:
                for i, line in enumerate(lines):
                    (span,) = intervals(line)
                    dest.write(
                        b"%d\t0\t%d\t%s\t%s\t%s\n"
                        % (i, len(line), span.left, span.inside, span.right)
                    )
            ranked = discover.orders(discover.join(source, output))
            self.assertEqual(discover.read_orders(output), ranked)
            self.assertEqual(ranked[0].display(), "la _ po")
            self.assertEqual(ranked[0].score(), (2, 2))
            self.assertEqual(ranked[0].contrast(), (1, 2))
            self.assertEqual(ranked[1].score(), (1, 3))

    def test_reassign(self) -> None:
        """A nonzero rotation preserves the columns on distinct endpoints."""
        pairs = [(b"X", b"U"), (b"Y", b"V"), (b"Z", b"W")]
        self.assertEqual(recheck.reassign(b"tam", pairs, 0), set(pairs))
        moved = recheck.reassign(b"tam", pairs, 1)
        self.assertTrue(moved.isdisjoint(pairs))
        self.assertEqual({x for x, _ in moved}, {x for x, _ in pairs})
        self.assertEqual({y for _, y in moved}, {y for _, y in pairs})

    def test_groups(self) -> None:
        """Keep literal, joint, spelling-only and arbitrary evidence separate."""
        p = fixture()
        self.assertEqual(
            [p.group(w) for w in [b"viz", b"tam", b"riz", b"zi"]],
            ["linked", "separate", "letters", "other"],
        )
        self.assertEqual(p.origin(b"la tam po"), (True, b"tam"))
        self.assertIsNone(p.origin(b"la tam po po"))
        self.assertIsNone(p.origin(b"la po"))
        self.assertIsNone(p.origin(b"po tam la"))
        self.assertIn(unordered(b"V", b"U"), p.pairs)

    def test_distinct_documents(self) -> None:
        """Different rows in the same book give no different-book credit."""
        t = (b"X", b"viz", b"Y")
        r = (b"Y", b"viz", b"X")
        c = cross.check(
            fixture(), t, {t: [1], r: [3]}, {t: [2], r: [4]}, {1: 7, 2: 7, 3: 8, 4: 9}
        )
        self.assertEqual((c["interior"], c["interior_diff"]), (1, 0))
        self.assertEqual((c["swap_diff"], c["exchange_diff"]), (1, 1))


class Construction(unittest.TestCase):
    """Test direction, the controls and the outside of the operation."""

    def test_edits(self) -> None:
        """Change both parts together, each alone and the inverse."""
        p = fixture()
        line = b"Tail . North One tam South fu now . Tail ."
        (part,) = intervals(line)
        s = example(p, 3, line, part)
        self.assertIsNotNone(s)
        if not s:
            return
        self.assertTrue(scope.compact(p, s))
        self.assertEqual(s.stratum(), "separate")
        self.assertEqual(s.display(p, "only_swap"), "South tam North One fu now .")
        self.assertEqual(
            s.display(p, "only_words"), "North One la tam po South fu now ."
        )
        new = s.display(p, "both")
        self.assertEqual(new, "South la tam po North One fu now .")
        (reverse,) = intervals(new.encode())
        restored = example(p, 4, new.encode(), reverse)
        self.assertIsNotNone(restored)
        if restored:
            self.assertEqual(restored.display(p, "both"), s.original())
        with self.assertRaisesRegex(ValueError, "Unknown"):
            s.display(p, "alien")

    def test_screen(self) -> None:
        """Enforce novelty, a terminal mark and endpoint asymmetry."""
        p = fixture()
        for line in (
            b"U tam V .",
            b"V viz U .",
            b"X viz Y",
            b"X viz Y " + b"z " * 33 + b".",
        ):
            (part,) = intervals(line)
            self.assertIsNone(example(p, 1, line, part))
        line = b"X viz Y " + b"z " * 32 + b"."
        (part,) = intervals(line)
        self.assertIsNotNone(sentence(line, part))
        p.left[b"X"] = 2
        self.assertTrue(p.blocked(b"X"))
        p.right[b"X"] = 1
        self.assertFalse(p.blocked(b"X"))
        self.assertEqual(scope.common([b"a", b"b"], [b"a", b"in"]), 1)

    def test_positions_across_hits(self) -> None:
        """Reversed lookup of one alignment must not count as a new triple."""
        a = Hit(0, 3, wide=False, x=b"X", m=b"viz", y=b"Y", tied=1)
        b = Hit(1, 6, wide=True, x=b"Y", m=b"viz", y=b"X", tied=1)
        self.assertEqual(a.order(), b.order())
        self.assertEqual(b.surface(fixture()), b"Y la viz po X")


class Continuation(unittest.TestCase):
    """Prevent the hidden continuation from entering the visible positions."""

    def test_target(self) -> None:
        """Change the entire hidden continuation without moving the cut."""
        p = fixture()
        prefix = b"X la tam po"
        wide = re.compile(rb" la ([a-z]+) po(?!\S)")
        for suffix, first, span in (
            (b" Y North .", b"Y", b"Y North"),
            (b" !", b"!", b""),
            (b" lower", b"lower", b""),
            (b"", b"", b""),
        ):
            text = prefix + suffix
            self.assertEqual(
                list(complete.locations(p, text, wide)),
                [(len(prefix), (True, b"X", b"tam"))],
            )
            self.assertEqual(complete.targets(text, len(prefix)), (first, span))
        self.assertEqual(
            list(complete.locations(p, b"X tam", wide)), [(5, (False, b"X", b"tam"))]
        )

    def test_choices(self) -> None:
        """Check each visible order and every tied best answer."""
        p = fixture()
        query = False, b"X", b"tam"
        other = True, b"X", b"tam"
        before = {
            query: Counter({b"A": 1}),
            other: Counter({b"C": 2, b"B": 2, b"Z": 1}),
        }
        p.left[b"C"] = 5
        after = {other: Counter({b"D": 2})}
        answers = complete.choose(p, query, after, before)
        self.assertEqual(answers["direct"], [])
        self.assertEqual(answers["swap"], [b"A"])
        self.assertEqual(answers["interior"], [b"D"])
        self.assertEqual(answers["reverse"], [b"B", b"C"])
        self.assertEqual(answers["direct_then_role"], [b"B"])
        after[query] = Counter({b"E": 1})
        self.assertEqual(
            complete.choose(p, query, after, before)["direct_then_reverse"], [b"E"]
        )

    def test_change(self) -> None:
        """Different middle spellings occupy opposite directions explicitly."""
        pairs = ((b"tam", b"viz"), (b"den", b"po"))
        self.assertEqual(
            variation.rotated(pairs), [((b"tam", b"po"), (b"den", b"viz"))]
        )
        lookup = variation.choices(pairs)
        evidence = {
            (True, b"X", b"viz"): Counter({b"C": 1}),
            (False, b"X", b"tam"): Counter({b"D": 1}),
        }
        self.assertEqual(
            variation.complete((False, b"X", b"tam"), evidence, lookup), [b"C"]
        )
        self.assertEqual(
            variation.complete((True, b"X", b"viz"), evidence, lookup), [b"D"]
        )


class Readings(unittest.TestCase):
    """Verify the frozen anonymous marks without downloading the corpus."""

    def test_marks(self) -> None:
        """Detect a missing judgment, malformed row or duplicate display."""
        seen: set[str] = set()
        for path, n in [
            (panel.RATINGS, 792),
            (scope.RATINGS, 538),
            (vary_read.RATINGS, 396),
        ]:
            labels = panel.read(path)
            self.assertEqual(len(labels), n)
            self.assertTrue(seen.isdisjoint(labels))
            seen.update(labels)


if __name__ == "__main__":
    unittest.main()
