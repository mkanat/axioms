"""Verify the conditional panels against their source documents and prior splits."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import csv
import unittest
from collections import Counter, defaultdict
from pathlib import Path

from ai.training.voynich.construct import data
from ai.training.voynich.construct.english import samples as english

from . import corpus

SAMPLES = tuple(str(sample) for sample in english.SAMPLES)
PANELS = {
    **dict.fromkeys((*SAMPLES, "large", "eva"), data.MAIN),
    "joined": data.JOIN,
}
BROWN_LOCAL = all(
    (english.BROWN / f"{partition}.{extension}").is_file()
    for partition in ("train", "dev", "test")
    for extension in ("txt", "ids")
)
INVENTORY_HEADER = [
    "sample",
    "panel",
    "train_docs",
    "held_docs",
    "train_rows",
    "held_rows",
    "train_tokens",
    "held_tokens",
    "train_types",
    "held_types",
]


class TestKeys(unittest.TestCase):
    """Check the public panel list independently of the local inputs."""

    def test_keys(self) -> None:
        """Each of the eight sample labels has the five expected panels."""
        self.assertEqual(
            corpus.keys(),
            [(sample, panel) for sample, panels in PANELS.items() for panel in panels],
        )


@unittest.skipUnless(data.SOURCE.is_file(), "Requires local ZL3b input")
class TestManuscript(unittest.TestCase):
    """Verify the two manuscript layouts."""

    def test_previous_divisions(self) -> None:
        """Preserve the old fold membership, folio labels and row order."""
        for sample in ("eva", "joined"):
            for panel in PANELS[sample]:
                with self.subTest(sample=sample, panel=panel):
                    for docs, records in zip(
                        corpus.load(sample, panel),
                        data.divide(data.SOURCE, panel),
                        strict=True,
                    ):
                        expected: corpus.Docs = defaultdict(list)
                        for record in records:
                            expected[record.folio].append(record.line)
                        self.assertEqual(docs, expected)
                        self.assertEqual(corpus.rows(docs), data.lines(records))


@unittest.skipUnless(
    data.SOURCE.is_file() and BROWN_LOCAL, "Requires local ZL3b and Brown inputs"
)
class TestCorpora(unittest.TestCase):
    """Verify the Brown panels and the complete panel inventory."""

    def test_excerpt_divisions(self) -> None:
        """Preserve the old natural sentence rows and the excerpt document labels."""
        excerpts = english.samples()
        for sample in english.SAMPLES:
            for fold, panel in enumerate(data.MAIN):
                with self.subTest(sample=sample, panel=panel):
                    train, held = corpus.load(str(sample), panel)
                    self.assertEqual(
                        (corpus.rows(train), corpus.rows(held)),
                        english.divide(sample, panel, natural=True),
                    )
                    self.assertEqual(
                        train,
                        {
                            item.doc: item.sentences
                            for item in excerpts[sample]
                            if item.fold != fold
                        },
                    )
                    self.assertEqual(
                        held,
                        {
                            item.doc: item.sentences
                            for item in excerpts[sample]
                            if item.fold == fold
                        },
                    )

    def test_large_documents(self) -> None:
        """Match the complete Brown documents and preserve the excerpt folds."""
        original = english.documents()
        for panel in data.MAIN:
            with self.subTest(panel=panel):
                large = corpus.load("large", panel)
                self.assertEqual(large[0].keys() | large[1].keys(), original.keys())
                excerpts = [corpus.load(sample, panel) for sample in SAMPLES]
                for side, docs in enumerate(large):
                    self.assertEqual(
                        list(docs.items()),
                        [(doc, rows) for doc, rows in original.items() if doc in docs],
                    )
                    self.assertCountEqual(
                        list(docs),
                        [doc for division in excerpts for doc in division[side]],
                    )

    def test_document_isolation(self) -> None:
        """Keep every document on one side per split and hold it out exactly once."""
        for sample, panels in PANELS.items():
            train, held = corpus.load(sample, panels[0])
            documents = train.keys() | held.keys()
            held_count: Counter[str] = Counter()
            for panel in panels:
                with self.subTest(sample=sample, panel=panel):
                    train, held = corpus.load(sample, panel)
                    self.assertTrue(train.keys().isdisjoint(held))
                    self.assertEqual(train.keys() | held.keys(), documents)
                    held_count.update(held.keys())
            with self.subTest(sample=sample):
                self.assertEqual(held_count, Counter(documents))

    def test_inventory(self) -> None:
        """Recalculate every document, row, token and type count in the inventory."""
        path = Path(__file__).with_name("inventory.tsv")
        with path.open(encoding="utf-8", newline="") as stream:
            header, *records = csv.reader(stream, delimiter="\t")
        self.assertEqual(header, INVENTORY_HEADER)
        self.assertEqual(len(records), len(corpus.keys()))
        for (sample, panel), record in zip(corpus.keys(), records, strict=True):
            with self.subTest(sample=sample, panel=panel):
                train, held = corpus.load(sample, panel)
                train_rows, held_rows = corpus.rows(train), corpus.rows(held)
                counts = (
                    len(train),
                    len(held),
                    len(train_rows),
                    len(held_rows),
                    sum(map(len, train_rows)),
                    sum(map(len, held_rows)),
                    len({token for row in train_rows for token in row}),
                    len({token for row in held_rows for token in row}),
                )
                self.assertEqual(record, [sample, panel, *map(str, counts)])
