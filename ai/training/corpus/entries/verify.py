"""Replay the source against both the byte-addressed English rows and every SQL value."""

from __future__ import annotations

import argparse
import gzip
import json
from collections import Counter
from typing import TYPE_CHECKING, cast

from ai.training.corpus.entries.lookup import connect
from ai.training.corpus.entries.prepare import ARCHIVE, DEST, ENGLISH, ROWS, check

if TYPE_CHECKING:
    import sqlite3
    from collections.abc import Iterable
    from pathlib import Path

    from ai.training.corpus.entries.index import Raw


def source(lines: Iterable[bytes], path: Path) -> None:
    """Identify English by the language name only and check all file coordinates."""
    count = total = 0
    with (
        (path / ENGLISH).open("rb") as selected,
        (path / ROWS).open(encoding="ascii") as offsets,
    ):
        for total, raw in enumerate(lines, 1):
            if json.loads(raw).get("lang") != "English":
                continue
            address = (total - 1, selected.tell(), len(raw))
            if (
                address != tuple(map(int, offsets.readline().split()))
                or selected.readline() != raw
            ):
                raise ValueError(f"English row {count} disagrees with source")
            count += 1
        if not count or offsets.readline() or selected.readline():
            raise ValueError("Missing or extra English records")
    print("Rechecked", total, "source records and", count, "English records")


def expect(cursor: sqlite3.Cursor, *values: object) -> None:
    """Reject missing, reordered or changed fields including list order."""
    actual = cursor.fetchone()
    if actual is None or len(actual) != len(values):
        raise ValueError(f"Missing record near {values[0]}")
    for i, (value, field) in enumerate(zip(values, actual, strict=True)):
        if value != (json.loads(field) if isinstance(value, list) else field):
            raise ValueError(f"Incorrect field {i} near {values[0]}")


def links(cursor: sqlite3.Cursor, i: int, j: int, row: Raw) -> None:
    """Check all fields listing words except descendants and translations."""
    for field, value in sorted(row.items()):
        if field in {"translations", "descendants"} or not isinstance(value, list):
            continue
        items = cast("list[object]", value)
        if (
            not items
            or not isinstance(items[0], dict)
            or "word" not in cast("Raw", items[0])
        ):
            continue
        for k, link in enumerate(cast("list[Raw]", items)):
            expect(
                cursor,
                i,
                j,
                field,
                k,
                link["word"],
                link.get("source", ""),
                link.get("sense", ""),
                link.get("tags", []),
            )


def full(db: sqlite3.Connection, path: Path) -> None:
    """Compare complete SQL streams to independently selected fields from every record."""
    if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
        raise ValueError("Bad database indexes")
    entry = db.execute("SELECT * FROM entries ORDER BY id")
    forms = db.execute("SELECT * FROM forms ORDER BY entry, ordinal")
    senses = db.execute("SELECT * FROM senses ORDER BY entry, sense")
    relations = db.execute(
        "SELECT * FROM relations ORDER BY entry, sense, kind, ordinal"
    )
    examples = db.execute("SELECT * FROM examples ORDER BY entry, sense, ordinal")
    stats: Counter[str] = Counter()
    with (
        (path / ENGLISH).open("rb") as data,
        (path / ROWS).open(encoding="ascii") as offsets,
    ):
        for i, (raw, address) in enumerate(zip(data, offsets, strict=True)):
            record: Raw = json.loads(raw)
            expect(
                entry,
                i,
                record["word"],
                record.get("pos", ""),
                record.get("source", ""),
                record.get("original_title", ""),
                *map(int, address.split()),
            )
            links(relations, i, -1, record)
            for k, form in enumerate(cast("list[Raw]", record.get("forms", []))):
                expect(
                    forms,
                    i,
                    k,
                    form["form"],
                    form.get("tags", []),
                    form.get("source", ""),
                )
            for j, s in enumerate(cast("list[Raw]", record.get("senses", []))):
                expect(
                    senses,
                    i,
                    j,
                    s.get("glosses", []),
                    s.get("tags", []),
                    s.get("raw_glosses", []),
                )
                links(relations, i, j, s)
                for k, example in enumerate(cast("list[Raw]", s.get("examples", []))):
                    text = cast("str", example.get("text", ""))
                    spans = cast(
                        "list[list[int]]", example.get("bold_text_offsets", [])
                    )
                    expect(
                        examples,
                        i,
                        j,
                        k,
                        example.get("type", ""),
                        text,
                        example.get("ref", ""),
                        spans,
                    )
                    stats["examples"] += 1
                    if spans:
                        stats["marked"] += 1
                        stats["bad"] += not all(
                            0 <= a < b <= len(text) for a, b in spans
                        )
    for cursor in (entry, forms, senses, relations, examples):
        if cursor.fetchone() is not None:
            raise ValueError("Extra row in index")
    print("SQL replay matched all values", stats)


def run(step: str, path: Path = DEST) -> None:
    """Run either stage in isolation or check the full pipeline."""
    if step in {"source", "all"}:
        check(path / ARCHIVE)
        with gzip.open(path / ARCHIVE) as lines:
            source(lines, path)
    if step in {"index", "all"}:
        with connect(path) as db:
            full(db, path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "step", choices=["source", "index", "all"], nargs="?", default="all"
    )
    run(parser.parse_args().step)
