# ruff: file-ignore[pytest-unittest-assertion]
"""Recount shorter endings directly for each tied continuation."""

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
    from ai.training.prose.literal.audit import Words


class Table(NamedTuple):
    """All occurrences and their supported first words and replies."""

    sites: Words
    first: Counter[int]
    whole: Counter[Words]


def verify(base: Path, file: Path) -> int:
    """Copy only the claimed width, then recover every answer by recounted votes."""
    d = Direct.prepare(base)
    target = base / "prose" / "dev"
    text = binary(target / "text")
    starts = binary(target / "starts")
    rows = target.parent / "literal"
    choices = [(rows / f"dev.{k}").read_bytes() for k in ("one", "three")]
    observed = file.read_bytes()
    raw = Struct("<6I")
    saved: dict[Words, Table] = {}
    answers: dict[Words, Words] = {(): (0, 0, 0)}

    def ending(p: int) -> Words:
        data = tuple(d.text[p + 1 : p + 7])
        return data[: data.index(0) + 1] if 0 in data else data

    def load(key: Words) -> Table:
        if key not in saved:
            sites = d.search(key)
            saved[key] = Table(
                sites,
                Counter(d.text[p + 1] for p in sites),
                Counter(ending(p) for p in sites),
            )
        return saved[key]

    def best(key: Words) -> Words:
        if key in answers:
            return answers[key]
        main = load(key)
        others = [load(key[k:]) for k in range(1, len(key))]
        first = max(
            main.first, key=lambda x: [main.first[x], *(a.first[x] for a in others)]
        )
        entire = max(
            main.whole, key=lambda w: [main.whole[w], *(a.whole[w] for a in others)]
        )
        priority = max(
            main.whole,
            key=lambda w: [
                main.whole[w],
                main.first[w[0]] if others else 0,
                *(a.whole[w] for a in others),
            ],
        )
        selected = tuple(p for p in main.sites if d.text[p + 1] == first)
        result = (
            next(p for p in main.sites if ending(p) == entire),
            count(d.text, selected, len(key), 1).column,
            next(p for p in main.sites if ending(p) == priority),
        )
        answers[key] = result
        return result

    i = 0
    for r, start in enumerate(starts[:-1]):
        for stop in range(start + 1, starts[r + 1]):
            expected = []
            for data in choices:
                width = RECORD.unpack_from(data, i * RECORD.size)[0]
                expected.extend(best(tuple(text[stop - width : stop])))
            actual = raw.unpack_from(observed, i * raw.size)
            if actual != tuple(expected):
                raise ValueError(("Different tie order", i, actual, expected))
            i += 1
    if len(observed) != raw.size * i:
        raise ValueError("Unexpected extra records")
    return i


class Shorter(unittest.TestCase):
    """Shorter evidence is looked up on training sites, including after End choices."""

    writer: ClassVar[Path]
    ties: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile the programs once."""
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.writer = compile_writer(Path(temp.name))
        cls.ties = tool(Path(temp.name), "ties")

    def test_progressive(self) -> None:
        """Votes can remain tied at the next shorter ending, then separate."""
        rows = [
            "a b c x out",
            "a b c y in",
            "b c x",
            "b c y in",
            "d c y",
            "end a b c",
            "long x c",
            "another b c y end",
        ]
        rows.extend(["z a b c q", "z a b c p", "z a b c p elsewhere", "z a b c q here"])
        rows.extend(f"new a b c branch {i}" for i in range(260))
        self.check(
            rows, ["a b c", "z a b c", "new a b c", "anything b c", "in z", "c y", "x"]
        )

    def test_late(self) -> None:
        """An earlier page can lose a first tie even when both have several sites."""
        rows = [
            "s t a early",
            "s t b late",
            "s t b late",
            "s t a early",
            "t b late",
            "t",
            "a z end",
            "a z",
            "z",
            "z",
            "z",
        ]
        self.check(rows, ["s t", "a z", "t", "s", "a early"])

    def check(self, rows: list[str], prompts: list[str]) -> None:
        """Compare the merged claims with every full scan."""
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            prepare(base, rows, [i // 2 for i in range(len(rows))])
            out = base / "prose" / "dev"
            out.mkdir()
            with redirect_stdout(io.StringIO()):
                encoded(prompts, vocabulary(base / "links" / "index"), out)
            generate(self.writer, base, "dev", 2)
            table = base / "ties"
            subprocess.run([self.ties, base, "dev", table, "3"], check=True)
            self.assertEqual(verify(base, table), sum(len(s.split()) for s in prompts))
