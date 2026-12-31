# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Small page pairs with known conflicts, release cuts and repeated language."""

from __future__ import annotations

import io
import json
import unittest
from contextlib import ExitStack, redirect_stdout
from importlib import import_module
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.corpus import encyclopedia
from ai.training.corpus.simple.archive import rows as archived
from ai.training.corpus.simple.overlap import (
    Prior,
    Sample,
    legacy,
    longest,
    samples,
    scan,
)
from ai.training.corpus.simple.pair import (
    COHORTS,
    SPLITS,
    Pair,
    build,
    folder,
    split,
)
from ai.training.corpus.simple.prepare import Output, bodies, ordinary
from ai.training.corpus.simple.rivals import Rival, choices, eligible, probes
from ai.training.corpus.simple.rivals import ordinary as ordinary_rivals
from ai.training.corpus.simple.source import Properties, properties, saved, store
from ai.training.corpus.simple.verify import Records, contains, route


def check_pair(en: int, simple: int, a: str, b: str) -> Pair:
    """Use an invented item for each English ID."""
    return Pair(en, simple, encyclopedia.split(str(en)), 0, en * 100, a, b)


class Match(unittest.TestCase):
    """Verify isolation of item IDs and unmodified titles."""

    def test_earlier(self) -> None:
        """Preserve old dev and test, with three disjoint training subsets."""
        counts = dict.fromkeys(SPLITS, 0)
        for page in range(1, 10000):
            s = split(page)
            counts[s] += 1
            expected = s if s in {"dev", "test"} else "train"
            self.assertEqual(encyclopedia.split(str(page)), expected)
            self.assertEqual(route(page), (expected, s))
        self.assertTrue(all(counts.values()))

    def test_archive(self) -> None:
        """Retain rival items and all evidence of ambiguous ordinary mappings."""
        with TemporaryDirectory() as d:
            root = Path(d)
            for part in encyclopedia.SPLITS:
                (root / f"{part}.entities").write_text(
                    "7\t1\tQ11\n8\t2\tQ11\n9\t3\tQ13\n10\t4\tQ14\n"
                    if part == "train"
                    else "",
                    encoding="ascii",
                )
            props = Properties({1: 11, 2: 12}, {1, 3})
            self.assertEqual(
                list(archived({1, 2, 3}, {9}, props, root)),
                [
                    (1, 7, 11, 1),
                    (2, 0, 12, 0),
                    (3, 0, 0, 1),
                    (0, 8, 11, 0),
                    (0, 9, 13, 0),
                ],
            )
            props.entities[4] = 12
            with self.assertRaises(ValueError):
                list(archived({1, 2, 3}, {9}, props, root))

    def test_saved(self) -> None:
        """Check both digests and count archived Simple IDs without any prose."""
        n = pages = 0
        for sid, _, _, _ in saved():
            n += 1
            pages += sid > 0
        self.assertEqual((n, pages), (247545, 241787))

    def test_source(self) -> None:
        """Do not interpret quoted metadata as database instructions."""
        line = b"INSERT INTO `page_props` VALUES (7,'disambiguation','',NULL),(7,'wikibase_item','Q39',NULL);\n"
        a = properties([b"ignored", line])
        self.assertEqual(a, Properties({7: 39}, {7}))
        with self.assertRaises(ValueError):
            properties([line, line])
        with self.assertRaises(ValueError):
            properties([line.replace(b"Q39", b"Q!!!")])

    def test_metadata(self) -> None:
        """Topic with changed spelling keeps a separate cohort and URL."""
        p = check_pair(5, 3, "Northern Lights (lake)", "Northern lights (lake)")
        self.assertEqual(p.cohort, "different")
        self.assertEqual(Pair.read(p.meta() + "\n"), p)
        with self.assertRaises(ValueError):
            Pair.read(p.meta().replace("curid=5", "curid=3") + "\n")

    def test_pair(self) -> None:
        """Reject ambiguous entities and retain a nominal rival only with a shared item."""
        with TemporaryDirectory() as t:
            d = Path(t)
            store(
                d / "en.titles",
                [
                    (5, "Silver creek"),
                    (9, "Sky"),
                    (10, "Amber"),
                    (11, "River"),
                    (12, "Dawn"),
                ],
            )
            store(
                d / "simple.titles",
                [
                    (1, "Silver creek"),
                    (2, "River"),
                    (3, "Dawn"),
                    (4, "Whale"),
                    (5, "Example"),
                ],
            )
            props = Properties({1: 7, 2: 8, 3: 9, 4: 10, 5: 11}, {2})
            for original in encyclopedia.SPLITS:
                ids = [
                    p
                    for p in (5, 9, 10, 11, 12)
                    if encyclopedia.split(str(p)) == original
                ]
                (d / f"{original}.ids").write_text(
                    "".join(f"{p}\n" for p in ids), encoding="ascii"
                )
                items = {5: 7, 9: 8, 10: 9, 11: 42, 12: 9, 13: 10}
                (d / f"{original}.entities").write_text(
                    "".join(
                        f"{p}\t1\tQ{q}\n"
                        for p, q in items.items()
                        if encyclopedia.split(str(p)) == original
                    ),
                    encoding="ascii",
                )
            result = build(d, props, d, d)
            self.assertEqual(set(result.selected), {1, 2})
            self.assertEqual(result.selected[1].cohort, "same")
            self.assertEqual(result.selected[2].en, 9)
            self.assertEqual(result.selected[2].cohort, "different")
            self.assertEqual(result.totals["ambiguous_english"], 1)
            self.assertEqual(result.totals["unlinked_english"], 1)
            self.assertEqual(result.totals["english_page_absent"], 1)
            self.assertEqual(result.totals["different_disambiguation"], 1)
            self.assertEqual(result.totals["title_items_conflict"], 1)

    def test_titles(self) -> None:
        """Matching titles must be unique even when IDs differ."""
        with TemporaryDirectory() as t:
            d = Path(t)
            store(d / "simple.titles", [(1, "X")])
            store(d / "en.titles", [(2, "X"), (3, "X")])
            with self.assertRaises(ValueError):
                build(d, Properties({1: 1}, set()), d, d)

    def test_filter(self) -> None:
        """Filter the source inside the reader before returning any Simple text."""
        try:
            db = import_module("duckdb")
        except ModuleNotFoundError:
            self.skipTest("Optional Parquet test needs DuckDB")
        with TemporaryDirectory() as d:
            f = Path(d) / "pages.parquet"
            with db.connect(config={"threads": 1}) as c:
                c.execute(
                    """COPY (SELECT * FROM (VALUES
                ('2','A','Red'),('3','B','Green'),('4','C','Blue')) AS t(id,title,text))
                TO ? (FORMAT PARQUET)""",
                    [str(f)],
                )
            p = check_pair(8, 2, "A", "A")
            self.assertEqual(list(bodies({2: p}, f)), [(p, "Red")])
            with self.assertRaises(ValueError):
                list(bodies({3: p}, f))


class Repeats(unittest.TestCase):
    """Detect reuse of exactly the same sequence, preserving each page's choices."""

    def test_windows(self) -> None:
        """Literal runs need adjacent words and respect repeated spellings."""
        self.assertEqual(longest("a b a c d", "a c d a b a c"), 4)
        self.assertEqual(longest("a b c", "c b a"), 1)
        self.assertEqual(longest("a a", "a"), 1)
        self.assertEqual(longest("", "a"), 0)

    def test_literal(self) -> None:
        """Bound the shared run and catch an omission in the recorded witness."""
        a, b = (b"a", b"b", b"a"), (b"b", b"a", b"b")
        self.assertTrue(contains(a, b, 2))
        self.assertFalse(contains(a, b, 3))
        ledger = Records()
        first = b"-\t-\t-\t-\t-\t0\t0\t2\t1"
        self.assertEqual(
            ledger.check(b"a b a", b"b a b", (b"b a b",), first, b"p"), (True, False)
        )
        with self.assertRaises(ValueError):
            ledger.check(b"a b a", b"b a b", (b"b a b",), first, b"p2")
        second = b"p\tp\tp\tp\tp\t1\t0\t2\t0"
        self.assertEqual(
            ledger.check(b"a b a", b"b a b", (b"b a b",), second, b"p2"), (False, False)
        )

    def test_record(self) -> None:
        """The current source is available, so matching it alone leaves a fresh pair."""
        h = Prior()
        t = Sample("tree", "tree", ["tree", "water"])
        v = h.add(t, "first")
        self.assertEqual((v.exact, v.keep, v.repeated), (1, 1, 0))
        v = h.add(Sample("storm", "water", ["water"]), "next")
        self.assertEqual((v.simple, v.simple_any, v.keep), ("-", "first", 0))
        v = h.add(t, "third")
        self.assertEqual(
            (v.en, v.simple, v.whole, v.repeated, v.keep),
            ("first", "first", "first", 2, 0),
        )
        self.assertEqual(h.add(Sample("some text", "", []), "last").keep, 0)

    def test_legacy(self) -> None:
        """Search both cohorts against a separate larger English corpus."""
        with TemporaryDirectory() as d, redirect_stdout(io.StringIO()):
            root = Path(d)
            p = check_pair(7, 2, "X", "X")
            (root / "train.ids").write_text("7\n20\n", encoding="ascii")
            (root / "train.txt").write_text("River .\nSky .\n", encoding="ascii")
            for cohort in COHORTS:
                with ExitStack() as stack:
                    dest = folder(root, cohort)
                    group = Output(stack, dest, "dev")
                    group.add(p, b"Source .", "sky.", marked=False)
            legacy(root, ("dev",), root)
            self.assertEqual((root / "dev.legacy").read_text(encoding="ascii"), "20\n")

    def test_roundtrip(self) -> None:
        """Keep every body byte and number tokenized paragraphs separately."""
        p = check_pair(7, 2, "X", "X")
        raw = "  Hân\u2018s river!\n\nFog fell.\n"
        with TemporaryDirectory() as d, redirect_stdout(io.StringIO()):
            root = Path(d)
            for cohort in COHORTS:
                with ExitStack() as stack:
                    b = Output(stack, folder(root, cohort), "train")
                    b.add(p, b"River .", raw, marked=False)
                    b.add(p, b"Later .", "", marked=True)
            j = (root / "train.simple.jsonl").read_text(encoding="ascii")
            self.assertEqual([json.loads(s) for s in j.splitlines()], [raw, ""])
            self.assertEqual(
                list(samples(root, "train")),
                [
                    Sample("river .", "hân's river !", ["hân's river !", "fog fell ."]),
                    Sample("later .", "", []),
                ],
            )
            scan(root, ("train",))
            scan(root, ("train",))
            self.assertEqual((root / "train.clean").read_text(encoding="ascii"), "0\n")
            self.assertFalse((root / "different" / "train.clean").read_bytes())
            (root / "train.spans").write_text("1\t2\n2\t2\n", encoding="ascii")
            with self.assertRaises(ValueError):
                list(samples(root, "train"))

    def test_ordinary(self) -> None:
        """Source position and page must agree. Only requested pages are returned."""
        p = Pair(17, 19, "train", 1, 29, "A", "A")
        with TemporaryDirectory() as d:
            root = Path(d)
            (root / "train.ids").write_text("7\n17\n", encoding="ascii")
            (root / "train.txt").write_text("River .\nSky .\n", encoding="ascii")
            self.assertEqual(ordinary([p], root), {17: b"Sky ."})
            with self.assertRaises(ValueError):
                ordinary([p._replace(en=29)], root)
            with self.assertRaises(ValueError):
                ordinary([p, p], root)


class Contrasts(unittest.TestCase):
    """Later ID agreement should determine which target can rival exact titles."""

    def test_boundaries(self) -> None:
        """Allow train or this split only, including when the paper title matches."""
        q = Rival(7, 19, "reserve", 42, paired=True)
        self.assertIsNone(eligible(q, "dev", 3))
        self.assertIsNone(eligible(q, "test", 3))
        self.assertIsNone(eligible(q, "reserve", 19))
        self.assertEqual(eligible(q, "reserve", 2), q)
        r = q._replace(part="train")
        self.assertTrue(all(eligible(r, s, 3) == r for s in SPLITS))

    def test_rivals(self) -> None:
        """Two title-swapped, unambiguous articles can oppose their own names."""
        a, b = next(i for i in range(1, 1000) if split(i) == "train"), 1001
        while split(b) != "train":
            b += 1
        x = check_pair(a, 23, "Cloud", "Storm")
        y = check_pair(b, 77, "Storm", "Cloud")
        with TemporaryDirectory() as t:
            d = Path(t)
            store(d / "en.titles", [(a, "Cloud"), (b, "Storm")])
            for original in encyclopedia.SPLITS:
                ids = [a, b] if original == "train" else []
                (d / f"{original}.ids").write_text(
                    "".join(f"{p}\n" for p in ids), encoding="ascii"
                )
                (d / f"{original}.entities").write_text(
                    "".join(f"{p}\t1\tQ{100 * p}\n" for p in ids), encoding="ascii"
                )
            available = choices({"train": [x, y]}, d, d, d)
            en, simple = probes([x, y], available, "train")
            self.assertEqual([s.page for s in en if s], [b, a])
            self.assertEqual([s.page for s in simple if s], [77, 23])
            (d / "train.txt").write_bytes(b"Cloud .\nStorm .\n")
            self.assertEqual(
                ordinary_rivals([None, *en], d), {a: b"Cloud .", b: b"Storm ."}
            )
            with self.assertRaises(ValueError):
                probes([x, y], available, "test")
