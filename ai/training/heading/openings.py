"""Enumerate an opening after the lead and after every observed short/long pair."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.overlap import LIMIT, OUT, read
from ai.training.corpus.prepare import ROOT
from ai.training.heading.writer import LEAD, START, UNKNOWN, Opening

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.heading.writer import Words, Writer

ARTICLES = ROOT / "articles"


class Outcome(NamedTuple):
    """Keep everything unavailable when writing on the scoring side."""

    line: str
    after: Words
    immediate: str
    gap: int
    repeated_body: bool
    repeated_span: bool


class Trial(NamedTuple):
    """Identify the opening by its page and last exposed paragraph."""

    page: str
    cut: int
    prompt: Opening
    outcome: Outcome


def trials(
    writer: Writer, page: str, rows: Sequence[str], repeated: bytes
) -> Iterator[Trial]:
    """Use every pair, including ones with entirely new words."""
    if len(repeated) != len(rows):
        raise ValueError("Inconsistent page lengths")
    lead = tuple(rows[0].split()[:LEAD])
    cues = writer.origins(lead)
    opening = Opening(lead, cues, START, 0)
    cut = 0
    lengths = [len(row.split()) for row in rows]
    for i in range(1, len(rows) - 1):
        if 1 <= lengths[i] <= 6 and lengths[i + 1] >= 20:
            answer = Outcome(
                rows[i],
                tuple(rows[i + 1].split()[:6]),
                rows[cut + 1],
                i - cut,
                bool(repeated[i + 1] & 1),
                bool(repeated[0] or repeated[i + 1]),
            )
            yield Trial(page, cut, opening, answer)
            cut = i + 1
            h = writer.codes.get(rows[i], UNKNOWN)
            opening = Opening(lead, cues, h, opening.depth + 1)
    immediate = rows[cut + 1] if cut + 1 < len(rows) else ""
    yield Trial(
        page,
        cut,
        opening,
        Outcome("", (), immediate, 0, repeated_body=False, repeated_span=False),
    )


def reuse(split: str) -> bytes:
    """For scoring only, mark entire rows and exact runs of at least 32 tokens."""
    with (ARTICLES / f"{split}.ids").open("rb") as source:
        data = bytearray(sum(1 for _ in source))
    for i, hit in read(OUT / f"{split}.tsv"):
        data[i] = int(hit.whole) + 2 * int(hit.width >= LIMIT)
    return bytes(data)


def sample(writer: Writer, split: str, *, audit: bool = False) -> Iterator[Trial]:
    """Read page boundaries in lockstep with the original article files."""
    repeated = reuse(split) if audit else b""
    with (
        (ARTICLES / f"{split}.pages").open(encoding="utf-8") as pages,
        (ARTICLES / f"{split}.txt").open(encoding="utf-8") as text,
    ):
        offset = 0
        for page in pages:
            key, raw_first, raw_stop, _ = page.split("\t", 3)
            first, stop = int(raw_first), int(raw_stop)
            if first != offset or first >= stop:
                raise ValueError("Invalid page")
            lines = [next(text).rstrip("\n") for _ in range(stop - first)]
            yield from trials(
                writer,
                key,
                lines,
                repeated[first:stop] if audit else bytes(stop - first),
            )
            offset = stop
        if (audit and len(repeated) != offset) or text.read(1):
            raise ValueError("Longer files than expected")
