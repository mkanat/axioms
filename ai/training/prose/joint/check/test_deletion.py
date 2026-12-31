# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Check the effects of excluding one occurrence and one complete article."""

from __future__ import annotations

import unittest
from struct import pack

from ai.training.prose.joint.check.deletion import (
    Articles,
    Case,
    Placement,
    Result,
    omit,
    status,
)
from ai.training.prose.joint.check.orders import Query
from ai.training.prose.joint.check.replay import Record


class Deletion(unittest.TestCase):
    """Exercise winning-address selection, surviving evidence and boundaries."""

    query = Query(0, 1, 4, (1, 2, 3, 4), 5, Record(4, 2, 3, 17, 0, 2), Record())

    def test_end(self) -> None:
        """The winning End belongs to its paragraph's article."""
        articles = Articles(
            memoryview(pack("<5I", 2, 5, 11, 14, 19)).cast("I"),
            memoryview(pack("<4I", 2, 2, 4, 8)).cast("I"),
        )
        self.assertEqual(articles.locate(4), (2, range(2, 11)))
        self.assertEqual(articles.locate(10), (2, range(2, 11)))
        self.assertEqual(articles.locate(11), (4, range(11, 14)))
        self.assertEqual(articles.locate(18), (8, range(14, 19)))
        with self.assertRaises(ValueError):
            articles.locate(19)

    def test_repeated(self) -> None:
        """Remove repeated support from one article and keep a rival End."""
        rows = [Placement(4, "5", 17), Placement(10, "5", 17), Placement(13, "", 17)]
        site = omit(self.query, rows, range(4, 5))
        article = omit(self.query, rows, range(2, 11))
        case = Case.parse(self.query, (0, 2, *site.packed(), *article.packed()))
        self.assertEqual(case.groups(), ["all", "within"])
        self.assertEqual(site.winner, Record(10, 1, 2, 17, 1, 2))
        self.assertEqual(article.winner, Record(13, 1, 1, 17, 0, 1))
        self.assertEqual(
            case.choices(7),
            {
                "remove_site": 5,
                "remove_article": 0,
                "two_sites": 5,
                "two_articles": 7,
                "still_site": 5,
                "still_article": 7,
            },
        )

    def test_lower(self) -> None:
        """A formerly losing row can retain the answer at a weaker rank."""
        q = self.query._replace(ordinary=Record(4, 1, 1, 25, 0, 1))
        rows = [Placement(4, "5", 25), Placement(13, "5", 17)]
        vote = omit(q, rows, range(2, 11))
        self.assertEqual(vote.retained, 0)
        self.assertEqual(status(q, vote, 7)["lower_same"], 1)
        self.assertEqual(vote.reply(1, 7), 5)

    def test_silence(self) -> None:
        """Distinguish no placement, no agreement, a weak rank and returning One."""
        for kind, vote in (
            ("none", Result(3, 0, 0, 0, Record())),
            ("silent", Result(2, 1, 0, 0, Record())),
            ("weak", Result(2, 1, 0, 5, Record(13, 1, 1, 9, 0, 1))),
            ("one", Result(2, 1, 0, 7, Record(13, 1, 1, 17, 0, 1))),
        ):
            self.assertEqual(status(self.query, vote, 7)[kind], 1)
            self.assertEqual(vote.reply(1, 7), 7)
