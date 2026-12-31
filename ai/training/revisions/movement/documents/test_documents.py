# ruff: file-ignore[pytest-unittest-assertion]
"""Exact controls for page movement, with visible order and future order separated."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from ai.training.revisions.movement.documents.anchors import (
    Anchor,
    Evidence,
    Index,
    catalog,
    options,
)
from ai.training.revisions.movement.documents.check import Counts, Page, Record
from ai.training.revisions.movement.documents.issue import Choice, Writer, issue, read
from ai.training.revisions.movement.documents.project import (
    Placement,
    cells,
    expose,
    group,
    train,
)

TEXT = (
    "Start the first row .",
    "Blue trees are very tall .",
    "Water moves along the shore .",
    "This ends our little tale .",
)


def sample(page: int, order: tuple[int, ...], *, replace: bool = False) -> str:
    """Prepare one matched sequence, changing only the destination."""
    return "".join(
        f"{page}\t42\t{page * 8 + i}\t{page * 8 + j}\t{text}\t{'other words here' if replace else text}\n"
        for i, (j, text) in enumerate(zip(order, TEXT, strict=True))
    )


class Projection(unittest.TestCase):
    """Check all masks and the denominator of a repeated positional claim."""

    def test_index(self) -> None:
        """Compare every indexed witness to a direct column test."""
        lines = [
            f"1\t{mask}\tBlue trees\ttall .\tWater moves\tshore .\n"
            for mask in range(8)
        ]
        items = sorted(set(options(lines)))
        index = Index(items)
        for mask in range(8):
            for left in ("Blue trees", "Blue rock", "Women talk"):
                columns = (*cells(left, "tall ."), *cells("Water moves", "shore ."), "")
                p = Placement(0, mask, columns)
                self.assertEqual(
                    sorted(index.matches(columns, mask)),
                    [i for i, r in enumerate(items) if r.fits(p)],
                )

    def test_project(self) -> None:
        """The same old page produces the same prompt even if all later text changes."""
        with tempfile.TemporaryDirectory() as folder:
            d = Path(folder)
            src = d / "source"
            src.write_text(
                "".join(sample(n, (0, 2, 1, 3)) for n in range(1, 4))
                + sample(4, (0, 1, 2, 3)),
                encoding="utf-8",
            )
            train(src, d / "visible", d / "changes")
            catalog(d / "visible", d / "changes", d / "rules")
            writer = Writer(d / "rules")
            one = Anchor(0, 4, "Blue", "Water", 0)
            (ev,) = (r for r in writer.rules if r.anchor == one)
            self.assertEqual(ev, Evidence(one, 3, 4, 3, 4))
            any_boundary = Anchor(8, 8, "", "", 0)
            (evidence,) = (r for r in writer.rules if r.anchor == any_boundary)
            self.assertEqual(evidence, Evidence(any_boundary, 3, 4, 3, 12))
            src.write_text(sample(6, (0, 2, 1, 3)), encoding="utf-8")
            expose(src, d / "query")
            src.write_text(sample(6, (3, 1, 2, 0), replace=True), encoding="utf-8")
            expose(src, d / "changed")
            self.assertEqual((d / "query").read_bytes(), (d / "changed").read_bytes())
            issue(d / "query", d / "rules", d / "order")
            result = read((d / "order").read_text(encoding="ascii"), 6, 4)
            self.assertEqual(result["majority"].at, 1)
            self.assertEqual(result["site_majority"].at, 1)
            (one_page,) = group((d / "query").read_text(encoding="utf-8").splitlines())
            self.assertEqual(writer.choose(one_page[1][:1]), {})

    def test_order(self) -> None:
        """A later sequence can have the predicted order while some text changes."""

        def measure(*, replace: bool = False) -> Counts:
            data = sample(6, (0, 2, 1, 3), replace=replace)
            page = Page([Record.parse(t.encode()) for t in data.splitlines()])
            answers = Counts()
            answers.add(page, Choice(1, 0), Choice(0, 0))
            return answers

        kept = measure()
        self.assertEqual(
            (kept.swapped, kept.order, kept.text, kept.adjacent_swap), (1, 1, 1, 1)
        )
        changed = measure(replace=True)
        self.assertEqual(
            (changed.swapped, changed.order, changed.text, changed.unchanged_swap),
            (1, 1, 0, 0),
        )
        self.assertEqual((changed.last_win, changed.swap_win), (1, 1))

    def test_missing(self) -> None:
        """Adjacency among matched paragraphs is weaker than raw adjacency."""
        x = Record(1, 1, 5, 20, b"text", b"text")
        y = Record(1, 1, 8, 17, b"words", b"words")
        c = Counts()
        c.add(Page([x, y]), Choice(0, 0), None)
        self.assertEqual((c.swapped, c.adjacent_old, c.adjacent_swap), (1, 0, 0))
