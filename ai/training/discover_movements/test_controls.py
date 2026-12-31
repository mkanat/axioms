"""Check matching, recursive use of a movement and unmarked continuation."""

# ruff: file-ignore[pytest-unittest-assertion]  # Keep the suite dependency-free.

from __future__ import annotations

import io
import tempfile
import unittest
from collections import Counter
from contextlib import redirect_stdout
from pathlib import Path

from ai.training.completion.index import Index, build
from ai.training.discover_movements import requests
from ai.training.discover_movements.free.events import Evidence, Positions, observed
from ai.training.discover_movements.free.measure import (
    Library,
    after,
    continuations,
    direct,
    partitions,
    success,
)
from ai.training.discover_movements.mine import Aligned, Order
from ai.training.discover_movements.scope import derive, panel
from ai.training.discover_movements.test_discovery import INSERT, examples
from ai.training.discover_movements.write import Writer


class ReadersTest(unittest.TestCase):
    """Recreate the reader assignments using the fixed prompts and vote records."""

    def test_open(self) -> None:
        """Every hidden insertion belongs to exactly two separate panels."""
        items = list(requests.tasks())
        answers = requests.responses(items)
        self.assertEqual(len(answers), 128)
        packets = requests.packets(items)
        self.assertEqual(len(packets), 4)
        seen: Counter[str] = Counter()
        for group in packets.values():
            self.assertEqual(len(group), 64)
            self.assertEqual(len({z.pair for z in group}), 64)
            seen.update(x.label() for x in group)
        self.assertEqual(seen, dict.fromkeys(answers, 2))
        for first, second in zip(items[::2], items[1::2], strict=True):
            self.assertEqual(first.pieces[1:], second.pieces[1:])
            self.assertEqual(first.pieces[0][:-1], second.pieces[0][:-1])
            self.assertNotEqual(first.pieces[0][-1], second.pieces[0][-1])

    def test_scope(self) -> None:
        """The alternatives appear in reverse orders under the same identifier."""
        items = panel.tasks()
        answers = panel.ratings(items)
        self.assertEqual(len(answers), 96)
        packets = panel.packets(items)
        self.assertEqual(len(packets), 4)
        seen: Counter[str] = Counter()
        for group in packets.values():
            self.assertEqual(len(group), 48)
            self.assertEqual(len({z.pair for z in group}), 48)
            seen.update(x.uid() for x in group)
        self.assertEqual(seen, dict.fromkeys(answers, 2))
        for item in items:
            a, b = (item.display(r).split("\t") for r in panel.READERS)
            self.assertEqual(a[:2], b[:2])
            self.assertEqual(a[2:], b[:1:-1])
            self.assertEqual(item.intended[item.anchor], item.mark)
        for first, second in zip(items[::2], items[1::2], strict=True):
            self.assertEqual(first.prefix, second.prefix)
            self.assertGreater(second.anchor, first.anchor)


class NestedTest(unittest.TestCase):
    """Transfer a tail on the evidence of a separate rotation."""

    def test_ends(self) -> None:
        """An initial word and width suffice only for the less specific procedure."""
        old = Aligned(
            Order((1, 0, 2, 3), (2, 1, 3), "zz", ""),
            (("m", "p"), ("o",), ("qq",)),
        )
        extra = derive.Evidence([old], ("qq",))
        extra.raw_last[("s", 2)] = 2
        writer = derive.Nested(Writer(INSERT, examples()), extra)
        source = ("b", "v", "d", "z", "f")
        opening = ("b", "v", "z", "f")
        for end in ("s", "r"):
            words = (*source, "m", end, "qq")
            moved = (*opening, "x", "d", "m", end, "qq")
            got = writer.write(words, opening)
            self.assertEqual(got["combined"], moved)
            self.assertEqual(got["rotation"], got["base"])
            self.assertNotEqual(got["base"], moved)
            self.assertEqual(got["cross"], moved if end == "s" else got["base"])
            self.assertEqual(got["double"], got["base"])
            self.assertTrue(all(x[: len(opening)] == opening for x in got.values()))
        self.assertEqual(list(derive.tails((*source, "q"), ("qq",))), [])


class FreeTest(unittest.TestCase):
    """Test unmarked completion with repeated and nested Collections."""

    def index(self, text: str) -> Index:
        """Build a tiny positional index with the usual end marker."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        source, dest = (Path(folder.name) / p for p in ("words", "idx"))
        source.write_text(text, encoding="utf-8")
        with redirect_stdout(io.StringIO()):
            build(source, dest)
        return Index(dest)

    def test_evidence(self) -> None:
        """An opposed occurrence or changed opening fails the repetition rule."""
        rows = examples()
        data = observed(rows)
        self.assertEqual(data.origins, {"v": "x", "w": "y"})
        self.assertEqual(data.second[("z", "f")], {"x": 1, "y": 1})
        self.assertEqual(observed(rows[:2]).origins, {})
        self.assertEqual(
            observed([*rows, rows[0]._replace(order=rows[1].order)]).origins, {"w": "y"}
        )

    def test_suffix(self) -> None:
        """Two potential origins coincide at the cut. Future text cannot select one."""
        data = Evidence(
            {"a": "x", "b": "y"},
            set(),
            {tuple(w): Counter(x=2) for w in ("bcd", "cd", "bc", "b", "bde")},
        )
        test = self.index("a b c d x\na b c d y\na b d\ne\na b c d")
        cuts = Positions(test, data).visible(2)
        self.assertEqual(len(cuts), 6)
        final = ("a", tuple("bcd"))
        for row in (0, 1, 4):
            start = test.starts[row]
            self.assertEqual(cuts[start + 3], final)
            self.assertEqual(cuts[start + 2], ("a", tuple("bc")))
        later = Positions(test, data).visible(test.starts[4])
        self.assertEqual(len(later), 2)
        self.assertEqual(later[test.starts[4] + 3], final)
        self.assertEqual(after(test, tuple("abcd")), {"x": 1, "y": 1, "": 1})
        self.assertEqual(after(test, tuple("zbcd")), {})
        self.assertEqual(after(test, tuple("bde")), {})

    def test_order(self) -> None:
        """Keep former a B C witnesses separate from observed a C and stop at END."""
        data = observed(examples())
        table = self.index("v d z f\nv d z f\nv e z f\nw z f y\nv z\nf\nv")
        former, seen = Positions(table, data).passages()
        a = ("v", tuple("zf"))
        b = ("w", tuple("zf"))
        self.assertEqual(former, {a: {("d",): 2, ("e",): 1}})
        self.assertEqual(seen, {b: {"y": 1}})
        lib = Library(data, {"book": table}, {"book": former}, set(seen))
        self.assertIn("both", set(partitions(lib, a)))
        self.assertNotIn("earlier", set(partitions(lib, b)))
        guess = lib.predict({a})[a]
        self.assertEqual(guess["leading"], "x")
        self.assertEqual(continuations(a, lib, guess)["reordered"], ("x", "d"))
        trial = self.index("v z f x d\nv z f x\nd")
        for start, hit in zip(trial.starts[:2], [True, False], strict=True):
            self.assertEqual(success(trial, start + 2, ("x", "d"), 2), hit)
        self.assertTrue(success(trial, trial.starts[1] + 2, ("x", ""), 2))
        self.assertFalse(success(trial, trial.starts[1] + 2, ("x", "", "d"), 3))

    def test_direct(self) -> None:
        """Check a product tie, no shared continuation, and an unknown Mass."""
        t = self.index(
            "a z y u\na z y v\na z y v\nb c v\nb c v\nb c u\nb c u\nb c u\np m n y"
        )
        k = ("a", ("b", "c"))
        n = ("p", ("b", "c"))
        unknown = ("p", ("b", "q"))
        choices = direct(t, {k, n, unknown})
        self.assertEqual(choices[k]["offset"], "v")
        self.assertEqual(choices[k]["suffix"], "u")
        self.assertEqual(choices[k]["both"], "v")
        self.assertEqual(choices[n]["both"], "u")
        self.assertEqual(choices[unknown]["suffix"], "\0")
