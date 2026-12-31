# ruff: file-ignore[pytest-unittest-assertion]
"""Compare sparse continuation scoring with a direct visit to every opening."""

from __future__ import annotations

import csv
import subprocess
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.returns.shorter.run import directory
from ai.training.prose.returns.shorter.test_links import records, text
from ai.training.prose.run import compile_program

RULES = (
    "prior",
    "reopen",
    "stay",
    "recur",
    "resume_X",
    "resume_3",
    "resume_cut",
    "resume_origin",
    "verify_X",
    "verify_3",
    "verify_cut",
    "verify_origin",
    "verify_12",
    "require_X",
    "require_3",
    "require_cut",
    "require_origin",
    "require_12",
)
type Counters = dict[tuple[str, str, int], Counter[str]]


class Invented:
    """Issue invented ballots to exercise both early and late changes."""

    def __init__(self) -> None:
        """Set up synthetic paragraphs, with and without room for a long answer."""
        self.lines = [list(range(1, n + 1)) for n in (48, 44, 37, 22, 11, 2)]
        self.proposals: list[int] = []
        self.marks: list[int] = []
        self.one: list[int] = []
        self.three: list[int] = []
        self.basic: list[list[int]] = []
        self.offers: dict[int, dict[str, list[int]]] = {}

    def add(self, i: int, future: list[int], width: int, *, miss: bool) -> None:
        """Use varied agreement, displacement, substitution and continuation lengths."""
        w = 1 + i % 5
        h = i % 6
        shorter = i % 3 == 0
        v = 1
        limit = 3 if shorter else width
        common = [5, 6, 8, 11, 12, 14, 23, 24][i % 8]
        copy = [*future, *([0] * 24)][:24]
        if not miss:
            copy[0] = 999
        again = copy.copy()
        if i % 3:
            copy[8] = 999
        else:
            again[8] = 999
        self.proposals.extend(
            [i, 3, 1, 2, 0, 0, w + 256 * v + 65536 * h, *copy[:6], int(shorter), 0]
        )
        self.marks.extend([i, common, common, 1, *([0] * 8), *copy, *again])
        choices = {"reopen": copy[:6], "stay": copy, "recur": again}
        for name, length in (
            ("X", w + h),
            ("3", w + h + 3),
            ("cut", limit),
            ("origin", limit + w + h),
            ("12", 12),
        ):
            n = max(6, length)
            if name != "12":
                choices["resume_" + name] = copy[:n]
            if n <= common:
                choices["verify_" + name] = copy[:n]
                choices["require_" + name] = copy[:6]
        self.offers[i] = choices

    def prepare(self, base: Path) -> None:
        """Only the test harness has direct access to the invented answers."""
        path = base / "prose"
        starts = text(path / "dev", self.lines)
        train = text(base / "links" / "index", [*self.lines, [999] * 7])
        records(path / "dev" / "pages", list(range(len(self.lines))))
        records(path / "overlap" / "dev.rows", [0] * (2 * len(self.lines)))
        records(path / "returns" / "support" / "dev.whole.replies", [])
        for r, line in enumerate(self.lines):
            for j in range(len(line)):
                i = len(self.basic)
                future = [*line[j + 1 :], 0]
                proposed = j >= 9 and j % 5 in {0, 1, 4}
                miss = proposed and (i + 1) % 4 != 0
                width = min(j + 1, 4 + i % 18)
                p = train[-2] if miss else starts[r] + j
                self.one.extend([width, 1, 1, p, 1, p, 1, 0])
                self.three.extend([3, 1, 1, p, 1, p, 1, 0])
                self.basic.append([999] * 6 if miss else future[:6])
                if proposed:
                    self.add(i, future, width, miss=miss)
        records(path / "literal" / "dev.one", self.one)
        records(path / "literal" / "dev.three", self.three)
        records(base / "dev.additions", self.proposals)
        records(base / "dev.trace", self.marks)

    def extend(self, i: int, rule: str, future: list[int]) -> list[int]:
        """Concatenate replies through the first departure from the synthetic text."""
        result: list[int] = []
        while len(result) < min(len(future), 24):
            pos = i + len(result)
            result.extend(self.offers.get(pos, {}).get(rule, self.basic[pos]))
            if result != future[: len(result)] or 0 in result:
                break
        return result

    def expected(self) -> Counters:
        """Count the true paired changes from all starts, including unaffected ones."""
        totals: Counters = {}
        i = 0
        for line in self.lines:
            for j in range(len(line)):
                future = [*line[j + 1 :], 0]
                outputs = {name: self.extend(i, name, future) for name in RULES}
                for n in (6, 12, 18, 24):
                    hit = {
                        name: out[: min(n, len(future))] == future[:n]
                        for name, out in outputs.items()
                    }
                    for name in RULES[1:]:
                        groups = (
                            ("all.real", "all.end") if len(future) > n else ("all.end",)
                        )
                        for group in groups:
                            c = totals.setdefault((group, name, n), Counter())
                            c["denominator"] += 1
                            c["gain"] += hit[name] and not hit["prior"]
                            c["loss"] += not hit[name] and hit["prior"]
                            c["better"] += hit[name] and not hit["reopen"]
                            c["worse"] += not hit[name] and hit["reopen"]
                            short = hit[name.replace("verify_", "require_")]
                            c["wait_gain"] += hit[name] and not short
                            c["wait_loss"] += not hit[name] and short
                            c["starts"] += name in self.offers.get(i, {})
                i += 1
        return totals


class TestContinuation(unittest.TestCase):
    """Check all matched prefixes before the handoff to another origin."""

    def test_all_starts(self) -> None:
        """Match an independent calculation with cases ending near each cut."""
        with TemporaryDirectory(dir=directory(pilot=True)) as folder:
            base = Path(folder)
            data = Invented()
            data.prepare(base)
            exe = compile_program("returns/shorter/follow", base)
            measured = subprocess.check_output(
                [exe, base, "dev", base / "dev"], text=True
            )
            expected = data.expected()
            for row in csv.DictReader(measured.splitlines(), delimiter="\t"):
                key = row["group"], row["rule"], int(row["length"])
                if key not in expected:
                    continue
                for field, value in expected.pop(key).items():
                    self.assertEqual(value, int(row[field]), (key, field))
            self.assertFalse(expected)
