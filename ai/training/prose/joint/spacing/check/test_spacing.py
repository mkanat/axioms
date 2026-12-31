"""Synthetic boundary tests for direct, shifted and pooled placements."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]

from __future__ import annotations

import unittest
from collections import Counter
from itertools import starmap
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.joint.gap.check.replay import (
    DECISION,
    SITE,
    Decision,
    Site,
    Training,
)

from .align import search, strict
from .direct import Paragraph, exhaustive
from .fixture import SCRATCH
from .replay import HEADER, Output

if TYPE_CHECKING:
    from ai.training.prose.joint.gap.check.replay import Words

    from .align import Result


class Tiny(Training):
    """Expose direct lookups in the scratch vocabulary."""

    def hits(self, key: Words) -> list[int]:
        """Locate the given interval in these synthetic rows."""
        return self.index.get(key, [])


class Shapes(unittest.TestCase):
    """Exercise ambiguity within a placement and across the three groups."""

    def align(self, rows: tuple[str, ...], prompt: str) -> tuple[Tiny, Result]:
        """Require exact agreement of both independent implementations."""
        source = Tiny(tuple(r) for r in rows)
        paras = []
        start = 2
        for text in rows:
            paras.append(Paragraph(start, source.encode(tuple(text))))
            start += len(text) + 1
        q = source.encode(tuple(prompt))
        w, result = exhaustive(q, paras)
        self.assertEqual(w, source.width(q))
        self.assertEqual(result, search(source, q, w, Counter()))
        return source, result

    def test_run(self) -> None:
        """Only one site survives moving the free position through repeated words."""
        _, a = self.align(("abbc",), "abbbc")
        _, b = self.align(("abbbc",), "abbc")
        self.assertEqual(a.groups[1], (Site(5, 5, 4),))
        self.assertEqual(b.groups[2], (Site(6, 5, 4),))

    def test_shift_union(self) -> None:
        """The two directions can reach the same maximal site."""
        _, result = self.align(("bac",), "abc")
        self.assertEqual(result.groups, ((), *((Site(4, 3, 2),),) * 4))

    def test_replace_unions(self) -> None:
        """A shared substitution and length change cannot grant a second vote."""
        for words, prompt, index in (("aac", "abc", 1), ("abc", "aac", 2)):
            source, result = self.align((words,), prompt)
            self.assertEqual(result.groups[0], result.groups[index])
            self.assertEqual(result.choices(source)[4].n, 1)

    def test_no_crossing(self) -> None:
        """End cannot serve as the extra training Mass."""
        _, result = self.align(("a", "b"), "ab")
        self.assertEqual(result.groups, ((),) * 5)

    def test_unknown_last(self) -> None:
        """No observed Q can finish with an unseen Mass."""
        _, result = self.align(("abc",), "abx")
        self.assertEqual(result.minimum, 0)

    def test_tied_end(self) -> None:
        """The earliest physical site can choose immediate End."""
        source, result = self.align(("ayb", "azbc"), "axb")
        winner = result.choices(source)[0]
        self.assertEqual((winner.n, winner.whole, winner.flags), (2, 4, 7))
        self.assertEqual(source.reply(winner.column), (0,) * 6)

    def test_budget(self) -> None:
        """The exact visit limit qualifies, and a later minimum may recover a site."""
        _, fits = self.align(("axb",) * 512, "ab")
        self.assertEqual(
            (fits.minimum, fits.visits, len(fits.groups[2])), (2, 1024, 512)
        )
        _, blocked = self.align(("axb",) * 513, "ab")
        self.assertEqual(blocked.minimum, 0)
        _, later = self.align(("paxb",) + ("axb",) * 512, "pab")
        self.assertEqual(
            (later.minimum, later.visits, later.groups[2]), (3, 1, (Site(5, 4, 2),))
        )

    def test_extension(self) -> None:
        """A small minimum permits a match that extends through all 42 agreements."""
        _, result = self.align(("a" * 40 + "ybc",), "a" * 40 + "xbc")
        self.assertEqual(result.groups[0], (Site(44, 43, 3),))
        _, too_wide = self.align(("py" + "a" * 32,), "px" + "a" * 32)
        self.assertEqual(too_wide.minimum, 0)

    def test_gate(self) -> None:
        """Check the support, literal fragility and tie criteria separately."""
        one = Decision(3, 0, 10, 11, 4, 3, 2, 0)
        main = Decision(5, 2, 20, 21, 4, 3, 2, 0)
        self.assertEqual(strict(one, main, whole=False), 20)
        self.assertEqual(strict(one, main, whole=True), 0)
        deep = main._replace(length=6)
        self.assertEqual(strict(one, deep, whole=True), 0)
        self.assertEqual(strict(one._replace(flags=1), deep, whole=True), 21)
        wide = main._replace(length=7, flags=4)
        self.assertEqual(strict(one, wide, whole=True), 21)
        self.assertEqual(strict(one, wide, whole=False), 0)

    def test_wrong_geometry(self) -> None:
        """A correct vote with an altered retained address must fail."""
        source, result = self.align(("bac",), "abc")
        row = HEADER.pack(0, result.minimum, result.visits, 2) + b"".join(
            starmap(DECISION.pack, result.choices(source))
        )
        SCRATCH.mkdir(exist_ok=True, parents=True)
        with TemporaryDirectory(dir=SCRATCH) as temp:
            root = Path(temp)
            (root / "rows").write_bytes(row)
            (root / "sites").write_bytes(SITE.pack(3, 3, 2) + SITE.pack(4, 3, 2))
            with self.assertRaisesRegex(ValueError, "Wrong witness"):
                Output(root).compare(0, source, result)


if __name__ == "__main__":
    unittest.main()
