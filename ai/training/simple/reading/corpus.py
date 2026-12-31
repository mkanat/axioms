"""Read the paired prose and the two predeclared writer ledgers, without metadata."""

from __future__ import annotations

import csv
import hashlib
from array import array
from contextlib import ExitStack
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple, Self

if TYPE_CHECKING:
    from collections.abc import Iterator
    from types import TracebackType

ROOT = Path("tmp/symbols/simple")
DATA = ROOT / "reading"
HERE = Path(__file__).parent
COHORTS = ("same", "different")
SPLITS = ("calibrate", "dev", "test", "reserve")
METHODS = ("paired", "base", "copy", "target")
BOUND = 36
type Words = tuple[str, ...]


class Key(NamedTuple):
    """Identify a verified pair with no page ID in the reader."""

    part: str
    cohort: str
    row: int

    def code(self) -> str:
        """Use a stable key in the shuffle."""
        return f"{self.part}.{self.cohort}.{self.row}"


def rank(*parts: object) -> str:
    """Deterministic, domain-separated ordering unrelated to candidate quality."""
    body = "\t".join(("simple-read-v1", *(str(v) for v in parts)))
    return hashlib.sha256(body.encode()).hexdigest()


def path(part: str, cohort: str, suffix: str) -> Path:
    """Use the same layout for the different-title cohort."""
    if part not in {*SPLITS, "train"} or cohort not in COHORTS:
        raise ValueError((part, cohort))
    folder = ROOT if cohort == "same" else ROOT / cohort
    return folder / f"{part}.{suffix}"


def words(line: str) -> Words:
    """Split on the corpus separator only, keeping punctuation and capitalization."""
    text = line.removesuffix("\n")
    return tuple(text.split(" ")) if text else ()


def fold(row: Words) -> Words:
    """Fold each Mass while keeping all positions."""
    return tuple(w.casefold() for w in row)


def display(row: Words) -> str:
    """Use the same spacing and case policy in every packet."""
    return " ".join(fold(row))


class File:
    """Index newlines only for reading a subset of candidate paragraphs."""

    def __init__(self, file: Path, stack: ExitStack) -> None:
        """Use one 64-bit offset per paragraph."""
        self.f = stack.enter_context(file.open("rb"))
        offsets: array[int] = array("Q", [0])
        for line in self.f:
            if not line.endswith(b"\n"):
                raise ValueError(f"Unterminated row in {file}")
            offsets.append(offsets[-1] + len(line))
        self.offsets = offsets

    def read(self, n: int) -> Words:
        """Read the raw tokens of one opening."""
        if not 0 <= n < len(self.offsets) - 1:
            raise IndexError(n)
        self.f.seek(self.offsets[n])
        return words(self.f.readline().decode("utf-8"))


class Corpus:
    """Use only the specified evaluation partition and training positions."""

    def __init__(self, part: str) -> None:
        """Leave the files closed until the first lookup."""
        if part not in SPLITS:
            raise ValueError(part)
        self.part = part
        self.stack = ExitStack()
        self.files: dict[Path, File] = {}
        self.clean: dict[str, set[int]] = {}

    def __enter__(self) -> Self:
        """Keep files open for the current task."""
        return self

    def __exit__(
        self,
        typ: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        """Close all paragraph files."""
        self.stack.close()

    def read(self, key: Key, edition: str) -> Words:
        """Read the selected row with original case for the positional mask."""
        if key.part not in {"train", self.part} or edition not in {"en", "simple"}:
            raise ValueError((key, edition))
        p = path(key.part, key.cohort, f"{edition}.txt")
        if p not in self.files:
            self.files[p] = File(p, self.stack)
        return self.files[p].read(key.row)

    def eligible(self, key: Key) -> bool:
        """Apply the exact-repetition screen for the query page."""
        if key.part != self.part:
            raise ValueError(key)
        if key.cohort not in self.clean:
            p = path(self.part, key.cohort, "clean")
            with p.open(encoding="utf-8") as stream:
                self.clean[key.cohort] = {int(line) for line in stream}
        return key.row in self.clean[key.cohort]


def rows(part: str, cohort: str = "same") -> Iterator[tuple[Key, Words, Words]]:
    """Read both sides together without opening the lookup table."""
    with (
        path(part, cohort, "en.txt").open(encoding="utf-8") as ordinary,
        path(part, cohort, "simple.txt").open(encoding="utf-8") as simple,
    ):
        for n, (a, b) in enumerate(zip(ordinary, simple, strict=True)):
            yield Key(part, cohort, n), words(a), words(b)


class Pick(NamedTuple):
    """Preserve the candidate identity and tie multiplicity for the alignment study."""

    answer: Key | None
    ties: int


def choices(part: str, rule: str) -> dict[Key, Pick]:
    """Read all blinded choices after the upstream alignment is complete."""
    if part not in SPLITS or rule not in {"hidden", "bag"}:
        raise ValueError((part, rule))
    dest = ROOT / "align" / f"{part}.{rule}.tsv"
    out: dict[Key, Pick] = {}
    with dest.open(encoding="utf-8") as stream:
        for record in csv.DictReader(stream, delimiter="\t", quoting=csv.QUOTE_NONE):
            row = int(record["row_to"])
            q = Key(part, record["cohort"], int(record["row"]))
            target = (
                None if row == -1 else Key(record["split_to"], record["cohort_to"], row)
            )
            ties = int(record["ties"])
            if q in out or ties < 0 or ((target is None) != (ties == 0)):
                raise ValueError(("Invalid alignment", q, record))
            out[q] = Pick(target, ties)
    return out


class Reply(NamedTuple):
    """Display a finite continuation, an intentional stop or an abstention."""

    text: Words
    stop: str

    @classmethod
    def reference(cls, tail: Words) -> Self:
        """Count exactly 36 remaining real positions as reaching the limit."""
        return cls(fold(tail[:BOUND]), "limit" if len(tail) >= BOUND else "end")

    @classmethod
    def decode(cls, line: str, stop: str) -> Self:
        """Check that a ledger uses exactly the reference horizon."""
        tokens = fold(words(line))
        if stop == "pass" and tokens:
            raise ValueError("Abstention with words")
        if (
            stop not in {"end", "limit", "pass"}
            or len(tokens) > BOUND
            or (stop == "limit") != (len(tokens) == BOUND)
            or "" in tokens
        ):
            raise ValueError(("Invalid continuation", stop, len(tokens)))
        return cls(tokens, stop)


def completions(
    part: str, *, pilot: bool = False
) -> dict[tuple[int, int], dict[str, Reply]]:
    """Use only the 0- and 8-position writing trials, identified by article and cut."""
    if part not in SPLITS:
        raise ValueError(part)
    if pilot and part not in {"dev", "calibrate"}:
        raise ValueError("Use the pilot on development material only")
    dest = (ROOT / "write" / ("pilot" if pilot else "")) / f"{part}.free.tsv"
    out: dict[tuple[int, int], dict[str, Reply]] = {}
    with dest.open(encoding="utf-8") as stream:
        for record in csv.DictReader(stream, delimiter="\t", quoting=csv.QUOTE_NONE):
            i, cut = int(record["page"]), int(record["cut"])
            method = record["method"]
            if cut not in {0, 8} or method not in METHODS:
                continue
            values = out.setdefault((i, cut), {})
            if method in values:
                raise ValueError(("Repeated decision", i, cut, method))
            values[method] = Reply.decode(record["words"], record["stop"])
    if not out or any(set(v) != set(METHODS) for v in out.values()):
        raise ValueError("Missing continuation method")
    return out
