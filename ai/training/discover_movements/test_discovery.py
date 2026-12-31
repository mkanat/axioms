"""Independent small searches for the movement inventory and the rewriting rules."""

# ruff: file-ignore[pytest-unittest-assertion]  # Keep the suite dependency-free.

from __future__ import annotations

import io
import tempfile
import unittest
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction
from itertools import combinations, permutations, product
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.discover_movements.concordance import Pairs
from ai.training.discover_movements.discovery import ANY, selection
from ai.training.discover_movements.mine import (
    Aligned,
    Order,
    align,
    displaced,
    grouped,
    inventory,
    read,
    signatures,
)
from ai.training.discover_movements.prefix import Prefix
from ai.training.discover_movements.write import (
    Boundary,
    Writer,
    choose,
    edges,
    priority,
    split,
)

if TYPE_CHECKING:
    from ai.training.discover_movements.mine import Words

INSERT = Order((1, 2, 3, 4), (1, 3, 0, 2, 4), "", ANY)


def examples() -> list[Aligned]:
    """Learn different insertions from a single position in a made-up vocabulary."""
    return [
        Aligned(
            INSERT._replace(add=add),
            ((name, move), (b,), ("z", c), ("qq",)),
        )
        for name, move, b, c, add in (
            ("a", "v", "d", "f", "x"),
            ("a", "w", "d", "f", "y"),
            ("b", "v", "e", "g", "x"),
            ("b", "w", "e", "g", "y"),
        )
    ]


def erase(row: Words, x: str) -> list[int]:
    """All the possible positions at which x is the extra Mass."""
    return [i for i, w in enumerate(row) if w == x] if x else [-1]


def brute(a: Words, b: Words) -> tuple[str, str, int | None] | None:
    """Compare inventories, then enumerate all bijections without matching runs."""
    left = list((Counter(a) - Counter(b)).elements())
    right = list((Counter(b) - Counter(a)).elements())
    if max(len(left), len(right)) > 1:
        return None
    x = "".join(left)
    y = "".join(right)
    scores = Counter()
    for i, j in product(erase(a, x), erase(b, y)):
        s = [u for u in range(len(a)) if u != i]
        t = [v for v in range(len(b)) if v != j]
        for path in permutations(t):
            choices = dict(zip(s, path, strict=True))
            if any(a[u] != b[v] for u, v in choices.items()):
                continue
            if list(path) == t:
                return None
            # Each preserved interior adjacency removes one Collection.
            n = len(s) - sum(choices.get(u + 1) == v + 1 for u, v in choices.items())
            scores[n] += 1
    n = min(scores)
    return x, y, n if scores[n] == 1 else None


class InventoryTest(unittest.TestCase):
    """Check grouping, embeddings, rejection of ties, and replay from disk."""

    def test_exhaustive(self) -> None:
        """Test every pair of rows of lengths three and four over three symbols."""
        rows = list(product("abc", repeat=3)) + list(product("abc", repeat=4))
        expected = {}
        for (i, a), (j, b) in combinations(enumerate(rows), 2):
            value = brute(a, b)
            if value:
                expected[(i, j)] = value
        found = {}
        for size in range(2, 5):
            items = [(n, w) for n, w in enumerate(rows) if size <= len(w) <= size + 1]
            for group in grouped(items, size):
                for observed in displaced(group):
                    i, j, a, b, x, y = observed
                    if i > j:
                        i, j, a, b, x, y = j, i, b, a, y, x
                    placement = align(a, b, x, y)
                    self.assertNotIn((i, j), found)
                    found[(i, j)] = (x, y, len(placement.pieces) if placement else None)
                    if placement:
                        self.assertEqual(placement.rows(), (a, b))
                        self.assertEqual(placement.inverse().rows(), (b, a))
                        self.assertEqual(placement.inverse().inverse(), placement)
                        self.assertEqual(placement.inverse(), align(b, a, y, x))
        self.assertEqual(found, expected)
        self.assertIn(None, {n for _, _, n in found.values()})

    def test_replay(self) -> None:
        """Repeated originals, case and length cannot inflate pair counts."""
        with tempfile.TemporaryDirectory() as folder:
            source, output = (Path(folder) / s for s in ("in", "out"))
            source.write_text(
                "A b c d\na b C d\na c x b d\na c d\n" + "long " * 17,
                encoding="utf-8",
            )
            stored = signatures(source)
            self.assertEqual(set(stored), {4, 5})
            self.assertEqual(stored[4], [(0, tuple("abcd"))])
            with redirect_stdout(io.StringIO()):
                inventory(source, output)
            [(i, j, value)] = read(source, output)
            self.assertEqual((i, j), (0, 2))
            self.assertEqual(value.order, INSERT._replace(add="x"))
            self.assertEqual(value.prefix(), ("a", "c"))

    def test_selection(self) -> None:
        """Let the invented vocabulary supply a new edit, mark and order."""
        p = (("a",), ("b",), ("c",))
        unchanged = Aligned(Order((1, 2, 3), (3, 2, 1), "", ""), p)
        changed = Aligned(Order((1, 0, 2, 3), (3, 0, 2, 1), "kk", "rr"), p)
        inserted = Aligned(Order((1, 2, 3), (2, 1, 3, 0), "", "zz"), p)
        result = selection([unchanged, changed, inserted.inverse(), inserted])
        self.assertEqual(result["insert"].rule, inserted.order._replace(add=ANY))
        self.assertEqual(result["extra"].rule, inserted.order.inverse())
        self.assertEqual(result["replace"].rule, changed.canonical().order)
        self.assertEqual(result["inverse"].rule, result["replace"].rule.inverse())
        self.assertEqual(result["keep"].rule, unchanged.order)


class WriterTest(unittest.TestCase):
    """Test inference on independent evidence about cuts, Masses and prefixes."""

    def test_witnesses(self) -> None:
        """Compare the bitsets with separate literal counts under every row mask."""
        pieces = [x.pieces for x in examples()]
        table = Boundary(pieces)
        for x in pieces:
            for mask in range(1 << len(pieces)):
                counts = [
                    sum(a == b for a, b in zip(edges(x), edges(p), strict=True))
                    for n, p in enumerate(pieces)
                    if mask & (1 << n)
                ]
                second = ([*sorted(counts, reverse=True), 0, 0])[1]
                self.assertEqual(
                    table.matches(edges(x), mask),
                    (second, sum(n >= second for n in counts)),
                )

    def test_placement(self) -> None:
        """A changed word occupies just one Mass and every piece has width ≥1."""
        self.assertEqual(len(list(split(tuple("abcd"), (1, 0, 2)))), 2)
        self.assertEqual(len(list(split(tuple("abcde"), INSERT.before))), 4)
        self.assertEqual(len(list(split(tuple("abc"), INSERT.before))), 0)

    def test_choice(self) -> None:
        """Count repeated sole choices and check every level of tie breaking."""
        table = {
            (0, "m"): Counter(x=2, y=2),
            (1, "n"): Counter(y=1),
            (1, "q"): Counter(x=2),
            (1, "r"): Counter(z=4),
        }
        prior = Counter(x=5, y=3, z=5)
        self.assertEqual(priority(table, 2), ((0, 6), (1, 0)))
        self.assertEqual(choose(table, prior, ("m", "n"), (0, 1)), "y")
        self.assertEqual(choose(table, prior, ("m", "r"), (0, 1)), "x")
        self.assertEqual(choose(table, prior, ("m", "r"), (1, 0)), "z")
        self.assertEqual(choose(table, prior, ("q", "s"), (0, 1)), "x")

    def test_unseen(self) -> None:
        """Allow a supplied insertion to override the preference of the writer."""
        writer = Writer(INSERT, examples())
        self.assertEqual(writer.order[0], 1)
        source = ("b", "v", "d", "z", "f", "qq")
        prefix = ("b", "v", "z", "f")
        item = writer.write(source, prefix)
        self.assertIsNotNone(item)
        if item:
            self.assertEqual(item.rows(), (source, (*prefix, "x", "d", "qq")))
        contrary = writer.write(source, (*prefix, "y"))
        self.assertIsNotNone(contrary)
        if contrary:
            self.assertEqual(contrary.order.add, "y")
        self.assertIsNone(writer.write(source, (*prefix, "new")))
        self.assertIsNone(writer.write(("r", "s", "s", "t")))
        self.assertIsNone(writer.write(source, ("z", "d")))

    def test_prefix(self) -> None:
        """The projection omits the originally intervening and trailing words."""
        writer = Prefix(examples())
        opening = ("b", "v", "z", "f")
        cuts = writer.divide(opening)
        self.assertEqual(cuts, (("b", "v"), ("z", "f")))
        self.assertEqual(list(writer.directs(cuts)), [("v", 3), ("f", 1)])
        self.assertEqual(writer.next(cuts), "x")
        self.assertEqual(writer.next((("b", "w"), cuts[1])), "y")

    def test_adjacencies(self) -> None:
        """Keep both ends and count all occurrences in both offsets."""
        table = Pairs([("s", "t")])
        for row in ("st", "sxt", "syt"):
            table.observe(tuple(row))
        self.assertEqual(table.score(("s", "t")), Fraction(5, 2))
        self.assertEqual(table.queries["s"]["t"], {1: 1, 2: 2})
