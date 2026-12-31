"""Check whole-column counting against the original per-prompt implementation."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import shutil
import tempfile
import unittest
from itertools import product
from pathlib import Path
from typing import ClassVar, override

from ai.training.completion import run
from ai.training.completion.index import Index, build
from ai.training.long_origins.exhaustive.measure import (
    Choices,
    Comparison,
    compare,
    compile_counter,
    prepare,
    read,
)
from ai.training.long_origins.exhaustive.report import Counts, transition
from ai.training.long_origins.exhaustive.trace import Replay


class TestReport(unittest.TestCase):
    """Keep alternative comparisons, missed targets and abstentions distinct."""

    def test_changes(self) -> None:
        """A new local winner or deeper Collection takes precedence over a restoration."""
        old = Choices(1, 2, 2, 1, 1, 1)
        data = Comparison(3, 2000, old, old)
        new = old._replace(veto=1)
        self.assertEqual(transition(data), "same")
        self.assertEqual(transition(data._replace(full=new)), "restored")
        self.assertEqual(
            transition(data._replace(full=new._replace(extra=2))), "longer"
        )
        self.assertEqual(
            transition(data._replace(full=old._replace(nearest=2, extra=2))),
            "new_local",
        )
        self.assertEqual(
            transition(data._replace(full=old._replace(run=3, veto=3))),
            "new_alternative",
        )

    def test_hits(self) -> None:
        """Count a literal End, a miss, a retention loss and an abstention."""
        total = Counts()
        words = ["", "x", "y"]
        for answer, target in (
            (Choices(1, 0, 0, 1, 1, 1), ""),
            (Choices(1, 2, 1, 1, 1, 1), "z"),
            (Choices(1, 2, 1, 1, 1, 1), "y"),
            (Choices(-1, -1, -1, -1, -1, 0), "z"),
        ):
            total.record(
                words,
                {"doc": "book", "target": target},
                Comparison(3, 7, answer, answer),
                answer,
            )
        s = total.summary()
        self.assertEqual((s["cases"], s["answered"], s["alpha"]), (4, 3, 3))
        self.assertEqual((s["nearest"], s["veto"], s["run"]), (0, 1, 2))
        self.assertEqual((s["wins"], s["losses"], s["veto_alpha"]), (1, 0, 0))
        self.assertEqual(
            (s["veto_vs_run"], s["retain_wins"], s["retain_losses"]), (2, 0, 1)
        )


@unittest.skipUnless(shutil.which("g++"), "Requires g++ with C++20 support")
class TestCount(unittest.TestCase):
    """Compare every returned choice, including direction controls and abstentions."""

    exe: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile the counter once for the small fixtures."""
        temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        cls.exe = compile_counter(Path(temporary.name))

    def check(
        self,
        rows: list[str],
        prompts: list[str],
        ends: list[int] | None = None,
        omit: set[int] | None = None,
    ) -> tuple[Index, list[Comparison]]:
        """Use one training index and the identical set of retained observations."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        folder = Path(tmp.name)
        source = folder / "train"
        source.write_text("\n".join(rows) + "\n", encoding="utf-8")
        build(source, folder / "index")
        t = Index(folder / "index")
        boundaries = ends or list(range(1, len(rows) + 1))
        cases = [t.encode(p.split()) for p in prompts]
        prepare(folder, boundaries, cases)
        data = list(read(compare(self.exe, folder, folder / "index", omit)))
        replay = Replay(t, boundaries)
        for p, r in zip(cases, data, strict=True):
            self.assertEqual(r.capped, replay.direct(p, omit or set(), run.LIMIT), p)
            self.assertEqual(r.full, replay.direct(p, omit or set(), len(t.text)), p)
            self.assertGreaterEqual(r.full.extra, r.capped.extra)
        return t, data

    def test_controls(self) -> None:
        """Reversing or rotating four earlier words offers different longer alignments."""
        rows = ["a b c local"] * 20 + [
            "y a b c old",
            "u a b c back",
            "v a b c turned",
        ] * 2
        prompts = ["u v w y a b c", "u v w y a b missing"]
        t, rows_out = self.check(rows, prompts)
        self.assertEqual(
            [t.words[i] for i in rows_out[0].full[:-1]],
            ["local", "old", "old", "back", "turned"],
        )
        self.assertEqual(rows_out[1].full.nearest, -1)
        _, removed = self.check(rows, prompts, omit={20})
        self.assertEqual(removed[0].full.veto, t.ids["local"])
        _, together = self.check(rows, prompts, ends=[20, 26])
        self.assertEqual(together[0].full.veto, t.ids["local"])

    def test_same_row(self) -> None:
        """Retain the better occurrence of a repeated word before resolving a tie."""
        rows = ["z k x b z y x a z y x b", "z k x a z k x b"]
        t, result = self.check(rows, ["z y x"])
        self.assertEqual(result[0].width, 1)
        self.assertEqual(result[0].full.nearest, t.ids["a"])

    def test_every_short_prompt(self) -> None:
        """Exercise all local widths, missing Masses, repeated tokens and End."""
        rows = [" ".join(p) for p in product(("a", "b", "c"), repeat=4)]
        rows += ["b a c", "a", "a a a a b c a", "c c a c b a c c", "c b c"] * 3
        prompts = [" ".join(p) for p in product(("a", "b", "c", "d"), repeat=4)]
        _, result = self.check(
            rows, prompts, ends=[16, 38, 70, len(rows)], omit={0, 3, 6, 10, 70, 71, 90}
        )
        self.assertEqual({v.width for v in result}, {1, 2, 3})
        self.assertTrue(any(v.full.nearest == 0 for v in result))

    def test_large_postings(self) -> None:
        """Compare full sets and evenly sampled alternatives at each width."""
        rows = [f"head z y x s{i % 7} z k x t{i % 3} y x u{i % 4}" for i in range(1300)]
        rows += [
            "near rare y x common",
            "near rare y x common",
            "z another x",
            "z another x",
        ]
        prompts = [
            "head z y x",
            "near rare y x",
            "z another x",
            "rare another x",
            "absent y x",
            "z missing x",
            "missing absent x",
            "z y x unknown",
        ]
        _, result = self.check(rows, prompts, omit={0, 18, 122, 561, 883, 1302})
        self.assertEqual({v.width for v in result if v.size > run.LIMIT}, {1, 2, 3})
        self.assertTrue(any(v.capped != v.full for v in result))
