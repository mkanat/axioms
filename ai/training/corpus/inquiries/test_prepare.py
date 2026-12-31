# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Exercise the raw character and word positions without any external corpus."""

from __future__ import annotations

import io
import json
import unittest
from collections import Counter
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from ai.training.corpus.inquiries import prepare as prep
from ai.training.inquiries import data
from ai.training.inquiries.data import fold, tokenize


def observation(number: int) -> prep.Question:
    """Give a hypothetical reply followed by a question at the next position."""
    return {
        "id": str(number),
        "question": f"Where was he {number}?",
        "answers": [{"answer_start": 0, "text": "Paris"}],
        "is_impossible": False,
    }


def article(number: int) -> prep.Article:
    """Construct one whole article with its own question."""
    return {
        "title": str(number),
        "paragraphs": [
            {"context": f"Paris, March {number}.", "qas": [observation(number)]}
        ],
    }


class Build(unittest.TestCase):
    """Given and withheld evidence never occupy the same presentation file."""

    def test_characters(self) -> None:
        """Keep case, punctuation and the length of the word sequence."""
        self.assertEqual(
            tokenize("Ha! “We\u2019re 45.6-5.”"),
            ("Ha", "!", "“", "We", "\u2019", "re", "45", ".", "6", "-", "5", ".", "”"),
        )
        self.assertEqual(fold(tokenize("weiß İ")), ("weiss", "i\u0307"))

    def test_locations(self) -> None:
        """Keep raw starts apart from repeated spellings and clipped words."""
        q = observation(8)
        text = "Paris, Paris. Pariser"
        q["answers"].extend(
            [
                {"answer_start": 7, "text": "Paris"},
                {"answer_start": 14, "text": "Paris"},
            ]
        )
        x = prep.reference((4, 42, "French", text, q))
        self.assertEqual(x["starts"], [0, 2, None])
        self.assertEqual(x["raw"], ["Paris"] * 3)
        with self.assertRaises(ValueError):
            prep.offset(text, {"answer_start": 8, "text": "Paris"})
        with self.assertRaises(ValueError):
            prep.offset(text, {"answer_start": 7, "text": ""})

    def test_titles(self) -> None:
        """Keep all questions on one side no matter how articles are enumerated."""
        docs = [article(k) for k in range(20)]
        labels = prep.assigned(docs, 2)
        self.assertEqual(labels, prep.assigned(list(reversed(docs)), 2))
        self.assertEqual(
            sorted(labels.values()), ["dev"] * 2 + ["reserve"] * 2 + ["train"] * 16
        )
        with self.assertRaises(ValueError):
            prep.assigned([*docs, docs[-1]], 2)

    def test_dedup(self) -> None:
        """Exclude a repeated text from any later source article across all partitions."""
        docs = [article(k) for k in range(4)]
        docs[2]["paragraphs"][0]["context"] = "PARIS,    March 0."
        split = {"0": "dev", "1": "train", "2": "train", "3": "reserve"}
        with patch.object(prep, "select", return_value=(docs, split, set())):
            records, stats = prep.cases("train")
        self.assertEqual([r[0] for r in records], [1])
        self.assertEqual(stats["duplicates"], 1)

    def test_empty_unsupported(self) -> None:
        """Reject disagreement between the source flag and nonempty answers."""
        q = observation(3)
        q["is_impossible"] = True
        with self.assertRaises(ValueError):
            prep.reference((2, 3, "Paris", "Paris, March 3.", q))

    def test_projection(self) -> None:
        """Ask a normal and unsupported question without leaking their statuses."""
        place = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.object(prep, "ROOT", place))
        self.enterContext(patch.object(data, "ROOT", place))
        self.enterContext(redirect_stdout(io.StringIO()))
        yes = observation(3)
        no = observation(5)
        no["answers"] = []
        no["is_impossible"] = True
        no["plausible_answers"] = [{"answer_start": 0, "text": "Paris"}]
        cases = [(8, 1, "title", "Paris, March 3.", q) for q in (yes, no)]
        with patch.object(prep, "cases", return_value=(cases, Counter())):
            prep.write("train", answers=False)
            prep.write("dev", answers=False)
            self.assertFalse((place / "dev" / "gold.jsonl").exists())
            first = data.request_path("dev").read_bytes()
            prep.write("dev", answers=True)
            self.assertEqual(first, data.request_path("dev").read_bytes())
        self.assertEqual([x.answer for x in data.training()], [("Paris",)])
        self.assertEqual(len(list(data.requests("dev"))), 2)
        self.assertTrue(all(len(json.loads(line)) == 2 for line in first.splitlines()))
        data.request_path("dev").write_text("changed", encoding="utf-8")
        with (
            patch.object(prep, "cases", return_value=(cases, Counter())),
            self.assertRaises(ValueError),
        ):
            prep.write("dev", answers=False)
