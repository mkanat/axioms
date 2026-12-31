# ruff: file-ignore[pytest-unittest-assertion]
"""Independently enumerate possible return positions on small artificial books."""

from __future__ import annotations

import subprocess
from collections import Counter
from csv import DictReader
from typing import TYPE_CHECKING
from unittest import TestCase

from ai.training.prose.opening import test_opening as opening
from ai.training.prose.opening.books.run import HERE
from ai.training.prose.opening.direct import widths
from ai.training.prose.opening.run import compile_cpp

if TYPE_CHECKING:
    from ai.training.prose.opening.ledger import Decision, Tokens


def placements(p: Tokens, truth: Tokens, case: opening.Fixture) -> set[tuple[int, int]]:
    """Try every admissible opening and every full start inside the next six."""
    return {
        (len(p) + h, w)
        for w in widths(p, case.alpha, case.frequency, 0)
        for h in range(7 - w)
        if p[:w] == truth[h : h + w]
    }


def counts(case: opening.Fixture, results: list[Decision], r: int) -> Counter[str]:
    """Keep the first complete proposal for each physical position and width."""
    actual = tuple(case.dev.row(r))
    issued = {d.cut: d for d in results if d.row == r}
    possible: set[tuple[int, int]] = set()
    chosen: dict[tuple[int, int], bool] = {}
    score: Counter[str] = Counter()
    for q in range(1, len(actual) - 5):
        p, truth = actual[:q], actual[q : q + 6]
        good = placements(p, truth, case)
        possible.update(good)
        score["n6"] += 1
        score["room"] += q >= 6
        score["letters"] += q >= 6 and case.alpha[p[0]] > 0
        score["legal"] += any(widths(p, case.alpha, case.frequency, 0))
        score["possible"] += bool(good)
        score["wider"] += any(w > 1 for _, w in good)
        if q not in issued:
            continue
        d = issued[q]
        score["frames"] += 1
        score["supported"] += bool(good)
        selected = any(w == d.width for _, w in good)
        score["chosen"] += selected
        source = case.matrix.site(d.move.index)
        score["returns"] += source.step < 6
        if source.step + d.width > 6:
            continue
        target = q + source.step, d.width
        right = source.answer(case.train, p, d.width) == truth
        score["complete"] += 1
        score["available"] += selected
        score["placed"] += target in good
        score["exact"] += right
        chosen.setdefault(target, right)
    score["positions"] = len(possible)
    score["proposals"] = len(chosen)
    score["right"] = len(possible.intersection(chosen))
    score["six"] = sum(chosen.values())
    return score


class BookTest(TestCase):
    """Test punctuated openings, varying widths and overlapping true placements."""

    def test_all(self) -> None:
        """Run the original writers then compare every new audit column."""
        opening.Suite.setUpClass()
        self.addCleanup(opening.Suite.doClassCleanups)
        f = opening.Suite()
        f.setUp()
        self.addCleanup(f.doCleanups)
        rows = [
            f"{y} a b c d e pre {y} same after the rest of this"
            for y in ("Red", "Blue Hill", "East Green Park")
        ]
        prompts = [
            "Rose a b c d e pre Rose same after the rest of this",
            "New Hill a b c d e pre New Hill same after the rest of New Hill ago",
            ". a b c d e pre . same after the rest of it",
            "New proposed sequence does not match . New New New New New New",
        ]
        case = f.prepare(rows, [0, 1, 2], prompts)
        results = f.verify(case)
        opening.write(f.root / "prose" / "dev" / "pages", [0, 0, 1, 1])
        exposure = f.root / "prose" / "overlap"
        exposure.mkdir()
        opening.write(exposure / "dev.rows", [0, 0, 0, 1, 0, 0, 0, 0])
        exe = compile_cpp(HERE / "opportunities.cpp", f.out)
        report = subprocess.check_output([exe, f.root, "dev", f.out], text=True)
        tables = {
            row.pop("panel"): Counter({k: int(v) for k, v in row.items()})
            for row in DictReader(report.splitlines(), delimiter=" ")
        }
        a, b, c, d = [counts(case, results, r) for r in range(4)]
        self.assertGreater(a["complete"], a["proposals"])
        self.assertGreater(b["wider"], 0)
        self.assertEqual(c["legal"], 0)
        self.assertGreater(d["possible"], 0)
        self.assertEqual(tables["all"], a + b + c + d)
        self.assertEqual(tables["first"], a + c)
        self.assertEqual(tables["later"], b + d)
        self.assertEqual(tables["clear"], a + c + d)
