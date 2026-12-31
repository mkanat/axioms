# ruff: file-ignore[pytest-unittest-assertion]
"""Check new controls against all shorter alignments and detect corrupted evidence."""

from __future__ import annotations

import io
import subprocess
import tempfile
import unittest
from collections import Counter
from contextlib import redirect_stdout
from pathlib import Path
from struct import Struct
from typing import TYPE_CHECKING, ClassVar, NamedTuple, override

from ai.training.prose.literal.audit import RECORD, Direct, binary, count
from ai.training.prose.literal.confirm import tool
from ai.training.prose.literal.test_literal import prepare
from ai.training.prose.literal.write import compile_writer, generate
from ai.training.prose.prepare import encoded, vocabulary

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.prose.literal.audit import Reply, Words

EXTRA = Struct("<10I")


class Support(NamedTuple):
    """All distinct answers to the same ending, ordered by their counts."""

    r: Reply
    ties: tuple[int, int]


def tally(d: Direct, width: int, sites: Words) -> Support:
    """Retain insertion order on equal secondary counts."""
    pages = {d.page[p] for p in sites}
    first = Counter(d.text[p + 1] for p in sites)
    replies = []
    for p in sites:
        raw = tuple(d.text[p + 1 : p + 7])
        replies.append(raw[: raw.index(0) + 1] if 0 in raw else raw)
    whole = Counter(replies)
    a = max(whole, key=lambda k: (whole[k], first[k[0]]))
    b = max(whole, key=lambda k: (first[k[0]], whole[k]))
    return Support(
        count(d.text, sites, width, len(pages)),
        (sites[replies.index(a)], sites[replies.index(b)]),
    )


def verify(base: Path) -> int:
    """Try widths from one upward without using either published claim."""
    d = Direct.prepare(base)
    current = base / "prose" / "dev"
    text = binary(current / "text")
    starts = binary(current / "starts")
    table = (current.parent / "literal" / "dev.extra").read_bytes()
    cache: dict[Words, Support] = {}
    i = 0
    for r, start in enumerate(starts[:-1]):
        for stop in range(start + 1, starts[r + 1]):
            one = three = (0, 0)
            two = third = (0, 0, 0)
            for a in range(stop - 1, start - 1, -1):
                key = tuple(text[a:stop])
                if key not in cache:
                    sites = d.search(key)
                    if not sites:
                        break
                    cache[key] = tally(d, len(key), sites)
                c, ties = cache[key]
                one = ties
                if c.pages >= 3:
                    three = ties
                if c.pages >= 2:
                    two = (c.width, c.whole, c.column)
                if c.sites >= 3:
                    third = (c.width, c.whole, c.column)
            if EXTRA.unpack_from(table, i * EXTRA.size) != one + three + two + third:
                raise ValueError(("Different literal controls", i))
            i += 1
    if len(table) != i * EXTRA.size:
        raise ValueError("Trailing controls")
    return i


class Confirmation(unittest.TestCase):
    """Verify both auxiliary choices and failures on altered primary records."""

    writer: ClassVar[Path]
    reader: ClassVar[Path]
    root: Path = Path()

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile both programs once."""
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.writer = compile_writer(Path(tmp.name))
        cls.reader = tool(Path(tmp.name), "confirm")

    @override
    def setUp(self) -> None:
        """Use per-test input and evidence."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def write(
        self, rows: Sequence[str], pages: Sequence[int], prompts: Sequence[str]
    ) -> Path:
        """Answer every supplied prefix."""
        prepare(self.root, rows, pages)
        target = self.root / "prose" / "dev"
        target.mkdir()
        with redirect_stdout(io.StringIO()):
            encoded(prompts, vocabulary(self.root / "links" / "index"), target)
        generate(self.writer, self.root, "dev", 2)
        return target.parent / "literal"

    def confirm(self, *, valid: bool = True) -> bytes:
        """Expect the second reader to accept only valid claims."""
        output = self.root / "prose" / "literal" / "dev.extra"
        result = subprocess.run(
            [self.reader, self.root, "dev", output, "2"],
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0 if valid else 1, result.stderr)
        return output.read_bytes()

    def test_extra(self) -> None:
        """Tied replies, disjoint articles, repeated sites and partial support."""
        rows = [
            "a b c d e x y",
            "b c d e w z",
            "b c d e w q",
            "c d e w p",
            "d e y p",
            "e y p",
            "a r m",
            "a s x",
            "a s y",
            "a r m",
            "u v w .",
        ]
        pages = [0, 0, 0, 2, 4, 6, 8, 8, 8, 9, 10]
        self.write(
            rows, pages, ["a b c d e", "a r", "m e", "unknown v w", "u v w .", "unseen"]
        )
        raw = self.confirm()
        self.assertEqual(verify(self.root), len(raw) // EXTRA.size)
        result = EXTRA.unpack_from(raw, 4 * EXTRA.size)
        self.assertEqual((result[4], result[7]), (3, 4))

    def test_corruption(self) -> None:
        """Check the maximal width, independent vote and occurrence list."""
        out = self.write(["a b c x", "d b c y", "e b c x"], [0, 1, 2], ["a b c"])
        primary = out / "dev.one"
        other = out / "dev.three"
        witness = out / "dev.one.witnesses"
        raw = primary.read_bytes()
        self.confirm()
        primary.write_bytes(raw[:-4] + (1).to_bytes(4, "little"))
        self.confirm(valid=False)
        primary.write_bytes(raw)
        saved = witness.read_bytes()
        witness.write_bytes((3).to_bytes(4, "little"))
        self.confirm(valid=False)
        # A real answer at a shorter, fully supported width. The third
        # occurrence count matches and no witnesses should be required.
        witness.write_bytes(b"")
        primary.write_bytes(raw[: -RECORD.size] + other.read_bytes()[-RECORD.size :])
        self.confirm(valid=False)
        primary.write_bytes(raw)
        witness.write_bytes(saved)
        self.confirm()

    def test_bucket(self) -> None:
        """The most common complete tuple can dominate a large bucket."""
        self.write(["word " * 100005], [0], ["word"])
        self.confirm()
        self.assertEqual(verify(self.root), 1)
