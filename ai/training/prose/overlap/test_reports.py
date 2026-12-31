"""Verify consistency across published tables without the large local corpus."""

# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import unittest
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).parent


def rows(part: str, name: str = "dev") -> list[list[str]]:
    """Read a small recorded report."""
    text = (ROOT / part / "results" / (name + ".txt")).read_text(encoding="utf-8")
    return [line.split() for line in text.splitlines() if line]


class Reports(unittest.TestCase):
    """Compare independently generated views of the same evidence."""

    def test_author(self) -> None:
        """Adding writers must preserve every earlier author comparison."""
        first = rows("pairs", "dev-author")
        full = rows("pairs")
        start = next(i for i, r in enumerate(first) if r[:2] == ["writer", "author"])
        begin = next(i for i, r in enumerate(full) if r[:2] == ["writer", "author"])
        self.assertEqual(first[start:], full[begin : begin + len(first) - start])
        report = rows("")
        total, absence = int(report[0][3]), int(report[0][5])
        counts = next(r for r in report if r[0] == "all" and len(r) == 9)
        self.assertEqual(sum(map(int, counts[2:])), total)
        self.assertEqual(sum(map(int, counts[2:-1])), absence)

    def test_triples(self) -> None:
        """Require the earlier triple controls and larger-set readout to agree."""
        source = {r[0]: r for r in rows("collections")}
        depth = {r[0]: r for r in rows("depth")}
        for previous, name in (
            ("all", "all"),
            ("alpha", "alpha"),
            ("four_all", "tight"),
            ("same_all", "same"),
        ):
            a, b = source[previous], depth["3_" + name]
            self.assertEqual(a[1:10], b[1:10])
            self.assertEqual(a[12:15], b[10:13])
            self.assertEqual(a[13], b[13])
        for shared in range(1, 5):
            for name in ("all", "sparse", "lexical", "lexical_tight"):
                key = f"{shared}_{name}"
                a, b = source[key], depth["3_" + key]
                self.assertEqual(a[1], b[1])
                self.assertEqual(a[5], b[2])
                self.assertEqual(a[8:], b[3:6] + b[7:9])

    def test_equal_opportunities(self) -> None:
        """Compare each full-window result and the balanced first-position panels."""
        source = {r[0]: r for r in rows("depth")}
        trial = {r[0]: r for r in rows("depth", "dev-balanced")}
        for name in ("all", "alpha"):
            self.assertEqual(source["6_" + name][11], trial[name][-1])
        for shared in range(1, 5):
            for name in ("all", "lexical", "sparse"):
                key = f"{shared}_{name}"
                full, subset = source["6_" + key], trial[key]
                self.assertEqual(full[8], subset[-1])
                for score, mean in zip(
                    subset[2:], trial[key + "_mean"][2:], strict=True
                ):
                    w, t, loss = map(int, score.split("/"))
                    self.assertEqual(w + t + loss, int(subset[1]))
                    self.assertAlmostEqual((w + t / 2) / (w + t + loss), float(mean))

    def test_frames(self) -> None:
        """Check every denominator and nested restriction in the exchange table."""
        for r in rows("frames"):
            if not r[0].isdigit():
                continue
            n = int(r[3])
            self.assertEqual(len(r), 7 + int(r[0]))
            for measure in r[4:]:
                self.assertEqual(sum(map(int, measure.split("/"))), n)
            if r[2].endswith(("pairs", "triples")):
                self.assertEqual(r[6], f"0/{n}/0")
            if r[2].endswith("triples"):
                self.assertEqual(r[7], f"0/{n}/0")

    def test_replies(self) -> None:
        """Reconcile the six search, the piece tables and all exact recoveries."""
        for path in sorted((ROOT / "replies" / "results").glob("dev-*-exact.txt")):
            batch = path.name.removesuffix("-exact.txt")
            data = rows("replies", batch)
            exposure = {
                data[i - 1][1]: tuple(map(int, data[i + 1]))
                for i, r in enumerate(data)
                if r[0] == "listed"
            }
            exact = {
                r[0]: tuple(map(int, r[1:]))
                for r in rows("replies", batch + "-exact")[2:]
                if r[0] != "width"
            }
            self.assertEqual(exposure.keys(), exact.keys())
            for r in data:
                if r[0] in exposure and r[1] in {
                    "unsupplied",
                    "all",
                    "opening",
                    "earlier",
                    "training",
                }:
                    e = exposure[r[0]]
                    self.assertEqual(e[0], sum(e[1:4]))
                    self.assertEqual(e[4], sum(e[5:8]))
                    expected = {
                        "all": e[3],
                        "unsupplied": e[7],
                        "earlier": e[5],
                        "opening": e[6],
                        "training": e[3] - e[4],
                    }
                    self.assertEqual(sum(map(int, r[3:])), expected[r[1]])
                    self.assertEqual(int(r[2]), expected[r[1]])
            for name, counts in exact.items():
                self.assertEqual(counts[0], exposure[name][12])
                self.assertLessEqual(counts[1], counts[0])
                self.assertLessEqual(counts[4], counts[0])

    def test_partition_widths(self) -> None:
        """The enumeration and the posting-based width counts must match."""
        for path in sorted((ROOT / "replies" / "results").glob("dev-*-assembly.txt")):
            batch = path.name.removesuffix("-assembly.txt")
            counts: dict[str, list[int]] = defaultdict(lambda: [0] * 7)
            totals = {}
            label = ""
            for r in rows("replies", batch + "-exact")[2:]:
                if r[0] == "width":
                    counts[label][int(r[1])] = int(r[-1])
                else:
                    label = r[0]
                    totals[label] = {"all": int(r[1]), "disjoint": int(r[5])}
            for r in rows("replies", batch + "-assembly")[1:]:
                total = totals[r[0]][r[1]]
                self.assertEqual(int(r[3]), total)
                self.assertEqual(sum(map(int, r[4:11])), total)
                self.assertEqual(sum(map(int, r[11:])), total)
                self.assertEqual((r[5], r[-1]), ("0", "0"))
                if r[1:3] == ["all", "training"]:
                    self.assertEqual(counts[r[0]], list(map(int, r[11:])))

    def test_opportunities(self) -> None:
        """Check subsets selected before and after observing correct replies."""
        data = rows("replies", "dev-opportunity")[1:]
        counts = {(r[0], r[1], r[2]): tuple(map(int, r[3:])) for r in data}
        for name in ("primary", "partners", "support"):
            for line in rows("replies", "dev-" + name + "-exact")[2:]:
                if line[0] == "width":
                    continue
                writer = line[0]
                full = counts[(writer, "all", "all")]
                disjoint = counts[(writer, "disjoint", "all")]
                first = counts[(writer, "first", "all")]
                self.assertEqual(full[3], int(line[1]))
                self.assertEqual(full[4], int(line[3]))
                self.assertEqual(disjoint[1], full[1])
                self.assertEqual(first[0], first[1])
                self.assertEqual(first[1], full[1])
                self.assertEqual(first[3], first[4])
                self.assertLessEqual(disjoint[3], int(line[5]))
                self.assertEqual(counts[(writer, "all", "letters")][3], int(line[6]))
                for kind in ("all", "letters", "unknown"):
                    panels = [
                        counts[(writer, key, kind)]
                        for key in ("all", "disjoint", "first")
                    ]
                    for a, b, c in zip(*panels, strict=True):
                        self.assertGreaterEqual(a, b)
                        self.assertGreaterEqual(b, c)
        for a, b, n, m, u, v in rows("replies", "dev-support-retained")[1:]:
            self.assertLessEqual(int(m), int(n))
            self.assertEqual(int(u), counts[(a, "all", "all")][0])
            self.assertEqual(int(v), counts[(b, "all", "all")][0])
