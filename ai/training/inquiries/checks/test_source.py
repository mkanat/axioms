# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Fictitious files exercising boundary and duplicate handling."""

from __future__ import annotations

import hashlib
import json
import unittest
from collections import Counter
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus.inquiries.prepare import offset, reference
from ai.training.inquiries.checks.source import (
    Case,
    by_article,
    collect,
    coordinates,
    key,
    labels,
    location,
    parts,
    positions,
    verify,
)
from ai.training.inquiries.data import tokenize

if TYPE_CHECKING:
    from ai.training.inquiries.checks.source import (
        File,
        Query,
    )


def query(name: str) -> Query:
    """Give two acceptable answers and one nearby distractor."""
    return {
        "id": name,
        "question": "Which name?",
        "is_impossible": False,
        "answers": [
            {"answer_start": 0, "text": "A"},
            {"answer_start": 2, "text": "fox"},
        ],
        "plausible_answers": [{"answer_start": 9, "text": "fox"}],
    }


def saved(path: Path, data: object) -> None:
    """Write one projected prompt with its exact filename and checksum."""
    path.write_text(json.dumps(data) + "\n", encoding="ascii")
    fingerprint = hashlib.sha256(path.read_bytes()).hexdigest()
    path.with_suffix(".sha256").write_text(f"{fingerprint}  {path}\n", encoding="ascii")


class Audit(unittest.TestCase):
    """Require the character walk to agree with the projection on hard examples."""

    def test_tokens(self) -> None:
        """Preserve a combining mark, underscores, non-Latin numerals and punctuation."""
        sample = (
            "a",
            "É",
            "²",
            "六",
            "_",
            " ",
            "\u0301",
            "\u200c",
            "!",
            "\n",
            "\xa0",
            "ß",
            "Ⅳ",
        )
        for length in range(4):
            for letters in product(sample, repeat=length):
                s = "".join(letters)
                self.assertEqual(parts(s), tokenize(s))
        self.assertEqual(key("ß.  23"), key("SS .\n23"))
        self.assertNotEqual(key("a bc"), key("ab c"))
        with self.assertRaises(ValueError):
            key("\0")

    def test_articles(self) -> None:
        """Identify same-fold titles even when raw code point lengths differ."""
        books: list[File] = [
            {"title": x, "paragraphs": []} for x in ("a", "b", "c", "ß")
        ]
        assigned = by_article(books, 1)
        self.assertEqual(sorted(assigned), ["dev", "reserve", "train", "train"])
        books.append({"title": "ss", "paragraphs": []})
        with self.assertRaises(ValueError):
            by_article(books, 1)

    def test_earliest(self) -> None:
        """Deduplicate before choosing a split, then hash request IDs."""
        books: list[File] = [
            {"title": "a", "paragraphs": [{"context": "old.", "qas": [query("a")]}]},
            {
                "title": "b",
                "paragraphs": [
                    {"context": "OLD .", "qas": [query("b")]},
                    {"context": "new", "qas": [query("c"), query("d")]},
                ],
            },
        ]
        used: Counter[str] = Counter()
        a, b = collect(books, ["train", "dev"], "dev", set(), used)
        self.assertEqual({a.row, b.row}, {2})
        self.assertEqual(used["discarded"], 1)
        self.assertEqual({a.query["id"], b.query["id"]}, {"c", "d"})
        books[-1]["paragraphs"][-1]["qas"].append(query("d"))
        with self.assertRaises(ValueError):
            collect(books, ["train", "dev"], "dev", set(), used)

    def test_boundaries(self) -> None:
        """A partial Mass can occur later as a whole Mass."""
        text = "A foxlet fox."
        g = query("a")
        c = Case(0, 0, "a", text, g)
        a = labels(c, parts(text), Counter())
        self.assertEqual(a["starts"], [0, None])
        self.assertEqual(positions(parts(text), ("fox",)), [2])
        self.assertEqual(a, json.loads(json.dumps(reference(c))))
        g["answers"][1]["answer_start"] = 9
        self.assertEqual(labels(c, parts(text), Counter())["starts"], [0, 2])
        self.assertEqual(positions(("q",) * 5, ("q",) * 3), [0, 1, 2])
        for start in (-1, 2, 10, 13, 290):
            bad = {"text": "fox", "answer_start": start}
            if start == 2:
                self.assertIsNone(location(text, bad, list(coordinates(text))))
                continue
            with self.assertRaises(ValueError):
                location(text, bad, list(coordinates(text)))
            with self.assertRaises(ValueError):
                offset(text, bad)

    def test_distractor(self) -> None:
        """Validate the annotation even for an unsupported question."""
        q = query("name")
        q["answers"] = []
        text = "A foxlet fox."
        c = Case(10, 11, "animals", text, q)
        with self.assertRaises(ValueError):
            labels(c, parts(text), Counter())
        q["is_impossible"] = True
        self.assertEqual(
            labels(c, parts(text), Counter()), json.loads(json.dumps(reference(c)))
        )
        q["plausible_answers"] = [{"text": "fox", "answer_start": 3}]
        with self.assertRaises(ValueError):
            labels(c, parts(text), Counter())

    def test_hidden_fields(self) -> None:
        """Reject a visible row with an added address even when the checksum agrees."""
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "requests.jsonl"
            r = Case(1, 2, "name", "A foxlet fox.", query("x"))
            q = [list(parts(r.text)), list(parts(r.query["question"]))]
            saved(p, q)
            verify(p, [r], "dev", Counter(), gold=False)
            saved(p, [*q, 2])
            with self.assertRaises(ValueError):
                verify(p, [r], "dev", Counter(), gold=False)
            with self.assertRaises(ValueError):
                verify(p, [], "dev", Counter(), gold=False)
