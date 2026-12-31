"""Index the reported English relations, definitions, forms and example records."""

from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, cast

from ai.training.corpus.entries.prepare import DEST, ENGLISH, ROWS

if TYPE_CHECKING:
    from collections.abc import Iterator

INDEX = "entries.sqlite"
FIELDS = (
    "abbreviations",
    "alt_of",
    "anagrams",
    "antonyms",
    "compound_of",
    "coordinate_terms",
    "derived",
    "form_of",
    "holonyms",
    "hypernyms",
    "hyponyms",
    "instances",
    "meronyms",
    "proverbs",
    "related",
    "synonyms",
    "troponyms",
)
type Raw = dict[str, object]
type Row = tuple[int | str, ...]


def objects(record: Raw, field: str) -> Iterator[Raw]:
    """Read one array of JSON objects without flattening nested values."""
    values = record.get(field, [])
    if not isinstance(values, list):
        raise TypeError(f"Expected an array for {field}")
    for item in cast("list[object]", values):
        if not isinstance(item, dict):
            raise TypeError(f"Expected dictionary objects in {field}")
        yield cast("Raw", item)


def string(record: Raw, field: str) -> str:
    """Use the original spelling or an empty string for a missing field."""
    value = record.get(field, "")
    if not isinstance(value, str):
        raise TypeError(f"Expected a string for {field}")
    return value


def array(record: Raw, field: str) -> str:
    """Store list values as JSON, preserving order and non-ASCII text."""
    values = record.get(field, [])
    if not isinstance(values, list):
        raise TypeError(f"Expected an array for {field}")
    if not values:
        return "[]"
    return json.dumps(
        cast("list[object]", values), ensure_ascii=False, separators=(",", ":")
    )


def edges(entry: int, sense: int, record: Raw) -> Iterator[Row]:
    """Read outgoing links as given. They can be repeated or point back to the head."""
    for kind in FIELDS:
        if kind not in record:
            continue
        for i, r in enumerate(objects(record, kind)):
            yield (
                entry,
                sense,
                kind,
                i,
                string(r, "word"),
                string(r, "source"),
                string(r, "sense"),
                array(r, "tags"),
            )


def add(
    db: sqlite3.Connection, key: int, data: Raw, location: tuple[int, int, int]
) -> None:
    """Store the named fields of one entry and its exact source location."""
    if data.get("lang_code") != "en" or data.get("lang") != "English":
        raise ValueError("Expected an English entry")
    db.execute(
        "INSERT INTO entries VALUES(?,?,?,?,?,?,?,?)",
        (
            key,
            string(data, "word"),
            string(data, "pos"),
            string(data, "source"),
            string(data, "original_title"),
            *location,
        ),
    )
    db.executemany(
        "INSERT INTO forms VALUES(?,?,?,?,?)",
        (
            (key, i, string(item, "form"), array(item, "tags"), string(item, "source"))
            for i, item in enumerate(objects(data, "forms"))
        ),
    )
    sql = "INSERT INTO relations VALUES(?,?,?,?,?,?,?,?)"
    db.executemany(sql, edges(key, -1, data))
    for k, sense in enumerate(objects(data, "senses")):
        db.execute(
            "INSERT INTO senses VALUES(?,?,?,?,?)",
            (
                key,
                k,
                array(sense, "glosses"),
                array(sense, "tags"),
                array(sense, "raw_glosses"),
            ),
        )
        db.executemany(sql, edges(key, k, sense))
        db.executemany(
            "INSERT INTO examples VALUES(?,?,?,?,?,?,?)",
            (
                (
                    key,
                    k,
                    i,
                    string(e, "type"),
                    string(e, "text"),
                    string(e, "ref"),
                    array(e, "bold_text_offsets"),
                )
                for i, e in enumerate(objects(sense, "examples"))
            ),
        )


def populate(db: sqlite3.Connection, path: Path) -> None:
    """Check source correspondence and create additional spelling indexes at the end."""
    db.execute("PRAGMA cache_size = -65536")
    db.executescript(Path(__file__).with_name("schema.sql").read_text(encoding="utf-8"))
    previous, start = -1, 0
    with (
        (path / ENGLISH).open("rb") as data,
        (path / ROWS).open(encoding="ascii") as loc,
    ):
        for key, (raw, address) in enumerate(zip(data, loc, strict=True)):
            line, offset, width = map(int, address.split())
            if offset != start or width != len(raw) or line <= previous:
                raise ValueError(f"Incorrect location for entry {key}")
            previous, start = line, start + width
            add(db, key, json.loads(raw), (line, offset, width))
            if (key + 1) % 100_000 == 0:
                print(key + 1, "entries", flush=True)
    if previous < 0:
        raise ValueError("Empty source")
    db.execute("CREATE INDEX by_head ON entries(head)")
    db.execute("CREATE INDEX by_kind ON relations(kind)")
    db.execute("CREATE INDEX by_target ON relations(target)")
    db.execute("CREATE INDEX by_form ON forms(form)")
    db.execute("ANALYZE")


def run(path: Path = DEST) -> None:
    """Publish the database only after the complete transaction."""
    with TemporaryDirectory(dir=path) as tmp:
        target = Path(tmp) / INDEX
        with closing(sqlite3.connect(target)) as db, db:
            populate(db, path)
        target.replace(path / INDEX)


if __name__ == "__main__":
    run()
