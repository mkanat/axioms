"""Exercise span selection, separate publication and byte lookups on invented text."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Standard library tests.

from __future__ import annotations

import hashlib
import io
import json
import unittest
from collections import Counter
from contextlib import ExitStack, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING
from unittest.mock import patch

from ai.training.corpus.encyclopedia import tokenize
from ai.training.corpus.links import extract, merge
from ai.training.corpus.links.lookup import Paragraphs, References
from ai.training.corpus.links.overlap import screen
from ai.training.corpus.links.parse import PREFIX, locate
from ai.training.corpus.links.plan import first
from ai.training.corpus.links.verify import Source

if TYPE_CHECKING:
    from ai.training.corpus.links.parse import Link


def anchor(text: str, target: str = "River") -> Link:
    """Invent a displayed name and an independent local URL."""
    return {"text": text, "url": PREFIX + target}


class Selection(unittest.TestCase):
    """Reject ambiguities without changing even one prose token."""

    def test_cohort(self) -> None:
        """Drop empty and repeated abstracts before considering the body."""
        seen: set[bytes] = set()
        self.assertFalse(first(None, seen))
        self.assertTrue(first("Pat\u2019s new bike.", seen))
        self.assertFalse(first("PAT'S new bike .", seen))
        self.assertTrue(first("Pat's new bike?", seen))

    def test_unicode(self) -> None:
        """Check raw character offsets through a non-ASCII prefix and apostrophe."""
        raw = "Café, Pat\u2019s red bike."
        labels = [anchor("Pat\u2019s", "Pat%3F"), anchor("red bike", "Two_wheels#Part")]
        line, hits = locate(raw, labels, Counter())
        self.assertEqual(line, tokenize(raw))
        self.assertEqual(line.split()[hits[0].start : hits[0].stop], ["Pat's"])
        self.assertEqual(hits[0].title, "Pat?")
        self.assertEqual(hits[1].title, "Two wheels")
        self.assertEqual(raw[hits[1].left : hits[1].right], "red bike")
        self.assertEqual(hits[1].stop - hits[1].start, 2)

    def test_uncertainty(self) -> None:
        """Reject repeats even when exactly one occurrence is a full token."""
        for text, label, reason in [
            ("York and Yorkshire", "York", "repeated_one"),
            ("York or York", "York", "repeated_many"),
            ("banana", "ana", "repeated_none"),
            ("May-day", "May", "partial"),
            ("A cat.", "cat!", "absent"),
        ]:
            counts: Counter[str] = Counter()
            line, spans = locate(text, [anchor(label)], counts)
            self.assertEqual(line, tokenize(text))
            self.assertFalse(spans)
            self.assertEqual(counts[reason], 1)

    def test_collision(self) -> None:
        """Drop all overlapping claims, missing displays and non-article URLs."""
        links = [
            anchor("New York"),
            anchor("York"),
            anchor("old", "Old?action=edit&redlink=1"),
            anchor("shop"),
            anchor("", "Other"),
            anchor("city", "Illegal%0Aname"),
        ]
        links.append({"text": "The", "url": "https://example.org/"})
        counts: Counter[str] = Counter()
        _, spans = locate("The old shop in New York city.", links, counts)
        self.assertEqual([(s.ordinal, s.title) for s in spans], [(3, "River")])
        self.assertEqual(counts["overlap"], 2)
        self.assertEqual(counts["query"], 1)
        self.assertEqual(counts["outside"], 1)
        self.assertEqual(counts["malformed"], 1)
        self.assertEqual(counts["no_display"], 1)


def fixture(root: Path) -> str:
    """Generate the real output layout from two small synthetic revisions."""
    raw = json.dumps(
        [
            {
                "type": "section",
                "has_parts": [
                    {
                        "type": "list",
                        "has_parts": [
                            {"type": "paragraph", "value": "Exclude this list."}
                        ],
                    },
                    {
                        "type": "section",
                        "has_parts": [
                            {"type": "paragraph", "value": "An unlinked line."},
                            {
                                "type": "paragraph",
                                "value": "A B C D E.",
                                "links": [
                                    anchor("A", "Known"),
                                    anchor("B", "Alias"),
                                    anchor("C", "Ambiguous"),
                                    anchor("D", "Help:Example"),
                                    anchor("E", "Known"),
                                ],
                            },
                        ],
                    },
                ],
            }
        ]
    )
    (root / "titles.tsv").write_text(
        "15\tKnown\n16\tAmbiguous\n17\tAmbiguous\n", encoding="utf-8"
    )
    parts = root / "parts"
    with patch.object(extract, "PARTS", parts), ExitStack() as stack:
        writer = extract.Writer(stack, 0, "dev")
        writer.add(
            extract.Page(5, "dev", 19, 250, "Zero", "https://example.org/A"), None
        )
        writer.add(extract.Page(8, "dev", 21, 300, "Two", "https://example.org/B"), raw)
    writer.base.with_suffix(".json").write_text(
        json.dumps(writer.stats), encoding="utf-8"
    )
    with (
        patch.object(merge, "DEST", root),
        patch.object(merge, "PARTS", parts),
        patch.object(merge, "PLANS", root),
        patch.object(merge, "SHARDS", 1),
        redirect_stdout(io.StringIO()),
    ):
        merge.merge(("dev",))
    return raw


class Publication(unittest.TestCase):
    """Exercise preview access and the independent audit through public readers."""

    def test_publication(self) -> None:
        """Keep empty pages, source locations, unknown target names and label IDs."""
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw = fixture(root)
            with Paragraphs("dev", root) as p, References("dev", root) as refs:
                self.assertEqual(len(p), 2)
                self.assertEqual(p.page(0).first, p.page(0).stop)
                self.assertEqual(p.by_row(1).source_row, 8)
                self.assertEqual(p.path(1), (0, 1, 1))
                self.assertEqual(p.text(1), "A B C D E .")
                self.assertFalse(refs.links(0))
                self.assertEqual([x.target for x in refs.links(1)], [1, 2, 3, 1])
                self.assertEqual(refs.target(1).page, 15)
                self.assertEqual(refs.target(2).status, "unresolved")
                self.assertEqual(refs.target(3).status, "ambiguous")
                self.assertEqual(Source(8, p.page(1), p, refs).audit(raw), 4)
                with self.assertRaisesRegex(ValueError, "Inconsistent anchor"):
                    Source(8, p.page(1), p, refs).audit(raw.replace("Known", "Other"))
                with self.assertRaises(IndexError):
                    p.text(2)
            (root / "dev.links.tsv").rename(root / "hidden")
            with Paragraphs("dev", root) as p:
                self.assertEqual(p.text(0), "An unlinked line .")

    def test_repeats(self) -> None:
        """Recognize exact folded text across snapshots and preserve partial rows."""
        with TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            root = Path(tmp)
            old = root / "older.txt"
            old.write_bytes(b"Older .\n")
            (root / "dev.txt").write_bytes(b"only .\nolder .\n")
            (root / "train.txt").write_bytes(b"only .\n")
            (root / "test.txt").write_bytes(b"Only .\nOlder .\nOnly . Once .\n")
            screen(root, old, hashlib.sha256(old.read_bytes()).hexdigest())
            self.assertEqual(
                (root / "test.repeats.tsv").read_text(encoding="utf-8"),
                "0\t0\t-1\t0\n1\t-1\t0\t1\n",
            )
