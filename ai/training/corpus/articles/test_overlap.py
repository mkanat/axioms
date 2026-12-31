"""Compare the exact passage screen with direct small-text searches."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library.

from __future__ import annotations

import tempfile
import unittest
from functools import cached_property
from pathlib import Path

from ai.training.completion.index import Index, build
from ai.training.corpus.articles.jumped import ORIGINS, columns, following
from ai.training.corpus.articles.openings import (
    distant,
    groups,
    locations,
    simultaneous,
)
from ai.training.corpus.articles.overlap import LIMIT, Match, merge, read, search
from ai.training.corpus.articles.scopes import LATER, TWO, collect, spans, survivors


def literal(one: list[str], two: list[str]) -> tuple[int, bool]:
    """Use every possible start in each sentence, keeping only eligible matches."""
    if one and one == two:
        return len(one), True
    best = 0
    for a in range(len(one) - LIMIT + 1):
        for b in range(len(two) - LIMIT + 1):
            n = 0
            while a + n < len(one) and b + n < len(two) and one[a + n] == two[b + n]:
                n += 1
            if n >= LIMIT:
                best = max(best, n)
    return best, False


class Reuse(unittest.TestCase):
    """Check every residue class under the disjoint anchors."""

    @cached_property
    def folder(self) -> Path:
        """Isolate artifacts and discard them after each test."""
        return Path(self.enterContext(tempfile.TemporaryDirectory()))

    def table(self, rows: list[str]) -> Index:
        """Write the ordinary position index over the fixture."""
        source = self.folder / "raw"
        source.write_text("\n".join(rows) + "\n", encoding="utf-8")
        build(source, self.folder)
        return Index(self.folder)

    def test_exact(self) -> None:
        """Short rows count only when the entire row recurs."""
        t = self.table(
            ["Read all about it", "READ", "Brown paper", "First part", "Last part", ""]
        )
        self.assertEqual(
            search(t, 20, "rEad"),
            Match(1, whole=True, start=0, train_row=21, train_start=0),
        )
        self.assertEqual(
            search(t, 20, "brown paper"),
            Match(2, whole=True, start=0, train_row=22, train_start=0),
        )
        for text in (
            "",
            "about it",
            "Read all",
            "First part Last part",
            "about",
            "zzz",
        ):
            self.assertIsNone(search(t, 20, text))

    def test_columns(self) -> None:
        """Distinguish separate witnesses, one observed row, and a row boundary."""
        t = self.table(
            [
                "The horse jumped over the wooden fence .",
                "The horse jumped into the wooden pool .",
                "A frog jumped into very cold water",
                "The cold",
                "cold day .",
                "He jumped over the",
                "wooden fence .",
            ]
        )
        marks = columns(t, "wooden")
        self.assertEqual(marks["together3"], 2)
        self.assertEqual(marks["together4"], 1)
        self.assertEqual(marks["together7"], 1)
        pages = columns(t, "wooden", [0, 2, 4, 9], offset=2)
        self.assertEqual(pages["pages.jumped(+3)"], 1)
        self.assertEqual(pages["pages.fence(-1)"], 2)
        other = columns(t, "cold")
        self.assertEqual(other["jumped(+3)"], 1)
        self.assertEqual(other["the(+1)"], 1)
        self.assertEqual(other[".(-2)"], 1)
        self.assertEqual(other["together3"], 0)
        all_words, constrained = following(t)
        self.assertEqual(all_words, {"wooden": 1, "": 1})
        self.assertEqual(constrained, {"wooden": 1})
        self.assertCountEqual(
            [t.words[t.text[i]] for i in locations(t, *ORIGINS[0])],
            ["wooden", "wooden", "cold"],
        )
        rows = simultaneous(t)
        self.assertEqual(rows[1], {"cold": 1, "wooden": 2})
        self.assertEqual(rows[2], {"wooden": 2})
        self.assertEqual(rows[7], {"wooden": 1})
        columns_seen: list[set[str]] = [set() for _ in ORIGINS]
        for word in ("cold", "wooden", "other"):
            distant(t, word, columns_seen)
        self.assertEqual(columns_seen[1], {"cold", "wooden"})
        self.assertEqual(columns_seen[2], {"cold", "wooden"})
        self.assertEqual(columns_seen[6], {"wooden"})

    def test_contexts(self) -> None:
        """Keep article membership distinct from positions visible so far."""
        self.assertEqual(
            list(groups(["the", "horse"], ["the", "horse", "cow"])),
            [
                "horse page",
                "horse earlier",
                "horse adjacent",
                "horse with the",
                "cow page",
            ],
        )

    def test_scopes(self) -> None:
        """Restrict supporting evidence while keeping each individual pair intact."""
        page = [
            "The wooden fence . He jumped from the wooden bridge at noon .",
            "The cold fence .",
            "The cold day . She jumped onto very cold ground",
        ]
        group, rows = collect([page])
        self.assertEqual(rows, {"pages": 1, "article": 3, "paragraph": 2, "period": 2})
        self.assertEqual(group["article"][3], {"wooden": 1, "cold": 1})
        self.assertEqual(group["paragraph"][3], {"wooden": 1})
        self.assertEqual(group["period"][3], {})
        self.assertEqual(group["paragraph"][1]["cold"], 1)
        self.assertEqual(group["paragraph"][LATER]["cold"], 0)
        self.assertEqual(group["period"][TWO], {"wooden": 1})
        self.assertEqual(list(survivors(group["article"], 1))[3], {"wooden", "cold"})
        self.assertEqual(list(survivors(group["article"], TWO))[3], {"wooden"})
        self.assertEqual(list(spans([".", ".", "end"])), [["."], ["."], ["end"]])

    def test_distances(self) -> None:
        """Run a separate direct search across alignments with unknowns at both ends."""
        main = [str(i % 11) for i in range(44)]
        reference = [["start", *main, "stop"], main[:18], main[18:]]
        t = self.table([" ".join(r) for r in reference])
        for p in range(32):
            for n in (31, 32, 33, 39):
                q = [*["unknown"] * p, *main[3 : 3 + n], "extra"]
                expected = max(literal(q, r) for r in reference)
                actual = search(t, 1, " ".join(q))
                self.assertEqual(
                    expected, (actual.width, actual.whole) if actual else (0, False)
                )
                if actual:
                    chosen = reference[actual.train_row - 1]
                    self.assertEqual(
                        q[actual.start : actual.start + actual.width],
                        chosen[actual.train_start : actual.train_start + actual.width],
                    )

    def test_whole_wins(self) -> None:
        """A full repeat overrides the same interval in a longer paragraph."""
        row = " ".join(["place"] * 64)
        t = self.table([row + " .", row])
        self.assertEqual(
            search(t, 200, row),
            Match(64, whole=True, start=0, train_row=201, train_start=0),
        )

    def test_boundary(self) -> None:
        """No full-length match can come from different paragraphs."""
        t = self.table([" ".join(["p"] * 29), " ".join(["q"] * 29)])
        self.assertIsNone(search(t, 0, " ".join(["p"] * 29 + ["q"] * 29)))

    def test_merge(self) -> None:
        """Resolve competing shards and retain the maximum once per held row."""
        first, second, final = [
            self.folder / name for name in ("first", "second", "result")
        ]
        first.write_text("1\t36\t0\t1\t50\t2\n3\t38\t0\t0\t70\t1\n", encoding="utf-8")
        second.write_text(
            "0\t1\t1\t0\t84\t0\n1\t41\t0\t3\t90\t1\n3\t38\t1\t0\t92\t0\n",
            encoding="utf-8",
        )
        merge([first, second], final)
        self.assertEqual(list(read(final)), list(read(second)))


if __name__ == "__main__":
    unittest.main()
