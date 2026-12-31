"""Read independent answers only after the placements have been saved."""

from __future__ import annotations

import hashlib
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.mobility.positions import addresses
from ai.training.simple.mobility.train import OUT, token_rows

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.simple.mobility.positions import Entry
    from ai.training.simple.mobility.train import Row

OUTCOMES = ("neither", "x", "y", "both", "blank")


class Article(NamedTuple):
    """A matched article and the separate evidence of overlap."""

    ordinary: Row
    simple: Row
    full: Row
    equal: bool
    longest: int
    clean: bool
    order: bytes


def articles(split: str, *, different: bool) -> list[Article]:
    """Consult target text and cross-split screens on the same row numbers."""
    source, ledger = addresses(split, different=different)
    if not (ledger.with_suffix(".actions") / "written.sha256").exists():
        raise ValueError("Must commit to actual article wording first")
    folder = source.parent
    result = []
    with (folder / f"{split}.overlap").open(encoding="utf-8") as screen:
        triples = zip(
            token_rows(source),
            token_rows(folder / f"{split}.simple.txt"),
            screen,
            strict=True,
        )
        for i, (ordinary, simple, raw) in enumerate(triples):
            equal, common, clean = map(int, raw.rstrip("\n").split("\t")[-3:])
            if bool(equal) != (ordinary == simple):
                raise ValueError("Unexpected agreement marker")
            order = hashlib.sha256(f"place/{different}/{split}/{i}".encode()).digest()
            result.append(
                Article(
                    ordinary,
                    simple,
                    ("<start>", *simple, "<end>"),
                    bool(equal),
                    common,
                    bool(clean),
                    order,
                )
            )
    return result


def discovery_counts(
    dictionary: list[Entry], path: Path = OUT / "observations.tsv"
) -> list[tuple[int, int, int]]:
    """Distinguish new placements from earlier observations of low support."""
    counts = {}
    with path.open(encoding="utf-8") as f:
        for raw in f:
            x, y, *rest = raw.strip().split("\t")
            counts[(x, y)] = int(rest[0]), int(rest[3]), int(rest[6])
    data = [counts[(" ".join(e.x), " ".join(e.y))] for e in dictionary]
    if any(v[e.round - 1] != e.support for e, v in zip(dictionary, data, strict=True)):
        raise ValueError("Discovery support differs")
    return data


def contains(row: Row, span: Row) -> bool:
    """Look for any occurrence of a contiguous Collection in the whole account."""
    if len(span) == 1:
        return span[0] in row
    i = 0
    while True:
        try:
            i = row.index(span[0], i)
        except ValueError:
            return False
        if row[i : i + len(span)] == span:
            return True
        i += 1


def placement(article: Article, i: int, e: Entry, candidate: Row, reach: int) -> Row:
    """Describe the supplied placement including up to reach neighbors on each side."""
    ordinary = article.ordinary
    end = i + len(e.x)
    left = ordinary[max(0, i - reach) : i]
    right = ordinary[end : end + reach]
    if i < reach:
        left = ("<start>", *left)
    if end + reach > len(ordinary):
        right = (*right, "<end>")
    return left + candidate + right


def correct(article: Article, i: int, e: Entry, candidate: Row, reach: int = 1) -> bool:
    """Check the Collection in the proposed interval in the other introduction."""
    return contains(article.full, placement(article, i, e, candidate, reach))


def outcome(article: Article, e: Entry) -> int:
    """Read the four distinct possibilities without suppressing empty introductions."""
    if not article.simple:
        return 4
    return contains(article.simple, e.x) + 2 * contains(article.simple, e.y)


def lexical(e: Entry) -> bool:
    """Describe a change between longer words without a common three-letter opening."""
    return (
        len(e.x) == len(e.y) == 1
        and min(len(e.x[0]), len(e.y[0])) >= 4
        and e.x[0][:3] != e.y[0][:3]
    )


def latest(e: Entry, witnesses: tuple[int, int, int]) -> bool:
    """Ask if all observations required this round of new alignments."""
    return e.round > 1 and witnesses[e.round - 2] == 0
