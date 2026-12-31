# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Check overlaps, early stops, training and supplied text without corpus files."""

from __future__ import annotations

import subprocess
import unittest
from array import array
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.free.echo.natural.audit import (
    Direct,
    direct_sites,
    enumerate_pairs,
)
from ai.training.prose.free.echo.natural.cache import SITE, lookup, publish
from ai.training.prose.free.echo.natural.cases import (
    Flags,
    answers,
    ask,
    pairs,
    possible,
    supplied,
)
from ai.training.prose.free.echo.natural.gather import Author
from ai.training.prose.free.echo.natural.run import NAME
from ai.training.prose.free.echo.natural.summary import Census, Matched
from ai.training.prose.run import compile_program

if TYPE_CHECKING:
    from ai.training.prose.live.names import Words


class Visible(unittest.TestCase):
    """Control all cuts, including those at a boundary or inside the first G."""

    def test_short(self) -> None:
        """Enumerate every short binary row in two independent orders."""
        for n in range(12):
            for row in product((1, 2), repeat=n):
                self.assertEqual(list(pairs(row)), list(enumerate_pairs(row)))
        for n in range(80):
            expected = sum(min(30, j) for j in range(n - 5))
            self.assertEqual(possible(n), expected)
            self.assertEqual(sum(m.matched == 6 for m in pairs((1,) * n)), expected)

    def test_no_future(self) -> None:
        """Keep the same question with a miss, a successful repeat and an early End."""
        g = (1, 2, 3, 4, 5, 6)
        prefix = (*g, 7, *g[:3])
        for rest in ((), (8, 9, 10), g[3:]):
            m = next(pairs(prefix + rest))
            self.assertEqual(m.proposed, prefix + g[3:])
            self.assertEqual(m.available, 3 + len(rest))
            self.assertEqual(m.matched, 6 if rest == g[3:] else 3)
        self.assertFalse(list(pairs((1,) * 5)))
        early = next(pairs((1,) * 6))
        self.assertEqual((early.d, early.available, early.matched), (1, 5, 5))
        self.assertEqual(early.proposed, (1,) * 7)

    def test_runs(self) -> None:
        """Distinguish sliding pairs from the start of a longer repeated interval."""
        events = [m for m in pairs(tuple(range(1, 10)) * 2) if m.matched == 6]
        self.assertEqual([m.head for m in events], [True, False, False, False])
        self.assertEqual([m.d for m in events], [9] * 4)


def question(g: Words, distance: int, gap: int = 100) -> Words:
    """Propose a full repeated interval, with a compatible overlap where used."""
    result = g[:distance] + (gap,) * max(0, distance - 6) + g
    if result[:6] != g:
        raise ValueError("Incompatible overlap")
    return result


def training(folder: Path, rows: list[Words]) -> None:
    """Add End and preserve all real positions, including repeated words."""
    words: array[int] = array("I", [0, 0])
    starts: array[int] = array("I", [2])
    for row in rows:
        words.extend((*row, 0))
        starts.append(len(words))
    (folder / "text").write_bytes(words.tobytes())
    (folder / "starts").write_bytes(starts.tobytes())


class Dictionary(unittest.TestCase):
    """Compare the compiled scan with direct enumeration in both sources."""

    def test_scan(self) -> None:
        """Check every answer, including all counts and addresses."""
        g, h, j, k, s, separate, distant = [
            tuple(range(n, n + 6)) for n in range(1, 62, 10)
        ]
        rows = [
            (*g, 8, *g, 9, *g),
            h[:3] + (99,) * 4 + h[:3],
            h[3:] + (99,) * 4 + h[3:],
            j + (99,) + j[:3] + (98,) * 3,
            (*k, 99, *k[:5], 98),
            (*s, 99, *s[:5]),
            separate,
            separate,
            question(distant, 31),
            (72,) * 7,
            (73,) * 41,
        ]
        proposals = [question(x, 7) for x in (g, h, j, k, s, separate, (999_001,) * 6)]
        proposals.extend(
            [
                question(g, 7, 8),
                question(g, 7, 9),
                question(distant, 30),
                question((72,) * 6, 1),
            ]
        )
        proposals.extend(question((73,) * 6, d, 73) for d in range(1, 31))
        direct = Direct(rows)
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            training(folder, rows)
            executable = compile_program(NAME + "/observe", base=folder)
            with (folder / "questions").open("wb") as out:
                for q in [*proposals, *reversed(proposals)]:
                    ask(out, q)
            subprocess.run(
                [
                    executable,
                    folder,
                    folder / "questions",
                    folder / "answers",
                    folder / "sites",
                ],
                check=True,
            )
            self.assertEqual(len(list(answers(folder))), 2 * len(proposals))
            publish(folder, folder / "cache")
            table = lookup(folder / "cache")
            sites = (folder / "cache" / "sites").read_bytes()
            self.assertEqual(
                list(SITE.iter_unpack(sites)),
                list(direct_sites(rows, {q[:6] for q in proposals})),
            )
            self.assertEqual(set(table), set(proposals))
            with self.assertRaises(KeyError):
                _ = table[question(g, 8)]
        for q, e in table.items():
            self.assertEqual(e, direct.answer(q))
            self.assertEqual(e.flags(len(q) - 6), supplied(rows, q))
        self.assertTrue(table[question(g, 7)].varied)
        self.assertFalse(table[question(g, 7)].intact)
        self.assertTrue(table[question(g, 7, 8)].intact)
        self.assertEqual(
            table[question(h, 7)].flags(7),
            Flags(
                seen=False,
                any=False,
                exact=False,
                near=False,
                halves=True,
                literal=False,
            ),
        )
        self.assertTrue(table[question(j, 7)].three)
        self.assertFalse(table[question(j, 7)].five)
        self.assertTrue(table[question(k, 7)].five)
        self.assertFalse(table[question(s, 7)].three)
        self.assertFalse(table[question(separate, 7)].distances)
        self.assertFalse(table[question((72,) * 6, 1)].flags(1).near)
        self.assertEqual(
            table[question(distant, 30)].flags(30),
            Flags(
                seen=True,
                any=False,
                exact=False,
                near=True,
                halves=False,
                literal=False,
            ),
        )


class Reporting(unittest.TestCase):
    """Protect implications of the opportunity and disagreement definitions."""

    def test_first(self) -> None:
        """Choose the first opportunity on an article without regard to success."""
        with TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "opportunities.tsv").write_text(
                "scope\td\tpossible\nall\t7\t20\n", encoding="ascii"
            )
            census = Census(path)
        q = question((1, 2, 3, 4, 5, 6), 7)
        e = Direct([q]).answer(q)
        a = Author(2, 3, "plain", 1, 6, 7, 7, 6, 3, 1)
        for m in (
            a._replace(available=3),
            a._replace(row=4),
            a._replace(row=5, matched=6),
        ):
            census.add(m, b"g", e)
        table = census.forecasts
        self.assertEqual(table[("all", "3", "first", "other")]["pairs"], 1)
        self.assertNotIn(("all", "3", "first", "repeat"), table)
        self.assertEqual(table[("all", "5", "first", "repeat")]["pairs"], 1)
        self.assertEqual(table[("all", "3", "apart", "short")]["pairs"], 1)

    def test_disagreements(self) -> None:
        """Count one vote per G only when both directions are represented."""
        table = Matched()
        table.add(b"g", exact=True, hit=True)
        table.add(b"g", exact=False, hit=False)
        table.add(b"g", exact=False, hit=True)
        table.add(b"h", exact=True, hit=False)
        result = table.summary()
        self.assertEqual((result["sixes"], result["exact_higher"]), (1, 1))
