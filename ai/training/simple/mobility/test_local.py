# ruff: file-ignore[pytest-unittest-assertion]
"""End-to-end editing and anonymous allocation without the natural-language corpus."""

from __future__ import annotations

import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.simple.mobility.admit import Edit, written
from ai.training.simple.mobility.blind.editors.assess import allocation, score
from ai.training.simple.mobility.blind.editors.panel import (
    NAMES,
    disagreement,
    packet,
    selection,
)
from ai.training.simple.mobility.concentration import observations, subsets
from ai.training.simple.mobility.edit import active
from ai.training.simple.mobility.local import Editor, conditions, history
from ai.training.simple.mobility.positions import Entry
from ai.training.simple.mobility.recovery import supports
from ai.training.simple.mobility.test_controls import example
from ai.training.simple.mobility.train import encode

PORT = Entry(("port",), ("harbor",), 1, 3)
TOWN = Entry(("town",), ("city",), 2, 5)


class TestLocal(unittest.TestCase):
    """Check article denominators and two distinct change positions."""

    def test_real_query(self) -> None:
        """Three literal uses support an unobserved outside pair at a new placement."""
        folder = Path(self.enterContext(TemporaryDirectory()))
        data = [
            ("the port in", "the harbor in"),
            ("the port at", "the harbor at"),
            ("the port from", "the harbor from"),
            ("the port near", "the harbor among"),
            ("the port along", "the port along"),
        ]
        source = folder / "source"
        source.write_text("".join(f"{a}\n" for a, _ in data), encoding="utf-8")
        witnesses = folder / "witnesses.tsv"
        witnesses.write_text(
            "".join(
                f"port\tharbor\t{i}\t1\t1\t{1 if i < 3 else 2}\n" for i in range(4)
            ),
            encoding="utf-8",
        )
        encode([(tuple(a.split()), tuple(b.split())) for a, b in data], folder)
        dictionary = [TOWN, PORT]
        row = ("the", "port", "by", "night")
        offered = active(row, dictionary, folder, folder)
        self.assertEqual(offered, [Edit(1, 0, 1, 2, 1, 4, 5, 0)])
        self.assertEqual(active(("two", "harbors"), dictionary, folder, folder), [])
        evidence = history([PORT], folder, source)
        shifted = [offered[0]._replace(k=0)]
        writer = Editor([PORT], {PORT}, evidence)
        chosen = dict(writer.select(row, shifted))
        self.assertEqual(chosen["joint"].y, 4)
        self.assertEqual(chosen["local"].y, 3)
        self.assertEqual(chosen["observed"].y, 3)
        self.assertEqual(chosen["local-reciprocal"], chosen["local-first"])
        self.assertEqual(
            written(row, [chosen["local"]], [PORT]), ("the", "harbor", "by", "night")
        )
        self.assertEqual(
            supports([0, 2, 1, 3], [PORT], witnesses), {("port", "harbor"): 1}
        )

    def test_filter(self) -> None:
        """Matched changes may have the observed majority yet lack sufficient literal support."""
        p = Edit(0, 0, 1, 12, 0, 5, 6, 6)
        tags = dict(conditions(p, TOWN, 1, 5, {TOWN}))
        self.assertIn("seen", tags)
        self.assertNotIn("twice", tags)
        self.assertIn("observed", tags)
        self.assertNotIn("local", tags)
        accepted = dict(conditions(p, TOWN, 4, 5, {TOWN}))
        self.assertNotIn("local-first", accepted)
        self.assertIn("local-reciprocal", accepted)

    def test_repeat(self) -> None:
        """A change of article does not by itself add a new lexical pair or frame."""
        items = []
        p = Edit(0, 0, 1, 12, 1, 3, 4, 4)
        for j in range(4):
            a = example(f"the port in place {j}", "the harbor in town")
            items.append(observations(a, a.ordinary, p._replace(row=j), [PORT]))
        sizes = {name: len(parts) for name, parts in subsets(items)}
        self.assertEqual(sizes["one-pair"], 1)
        self.assertEqual(sizes["one-frame"], 1)
        self.assertEqual(sizes["varied"], 1)
        self.assertEqual(sizes["outside-top"], 0)

    def test_editor_ballots(self) -> None:
        """Two independent alternatives can lie at the same or different starting words."""
        folder = Path(self.enterContext(TemporaryDirectory()))
        dictionary = [PORT, TOWN, Entry(("port",), ("haven",), 1, 5)]
        rows: list[tuple[str, ...]] = [
            ("the", "port", "in", "town", str(i)) for i in range(18)
        ]
        counts: Counter[str] = Counter()
        options = []
        for i, row in enumerate(rows):
            a = Edit(0, i, 1, 12, 1, 3, 4, 4)
            b = a._replace(k=1, i=3) if i % 2 else a._replace(k=2)
            item = disagreement(row, (a, b), dictionary, counts)
            if item is not None:
                options.append(item)
        chosen = selection(options, rows, counts)
        self.assertEqual(len(chosen), 12)
        packet(chosen, rows, dictionary, folder)
        sample = allocation(folder)
        with self.subTest():
            self.assertEqual(len(sample), len(chosen))
        replies = folder / "ratings"
        replies.mkdir()
        for name in NAMES:
            (replies / f"{name}.tsv").write_text(
                "".join(f"{k}\tEYF\n" for k in range(1, 13)), encoding="utf-8"
            )
        score(replies, sample)
        outcomes = (replies / "scores.tsv").read_text(encoding="utf-8").splitlines()
        self.assertIn("same-start\tall\tusable\t6\t0\t0\t0", outcomes)
        self.assertIn("different-start\tfirst\tusable\t1\t0\t0\t0", outcomes)
