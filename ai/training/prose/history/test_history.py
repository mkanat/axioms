# ruff: file-ignore[pytest-unittest-assertion]
"""Exact fixtures for visible histories and a reciprocal change of origin."""

from __future__ import annotations

import io
import tempfile
import unittest
from array import array
from contextlib import redirect_stdout
from pathlib import Path
from typing import ClassVar, override

from ai.training.completion.index import build
from ai.training.prose.history.audit import Check
from ai.training.prose.history.live import Decision, complete
from ai.training.prose.history.run import build as compile_pass
from ai.training.prose.history.run import run
from ai.training.prose.literal.write import compile_writer, generate
from ai.training.prose.prepare import encoded, letters, vocabulary

TRAIN = [
    "z a b c wrong avenue afternoon .",
    "f g right good yes .",
    "r x y t",
    "r x y t",
    "q x y t",
    "last",
    "oak amber cedar stone blue water",
    "oak amber cedar fern reed water",
    "same cue opens all four directions",
    "same cue opens all five directions",
    "raised the red flag over the gate",
    "tiny unit ends",
    "tiny unit ends different possible continuation",
    "panel ballot marker coral bark falls",
    "panel ballot marker coral bark falls",
    "panel ballot marker coral bark falls",
    "panel ballot marker silver maple bends",
    "panel ballot marker silver fir sways",
    "panel ballot marker silver fir leans",
    "my own paper forest old ford",
    "my own paper forest old ford",
    "my own paper spring old ford",
    "my own paper spring new ford",
    "quiet words separated by spaces " * 35,
]


def ids(path: Path, values: list[int]) -> None:
    """Write one integer table in the shared format."""
    with path.open("wb") as stream:
        array("I", values).tofile(stream)


class History(unittest.TestCase):
    """Check training and article origins in a private corpus."""

    literal: ClassVar[Path]
    local: ClassVar[Path]
    revisit: ClassVar[Path]
    slots: ClassVar[Path]
    restrict: ClassVar[Path]
    extract: ClassVar[Path]
    tie: ClassVar[Path]
    elect: ClassVar[Path]
    roles: ClassVar[Path]
    clues: ClassVar[Path]
    publish: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Share only compiled executables between trials."""
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        folder = Path(temp.name)
        cls.literal = compile_writer(folder)
        folder /= "history"
        folder.mkdir()
        cls.local = compile_pass("local", folder)
        cls.revisit = compile_pass("revisit", folder)
        cls.slots = compile_pass("slots", folder)
        cls.restrict = compile_pass("restrict", folder)
        cls.extract = compile_pass("extract", folder)
        cls.tie = compile_pass("tie", folder)
        cls.elect = compile_pass("elect", folder)
        cls.roles = compile_pass("roles", folder)
        cls.clues = compile_pass("clues", folder)
        cls.publish = compile_pass("write", folder)

    def prepare(self, rows: list[str], pages: list[int]) -> Check:
        """Run two independent writers and replay their new decisions."""
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        prose = root / "prose"
        held = prose / "dev"
        train = prose / "train"
        for path in (held, train):
            path.mkdir(exist_ok=True, parents=True)
        source = root / "input.txt"
        source.write_text("\n".join(TRAIN) + "\n", encoding="utf-8")
        with redirect_stdout(io.StringIO()):
            build(source, root / "links" / "index")
        ids(train / "pages", list(range(len(TRAIN))))
        words = vocabulary(root / "links" / "index")
        encoded(rows, words, held)
        letters(words, held / "letters")
        ids(held / "pages", pages)
        generate(self.literal, root, "dev", 1)
        work = prose / "history"
        for binary in (
            self.local,
            self.revisit,
            self.slots,
            self.restrict,
            self.extract,
            self.tie,
            self.elect,
            self.roles,
            self.clues,
            self.publish,
        ):
            run(binary, root, "dev", work)
        check = Check(root, work, "dev")
        with redirect_stdout(io.StringIO()):
            check.run(1)
        return check

    def test_origin(self) -> None:
        """A pair inside proposed text can activate a different source."""
        check = self.prepare(
            [
                "k b c hello yes end",
                "z a b c hello yes end",
                "d a f g wrong wrong wrong",
                "d a f g right good yes",
            ],
            [1, 1, 2, 2],
        )
        anchors = {
            (pos, arm): tuple(check.pivots[i + 2 : i + 5])
            for i in range(0, len(check.pivots), 8)
            for pos, arm in [check.pivots[i : i + 2]]
        }
        self.assertEqual(anchors[(6, 0)], (4, 2, 3))
        self.assertEqual(anchors[(20, 5)], (12, 2, 3))

    def test_live(self) -> None:
        """A caller supplies just visible IDs and the selected training ballot."""
        self.assertEqual(
            complete([1, 2], [[1, 2, 7], [1, 2, 8]], 1, [3, 0]),
            Decision((7, 0, 0, 0, 0, 0), "earlier", 2, 0, 1, 2),
        )
        rows = [[1, 2, 3, 4], [1, 2, 3, 5], [1, 2, 3, 6], [1, 2, 7], [1, 2, 7]]
        self.assertEqual(complete([1, 2], rows, 1, [9]).reply[0], 3)
        self.assertEqual(complete([1, 2], rows, 1, [9], whole=True).reply[0], 7)
        self.assertEqual(complete([1], [], 0, []).source, "abstain")
        self.assertEqual(complete([1], [], 1, [0]).reply, (0,) * 6)
        self.assertEqual(complete([1, 2, 3, 4, 5, 6, 1], [], 0, []).source, "prefix")
        self.assertEqual(complete([1, 2, 3, 4, 5, 1], [], 0, []).source, "abstain")

    def test_cap(self) -> None:
        """Only the maximum training length can shorten the unrelated control."""
        check = self.prepare(["ink " * 190, "ink"], [0, 0])
        self.assertEqual(check.sources[3], 175)
        self.assertEqual(check.sources[3], check.longest)

    def test_boundary(self) -> None:
        """Unknown Masses, End, article resets and incomplete witnesses differ."""
        check = self.prepare(["new", "new new", "new new", "new"], [0, 0, 2, 3])
        self.assertEqual(check.local[44], 1)
        self.assertEqual(check.local[2 * 44 + 8], 0)
        self.assertEqual(check.local[2 * 44 + 40], 1)
        self.assertEqual(check.local[3 * 44], 0)
        self.assertEqual(check.local[5 * 44], 0)

    def test_mutation(self) -> None:
        """A hidden continuation cannot affect earlier answers or two-way pivots."""
        prefix = ["a z c b c hello yes end", "z a b c"]
        a = self.prepare(prefix, [0, 0])
        b = self.prepare([prefix[0], prefix[1] + " new last wrong", "z"], [0, 0, 0])
        self.assertEqual(a.local, b.local[: len(a.local)])
        self.assertEqual(a.pivots, b.pivots[: len(a.pivots)])
        self.assertEqual(a.slots, b.slots[: len(a.slots)])
        self.assertEqual(a.filters, b.filters[: len(a.filters)])
        self.assertEqual(a.ties, b.ties[: len(a.ties)])
        self.assertEqual(a.roles, b.roles[: len(a.roles)])
        self.assertEqual(a.revised, b.revised[: len(a.revised)])
        self.assertEqual(a.clues, b.clues[: len(a.clues)])
        self.assertEqual(a.changes, b.changes[: len(a.changes)])
        if len(b.pivots) > len(a.pivots):
            self.assertGreaterEqual(b.pivots[len(a.pivots)], a.cuts)

        if len(b.slots) > len(a.slots):
            self.assertGreaterEqual(b.slots[len(a.slots)], a.cuts)

    def test_confirmation(self) -> None:
        """Two routes can agree on a new six using the same article witness."""
        check = self.prepare(
            [
                "raised the blue flag over the tower",
                "raised the blue flag over the gate",
            ],
            [0, 0],
        )
        n = 7
        pivots = {
            arm: (origin, width, j)
            for i in range(0, len(check.pivots), 8)
            for number, arm, origin, width, j in [check.pivots[i : i + 5]]
            if number == n
        }
        training = check.one[8 * n + 5]
        first = tuple(check.train[training + 1 : training + 7])
        article = tuple(check.text[3:9])
        expected = tuple(check.text[11:17])
        forward, reverse = pivots[0], pivots[5]
        self.assertEqual(forward[1:], (3, 5))
        self.assertEqual(reverse[1:], (3, 5))
        self.assertEqual((*article[:5], check.train[reverse[0] + 1]), expected)
        self.assertNotEqual((*first[:5], check.text[forward[0] + 1]), expected)
        chosen = next(
            check.slots[i + 3]
            for i in range(0, len(check.slots), 11)
            if tuple(check.slots[i : i + 3]) == (n, 0, 1)
        )
        self.assertEqual((*first[:1], check.text[chosen], *first[2:]), expected)
        self.assertEqual(chosen, check.local[n * 44 + 5] + 2)
        self.assertNotEqual(first, expected)
        self.assertNotEqual(article, expected)

    def test_roles(self) -> None:
        """Demand direct evidence of varying one position and holding the rest."""
        check = self.prepare(
            ["all three directions", "same cue opens all three directions"], [0, 0]
        )
        mask = check.mobility[5]
        self.assertTrue(mask & (1 << 1))
        self.assertTrue(mask & (1 << 6))
        self.assertTrue(mask & (1 << 11))
        self.assertFalse(mask & (1 << 16))

    def test_repeated(self) -> None:
        """A single donor and a separate appearance suffice for a changed role."""
        check = self.prepare(
            ["three", "all three directions", "same cue opens all three directions"],
            [0, 0, 0],
        )
        for label in ("J-rest", "E-rest"):
            self.assertEqual(check.extra[label][0], 6)
            self.assertEqual(check.extra[label][2], check.text[2])

    def test_indirect(self) -> None:
        """Seeing only the second rare word can reveal its unseen predecessor."""
        check = self.prepare(["reed", "oak amber cedar fern reed water"], [0, 0])
        self.assertEqual(check.extra["E-rare"][0], 3)
        self.assertEqual(check.extra["E-rare"][1], check.text[7])
        self.assertEqual(check.extra["E-rare"][2], check.text[2])
        self.assertEqual(check.clues[0], 3)
        self.assertEqual(check.clues[3] & 65535, 1 << 7)
        self.assertEqual((check.clues[4] >> 16) & 255, 1)
        self.assertEqual((check.clues[4] >> 24) & 3, 3)

    def test_elected(self) -> None:
        """Changing only the first Mass can make the second position variable."""
        check = self.prepare(
            ["spring gold ford", "gold", "my own paper spring gold ford"], [0, 0, 0]
        )
        n = 6
        initial = check.one[8 * n + 5]
        spring, gold, ford = check.text[2:5]
        self.assertNotEqual(check.train[initial + 1], spring)
        self.assertEqual(
            tuple(check.extra["J-full"][:4]),
            (n, spring, check.train[initial + 2], ford),
        )
        self.assertFalse(check.mobility[n] & (1 << 11))
        self.assertEqual(tuple(check.revised[:4]), (n, spring, gold, ford))

    def test_clue_exchange(self) -> None:
        """Moving the later clue can reverse a decision about two unseen words."""
        first = self.prepare(["blue", "oak amber cedar"], [0, 0])
        second = self.prepare(["reed", "oak amber cedar"], [0, 0])
        revealed = self.prepare(["fern", "oak amber cedar"], [0, 0])
        self.assertEqual(first.clues[:3], second.clues[:3])
        self.assertEqual(first.clues[3] & 65535, 1 << 1)
        self.assertEqual(second.clues[3] & 65535, 1 << 7)
        self.assertEqual(len(revealed.clues), 0)

    def test_tied_end(self) -> None:
        """Only the explicitly unprotected alternative may discard an original End."""
        sample = self.prepare(
            ["different possible continuation", "tiny unit ends"], [0, 0]
        )
        entries = [
            sample.ties[i + 2]
            for i in range(0, len(sample.ties), 4)
            if sample.ties[i] == 5
        ]
        self.assertEqual(entries, [2])

    def test_restore(self) -> None:
        """An article chooses silver. Both fir votes return at the next column."""
        sample = self.prepare(
            ["silver maple bends", "panel ballot marker silver fir sways"], [0, 0]
        )
        self.assertEqual(
            tuple(sample.extra["J-vote"][:3]), (5, sample.text[2], sample.text[10])
        )
        self.assertEqual(
            tuple(sample.extra["J-phrase"][:3]), (5, sample.text[2], sample.text[3])
        )

    def test_alternatives(self) -> None:
        """Earlier words can separate two tied training openings."""
        check = self.prepare(["fern reed", "oak amber cedar fern reed water"], [0, 0])
        found = {
            check.filters[i + 3] & 255: check.filters[i + 1]
            for i in range(0, len(check.filters), 4)
            if check.filters[i] == 4
        }
        for method in (0, 2, 8, 10, 13, 14, 15, 16):
            self.assertEqual(check.train[found[method] + 1], check.text[2])

    def test_slot(self) -> None:
        """An unknown spelling can fill a gap in the generated continuation."""
        check = self.prepare(
            ["k a symbol c remains", "z a symbol c wrong avenue afternoon"], [0, 0]
        )
        found = [
            tuple(check.slots[i + 2 : i + 9])
            for i in range(0, len(check.slots), 11)
            if tuple(check.slots[i : i + 2]) == (5, 0)
        ]
        self.assertEqual(found, [(1, 4, 1, 1, 1, 1, 1)])

    def test_ties(self) -> None:
        """Equal widths pool all earlier and currently visible paragraph positions."""
        check = self.prepare(["r x y t", "r a b c d e f r"], [0, 0])
        reply = check.local[11 * 44 : 12 * 44]
        self.assertEqual(reply[16:19].tolist(), [1, 2, 2])
        self.assertEqual(reply[21], 2)
        self.assertEqual(reply[23], 7)
