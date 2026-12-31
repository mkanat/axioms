# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""A third pair can be discovered with no words shared between its two rows."""

from __future__ import annotations

import csv
import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.descriptions.meaning.discover import build, discover, run
from ai.training.descriptions.meaning.prepare import encode, prepare
from ai.training.descriptions.meaning.replay import examine, replay

type Pair = tuple[str, str]


def sample() -> list[Pair]:
    """Place the initial, second and third discoveries on disjoint articles."""
    first = [("Doran", "Dorani"), ("Lomas", "Lomisi"), ("Brigon", "Brigoni")]
    next_pairs = [
        ("smith", "metalworker"),
        ("teacher", "educator"),
        ("guard", "watchman"),
    ]
    rows = [("", "")] * 50
    for i, (land, adjective) in enumerate(first):
        for j, term in enumerate(("guide", "miner", "sailor")):
            k = 5 * (i * 3 + j)
            rows[k] = (f"{term} from {land}", f"{adjective} {term}")
        for j, (job, title) in enumerate(next_pairs):
            k = 5 * (i * 3 + j) + 2
            rows[k] = (f"{job} from {land}", f"{adjective} {title}")
    for i, (job, title) in enumerate(next_pairs):
        rows[5 * i + 3] = (f"{job} from Sovan", f"Sovani {title}")
        rows[5 * i + 4] = (f"{job} from Sovan", f"Third {title}")
    return rows


class TestDiscovery(unittest.TestCase):
    """Check signed offsets, exact anchor identity, recursion and isolated pages."""

    directory: ClassVar[Path]
    edges: ClassVar[dict[Pair, dict[str, str]]]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Rehearse all three stages on a known inventory."""
        root = Path(cls.enterClassContext(TemporaryDirectory()))
        cls.directory = root / "trial"
        for entry in ("align", "elect", "counts", "publish"):
            build(entry, root)
        encode(sample(), cls.directory)
        with redirect_stdout(io.StringIO()):
            discover(cls.directory, alternatives=False)
        with (cls.directory / "edges.tsv").open(encoding="utf-8") as f:
            cls.edges = {
                (r["source"], r["target"]): r for r in csv.DictReader(f, delimiter="\t")
            }

    def test_sequence(self) -> None:
        """Both later exposures depend on a different earlier alignment."""
        for x, y, stage in (
            ("doran", "dorani", "1"),
            ("smith", "metalworker", "2"),
            ("sovan", "sovani", "3"),
        ):
            row = self.edges[(x, y)]
            self.assertEqual(row["pass"], stage)
            self.assertEqual(row["chosen"], "1")
            self.assertEqual(row["same_origins"], "3")
            self.assertEqual(row["same_pages"], "3")

    def test_direction(self) -> None:
        """Define distance from the nearer end of the interval."""
        x = self.edges[("doran", "dorani")]
        self.assertEqual((x["dx"], x["dy"]), ("2", "-1"))
        y = self.edges[("smith", "metalworker")]
        # "from Doran" and "Doran" were both elected as origins.
        # Their two shapes tie and the first one gets printed.
        self.assertEqual(y["positions"], "2")
        self.assertEqual((y["dx"], y["dy"]), ("-1", "1"))
        longer = self.edges[("from doran", "dorani")]
        self.assertEqual((longer["dx"], longer["dy"]), ("1", "-1"))

    def test_no_ties(self) -> None:
        """Repeated choices tied at the top do not elect one word by position in file."""
        partners = [
            r for (x, y), r in self.edges.items() if x == "from" and " " not in y
        ]
        self.assertGreaterEqual(len(partners), 3)
        self.assertTrue(all(r["chosen"] == "0" for r in partners))

    def test_reserve(self) -> None:
        """The fifth set of rows cannot influence emissions, even through frequency."""
        self.assertNotIn(("sovan", "third"), self.edges)
        self.assertEqual(self.edges[("sovan", "sovani")]["pages_x"], "3")
        with redirect_stdout(io.StringIO()):
            replay(self.directory, 1)
            run(self.directory.parent / "align", self.directory, self.directory, 4)
            replay(self.directory, 1, reserve=True)

    def test_origin(self) -> None:
        """An origin must be unique on each side and long enough to align on."""
        for words in ((1, 2, 1), (1, 2)):
            lengths = bytes((0, 2 if len(words) > 2 else 1, 3, 4))
            self.assertEqual(list(examine(0, words, (1, 3), lengths, [{}])), [])

    def test_scope(self) -> None:
        """The joint training input is never available for a test page."""
        with self.assertRaises(ValueError):
            prepare("test", self.directory)
