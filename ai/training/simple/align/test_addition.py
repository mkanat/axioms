# ruff: file-ignore[pytest-unittest-assertion]
"""An alignment can propose a new paragraph without erasing any literal evidence."""

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.simple.align import addition, compare, exchange, ledger, prepare, score
from ai.training.simple.align.test_align import data


def observations(root: Path) -> None:
    """Ensure no solitary common word in the first question can supply a proposal."""
    for lang in ("en", "simple"):
        data(
            root,
            "train",
            lang,
            ["train a b c port hill lake . city . town . player runner"] * 65,
        )
    data(
        root,
        "dev",
        "en",
        [
            "Alpha beta gamma nr city . port",
            "Alpha beta gamma nr city . hill . water",
            "Alpha beta gamma nr city city . lake",
        ],
    )
    data(
        root,
        "dev",
        "simple",
        [
            "Marker echo foxtrot golf town . port",
            "Marker echo foxtrot golf town . hill . water",
            "Marker echo foxtrot golf town . lake",
        ],
    )


def links(work: Path) -> None:
    """Supply two controlled proposals and their rotations using training spellings."""
    lex = work / "lexicon"
    lex.mkdir()
    ids = {w: i for i, w in enumerate(exchange.words(work / "train"))}
    with (lex / "direct.support").open("w", encoding="ascii") as f:
        for a in ("port", "hill"):
            print(ids["city"], ids["town"], 0, ids[a], ids[a], -2, file=f)
    first = [("city", "town", 3), ("player", "runner", 3)]
    zero: list[exchange.Link] = []
    exchange.maps(
        work / "dev",
        {
            "original": zero,
            "direct": first,
            "twice": first,
            "supplied": first,
            "rotate": exchange.rotate(first),
        },
    )


class TestNewOrigins(unittest.TestCase):
    """Check direction, learned and rotated correspondences, and applicant exclusions."""

    def test_rare_alignment(self) -> None:
        """The original proposal list lacks exactly one recoverable unique answer."""
        with TemporaryDirectory() as p:
            temp = Path(p)
            work = temp / "work"
            observations(temp)
            prepare.prepare("train", temp, work)
            folder = prepare.prepare("dev", temp, work)
            prepare.write(folder, prepare.compile_program("match", work))
            ledger.export("dev", work)
            score.run("dev", temp, work)
            links(work)
            addition.run("dev", work)
            for mode in ("visible", "hidden"):
                report = compare.Comparison(folder, "dev", mode, "addition")
                details = {rule: report.observed(rule) for rule in addition.RULES}
                for rule, table in addition.RULES.items():
                    report.compare(rule, table)
                for lang in ("en", "simple"):
                    result = report.summary[("same", lang, "expands")]
                    self.assertEqual(result.gain_omitted, 1)
                    self.assertEqual(result.after, 2)
                    self.assertEqual(result.loss, 0)
                    self.assertEqual(
                        report.summary[("same", lang, "permuted")].after, 1
                    )
                    q = report.book.names[lang].index(prepare.Name("dev", "same", 1))
                    baseline = compare.idea(details["original"], lang, q).answer.rank
                    for rule in ("local", "extended", "any", "attested", "expands"):
                        r = compare.idea(details[rule], lang, q)
                        self.assertTrue(r.mutual)
                        self.assertEqual(r.answer.rank, baseline + (1 << 24))
                    for rule in ("opposite_side", "permuted", "rotation"):
                        r = compare.idea(details[rule], lang, q)
                        self.assertEqual(r.answer.rank, baseline)
