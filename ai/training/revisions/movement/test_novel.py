# ruff: file-ignore[pytest-unittest-assertion]
"""Compare the sequential novelty scanner to complete enumeration, including edges."""

from __future__ import annotations

import tempfile
import unittest
from itertools import product
from pathlib import Path

from ai.training.completion.index import build as index
from ai.training.revisions.movement.data import Pieces, build
from ai.training.revisions.movement.frames import END, START
from ai.training.revisions.movement.novel import find, folded, phrases


class Searches(unittest.TestCase):
    """Repetition, unseen words, case, adjacent anchors and short paragraphs."""

    def test_scanner(self) -> None:
        """Compare every candidate sequence to the first legal occurrence."""
        corpus = (
            "A A A A A",
            "k B B k C C",
            "",
            "K",
            "C K b A K K",
            "Straße a ß",
            "K A b B A",
            "A",
        )
        expected: dict[str, int] = {}
        at = 1
        symbols = {"strasse", "unknown"}
        for row in corpus:
            words = tuple(row.casefold().split())
            symbols.update(words)
            enclosed = (START, *words, END)
            for i in range(len(enclosed)):
                for j in range(i + 2, len(enclosed) + 1):
                    expected.setdefault(folded(enclosed[i:j]), at + i)
            at += len(words) + 1
        alphabet = sorted(symbols)
        samples = [folded(v) for n in range(2, 6) for v in product(alphabet, repeat=n)]
        samples.extend(q for q in expected if q != f"{START} {END}")
        samples.extend(
            [f"{START} k {END}", f"{START} c a {END}", "k k", "c k", "a k", "k k"]
        )
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            source = folder / "rows"
            want = folder / "requests"
            output = folder / "answers"
            source.write_text("\n".join(corpus) + "\n", encoding="utf-8")
            want.write_text("\n".join(samples) + "\n", encoding="utf-8")
            index(source, folder / "index")
            find(build(folder, "attested"), folder / "index", want, output)
            actual = list(map(int, output.read_text(encoding="ascii").split()))
            self.assertEqual(actual, [expected.get(w, 0) for w in samples])

    def test_windows(self) -> None:
        """The new middle changes length while the visible flanks are held fixed."""
        p = Pieces(("A",), ("X",), (), ("Y",), (), (), (), ())
        old = ("B", *p.old, "b")
        small = list(phrases(old, 1, p))
        self.assertEqual(small[:2], ["a x y", "y x"])
        self.assertEqual(
            small[2:], [f"{START} b a x y b {END}", f"{START} b y x b {END}"] * 2
        )
        for n in range(64):
            row = ("L",) * n + p.old + ("r",) * (63 - n)
            before, after = list(phrases(row, n, p))[-2:]
            self.assertEqual(len(before.split()), 32)
            self.assertEqual(after, before.replace("a x y", "y x"))
