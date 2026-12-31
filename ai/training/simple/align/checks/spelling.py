"""Read the original introductions and check the shuffled observations against them."""

from __future__ import annotations

import hashlib
import heapq
import re
import struct
from dataclasses import dataclass
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

LEXICAL = re.compile(r"[^\W_]").search
WIDTH = 96
SIDES = ("en", "simple")
COHORTS = ("same", "different")
type Words = tuple[str, ...]
type Origin = tuple[str, ...]


class Place(NamedTuple):
    """The original unshuffled location."""

    part: str
    cohort: str
    row: int


def tokens(line: bytes) -> Words:
    """Retain empty rows as real observations."""
    return tuple(line.decode("utf-8").split(" ")[:WIDTH]) if line else ()


def strings(raw: Words, *, hidden: bool) -> Words:
    """Leave omitted symbols at their original coordinates as empty positions."""
    if hidden:
        drop = {w.casefold() for w in raw[:4]}
        return tuple(
            w.casefold()
            if w.islower() and w.isalpha() and w.casefold() not in drop
            else ""
            for w in raw
        )
    return tuple(w.casefold() if LEXICAL(w) else "" for w in raw)


def origins(row: Words) -> set[Origin]:
    """Count any one or two consecutive spellings once per paragraph."""
    result: set[Origin] = {(w,) for w in row if w}
    result.update((a, b) for a, b in pairwise(row) if a and b)
    return result


class Source:
    """Every query and alternative is reconstructed from the tokenized source."""

    def __init__(self, data: Path, part: str, side: str, *, seed: int = 0) -> None:
        """Build independent row orders without consulting the released key."""
        self.side = side
        self.part = part
        self.first: dict[tuple[str, str], int] = {}
        self.lines: list[bytes] = []
        for name in dict.fromkeys(("train", part)):
            for cohort in COHORTS:
                self.first[(name, cohort)] = len(self.lines)
                folder = data if cohort == "same" else data / "different"
                with (folder / f"{name}.{side}.txt").open("rb") as f:
                    self.lines.extend(row.removesuffix(b"\n") for row in f)
        self.train = len(self.lines) if part == "train" else self.first[(part, "same")]
        salt = f"unpair/{side}/{seed}/".encode("ascii")
        self.order = sorted(
            range(len(self.lines)),
            key=lambda n: hashlib.sha256(salt + str(n).encode()).hexdigest(),
        )
        self.index = [0] * len(self.lines)
        for i, n in enumerate(self.order):
            self.index[n] = i

    def question(self, i: int) -> Words:
        """Return original spellings for a shuffled address."""
        return tokens(self.lines[self.order[i]])

    def place(self, i: int) -> Place:
        """Recover the location of a query in a source file."""
        n = self.order[i]
        part = "train" if n < self.train else self.part
        group = "different" if n >= self.first[(part, "different")] else "same"
        return Place(part, group, n - self.first[(part, group)])

    def checks(self, n: int = 96) -> Iterator[int]:
        """Use distinct hash inputs for each cohort, split and side."""
        for c in COHORTS:
            start = self.first[(self.part, c)]
            stop = (
                len(self.lines)
                if c == "different"
                else self.first[(self.part, "different")]
            )
            salt = f"audit/simple/{self.side}/{self.part}/{c}/".encode("ascii")
            for i in heapq.nsmallest(
                n,
                range(stop - start),
                key=lambda j, s=salt: hashlib.sha256(s + str(j).encode()).digest(),
            ):
                yield self.index[start + i]

    def verify_keys(self, folder: Path) -> None:
        """Require every shuffled address exactly once, in the specified order."""
        with (folder / "key" / self.side).open(encoding="utf-8") as f:
            for i, line in zip(range(len(self.lines)), f, strict=True):
                expected = "\t".join(map(str, self.place(i))) + "\n"
                if line != expected:
                    raise ValueError((self.side, i, "Unexpected public order"))


@dataclass(slots=True)
class Coverage:
    """What survives the two word masks, including recurrences of early spellings."""

    rows: int = 0
    truncated: int = 0
    positions: int = 0
    visible: int = 0
    lexical_with_punctuation: int = 0
    digits: int = 0
    capitals: int = 0
    lower_suffix: int = 0
    repeated_opening: int = 0
    repeat_rows: int = 0
    hidden: int = 0
    visible_blank: int = 0
    hidden_blank: int = 0


class Alphabet:
    """Decode every public number without using those numbers to form proposals."""

    def __init__(self, folder: Path) -> None:
        """Check that each folded spelling is represented uniquely."""
        with (folder / "key" / "words").open("rb") as f:
            self.words = ["", *(b.removesuffix(b"\n").decode("utf-8") for b in f)]
        if len(self.words) != len(set(self.words)):
            raise ValueError("Duplicate Mass")
        self.last = 0

    def record(
        self, row: Words, values: tuple[int, ...], stats: Coverage
    ) -> tuple[Words, Words]:
        """Verify positional omissions, lexical flags, and first-seen numbering."""
        visible = strings(row, hidden=False)
        hidden = strings(row, hidden=True)
        suppressed = False
        for j, (w, value, text, kept) in enumerate(
            zip(row, values, visible, hidden, strict=True)
        ):
            flags, code = divmod(value, 4194304)
            if code > self.last + 1 or self.words[code] != text:
                raise ValueError("Incorrect spelling or order")
            self.last = max(self.last, code)
            number = any(map(str.isdigit, w))
            upper = any(map(str.isupper, w))
            if flags != bool(kept) + 2 * number + 4 * upper:
                raise ValueError("Wrong mask, digit or capital bit")
            stats.lexical_with_punctuation += bool(code) and not w.isalnum()
            stats.digits += number
            stats.capitals += upper
            stats.visible += bool(code)
            if j >= 4 and w.islower() and w.isalpha():
                stats.lower_suffix += 1
                if not kept:
                    suppressed = True
                    stats.repeated_opening += 1
                else:
                    stats.hidden += 1
        stats.rows += 1
        stats.repeat_rows += suppressed
        stats.positions += len(row)
        stats.visible_blank += not any(visible)
        stats.hidden_blank += not any(hidden)
        return visible, hidden

    def compare(
        self, folder: Path, source: Source, stats: Coverage
    ) -> Iterator[tuple[Words, Words]]:
        """Compare every field of both projections, including blank rows."""
        with (folder / "public" / source.side).open("rb") as f:
            for i, location in enumerate(source.order):
                row = source.question(i)
                (n,) = struct.unpack("<I", f.read(4))
                if n != len(row):
                    raise ValueError("Length or truncation mismatch")
                if n == WIDTH:
                    stats.truncated += source.lines[location].count(b" ") >= WIDTH
                values = struct.unpack(f"<{n}I", f.read(4 * n))
                yield self.record(row, values, stats)
            if f.read(1):
                raise ValueError("Public stream contains excess data")

    def finish(self) -> None:
        """Detect any spelling that the source failed to supply."""
        if self.last + 1 != len(self.words):
            raise ValueError("Unused public spelling")
