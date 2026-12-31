"""Check source isolation, exact alignment and preservation of Brown text."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
from __future__ import annotations

import unittest
from itertools import chain

from ai.training.voynich.construct import data

from .samples import BROWN, SAMPLES, divide, documents, excerpt, samples


class TestExcerpts(unittest.TestCase):
    """Check that only the last sentence can be shortened."""

    def test_limits(self) -> None:
        """Keep the correct truncation flag even on exact boundaries."""
        rows: data.Rows = [("a", "b"), ("c", "d")]
        self.assertEqual(excerpt("doc", rows, 3), (0, [rows[0], ("c",)], True))
        self.assertEqual(excerpt("doc", rows, 4), (0, rows, False))
        with self.assertRaisesRegex(ValueError, "too short"):
            excerpt("doc", rows, 5)


@unittest.skipUnless(
    data.SOURCE.is_file() and (BROWN / "train.txt").is_file(),
    "Local ZL3b and Brown inputs",
)
class TestAlignment(unittest.TestCase):
    """Verify the complete controls against the two prepared sources."""

    def test_documents(self) -> None:
        """Every file supplies a single contiguous span in one sample and fold."""
        docs = documents()
        used = [item.doc for group in samples() for item in group]
        self.assertCountEqual(used, list(docs))
        for group in samples():
            for item in group:
                original = docs[item.doc][item.first : item.first + len(item.sentences)]
                self.assertEqual(original[:-1], item.sentences[:-1])
                self.assertEqual(
                    item.truncated, len(item.sentences[-1]) < len(original[-1])
                )
                self.assertEqual(
                    original[-1][: len(item.sentences[-1])], item.sentences[-1]
                )
                self.assertEqual(
                    list(chain.from_iterable(item.matched)),
                    list(chain.from_iterable(item.sentences)),
                )

    def test_folds(self) -> None:
        """Both layouts give each fold the same words in the same order."""
        for panel in data.MAIN:
            manuscript = data.divide(data.SOURCE, panel)
            for sample in SAMPLES:
                for records, rows, sentences in zip(
                    manuscript,
                    divide(sample, panel),
                    divide(sample, panel, natural=True),
                    strict=True,
                ):
                    self.assertEqual(
                        list(map(len, data.lines(records))), list(map(len, rows))
                    )
                    self.assertEqual(
                        list(chain.from_iterable(rows)),
                        list(chain.from_iterable(sentences)),
                    )
