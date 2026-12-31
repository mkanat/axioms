"""Replace every spelling, including punctuation, by an arbitrary unique symbol."""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path


def label(token: str, number: int) -> str:
    """Retain only the two token tests used to select words."""
    digits = []
    for _ in range(4):
        number, digit = divmod(number, 26)
        digits.append(chr(ord("a") + digit))
    if number:
        raise ValueError("Too many distinct spellings")
    base = "qq" + "".join(digits)
    if token.isalpha():
        return base
    return base + "_" if token[0].isalnum() else "_" + base


def ordered(lines: Iterable[str], salt: str) -> list[str]:
    """Use a different deterministic permutation of row numbers on each side."""
    rows = list(lines)
    keys = sorted(
        range(len(rows)), key=lambda i: sha256(f"{salt} {i}".encode()).digest()
    )
    return [rows[i] for i in keys]


@dataclass(frozen=True)
class Names:
    """Pair each spelling with a unique name, shared by all files in one replay."""

    encode: dict[str, str]
    decode: dict[str, str]

    @classmethod
    def read(cls, *files: Path) -> Names:
        """Read training and visible questions only. Preserve the End marker."""
        pool = set()
        for path in files:
            with path.open(encoding="utf-8") as f:
                for line in f:
                    pool.update(line.split())
        if {"[End]", "[Start]"} & pool:
            raise ValueError("Boundary in input")
        words = ordered(sorted(pool), "unpaired-words")
        table = {s: label(s, i) for i, s in enumerate(words)}
        while not pool.isdisjoint(table.values()):
            table = {s: code + "q" for s, code in table.items()}
        reverse = {b: a for a, b in table.items()}
        if len(reverse) != len(words):
            raise ValueError("Repeated replacement")
        reverse["[End]"] = "[End]"
        return cls(table, reverse)

    def transform(self, row: str, *, restore: bool = False, skip: int = 0) -> str:
        """Preserve tab-separated fields and optionally a leading numeric block."""
        table = self.decode if restore else self.encode
        cells = row.removesuffix("\n").split("\t")
        for i in range(skip, len(cells)):
            cells[i] = " ".join(table[word] for word in cells[i].split())
        return "\t".join(cells) + "\n"
