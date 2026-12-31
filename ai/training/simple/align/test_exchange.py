# ruff: file-ignore[pytest-unittest-assertion]
"""Exercise two consecutive changes of origin from shuffled and initially unpaired rows."""

from __future__ import annotations

import csv
import string
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.simple.align import compare, exchange, ledger, lineage, prepare, score
from ai.training.simple.align.test_align import data


def observed(folder: Path) -> None:
    """Set up two lexical exchanges followed by an initially unaligned third."""
    ordinary = []
    simple = []
    for i, suffix in enumerate(string.ascii_lowercase):
        prefix = f"example{suffix} address{suffix} : . . . . "
        if i < 8:
            a, b = f"origin{suffix} harbor", f"origin{suffix} port"
        elif i < 16:
            a, b = f"origin{suffix} city", f"origin{suffix} town"
        elif i % 2:
            a, b = "city official", "town officer"
        else:
            a, b = "harbor official", "port officer"
        ordinary.append(prefix + a)
        simple.append(prefix + b)
    data(folder, "train", "en", ordinary)
    # Disagree with the answer key deliberately. The paragraphs can find
    # their counterparts by their unique written addresses.
    data(folder, "train", "simple", list(reversed(simple)))
    data(folder, "dev", "en", ["new place without numbers harbor official city"])
    data(folder, "dev", "simple", ["new place without numbers port officer town"])


class TestExchange(unittest.TestCase):
    """Use small prose files to check exact counts and witness provenance."""

    def test_unaligned(self) -> None:
        """Derive a correspondence whose two surrounding anchors were learned first."""
        with TemporaryDirectory() as path:
            root = Path(path)
            work = root / "work"
            observed(root)
            writer = prepare.compile_program("match", work)
            for part in ("train", "dev"):
                folder = prepare.prepare(part, root, work)
                prepare.write(folder, writer)
                ledger.export(part, work)
            score.run("dev", root, work)
            exchange.learn(work)
            lineage.run(work)
            with (work / "lexicon" / "lineage.tsv").open(encoding="utf-8") as f:
                evidence = list(csv.DictReader(f, delimiter="\t"))
            self.assertTrue(all(item["correct"] == "0" for item in evidence))
            self.assertEqual(sum(int(item["only_derived"]) for item in evidence), 10)
            self.assertEqual(len(evidence), 5)
            words = exchange.words(work / "train")
            first = exchange.direct(words, work / "lexicon" / "direct")
            second = exchange.direct(words, work / "lexicon" / "twice")
            self.assertIn(("harbor", "port", 8), first)
            self.assertIn(("city", "town", 8), first)
            self.assertNotIn(("official", "officer"), [(x, y) for x, y, _ in first])
            self.assertIn(("official", "officer", 10), second)
            folder = work / "dev"
            control: list[exchange.Link] = []
            files = exchange.maps(
                folder, {"original": control, "direct": first, "twice": second}
            )
            exchange.issue(folder, files, prepare.compile_program("transfer", work))
            compare.check(folder)
            for mode in ("hidden", "visible"):
                report = compare.Comparison(folder, "dev", mode)
                for key in ("original", "direct", "twice"):
                    report.compare(key)
                original = report.summary[("same", "simple", "original")]
                self.assertEqual(original.changed, 0)
                self.assertEqual(original.before, original.after)
                self.assertEqual(report.summary[("same", "simple", "twice")].after, 1)

    def test_rotation(self) -> None:
        """Each exchange changes partners. Each spelling occurs just once again."""
        source = [(str(i), f"b{i}", i + 3) for i in range(7)]
        shuffled = exchange.rotate(source)
        self.assertEqual({x for x, _, _ in shuffled}, {x for x, _, _ in source})
        self.assertEqual({y for _, y, _ in shuffled}, {y for _, y, _ in source})
        self.assertTrue(set(shuffled).isdisjoint(source))
