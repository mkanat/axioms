"""Explore alternate links when many leads have exactly the same short name."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai.training.boundaries.run import SOURCE, Boundary, Positions, sample
from ai.training.inferred.prepare import CONDITIONS, OUT

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.definitions.run import Corpus
    from ai.training.subjects.run import Text

RESOLVED = ("repeat", "pivot", "single", "last")
RUNS = (*CONDITIONS, *RESOLVED, "supplied")


def folder_for(cut: str) -> Path:
    """Use the same four-marker inventory for the collision checks."""
    if cut == "supplied":
        return SOURCE
    return OUT / ("edge" if cut in RESOLVED else cut)


def priority(
    book: Corpus,
    row: int,
    title: str,
    table: Positions,
    rule: Boundary,
) -> tuple[int, int]:
    """Count later occurrences of this Collection and record marker variety."""
    body = book.text(row)
    start = int(book.table.words[body[0]] == rule.opener)
    words = title.split()
    end = start + len(words)
    if book.table.encode(words) != body[start:end]:
        raise ValueError("Inferred heading no longer matches lead")
    marker = book.table.words[body[end]]
    if marker not in rule.markers:
        raise ValueError("Changed boundary")
    codes = book.table.encode(book.names[row].split())
    later = sum(
        body[i : i + len(codes)] == codes
        for i in range(end, len(body))
        if body[i] == codes[0]
    )
    return later, table.difference(marker)


def resolve(cut: str, book: Corpus, folder: Path, text: Text | None = None) -> None:
    """Change only conflicting lookups, then optionally restrict row support."""
    if cut not in RESOLVED:
        return
    if cut != "last":
        table = Positions.observe(sample(book.table))
        rule = Boundary.from_table(table)
        ambiguous = {
            name for i, name in enumerate(book.names) if name and book.pages[name] != i
        }
        folded: dict[str, tuple[int, bool, int]] = {}
        exact: dict[str, tuple[int, bool, int]] = {}
        with (folder / "train.titles").open(encoding="utf-8") as stream:
            for i, line in enumerate(stream):
                name = book.names[i]
                if name not in ambiguous:
                    continue
                raw = line.rstrip("\n")
                later, contrast = priority(book, i, raw, table, rule)
                weight = contrast if cut == "pivot" else later
                old = book.pages[name]
                folded[name] = max(
                    folded.get(name, (-1, False, -1)), (weight, i == old, i)
                )
                if text and raw.casefold() == name:
                    old = text.distinct.get(raw, old)
                    exact[raw] = max(
                        exact.get(raw, (-1, False, -1)), (weight, i == old, i)
                    )
        changes = sum(book.pages[key] != entry[2] for key, entry in folded.items())
        print(cut, len(ambiguous), "ambiguous names", changes, "reassigned")
        book.pages.update((key, entry[2]) for key, entry in folded.items())
        if text:
            text.distinct.update((key, entry[2]) for key, entry in exact.items())
    if cut in {"single", "last"}:
        for i, name in enumerate(book.names):
            if name and book.pages[name] != i:
                book.names[i] = ""
        if text:
            text.distinct.clear()
