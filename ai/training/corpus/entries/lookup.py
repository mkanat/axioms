"""Read the English dictionary evaluation data without silently selecting a sense."""

from __future__ import annotations

import json
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple
from urllib.parse import quote

from ai.training.corpus.entries.index import INDEX
from ai.training.corpus.entries.prepare import DEST, ENGLISH

if TYPE_CHECKING:
    from collections.abc import Generator, Iterator

    from ai.training.corpus.entries.index import Raw


@contextmanager
def connect(path: Path = DEST) -> Generator[sqlite3.Connection, None, None]:
    """Open the evaluation index in read-only mode and close it on exit."""
    uri = (path / INDEX).resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        db.execute("PRAGMA query_only=ON")
        yield db


class Relation(NamedTuple):
    """One directed record attributed to a spelling or a specific sense."""

    entry: int
    sense: int
    kind: str
    ordinal: int
    head: str
    pos: str
    target: str
    source: str
    entry_source: str
    hint: str
    tags: tuple[str, ...]

    @property
    def local_sense(self) -> bool:
        """Require a sense field and no separate source marker on either record."""
        return self.sense >= 0 and self.source == self.entry_source == ""


def relations(
    db: sqlite3.Connection, *, head: str | None = None, kind: str | None = None
) -> Iterator[Relation]:
    """Return matching records, including repeated links and external expansions."""
    sql = """
    SELECT r.entry, r.sense, r.kind, r.ordinal, e.head, e.pos, r.target,
           r.source, e.source, r.hint, r.tags
    FROM relations AS r JOIN entries AS e ON e.id = r.entry
    """
    params = []
    if head is not None:
        sql += " WHERE e.head=?"
        params.append(head)
    if kind is not None:
        sql += " AND r.kind=?" if params else " WHERE r.kind=?"
        params.append(kind)
    for row in db.execute(sql, params):
        yield Relation._make((*row[:-1], tuple(json.loads(row[-1]))))


def raw(db: sqlite3.Connection, entry: int) -> Raw:
    """Read the complete English record including all original extractor metadata."""
    location = db.execute(
        "SELECT start, bytes, head FROM entries WHERE id=?", (entry,)
    ).fetchone()
    if location is None:
        raise IndexError(entry)
    start, width, head = location
    filename = db.execute("PRAGMA database_list").fetchone()[2]
    with Path(filename).with_name(ENGLISH).open("rb") as stream:
        stream.seek(start)
        line = stream.read(width)
    record: Raw = json.loads(line)
    if (
        len(line) != width
        or record.get("word") != head
        or record.get("lang_code") != "en"
    ):
        raise ValueError("English text and index disagree")
    return record


def url(db: sqlite3.Connection, entry: int) -> str:
    """Return a current page URL. The raw export does not pin a revision."""
    row = db.execute(
        "SELECT title, head, source FROM entries WHERE id=?", (entry,)
    ).fetchone()
    if row is None:
        raise IndexError(entry)
    prefix = "Thesaurus:" if row[2] == "thesaurus" else ""
    return (
        "https://en.wiktionary.org/wiki/"
        + prefix
        + quote((row[0] or row[1]).replace(" ", "_"), safe="")
        + "#English"
    )
