"""Check longer Collections and second origins on tiny, inspectable rows."""

# ruff: file-ignore[pytest-unittest-assertion]  # Use the standard library.

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ai.training.linked.continuation.panel import Prompt
from ai.training.linked.longer import book
from ai.training.linked.longer.collect import Slot, column, grouped
from ai.training.linked.longer.evaluate import possible
from ai.training.linked.longer.index import merged, uses
from ai.training.linked.longer.panel import choose
from ai.training.linked.longer.study import choices, indirect, options, propose
from ai.training.linked.questions import Row
from ai.training.linked.test_continuation import example_book

T = Prompt(("they", "departed", "."), ("they", "walked"))


def toy() -> book.Book:
    """Create repeated positions for a direct exchange and a second path."""
    rows = [
        "departed\t50",
        "walked out of the room\t20",
        "left\t100",
        "walked away\t100",
        "departed early\t60",
    ]
    pairs = [(0, 1, 8, 4), (0, 2, 20, 10), (2, 3, 8, 5), (1, 4, 10, 5)]
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "forms.tsv"
        path.write_text("\n".join(rows) + "\n", encoding="utf-8")
        with (
            patch.object(book, "FORMS", path),
            patch.object(book, "indexed", return_value=pairs),
        ):
            return book.Book([T])


class Longer(unittest.TestCase):
    """Exercise both the training and application of the exchanges."""

    def test_observations(self) -> None:
        """Keep separate rows for the two forms and count one vote per shared frame."""
        rows = [
            "a little bird at noon .",
            "a little bird at noon .",
            "a small animal at noon .",
            "a ? at noon .",
        ]
        buckets = grouped(tuple(row.split()) for row in rows)
        self.assertEqual(
            list(column(buckets, 4, 1)),
            [Slot(("little", "bird"), ("small", "animal"), narrow=True)],
        )

    def test_uses(self) -> None:
        """Count repeated occurrences when comparing support."""
        ids: dict[tuple[str, ...], int] = {
            ("at", "noon"): 0,
            ("at",): 1,
            ("noon", "."): 2,
        }
        self.assertEqual(uses(ids, [("at", "noon", "at", "noon", ".")]), [2, 2, 0])

    def test_merge(self) -> None:
        """Merge a pair across remainder lengths without mixing up the counts."""
        with tempfile.TemporaryDirectory() as directory:
            left = Path(directory) / "first.tsv"
            right = Path(directory) / "second.tsv"
            left.write_text("gone\twent away\t0\t2\n", encoding="utf-8")
            right.write_text("gone\twent away\t1\t3\n", encoding="utf-8")
            self.assertEqual(
                list(merged((left, right))), [(("gone",), ("went", "away"), 5, 3)]
            )

    def test_completion(self) -> None:
        """Predict several unseen words and reuse a newly supplied prefix."""
        catalog = toy()
        offers = list(options(catalog, T, catalog.direct(T)))
        self.assertEqual(offers[0].ending, ("out", "of", "the", "room", "."))
        resolved = choices(catalog, offers)
        self.assertIsNone(resolved["reciprocal"])
        self.assertIsNone(resolved["short"])
        self.assertEqual(resolved["wide"], offers[0])
        self.assertEqual(
            next(iter(options(catalog, T, catalog.direct(T), ("out", "of")))).ending,
            ("the", "room", "."),
        )
        self.assertFalse(list(options(catalog, T, catalog.direct(T), ("of", "out"))))
        final = propose(catalog, example_book(), T)
        self.assertEqual(final["prior"], "0")
        self.assertFalse(final["protected"])

    def test_common_origin(self) -> None:
        """Require a second path absent from the direct offers."""
        catalog = toy()
        offers, _, unseen = indirect(catalog, T, {(1, 1)}, scramble=False)
        self.assertEqual(offers, [(1, 3)])
        self.assertIsNotNone(unseen)
        if unseen:
            self.assertEqual(unseen.ending, ("away", "."))
            self.assertEqual(unseen.route.between, 2)
        found = possible({"common": [[1, 3]]}, {(1, ("walked", "away"))}, catalog.forms)
        self.assertEqual(found, {"common", "common_new"})

    def test_cut(self) -> None:
        """Stop after the first difference whichever direction the pair takes."""
        a = ("they", "all", "left", "soon", ".")
        b = ("they", "all", "departed", "early", ".")
        rows = {1: Row(a, "v", 1), 2: Row(b, "z", 1)}
        (task,) = choose(rows, [(1, 2)], set())
        self.assertEqual(len(task.prompt.prefix), 3)
        self.assertEqual(task.prompt.source[:2], task.prompt.prefix[:2])
        self.assertNotEqual(task.prompt.source[2], task.prompt.prefix[2])
        self.assertEqual(list(choose(rows, [(1, 2)], {1})), [])
