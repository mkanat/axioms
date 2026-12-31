# ruff: file-ignore[pytest-unittest-assertion]
"""Check spelling, exclusions, repeated words and hidden continuations on invented text."""

from __future__ import annotations

import json
import sqlite3
import subprocess
import unittest
from array import array
from collections import Counter
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, ClassVar, override
from unittest.mock import patch

from ai.training.lexicon.observations.senses import decide
from ai.training.lexicon.observations.senses.assign import Pool, eligible, select
from ai.training.lexicon.observations.senses.cases import Raw, links
from ai.training.lexicon.observations.senses.oracle import Probe, answer, reduce_rows
from ai.training.lexicon.observations.senses.questions import ask
from ai.training.lexicon.observations.senses.screen import WORK, build

if TYPE_CHECKING:
    from ai.training.lexicon.observations.senses.cases import Example


def invented(sentence: str, reading: int) -> Example:
    """Supply a token position and explicit synthetic label."""
    p = sentence.casefold().index("track")
    row = Raw(
        1,
        reading,
        0,
        "track",
        json.dumps([str(reading)]),
        "example",
        sentence,
        "",
        json.dumps([[p, p + 5]]),
    )
    parsed = row.parse(set(), {(1, 0): {"rail"}, (1, 1): {"lane"}})
    if parsed is None:
        raise ValueError("Bad example")
    return parsed


class Entries(unittest.TestCase):
    """Exercise lexical case formation and prefix isolation."""

    def test_directions(self) -> None:
        """Reject marked links, repeated senses and contradictory assignments."""
        with closing(sqlite3.connect(":memory:")) as db:
            db.executescript("""
                CREATE TABLE entries (id, head, source);
                CREATE TABLE relations (entry, target, kind, sense, source);
                INSERT INTO entries VALUES (1, 'track', ''), (2, 'track', ''), (3, 'track', 'external');
                INSERT INTO relations VALUES
                    (1, 'guide', 'synonyms', 0, ''), (1, 'guide', 'antonyms', -1, ''),
                    (1, 'trail', 'synonyms', 0, ''), (2, 'trail', 'synonyms', 1, ''),
                    (1, 'trace', 'synonyms', 0, ''), (1, 'trace', 'synonyms', 0, ''),
                    (1, 'road', 'synonyms', -1, ''), (1, 'path', 'synonyms', 0, 'external'),
                    (1, 'track', 'synonyms', 1, ''), (3, 'line', 'synonyms', 1, '');
            """)
            self.assertEqual(links(db), {(1, 0): {"trace"}})

    def test_offsets(self) -> None:
        """Require exact half-open character offsets for one whole token."""
        base = Raw(
            1, 0, 0, "track", '["rail"]', "example", "Our track is blue.", "", "[[4,9]]"
        )
        self.assertIsNotNone(base.parse(set(), {}))
        for bad in (
            base._replace(text="Our track-side is blue."),
            base._replace(text="Our track is your track."),
            base._replace(offsets="[[4,9],[12,13]]"),
            base._replace(offsets="[[3,9]]"),
            base._replace(text="Our track."),
        ):
            self.assertIsNone(bad.parse(set(), {}))

    def test_pair(self) -> None:
        """Hold a single spelling fixed and test both orientations of discovery."""
        a = invented("Our track was repaired.", 0)
        b = invented("Runners took our track by surprise.", 1)
        self.assertTrue(eligible(a, b))
        self.assertFalse(eligible(a, b._replace(gloss=a.gloss)))
        self.assertFalse(eligible(a, b._replace(entry=2)))
        self.assertFalse(
            eligible(a._replace(kind="quotation"), b._replace(kind="quotation"))
        )
        self.assertFalse(eligible(a, b._replace(sense=0)))
        pool = Pool(
            {"track": {"lane": {"Frame"}, "path": {"Adjacent"}}},
            {"track"},
            {"track": 10, "lane": 4, "rail": 3, "path": 5},
        )
        rows = {r.arm: r for _, _, r in select({1: a, 2: b}, pool)}
        self.assertEqual(rows["both"], ("both", 1, 2, "rail", "lane"))
        self.assertEqual(rows["discovered"], ("discovered", 2, 1, "lane", "path"))
        self.assertEqual(rows["continue"].first, 1)
        mention = invented("Our track included a lane.", 0)
        self.assertEqual(
            {r.arm for _, _, r in select({1: mention, 2: b}, pool)}, {"continue"}
        )

    def test_future(self) -> None:
        """Vary the entire continuation without changing the prefix request."""
        a = invented("Runners took our track into town.", 1)
        b = invented("Runners took our track home.", 1)
        left = ask(a, "lane", prefix=True)
        self.assertEqual(left, ask(b, "lane", prefix=True))
        self.assertFalse(any(left.context[6:]))
        self.assertNotEqual(ask(a, "lane", prefix=False), ask(b, "lane", prefix=False))


def fixture(work: Path, data: list[int]) -> None:
    """Write one permitted book with two paragraphs and one excluded book."""
    (work / "alpha.bin").write_bytes(bytes([0] + [1] * 14 + [0]))
    (work / "books.tsv").write_text(f"p1 2 {len(data) + 3} 1\np2 1 6 0\n")
    (work / "input").write_bytes(
        array("I", [0, 0, 1, 2, 3, 0, *data, 0, 7, 8, 9, 10, 11, 12, 0]).tobytes()
    )


def around(tokens: list[int], center: int) -> list[tuple[int, ...]]:
    """Build a tiny independent table with explicit padding."""
    padded = 6 * [0] + tokens + 6 * [0]
    return [
        (*padded[i : i + 6], *padded[i + 7 : i + 13])
        for i, x in enumerate(tokens)
        if x == center
    ]


class Programs(unittest.TestCase):
    """Replay the compiled book routines in an isolated fixture directory."""

    path: ClassVar[Path]
    folder: ClassVar[TemporaryDirectory[str]]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Prepare only ignored temporary files."""
        WORK.mkdir(parents=True, exist_ok=True)
        cls.folder = TemporaryDirectory(dir=WORK)
        cls.path = Path(cls.folder.name)
        cls.addClassCleanup(cls.folder.cleanup)
        for name in ("table", "overlap", "compare"):
            build(cls.path, name)

    def test_overlap(self) -> None:
        """Match across paragraphs and excluded books, respecting book and row boundaries."""
        f = self.path
        fixture(f, [15, 4, 5, 6])
        (f / "previous.bin").write_bytes(
            array("I", [3, 4, 0, 5, 6, 12, 13, 14, 0]).tobytes()
        )
        (f / "segments.tsv").write_text(
            "1 2 6 1 2 3 4 5 6\n"
            "2 0 4 4 5 6 7\n"
            "3 0 5 7 8 9 10 11\n"
            "4 2 4 3 4 5 6\n"
            "5 1 4 6 12 13 14\n"
            "6 4 6 1 2 3 4 6 5\n"
        )
        subprocess.run([f / "overlap", f, f / "input"], check=True, capture_output=True)
        actual = [
            list(map(int, line.split()))[1:]
            for line in (f / "overlap.tsv").read_text().splitlines()
        ]
        pg = [1, 0, 1, 0]
        no = [0, 0, 0, 0]
        self.assertEqual(actual, [pg, no, pg, pg, [0, 1, 0, 1], no])
        exposure = memoryview((f / "exposure.bin").read_bytes()).cast("I")
        self.assertEqual(exposure[7], 0)
        self.assertEqual(exposure[15], 1)

    def test_rows(self) -> None:
        """Verify padding, sampling and every signed or unordered position measure."""
        f = self.path
        data = [4, 4, 2, 1, 8, 15, 2, 3, 4, 3] + [5] * 70000 + [2, 4, 9]
        fixture(f, data)
        subprocess.run([f / "table", f, f / "input"], check=True, capture_output=True)
        probes = [
            Probe(0, 0, 2, 8, 4095, (1, 3, 4, 2, 1, 3, 1, 1, 1, 4, 2, 2)),
            Probe(1, 0, 5, 3, 4095, (5,) * 12),
            Probe(2, 0, 19, 0, 2048, (9,) * 12),
            Probe(3, 1, 2, 0, 32, (0,) * 5 + (1,) + (0,) * 6),
            Probe(4, 0, 8, 0, 3, (1, 1) + (0,) * 10),
        ]
        (f / "questions.tsv").write_text("".join(a.line() + "\n" for a in probes))
        subprocess.run([f / "compare", f, f], check=True, capture_output=True)
        with patch.object(decide, "WORK", f):
            observed = decide.matches()
        for probe in probes:
            obs = around([1, 2, 3], probe.center) + around(data, probe.center)
            wanted = reduce_rows(obs, 65536)
            self.assertEqual(observed[probe.key], answer(probe, wanted))
        self.assertEqual(observed[1].signed.joint, 66)
        self.assertEqual(observed[4].anywhere.joint, 0)
        supplied = (f / "offers.tsv").read_text().splitlines()
        complete = list(map(int, supplied[0].split()))
        self.assertEqual(complete[:2], [2, 0])
        self.assertEqual(
            Counter(dict(zip(complete[4::2], complete[5::2], strict=True))),
            Counter({3: 2, 1: 1, 4: 1}),
        )
