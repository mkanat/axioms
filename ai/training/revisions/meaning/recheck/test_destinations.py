# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Verify destination decisions with invented displays, articles and forecasts."""

from __future__ import annotations

from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory
from unittest import TestCase

from ai.training.revisions.meaning.recheck.destinations import (
    Reference,
    compare,
    evaluate,
    independent,
    issue,
    relation,
    resolve,
    summarize,
    trials,
)


class DisplayTest(TestCase):
    """Check the evidence for each spelling before scoring."""

    def test_conflicts(self) -> None:
        """A late conflict or unresolved repeat disqualifies the complete spelling."""
        rows = [
            "1 10 5 1",
            "1 10 6 1",
            "1 10 7 1",
            "1 10 8 1",
            "1 11 9 0",
            "2 12 9 1",
            "2 0 10 0",
            "3 13 8 0",
            "4 14 7 1",
            "4 14 7 1",
            "4 14 8 0",
            "5 15 7 1",
            "5 16 8 1",
            "6 0 6 1",
        ]
        for data in (rows, list(reversed(rows))):
            self.assertEqual(resolve(data), {4: Reference(14, {7})})
        with self.assertRaisesRegex(ValueError, "Invalid display"):
            resolve(["7 13 12 2"])

    def test_witnesses(self) -> None:
        """Compare the subset checks with every assignment on four articles."""
        sets = [{p for p in range(4) if mask & (1 << p)} for mask in range(16)]
        for size in (2, 3):
            for groups in product(sets, repeat=size):
                possible = any(len(set(p)) == size for p in product(*groups))
                self.assertEqual(independent(*groups), possible, groups)

    def test_joint_witnesses(self) -> None:
        """Both pairs can be valid despite a shortage of pages for the triple."""
        rows = [(1, 2, 32, 1, 1), (1, 3, 32, 2, 2)]
        now = {
            1: Reference(10, {1, 2, 3}),
            2: Reference(10, {1}),
            3: Reference(20, {1}),
        }
        self.assertTrue(relation(now, 1, 2))
        self.assertTrue(relation(now, 1, 3) is False)
        self.assertIsNone(relation(now, 2, 3))
        self.assertEqual(list(trials(rows, now)), [])
        now[2].witnesses.add(2)
        self.assertEqual(len(list(trials(rows, now))), 1)


class DestinationScoreTest(TestCase):
    """Exercise the open and paired decisions with different available evidence."""

    def test_panels(self) -> None:
        """Keep all unknowns in the open count and average equally across origins."""
        now = {
            1: Reference(100, {11, 12}),
            2: Reference(100, {11, 13}),
            3: Reference(200, {12, 13}),
            4: Reference(200, {14}),
            5: Reference(300, {16, 17}),
            6: Reference(300, {17, 18}),
            7: Reference(400, {18, 19}),
        }
        prior = {1: Reference(10, {1}), 2: Reference(10, {1}), 3: Reference(20, {2})}
        data = [
            (1, 2, 32, 6, 0),
            (1, 3, 32, 3, 4),
            (1, 4, 0, 6, 1),
            (1, 8, 0, 7, 0),
            (5, 6, 32, 2, 3),
            (5, 7, 32, 4, 2),
        ]
        groups, totals = evaluate(data, "pages", now, prior)
        self.assertEqual(
            summarize(groups["all"], control=False), (2, 3, 1, 1, 1, "37.5000", 1, 1)
        )
        self.assertEqual(
            summarize(groups["all"], control=True), (2, 3, 1, 0, 2, "50.0000", 0, 0)
        )
        self.assertEqual(groups["strict"], groups["replicated"])
        self.assertEqual(groups["strict"][1].wins, 1)
        self.assertEqual(groups["fresh"][1].ties, 1)
        self.assertEqual(groups["fresh"][1].total, 1)
        self.assertEqual(len(groups["disjoint"]), 2)
        self.assertEqual(totals[("broad", "pages")], [2, 2, 1, 0, 1, 1, 0])
        self.assertEqual(totals[("broad_multiple", "signed")], [2, 2, 2, 1, 1, 1, 1])
        self.assertEqual(totals[("strict", "pages")], [2, 2, 2, 1, 1, 2, 1])

    def test_abstentions(self) -> None:
        """An unresolved leader, an unsupported choice and a tie are different."""
        rows = [(1, 2, 32, 5, 0), (1, 3, 0, 5, 0)]
        _, counts = evaluate(rows, "third", {}, {})
        self.assertEqual(counts[("broad", "third")], [1, 0, 0, 0, 0, 0, 0])
        self.assertEqual(counts[("strict", "third")], [1, 1, 0, 0, 0, 0, 0])
        self.assertEqual(counts[("strict", "signed")], [1, 0, 0, 0, 0, 0, 0])
        self.assertNotIn(("strict_multiple", "third"), counts)

    def test_files(self) -> None:
        """Replay both layouts, saving counts with no reference tables available."""
        with TemporaryDirectory() as location, redirect_stdout(StringIO()):
            path = Path(location)
            (path / "train").mkdir()
            (path / "dev.displays").write_text("", encoding="ascii")
            (path / "test.displays").write_text(
                "1 10 1 1\n1 10 2 1\n2 10 2 1\n2 10 3 1\n3 11 3 1\n3 11 1 1\n",
                encoding="ascii",
            )
            for name, size in (("arcs", 24), ("pathways", 18)):
                with (path / "train" / f"{name}.scores").open("wb") as f:
                    for y, primary, control in ((2, 5, 1), (3, 3, 4)):
                        words = [99] * size
                        words[:4] = 1, y, 32, primary
                        words[-6] = control
                        f.write(pack(f"<{size}I", *words))
            issue(path)
            for name, rule in (("arcs", "pages"), ("pathways", "third")):
                paired = ["header"]
                opened = ["header"]
                for panel in ("all", "strict", "replicated", "fresh", "disjoint"):
                    paired.extend(
                        (
                            f"{panel} {rule} 1 1 1 0 0 100.0000 1 0",
                            f"{panel} signed 1 1 0 0 1 0.0000 0 0",
                        )
                    )
                for screen in ("broad", "strict", "broad_multiple", "strict_multiple"):
                    opened.extend(
                        (
                            f"{screen} {rule} 1 1 1 1 0 1 1",
                            f"{screen} signed 1 1 1 0 1 1 0",
                        )
                    )
                (path / f"test.{name}.choices").write_text(
                    "\n".join(paired), encoding="ascii"
                )
                (path / f"test.{name}.open").write_text(
                    "\n".join(opened), encoding="ascii"
                )
            compare(path)
            (path / "test.pathways.open").write_text("header\n", encoding="ascii")
            with self.assertRaisesRegex(ValueError, "disagrees"):
                compare(path)
