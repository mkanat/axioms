# ruff: file-ignore[pytest-unittest-assertion]
"""Replay every unrestricted decision by directly enumerating a small corpus."""

from __future__ import annotations

import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.simple.align import ledger, prepare, rivals, score, unrestricted
from ai.training.simple.align.test_align import data


def create(root: Path) -> None:
    """Build a pool with an initially excluded 65-row spelling and tied displacements."""
    for lang in ("simple", "en"):
        data(root, "train", lang, ["word word Early 141 page lower lower rain"] * 64)
    data(
        root,
        "dev",
        "simple",
        [
            "word word Early 141 page lower lower rain",
            "word word Early 142 page lower star rain",
            "Tide of The sea is mostly water",
            "None",
            "9 . 19 . rain",
            "",
        ],
    )
    data(
        root,
        "dev",
        "en",
        [
            "word word Early 141 page lower lower rain",
            "Early word 142 9 page rain star lower",
            "Water in the sea is mostly water",
            "vanished",
            "9 . 19 . rain",
            "",
        ],
    )


def replay(folder: Path, mode: str) -> None:
    """Resolve ties by original unpaired order on every evaluated question."""
    book = ledger.Book(folder, mode)
    hidden = mode == "hidden"
    sides = {
        s: unrestricted.active(folder, s, set(range(len(book.names[s]))))
        for s in prepare.LANGS
    }
    counts: Counter[int] = Counter()
    for rows in sides.values():
        for row in rows.values():
            counts.update(rivals.keys(rivals.project(row, hidden=hidden)))
    n = sum(len(rows) for rows in sides.values())
    incidence = {k: n + 1 - v for k, v in counts.items()}
    for q, _, selections in unrestricted.read(folder / "unrestricted" / mode):
        rows = [
            unrestricted.votes(en, sides["simple"][q], incidence, hidden=hidden)
            for en in sides["en"].values()
        ]
        for method, pick in zip(unrestricted.RULES, selections, strict=True):
            scores = [a[method] for a in rows]
            top = max(scores)
            expected = ledger.Decision(
                top,
                scores.index(top) if top else ledger.MISSING,
                scores.count(top) if top else 0,
            )
            if pick != expected:
                raise ValueError((mode, q, method, pick, expected))


class TestFull(unittest.TestCase):
    """Require the saved full-inventory ranking to match complete enumeration."""

    def test_all(self) -> None:
        """Keep every alternative, including those without any rare origin."""
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            work = root / "work"
            create(root)
            folder = prepare.prepare("dev", root, work)
            prepare.write(folder, prepare.compile_program("match", work))
            ledger.export("dev", work)
            score.run("dev", root, work)
            unrestricted.run("dev", work, root)
            for mode in ("visible", "hidden"):
                replay(folder, mode)
                book = ledger.Book(folder, mode)
                j = book.names["simple"].index(prepare.Name("dev", "same", 0))
                self.assertEqual(ledger.request(book.votes["simple"], j, 0).rank, 0)
                full = next(
                    r
                    for r in unrestricted.read(folder / "unrestricted" / mode)
                    if r.index == j
                )
                self.assertEqual(full.methods[0].ties, 65)
