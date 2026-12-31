# ruff: file-ignore[pytest-unittest-assertion]
"""Exercise the supplementary decisions and the writer as a test subject."""

from __future__ import annotations

import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.descriptions.write.channel import Trial, issue
from ai.training.descriptions.write.verify.breadth import aliases, audit, digest
from ai.training.descriptions.write.verify.broader import (
    Entry,
    columns,
    edge,
    groups,
    tail,
)
from ai.training.descriptions.write.verify.test_verify import prepare, trial
from ai.training.descriptions.write.verify.votes import Answer

if TYPE_CHECKING:
    from ai.training.descriptions.write.verify.positions import Words


def candidate(
    text: Words, old: Words = (), positions: int = 1, missing: int = 0
) -> Entry:
    """Build one hand-checked candidate for a single question."""
    return Entry(text, old, text, positions, 1, missing, 0)


class Additional(unittest.TestCase):
    """Distinguish alternative ordering, filtering and composition rules."""

    def test_linked(self) -> None:
        """Prefer the fewest missing positions before counting agreements."""
        rows = [
            candidate((9, 1), positions=4, missing=1),
            candidate((9, 2), positions=7, missing=1),
            candidate((9, 3), positions=12, missing=2),
        ]
        fallback = Answer("pass", ())
        study = groups(rows, 1, fallback)
        self.assertEqual(study["linked"], Answer("end", (1,)))
        self.assertEqual(study["linked_positions"], Answer("end", (2,)))
        self.assertEqual(study["positions"], Answer("end", (3,)))
        rows.append(candidate((9, 1), positions=3, missing=1))
        tied = groups(rows, 1, fallback)
        self.assertEqual(tied["linked_positions"], Answer("end", (1,)))

    def test_ending(self) -> None:
        """Length wins before same distance and then earliest tied site on a page."""
        span = candidate((2, 3, 4, 2, 3, 9))
        aligned = candidate((7, 2, 3))
        shorter = candidate((6, 7, 3, 10))
        self.assertEqual(tail([span, aligned, shorter], (8, 2, 3)), [()])
        self.assertEqual(tail([span, shorter], (8, 2, 3)), [(4, 2, 3, 9)])
        self.assertEqual(tail([candidate((3, 7, 3, 8))], (8, 2, 3)), [(8,)])

    def test_last_change(self) -> None:
        """Longer initial agreement can win against a smaller replacement."""
        rows = [
            candidate((1, 5, 6, 8), (5, 6)),
            candidate((1, 8, 2, 3, 7), (2, 3)),
        ]
        self.assertEqual(edge(rows, (8, 9, 2), (1, 8, 9)), [(7,)])

    def test_columns(self) -> None:
        """Leading choices in three independent columns can produce a new row."""
        rows = [candidate(w) for w in [(1, 2, 4), (1, 3, 5), (6, 2, 5)]]
        self.assertEqual(columns(rows, 0, Answer("pass", ())), Answer("end", (1, 2, 5)))

    def test_supplement(self) -> None:
        """Compare all alternate ledgers with the independently computed witnesses."""
        with TemporaryDirectory() as root:
            base = Path(root)
            training, prompts = trial()
            prepare(base, training, prompts)
            for stage, name in (("blank", "linked_positions"), ("prefix", "tail")):
                folder = base / "breadth"
                issue(
                    base,
                    base / f"dev.{stage}.tsv",
                    folder,
                    Trial("dev", stage),
                    area="breadth",
                )
                lines = []
                for tag in ("", "_raw"):
                    result = base / f"dev.selected{tag}.{stage}.tsv"
                    shutil.copyfile(folder / f"dev.{name}{tag}.{stage}.tsv", result)
                    lines.append(f"{digest(result)}  {result}\n")
                (base / f"dev.selected.{stage}.sha256").write_text(
                    "".join(lines), encoding="utf-8"
                )
            report = audit(base, base, "dev", set(range(len(prompts))), base)
            self.assertEqual(aliases(base, "dev"), 4)
            self.assertEqual(report["blank_answers"], 26 * len(prompts))
            self.assertEqual(
                report["prefix_answers"], 34 * sum(len(w) for _, w in prompts)
            )
            self.assertGreater(report["tail_after_missed_prefix"], 0)
