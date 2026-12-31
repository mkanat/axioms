"""Require one answer for each opening and keep missing labels distinct from End."""

from __future__ import annotations

from itertools import islice
from sys import intern
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.checks.exposure import table
from ai.training.descriptions.checks.requests import DATA, PILOT_DEV, fields, location

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path

    from ai.training.descriptions.checks.exposure import Words


def folded(text: str) -> Words:
    """Use exact case-folded token strings and share repeated spellings."""
    return tuple(intern(w) for w in fields(text).casefold().split())


class Page(NamedTuple):
    """Use zero-based article positions and distinguish unavailable rows."""

    ordinal: int
    paragraph: Words
    label: Words
    status: str
    shared: str

    def cuts(self, *, partial: bool = False) -> range:
        """Enumerate the tests, including both whole answer and immediate End."""
        return range(1, len(self.label) + 1) if partial else range(1)

    def paired(self) -> bool:
        """Ask whether both text rows exist."""
        return bool(self.paragraph and self.label)


def read_pages(split: str, *, pilot: bool = False) -> Iterator[Page]:
    """Read exposed or missing first-paragraph status only for retrospective checks."""
    location(split, pilot=pilot)
    base = DATA.parent
    limit = PILOT_DEV if pilot else None
    overlap = None if pilot else table(base / "prose" / "overlap" / f"{split}.rows")
    with (
        (DATA / f"{split}.first.txt").open(encoding="utf-8") as prose,
        (DATA / f"{split}.clean.txt").open(encoding="utf-8") as labels,
        (DATA / f"{split}.clean.meta").open(encoding="utf-8") as meta,
        (base / "links" / f"{split}.pages").open(encoding="utf-8") as pages,
    ):
        stream = zip(prose, labels, meta, pages, strict=True)
        for i, row in enumerate(islice(stream, limit)):
            yield _page(i, row, overlap)


def _page(
    i: int, row: tuple[str, str, str, str], overlap: memoryview[int] | None
) -> Page:

    page, version, _, status = row[2].rstrip("\n").split("\t")
    other, revision, _, _, first, stop, _ = row[3].split("\t", 6)
    if page != other or version != revision:
        raise ValueError((i, "Article alignment"))
    label = folded(row[1])
    source = folded(row[0])
    if bool(label) != (status in {"cleaned", "present"}):
        raise ValueError((i, "Description alignment", status))
    if bool(source) != (int(stop) > int(first) and status != "held"):
        raise ValueError((i, "Paragraph alignment"))
    share = "unknown"
    if overlap is not None and source:
        at = int(first)
        full, run = overlap[2 * at : 2 * at + 2]
        share = "same_paragraph" if full else "same_32" if run else "clear"
    return Page(i, source, label, status, share)


class Answer(NamedTuple):
    """A continuation, with an explicit status independent of all matched positions."""

    state: str
    words: Words

    def first(self) -> str | None:
        """Use the empty string for End, and None for an absent first answer."""
        if self.words:
            return self.words[0]
        return "" if self.state == "end" else None

    def matches(self, remaining: Words) -> bool:
        """Require the final End even if every intervening Mass was supplied."""
        return self.state == "end" and remaining == self.words

    @classmethod
    def parse(cls, line: str, ordinal: int, cut: int) -> Answer:
        """Reject missing, duplicate, out-of-order and malformed decisions."""
        i, j, state, raw = line.removesuffix("\n").split("\t")
        if i != str(ordinal) or j != str(cut):
            raise ValueError(("Expected", ordinal, cut, "received", i, j))
        words = folded(raw)
        if state not in {"end", "limit", "pass"} or (state == "pass" and words):
            raise ValueError((ordinal, cut, state, "Invalid reply"))
        return Answer(state, words)


def read(
    path: Path, roster: Sequence[Page], *, partial: bool = False
) -> Iterator[Answer]:
    """Require the complete unfiltered roster and no additional decisions."""
    with path.open(encoding="utf-8", newline="") as stream:
        for page in roster:
            for k in page.cuts(partial=partial):
                line = stream.readline()
                if not line:
                    raise ValueError(("Missing reply", path, page.ordinal, k))
                yield Answer.parse(line, page.ordinal, k)
        if stream.read(1):
            raise ValueError(f"Excess replies in {path}")


def rule(path: Path, split: str, *, partial: bool = False) -> str:
    """Extract a writer label from the shared naming convention."""
    start = split + "."
    suffix = ".prefix.tsv" if partial else ".blank.tsv"
    if not path.name.startswith(start) or not path.name.endswith(suffix):
        raise ValueError(path)
    name = path.name[len(start) : -len(suffix)]
    if not name:
        raise ValueError("Missing writer label")
    return name
