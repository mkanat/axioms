"""Vary which source supplies the words and where the old origin is placed."""

from __future__ import annotations

import csv
from bisect import bisect_right
from collections import defaultdict
from dataclasses import astuple, fields
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import mapped
from ai.training.revisions.continuation.graph import Contest
from ai.training.revisions.continuation.recount import Source, adapt, agree, restore
from ai.training.revisions.continuation.tables import MISSING, Written, pad

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.continuation.tables import Receipt, Words

SWAPS = Struct("<19I")
COMPARISONS = (
    ("raw", "base"),
    ("donor", "raw"),
    ("late", "raw"),
    ("marked", "donor"),
    ("marked", "late"),
    ("current_transfer", "base"),
    ("current_transfer", "both_at_cut"),
    ("late", "current_transfer"),
    ("marked", "current_transfer"),
    ("marked", "recipient_at_cut"),
    ("marked", "rotated"),
    ("marked", "displaced"),
    ("marked", "base"),
)


def selected(book: Written) -> Iterator[int]:
    """Select by the pre-decision eligibility bit in the fixed-width receipts."""
    for n, flags in enumerate(memoryview(book.claims).cast("I")[26::51]):
        if flags & 1:
            yield n


def write(
    source: Source, record: Receipt, old: Words, cut: int
) -> tuple[Words, Words, Words]:
    """Keep the selected witness fixed and vary adaptation or origin."""
    r, responses = record
    current = source.after(r.current)
    agree(current, responses["base"])
    ordered = old[r.anchor :]
    placed = adapt(
        current, source.tail(r.current, 18), max(0, source.states[r.current] - 1)
    )
    # Both parties now use a common origin at the visible prefix length.
    row = bisect_right(source.current.starts, r.current) - 1
    source_cut = r.current + 1 - source.current.starts[row]
    absolute = adapt(current, source.old.row(row)[source_cut:], 0)
    # Independently check two existing proposals from their exact witnesses.
    chosen = adapt(source.after(r.site), source.tail(r.site, 18), r.gap)
    latest = adapt(source.after(r.raw_site), source.tail(r.raw_site, 18), r.gap)
    agree(restore(chosen, ordered), responses["marked"])
    agree(restore(latest, ordered), responses["late"])
    return (
        restore(placed, ordered),
        restore(absolute, old[cut:]),
        restore(chosen, old[cut:]),
    )


def issue(folder: Path) -> None:
    """Create all control replies before admitting the author's continuation."""
    source = Source(folder.parent / "train")
    ledger = Written(folder)
    with (folder / "written" / "origins").open("wb") as output:
        for n in selected(ledger):
            row, cut = ledger.locate(n)
            first, second, third = write(
                source, ledger.full(n), ledger.old.row(row), cut
            )
            output.write(SWAPS.pack(n, *first, *second, *third))


def labels(record: Receipt, cut: int) -> Iterator[str]:
    """Use only known characteristics of the voters."""
    r = record.data
    yield "all"
    yield "many" if r.n1 > 1 else "one"
    yield "same" if r.raw_site == r.current else "different"
    if r.resume == MISSING:
        yield "literal"
    else:
        yield "positions"
        yield "extra" if r.before else "immediate"
        if r.anchor != cut:
            yield "shifted"


def report(folder: Path) -> None:
    """Measure gains and losses after changing one decision at a time."""
    ledger = Written(folder)
    controls = SWAPS.iter_unpack(mapped(folder / "written" / "origins"))
    table: dict[tuple[str, str, str], Contest] = defaultdict(Contest)
    for n, line in zip(selected(ledger), controls, strict=True):
        agree(n, line[0])
        record = ledger.full(n)
        replies = record.responses
        replies.update(
            current_transfer=line[1:7],
            both_at_cut=line[7:13],
            recipient_at_cut=line[13:],
        )
        row, cut = ledger.locate(n)
        truth = pad(ledger.current.row(row)[cut:])
        for group in labels(record, cut):
            for a, b in COMPARISONS:
                table[(group, a, b)].compare(row, truth, replies[a], replies[b])
    with (folder / "results" / "origins.tsv").open(
        "w", encoding="ascii", newline=""
    ) as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(
            ["group", "method", "control", *(v.name for v in fields(Contest)[:-1])]
        )
        for key, result in sorted(table.items()):
            writer.writerow([*key, *astuple(result)[:-1]])
