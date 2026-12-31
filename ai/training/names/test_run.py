"""Check where evidence for extending a proposal can come from."""

# ruff: file-ignore[pytest-unittest-assertion]  # No external test dependency.

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.completion.index import build
from ai.training.definitions.run import Corpus
from ai.training.definitions.study import Trial
from ai.training.names.run import HERE, Evidence, decisions, elsewhere, possible
from ai.training.names.score import Case, tallies


class Endings(unittest.TestCase):
    """Exclude the local row and count distinct other witnesses per Collection."""

    def test_positions(self) -> None:
        """Check both signs, punctuation, width and duplicate mentions in one row."""
        rows = [
            "Call La Paz on Tuesday .",
            "La Paz on Tuesday and La Paz on Tuesday .",
            "La Paz on Thursday .",
            "Paz La .",
            "Tell Paz on Tuesday .",
            "La",
            "Paz on Tuesday .",
        ]
        with TemporaryDirectory() as tmp:
            directory = Path(tmp)
            source = directory / "train.txt"
            source.write_text("\n".join(rows) + "\n", encoding="utf-8")
            (directory / "train.titles").write_text(
                "La Paz\n" + "Unknown\n" * (len(rows) - 1), encoding="utf-8"
            )
            build(source, directory / "index")
            book = Corpus(directory)
            options = list(possible(book, rows[0].split(), 0, 1))
            self.assertEqual([o.whole for o in options], [2, 2, 1])
            self.assertEqual(options[0].backward, 1)
            self.assertTrue(options[0].heading)
            self.assertTrue(decisions(options[0])["capital_end"])
            self.assertFalse(decisions(options[1])["capital_end"])
            self.assertFalse(decisions(options[2])["capital_end"])
            self.assertEqual(list(possible(book, rows[0].split(), 0, 4)), [])
            ids = book.table.encode(["La", "Paz"])
            self.assertEqual(elsewhere(book.table, ids, 3), 3)

    def test_direction(self) -> None:
        """The less common endpoint can make an extension pass by itself."""
        obs = Evidence(
            "city of lights",
            3,
            2,
            1,
            100,
            20,
            capitals=False,
            initial=True,
            heading=False,
        )
        self.assertTrue(decisions(obs)["capital_end"])
        self.assertFalse(decisions(obs)["capital"])
        self.assertFalse(decisions(obs)["both"])
        self.assertFalse(decisions(obs)["backward"])
        self.assertFalse(decisions(obs._replace(ends=21))["tenth"])

    def test_credit(self) -> None:
        """Tie the second prompt to its first one without merging their outcomes."""
        a = Case(
            Trial("campus", "first", "new haven"),
            {"base": "new", "all": "new haven", "switch": "1", "capital": "new haven"},
        )
        b = Case(
            Trial("campus", "second", "new haven"),
            {"base": "new", "all": "new york", "switch": "1", "capital": "new york"},
        )
        results = tallies([a, b], "capital", paired=True)
        self.assertEqual(results["short"], 2)
        self.assertEqual(results["possible"], 1)
        self.assertEqual(results["gain"], 1)
        self.assertEqual(results["both"], 0)

    def test_keys(self) -> None:
        """Each paired request has an independent source and two distinct prompts."""
        labels = (HERE / "questions.tsv").read_text(encoding="utf-8").splitlines()
        links = (HERE / "sources.tsv").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(set(labels)), 320)
        for source, first, second in zip(links, labels[::2], labels[1::2], strict=True):
            subject, url = source.split("\t")
            group, prompt, expected = first.split("\t")
            other, changed, answer = second.split("\t")
            self.assertTrue(url.startswith(("http://", "https://")))
            self.assertEqual((group, expected), (other, answer))
            self.assertNotEqual(prompt, changed)
            self.assertIn(subject, prompt)
            self.assertIn(subject, changed)
