"""Read only the USFM markers actually found in the six pinned English editions."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import TYPE_CHECKING
from zipfile import ZipFile

from ai.training.corpus.editions.archive import fetch, filenames
from ai.training.corpus.editions.lookup import BOOKS, DEST, SOURCES, Ref
from ai.training.corpus.encyclopedia import tokenize

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

HEADINGS = frozenset(
    {
        "ide",
        "h",
        "toc1",
        "toc2",
        "toc3",
        "mt1",
        "mt2",
        "mt3",
        "ms1",
        "mr",
        "cl",
        "s1",
        "s2",
        "r",
        "sp",
        "qa",
        "qc",
        "d",
    }
)
LAYOUT = frozenset(
    {
        "p",
        "pmo",
        "pi1",
        "b",
        "nb",
        "m",
        "mi",
        "pc",
        "q1",
        "q2",
        "q3",
        "qr",
        "li1",
        "li2",
    }
)
NOTE = re.compile(r"\\([fx]) .*?\\\1\*")
WORD = re.compile(r"\\(\+?w) ([^|\\]*)\|[^\\]*\\\1\*")
STYLE = re.compile(r"\\(?:add|qs|bd|it|bk|wj)(?:\*| )")
BRACKETS = str.maketrans("", "", "[]*")


@dataclass
class Verse:
    """Hold a single numbered unit, possibly split across lines or paragraphs."""

    ref: Ref
    line: int
    tokens: list[str] = field(default_factory=list)
    breaks: list[tuple[int, int, str]] = field(default_factory=list)
    lacuna: bool = False

    def append(self, raw: str, pending: list[tuple[int, str]]) -> None:
        """Preserve the locations of paragraph and poetic line markers."""
        body = clean(raw)
        if "..." in body or "***" in body:
            self.lacuna = True
        if text := normalize(body):
            self.breaks.extend((len(self.tokens), n, mark) for n, mark in pending)
            pending.clear()
            self.tokens.extend(text.split())


def clean(raw: str) -> str:
    """Discard notes and lexical attributes and retain the marked-up text."""
    no_notes = NOTE.sub("", raw)
    words = WORD.sub(r"\2", no_notes)
    plain = STYLE.sub("", words)
    if any(ch in plain for ch in "\\|<>"):
        raise ValueError("An unrecognized markup character remains")
    return plain


def normalize(s: str) -> str:
    """Keep supplied words, dropping their typographic brackets and asterisks."""
    return tokenize(s.translate(BRACKETS))


def markers(book: str, raw: str) -> Iterator[tuple[int, str, str]]:
    """Pass through body, chapter and layout lines only."""
    lines = raw.splitlines()
    if lines[0].split()[:2] != ["\\id", book]:
        raise ValueError(f"Book mismatch for {book}")
    for n, line in enumerate(lines[1:], 2):
        if not line.strip():
            continue
        if not line.startswith("\\"):
            raise ValueError(f"Expected a marker at {book} line {n}")
        marker, _, body = line[1:].partition(" ")
        if marker in HEADINGS:
            continue
        if marker not in {"c", "v"} and marker not in LAYOUT:
            raise ValueError(f"Unknown marker {marker} at {book} line {n}")
        yield n, marker, body


def new_verse(book: str, n: int, chapter: int, body: str) -> tuple[Verse, str]:
    """Require a single numbered address, disallowing ranges and subdivisions."""
    label, _, rest = body.partition(" ")
    if not chapter or not label.isdecimal() or int(label) == 0:
        raise ValueError(f"Unsupported verse at {book} line {n}")
    return Verse(Ref(book, chapter, int(label)), n), rest


def parse(book: str, raw: str) -> Iterator[Verse]:
    """Require increasing verse numbers and unambiguous chapter boundaries."""
    chapter = 0
    current: Verse | None = None
    pending: list[tuple[int, str]] = []
    for n, marker, content in markers(book, raw):
        body = content
        if marker == "c":
            if int(body) != chapter + 1 or (chapter and not current):
                raise ValueError(f"Missing chapter or verses at {book} line {n}")
            if current is not None:
                yield current
            chapter += 1
            current = None
            pending.clear()
            continue
        if marker == "v":
            following, body = new_verse(book, n, chapter, body)
            if current is not None:
                if following.ref.verse <= current.ref.verse:
                    raise ValueError(f"Verse order at {book} line {n}")
                yield current
            current = following
        else:
            pending.append((n, marker))
        if body.strip():
            if current is None:
                raise ValueError(f"Unnumbered text at {book} line {n}")
            current.append(body, pending)
    if current is None:
        raise ValueError(f"Empty book or chapter in {book}")
    yield current


def verses(edition: str, root: Path = DEST) -> dict[Ref, Verse]:
    """Read and check an entire edition, keeping its explicit numbered gaps."""
    with ZipFile(fetch(edition, "usfm", root)) as z:
        names = filenames(SOURCES[edition], "usfm", z)
        return {
            v.ref: v
            for book in BOOKS
            for v in parse(book, z.read(names[book]).decode("utf-8-sig"))
        }
