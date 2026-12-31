# ruff: file-ignore[pytest-unittest-assertion]
"""Verify edit positions, the two directions of inference and the evaluation boundary."""

from __future__ import annotations

import subprocess
import unittest
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.corpus.entries.markup.scan import Link
from ai.training.revisions.meaning import assign, quartets, review_assign
from ai.training.revisions.meaning.blind import Card, Duel, Use, issue
from ai.training.revisions.meaning.check_matrix import check
from ai.training.revisions.meaning.check_windows import verify
from ai.training.revisions.meaning.evidence import Arc, Pathway, Winners, run
from ai.training.revisions.meaning.labels import Destinations, Dictionary
from ai.training.revisions.meaning.lookup import Lookup
from ai.training.revisions.meaning.positions import (
    DISTINCT,
    END,
    START,
    Window,
    build,
    keep,
    spelling,
    windows,
)
from ai.training.revisions.meaning.readings import result
from ai.training.revisions.meaning.requests import apply, ask
from ai.training.revisions.meaning.review import cases
from ai.training.revisions.meaning.sample import independent
from ai.training.revisions.meaning.score import Exam, comparisons, open_choices


def prepare(folder: Path) -> None:
    """Use synthetic observations only, exercising the same on-disk readers."""
    paired = folder / "pairs.tsv"
    rows = [
        (1, "the carefully", "movie", "picture", "made headlines"),
        (2, "the oldest", "movie", "picture", "moved us"),
        (3, "the oldest", "picture", "film", "moved us"),
        (4, "fans watching", "picture", "film", "enjoyed it"),
        (5, "that sad", "film", "picture", "stayed here"),
        (6, "a long", "picture", "movie", "ran quickly"),
        (7, "the deepest", "pool", "lagoon", "lies nearby"),
        (7, "our deepest", "lagoon", "pool", "is nearby"),
        (8, "held it", "prior to", "before", "a rainstorm"),
        (9, "they sat", "outside", "inside", "his house"),
        (10, "we sat", "outside", "outdoors", "his cottage"),
        (11, "we went", "outside", "outdoors", "to wait"),
        (12, "we went", "outside", "outdoors", "to wait"),
        (13, "an odd", "cart", "cab", "takes many"),
        (13, "a country", "cab", "coach", "brings people"),
        (14, "every red", "cab", "cart", "seems small"),
        (15, "this other", "coach", "cab", "is green"),
        (16, "the first", "coach", "cab", "goes swiftly"),
    ]
    with paired.open("w", encoding="utf-8") as stream:
        for i, (p, a, x, y, b) in enumerate(rows):
            print(
                p, 100 + p, i, i, f"{a} {x} {b}", f"{a} {y} {b}", sep="\t", file=stream
            )
        for i, (x, y) in enumerate(
            product(("red", "blue", "red blue", "red blue red"), repeat=2), 100
        ):
            print(
                i,
                200 + i,
                i,
                i,
                "the " + x + " flower",
                "the " + y + " flower",
                sep="\t",
                file=stream,
            )
        for i, (x, y) in enumerate(
            (
                (
                    "a small pen here and a small box here and",
                    "a small tin here and a small box here and",
                ),
                (
                    "a first dog near us so the best cat ran fast",
                    "the best fox ran fast so a first wolf near us",
                ),
                (
                    "an even older version was seen",
                    "in summer an even earlier version was seen",
                ),
            ),
            200,
        ):
            print(i, 400 + i, i, i, x, y, sep="\t", file=stream)
    with paired.open("rb") as f, (folder / "windows").open("wb") as out:
        subprocess.run(
            [build("extract", folder)],
            stdin=f,
            stdout=out,
            stderr=subprocess.PIPE,
            check=True,
        )
    keep(windows(folder), folder)
    run(folder, "count")
    # The sampler sees no edit page. Two words on page 5000 must not
    # contribute a shared observation to the comparison of those words.
    raw = "\n".join(
        (
            "5000\this blue movie and his blue film and a picture",
            "5001\tbefore the sky the long picture lay beside us",
            "5002\tthere is film in the old works",
            "5003\tthere is movie in a different hall",
            "5004\twe left prior to breakfast",
            "5005\toutside the barn",
            "5006\toutside the house",
            "5007\toutdoors near the tree",
            "5008\tinside the barn",
            *(f"{i}\ta picture was there" for i in range(5100, 5200)),
        )
    )
    subprocess.run(
        [build("sample", folder), folder],
        input=raw,
        text=True,
        stdout=subprocess.PIPE,
        check=True,
    )
    run(folder, "compare")
    run(folder, "choose")


class Pipeline(unittest.TestCase):
    """Check inference from text all the way through external scoring."""

    folder: ClassVar[Path]
    lookup: ClassVar[Lookup]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile each standard-library C++ command once."""
        cls.folder = Path(cls.enterClassContext(TemporaryDirectory()))
        prepare(cls.folder)
        cls.lookup = Lookup(cls.folder)

    def test_finds(self) -> None:
        """Match exhaustive enumeration, handling ties and changed widths."""
        n = verify(self.folder / "pairs.tsv", self.folder)
        self.assertGreaterEqual(n, 12)
        samples = {s.page: s for s in windows(self.folder)}
        self.assertNotIn(200, samples)
        self.assertNotIn(201, samples)
        self.assertEqual((samples[202].x, samples[202].y), ("older", "earlier"))
        self.assertEqual((samples[202].left, samples[202].right), (0, 1))
        self.assertEqual((samples[8].x, samples[8].y), ("prior to", "before"))
        self.assertEqual(samples[8].frames, ("held", "it", "a", "rainstorm"))
        self.assertEqual((samples[101].l2, samples[101].r2), (START, END))

    def test_replay(self) -> None:
        """Recount every direction, position agreement and path by independent sets."""
        check(self.folder)

    def test_direct(self) -> None:
        """The same spelling in the opposite role reverses the observation count."""
        a = self.lookup.get("Movie", "Picture")
        b = self.lookup.get("PICTURE", "movie")
        if not isinstance(a, Arc) or not isinstance(b, Arc):
            self.fail("Missing arc")
        self.assertEqual((a.forward, a.backward, a.pages), (2, 1, 3))
        self.assertEqual((b.forward, b.backward, b.first), (1, 2, a.second))
        self.assertEqual(a.separated, 1)
        same = self.lookup.get("pool", "lagoon")
        if not isinstance(same, Arc):
            self.fail("Missing second arc")
        self.assertEqual((same.pages, same.changes, same.separated), (1, 2, 0))
        self.assertIsNone(self.lookup.get("pool", "pool"))
        self.assertIsNone(self.lookup.get("pool", "unseen"))

    def test_indirect(self) -> None:
        """Three Masses and four separate pages suffice for an indirect proposal."""
        a = self.lookup.get("movie", "film")
        if not isinstance(a, Pathway):
            self.fail("Missing path")
        self.assertEqual((a.count, a.strict_arms, a.mutual), (1, 1, 1))
        self.assertEqual((a.chain, a.reverse, a.before, a.after), (1, 1, 1, 1))
        self.assertEqual(self.lookup.names[a.via], "picture")
        shared = self.lookup.get("cart", "coach")
        if not isinstance(shared, Pathway):
            self.fail("Missing path with repeated direction on one page")
        self.assertEqual((shared.chain, shared.mutual), (0, 0))

    def test_scoring(self) -> None:
        """A supplied reference labels choices only after generation."""
        x = self.lookup.ids
        d = Dictionary(
            x,
            [
                ("outside", "outdoors", "synonyms", 4, 5),
                ("outside", "inside", "antonyms", 4, 5),
            ],
        )
        exam = Exam(d)
        forced = comparisons(self.folder, "arcs", exam)
        self.assertIn("all pages 1 1 1 0 0 100.0000 1 0", forced)
        self.assertIn("one_sense pages 1 1 1 0 0", forced)
        self.assertIn("all signed 1 1 0 0 1 0.0000", forced)
        self.assertIn("broad_multiple pages", open_choices(self.folder, "arcs", exam))
        records = [
            (x["outside"], 77, 1, True),
            (x["outdoors"], 77, 2, True),
            (x["inside"], 88, 3, True),
        ]
        dest = Exam(Destinations(records))
        self.assertIn("all pages 1 1 1 0 0", comparisons(self.folder, "arcs", dest))
        records[1] = (x["outdoors"], 77, 3, True)
        self.assertEqual(
            len(
                comparisons(
                    self.folder, "arcs", Exam(Destinations(records))
                ).splitlines()
            ),
            1,
        )

    def test_markers(self) -> None:
        """A literal directed marker must support the extracted claim at that sense."""
        names = {"above": 1, "over": 2, "below": 3}
        entries = [
            ("above", "over", "synonyms", 23, 0),
            ("above", "below", "antonyms", 23, 0),
        ]
        d = Dictionary(names, entries)
        positive = Link("above", "over", "synonyms", 9, 12, 7, 8, 2, "syn")
        negative = Link("above", "below", "antonyms", 9, 12, 7, 9, 2, "ant")
        d.markers(names, [positive._replace(kind="near"), negative])
        self.assertFalse(d.confirmed(1, 2, 3))
        d.markers(names, [positive._replace(definition=2)])
        self.assertTrue(d.confirmed(1, 2, 3))
        self.assertFalse(d.one_definition(1, 2, 3))
        d.markers(names, [positive])
        self.assertTrue(d.one_definition(1, 2, 3))

    def test_transfer(self) -> None:
        """Require the old flank, never the answer, to control the new occupant."""
        with TemporaryDirectory() as td:
            held = Path(td)
            examples = [
                Window(
                    900,
                    2000,
                    55,
                    45,
                    2,
                    2,
                    0,
                    1,
                    "outside",
                    "inside",
                    "they",
                    "sat",
                    "his",
                    "house",
                ),
                Window(
                    901,
                    2001,
                    56,
                    46,
                    2,
                    2,
                    0,
                    1,
                    "movie",
                    "film",
                    "other",
                    "directors",
                    "preferred",
                    "songs",
                ),
                Window(
                    902,
                    2002,
                    57,
                    47,
                    2,
                    2,
                    0,
                    1,
                    "unknown",
                    "another",
                    "no",
                    "such",
                    "term",
                    "here",
                ),
            ]
            data = held / "windows"
            with data.open("w", encoding="utf-8") as f:
                for r in examples:
                    print(*r, sep="\t", file=f)
            self.assertEqual(ask(held, self.folder), 3)
            visible = (held / "questions").read_bytes()
            apply(held, self.folder)
            trial = list(cases(held, self.lookup))
            self.assertEqual(trial[0].replies["ranked"], "inside")
            self.assertEqual(trial[0].replies["common"], "outdoors")
            self.assertEqual(trial[1].replies["chain"], "film")
            self.assertFalse(any(trial[2].replies.values()))
            with data.open("w", encoding="utf-8") as f:
                for r in examples:
                    print(
                        *r._replace(y="fresh words", right=0, new=222), sep="\t", file=f
                    )
            self.assertEqual(ask(held, self.folder), 3)
            self.assertEqual((held / "questions").read_bytes(), visible)

    def test_assignment(self) -> None:
        """Show exactly the same four words and require frequency to tie."""
        with TemporaryDirectory() as td:
            folder = Path(td)
            with (folder / "windows").open("w", encoding="utf-8") as f:
                for i, (x, y) in enumerate((("movie", "picture"), ("pool", "lagoon"))):
                    print(
                        101 + i,
                        11 + i,
                        10 + i,
                        10 + i,
                        2,
                        2,
                        1,
                        1,
                        x,
                        y,
                        "here",
                        "the",
                        "was",
                        "small",
                        sep="\t",
                        file=f,
                    )
            quartets.prepare(folder)
            assign.run(folder, self.folder)
            table = review_assign.report(folder)
            self.assertIn("strict_two all frequency 1 0 1 0 50.0000", table)
            self.assertIn("strict_four all pages 1 1 0 0 100.0000", table)
            rule = assign.Evidence(self.folder)
            _, a = rule.answer("movie", "pool", "picture", "lagoon")
            _, b = rule.answer("movie", "pool", "lagoon", "picture")
            self.assertEqual(a, {name: -n for name, n in b.items()})


class Tests(unittest.TestCase):
    """Exercise ambiguity, abstention and exposure limits without a corpus."""

    def test_boundaries(self) -> None:
        """Different widths are allowed. Shared Masses and spelling clues are checked."""
        self.assertEqual(spelling("my house", "the house"), 0)
        self.assertEqual(spelling("town", "city 3"), 0)
        self.assertEqual(spelling("town", "TOWN"), 0)
        self.assertEqual(spelling("city", "İzmir"), 0)
        self.assertTrue(spelling("prior to", "before") & DISTINCT)
        self.assertFalse(spelling("planet", "plane") & DISTINCT)
        self.assertFalse(spelling("no way", "known now") & DISTINCT)

    def test_exclusion(self) -> None:
        """Unchanged text on a changed page cannot be independent usage here."""
        with TemporaryDirectory() as temp:
            path = Path(temp) / "data"
            path.write_bytes(
                b"1\t2\t3\t4\tRed\tBlue\n3\t4\t5\t6\tHall\tHall\n5\t6\t7\t8\tWall\tWall\n"
            )
            self.assertEqual(list(independent(path, {3})), [b"5\twall\n"])

    def test_tie(self) -> None:
        """Zero and tied support produce no choice even when evidence exists elsewhere."""
        w = Winners(3)
        w.add(7, (0, 3, 4))
        w.add(8, (0, 3, 2))
        self.assertEqual(w.winners, [0, 0, 7])
        w.add(9, (9, 4, 3))
        self.assertEqual(w.winners, [9, 9, 7])

    def test_labels(self) -> None:
        """Discard conflicts even when one label comes from an excluded duplicate."""
        d = Dictionary(
            {"up": 1, "down": 2},
            [("up", "down", "antonyms", 2, 1), ("down", "up", "synonyms", 3, -1)],
        )
        self.assertIsNone(d.label(1, 2))
        refs = Destinations(
            [(1, 5, 1, True), (2, 5, 2, True), (2, 6, 3, False), (3, 0, 7, True)]
        )
        self.assertIsNone(refs.label(1, 2))
        self.assertIsNone(refs.label(1, 3))

    def test_blind(self) -> None:
        """Reassemble independently ordered packets without interchanging arms."""
        names = ["", "movie", "film", "camp", "house", "dwelling", "trail"]
        cards = [
            Card(
                Duel("arcs", 1, 2, 3, 6, 1, 1, 2, 64, 80),
                Use(41, 44, 4, "a", "was here"),
            ),
            Card(
                Duel("pathways", 4, 5, 6, 3, 1, 2, 8, 90, 88),
                Use(55, 51, 4, "a", "was here"),
            ),
        ]
        with TemporaryDirectory() as td:
            folder = Path(td)
            issue(folder, names, cards)
            votes = folder / "ballots"
            with votes.open("w", encoding="ascii") as f:
                for side in (0, 1):
                    marks = []
                    for line in (
                        (folder / f"{side}-0.txt")
                        .read_text(encoding="utf-8")
                        .splitlines()
                    ):
                        i = line.partition(" ")[0]
                        answer = "E" if line.endswith(("[film]", "[dwelling]")) else "D"
                        marks.append(i + answer)
                    for r in (0, 1):
                        print(f"{side}-0", r, *marks, file=f)
            table = result(folder, votes, names)
            self.assertEqual(table.count("same 0 1 0 0 1 0"), 6)
            self.assertEqual(table.count("fluent 1 0 0 0 1 1"), 6)
