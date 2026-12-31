"""Score transfer when a needed spelling was absent from both training versions."""

from __future__ import annotations

import csv
from collections import defaultdict
from dataclasses import astuple, fields
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import mapped
from ai.training.revisions.continuation.graph import Contest
from ai.training.revisions.continuation.recount import agree
from ai.training.revisions.continuation.tables import MISSING, Written, pad

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.continuation.tables import Record, Words

OUTCOME = Struct("<100I")
CODES = ("unused", "left", "right", "both")
METHODS = (
    "masked",
    "guarded3",
    "raw_mask",
    "after_mask",
    "shifted_mask",
    "rotated_mask",
    "column_mask",
    "current_side",
    "both_masked",
    "current_raw",
    "current_column",
    "current_three",
    "older_side",
    "gap_only",
)
SIMPLE = ("base", "older", "same_width", "bridge")
ALTERNATIVES = (*SIMPLE, *METHODS[1:])


def replies(entry: Words) -> dict[str, Words]:
    """Recover the actual replies with fallback on every ineligible control."""
    return {method: entry[16 + 6 * i : 22 + 6 * i] for i, method in enumerate(METHODS)}


def groups(entry: Words, known: int, made: Words) -> Iterator[str]:
    """Label groups before examining the answer."""
    root = CODES[entry[1]]
    yield "all"
    yield root
    if not entry[5]:
        yield "missing"
        return
    yield "voted"
    yield root + "_voted"
    if entry[7]:
        yield root + "_supported"
    if entry[8]:
        yield root + "_current"
    if entry[9]:
        yield root + "_both"
    if entry[5] > 1:
        yield root + "_several"
    if entry[12] < 6:
        yield root + "_return"
    if made[-1] and made[0] != MISSING and max(made) >= known:
        yield "issued_unseen"
        yield root + "_issued_unseen"


type Table = dict[tuple[str, str, str], Contest]
ORDINARY = (
    ("marked", "current_side"),
    ("marked", "older_side"),
    ("marked", "gap_only"),
    ("marked", "both_masked"),
    ("marked", "bridge"),
    ("marked", "base"),
    ("current_side", "older_side"),
    ("current_side", "base"),
    ("current_side", "older"),
    ("current_side", "bridge"),
    ("current_side", "same_width"),
    ("current_side", "current_raw"),
    ("current_side", "current_three"),
    ("current_column", "base_col"),
    ("current_column", "marked_col"),
    ("older_side", "base"),
    ("gap_only", "base"),
)


def arms(entry: Words, record: Record) -> Iterator[str]:
    """Distinguish the main opportunity from missing training evidence."""
    yield "all"
    if entry[1]:
        yield "unknown"
    else:
        yield "known"
    if record.flags & 1:
        yield "offered"
        if record.before < 6:
            yield "old_positions"
        if record.n1 > 1:
            yield "multiple"
    else:
        yield "no_offer"
        if not entry[1]:
            yield "known_no_offer"
    if entry[8] and entry[15]:
        yield "both_sides"


def report(folder: Path) -> None:
    """Keep the exact questions shared by all baseline comparisons."""
    ledger = Written(folder)
    with (folder.parent / "train" / "words").open("rb") as source:
        known = sum(1 for _ in source)
    table: Table = defaultdict(Contest)
    ordinary: Table = defaultdict(Contest)
    for entry in OUTCOME.iter_unpack(mapped(folder / "written" / "masked")):
        row, cut = ledger.locate(entry[0])
        now = ledger.current.row(row)
        record, issued = ledger.full(entry[0])
        tail = ledger.old.row(row)[record.anchor :]
        mask = int(now[cut - 1] >= known) + 2 * int(bool(tail and tail[0] >= known))
        agree(entry[1:4], (mask, record.gap, record.anchor))
        agree(record.old_width, 0)
        issued.update(replies(entry))
        answer = pad(now[cut:])
        for group in arms(entry, record):
            for method, control in ORDINARY:
                ordinary[(group, method, control)].compare(
                    row, answer, issued[method], issued[control]
                )
        if not mask:
            continue
        agree(record.n1, 0)
        for group in groups(entry, known, issued["masked"]):
            for control in ALTERNATIVES:
                table[(group, "masked", control)].compare(
                    row, answer, issued["masked"], issued[control]
                )
            table[(group, "column_mask", "base_col")].compare(
                row, answer, issued["column_mask"], issued["base_col"]
            )
    save(folder / "results" / "masked.tsv", table)
    save(folder / "results" / "arms.tsv", ordinary)


def save(path: Path, table: Table) -> None:
    """Make each comparison readable independently."""
    with path.open("w", encoding="ascii", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(
            ["group", "method", "control", *(f.name for f in fields(Contest)[:-1])]
        )
        for key, result in sorted(table.items()):
            writer.writerow([*key, *astuple(result)[:-1]])
