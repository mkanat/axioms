"""Compare supplied-text and training lookup with exhaustive tiny examples."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]

from __future__ import annotations

import unittest
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.completion.index import build
from ai.training.prose.overlap.audit import UNAVAILABLE, Records
from ai.training.prose.overlap.replies.exposure import LEDGER, Prior, replies
from ai.training.prose.overlap.replies.pieces import Pieces
from ai.training.prose.overlap.test_overlap import encode, oracle, save

if TYPE_CHECKING:
    from ai.training.prose.overlap.test_overlap import Book


class Sources(unittest.TestCase):
    """Check boundaries, unseen tokens, separated origins, and sparse replies."""

    def test_visible(self) -> None:
        """Earlier text stops at the last visible position and resets per article."""
        with TemporaryDirectory() as temp:
            root = Path(temp)
            rows = root / "prose" / "dev"
            work = root / "prose" / "overlap"
            a, b = tuple(range(1, 7)), tuple(range(6, 0, -1))
            whole: Book = [a, a + b, a[:3], b[3:], b + b, a]
            pages = [0, 0, 2, 2, 2, 2]
            encode(rows, whole)
            save(rows / "pages", pages)
            save(work / "dev.rows", [0] * (len(whole) * 2))
            save(work / "dev.six", [0] * sum(map(len, whole)))
            save(work / "dev.starts", [UNAVAILABLE] * len(whole))
            data = Records(root, "dev")
            prior = Prior(data)
            proposals = [a, b, a[:3] + b[3:], a[-3:] + b[:3], (9,) * 6]
            for i, line in enumerate(whole):
                for k in range(1, len(line) + 1):
                    pos = data.starts[i] + k - 1
                    for q in proposals:
                        witness = prior.check(i, pos, q)
                        expected = "unsupplied"
                        if any(
                            pages[j] == pages[i] and q in oracle([whole[j]], {6})
                            for j in range(i)
                        ):
                            expected = "earlier"
                        elif q in oracle([line[:k]], {6}):
                            expected = "opening"
                        self.assertEqual(witness, expected)

    def test_all_widths(self) -> None:
        """Both extremes and all shorter widths agree with direct placements."""
        with TemporaryDirectory() as temp, redirect_stdout(StringIO()):
            root = Path(temp)
            raw = root / "source"
            for k in range(1, 7):
                rows = ["1", "2", "3", "4", "5", "6"]
                rows.extend(
                    " ".join(str(i + j + 1) for j in range(k)) for i in range(7 - k)
                )
                raw.write_text("\n".join(rows) + "\n", encoding="ascii")
                build(raw, root)
                with (
                    (root / "text").open("rb") as text,
                    (root / "positions").open("rb") as where,
                ):
                    index = Pieces(root, text, where)
                    self.assertEqual(index.largest((1, 2, 3, 4, 5, 6)), k)
                    self.assertEqual(index.largest((1, 2, 3, 4, 5, 7)), 0)
                    self.assertFalse(index.contains((6, 1)))

    def test_small_vocabulary(self) -> None:
        """Exercise repeated Masses and all 729 six-position choices."""
        rows: Book = [
            (1, 2, 3),
            (1, 1, 1, 1, 1, 1, 2, 3),
            (3, 1, 3, 2, 3, 3, 1, 2, 1),
            (2, 1, 1, 2, 2, 1, 3, 1),
        ]
        known = oracle(rows, set(range(1, 7)))
        with TemporaryDirectory() as temp, redirect_stdout(StringIO()):
            root = Path(temp)
            raw = root / "source"
            raw.write_text(
                "".join(" ".join(map(str, row)) + "\n" for row in rows),
                encoding="ascii",
            )
            build(raw, root)
            with (
                (root / "text").open("rb") as text,
                (root / "positions").open("rb") as where,
            ):
                index = Pieces(root, text, where)
                for words in product((1, 2, 3), repeat=6):
                    k = max(
                        n
                        for n in range(1, 7)
                        if all(words[i : i + n] in known for i in range(7 - n))
                    )
                    self.assertEqual(index.largest(words), k)

    def test_repeated_request(self) -> None:
        """A repeated switch could otherwise be counted as independent."""
        with TemporaryDirectory() as temp:
            path = Path(temp) / "replies"
            path.write_bytes(LEDGER.pack(2, 1, 2, 3, 4, 5, 6) * 2)
            with self.assertRaises(ValueError):
                list(replies(path))
