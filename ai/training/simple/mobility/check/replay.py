"""Reconstruct published exchanges and compare every supporting position."""

from __future__ import annotations

import hashlib
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.mobility.check.observe import ALL, Index, line, observe

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable, Iterator
    from sqlite3 import Connection

    from ai.training.simple.mobility.check.observe import Teachers

BASE = Path("tmp/symbols/simple")
LEDGERS = BASE / "mobility"
WORK = LEDGERS / "check"
type ReadRows = Callable[[], Iterable[tuple[str, str]]]
type Claim = tuple[str, str, int, int]
type Site = tuple[str, str, int, int, int, int]


def training() -> Iterator[tuple[str, str]]:
    """Keep every physical row, including any empty Simple counterpart."""
    with (
        (BASE / "train.en.txt").open(encoding="utf-8", newline="\n") as first,
        (BASE / "train.simple.txt").open(encoding="utf-8", newline="\n") as second,
    ):
        yield from zip(first, second, strict=True)


class Stage(NamedTuple):
    """Separate new placements from newly admitted correspondences."""

    round_number: int
    articles: int
    placements: int
    admitted: int
    origins: int


def teachers(db: Connection, level: int) -> Index:
    """Ask which sets of articles qualify each origin independently."""
    links: Teachers = {}
    for subset in range(1, ALL):
        if level == 3 and subset.bit_count() != 2:
            continue
        rows: Iterator[tuple[str, str]] = db.execute(
            """SELECT x,y FROM evidence
               WHERE available & ?
               GROUP BY x,y
               HAVING count(*) >= 2
                  AND min(ordinary) != max(ordinary)
                  AND min(simple) != max(simple)""",
            (1 << subset,),
        )
        for x, y in rows:
            choices = links.setdefault(tuple(x.split(" ")), {})
            phrase = tuple(y.split(" "))
            choices[phrase] = choices.get(phrase, 0) | (1 << subset)
    return Index.build(links)


def fill(db: Connection, source: ReadRows, level: int, index: Index | None) -> Stage:
    """Process each class with the same fixed table of possible teachers."""
    prior = db.total_changes
    count = 0
    for number, (a, b) in enumerate(source()):
        count += 1
        db.executemany(
            """INSERT INTO evidence VALUES (?,?,?,?,?,?,?,?,?)
               ON CONFLICT(x,y,page) DO NOTHING""",
            observe(line(a), line(b), number, level, index),
        )
    inserted = db.total_changes - prior
    before = db.total_changes
    db.execute(
        """INSERT OR IGNORE INTO published
           SELECT x,y,?,count(*) FROM evidence
           GROUP BY x,y
           HAVING count(*) >= 3
              AND min(ordinary) != max(ordinary)
              AND min(simple) != max(simple)""",
        (level,),
    )
    origins = (
        0 if index is None else sum(len(options) for options in index.links.values())
    )
    return Stage(level, count, inserted, db.total_changes - before, origins)


def run(db: Connection, source: ReadRows) -> list[Stage]:
    """Read the two introductions with no access to released results."""
    db.executescript("""
        PRAGMA cache_size=-32768;
        CREATE TABLE evidence(
            x TEXT, y TEXT, page INTEGER, p INTEGER, q INTEGER,
            ordinary TEXT, simple TEXT,
            stage INTEGER, available INTEGER CHECK(available & 128),
            PRIMARY KEY(x,y,page)
        ) WITHOUT ROWID;
        CREATE TABLE published(
            x TEXT, y TEXT, stage INTEGER, n INTEGER,
            PRIMARY KEY(x,y)
        ) WITHOUT ROWID;
    """)
    result = []
    for level in (1, 2, 3):
        index = None if level == 1 else teachers(db, level)
        with db:
            result.append(fill(db, source, level, index))
    if len({s.articles for s in result}) != 1:
        raise ValueError("Different numbers of rows read in the three rounds")
    return result


def claims(db: Connection) -> Iterator[Claim]:
    """Yield only the first qualifying round and support in that round."""
    yield from db.execute("SELECT x,y,stage,n FROM published ORDER BY x,y")


def placements(db: Connection) -> Iterator[Site]:
    """Keep early and late evidence for every eventual claim."""
    yield from db.execute("""
        SELECT e.x,e.y,e.page,e.p,e.q,e.stage
        FROM evidence AS e JOIN published USING (x,y)
        ORDER BY e.x,e.y,e.page
    """)


def encode(entry: Claim | Site) -> str:
    """Encode the independent result using the release layout."""
    return "\t".join(map(str, entry)) + "\n"


def verify(db: Connection, path: Path) -> tuple[str, str]:
    """Require all claims in order, then compare all physical rows in either order."""
    claim_digest = hashlib.sha256()
    with (path / "exchanges.tsv").open(encoding="utf-8", newline="\n") as f:
        for expected, actual in zip(claims(db), f, strict=True):
            text = encode(expected)
            if text != actual:
                raise ValueError(("Different proposal", text, actual))
            claim_digest.update(text.encode())
    db.execute("CREATE TABLE ledger(line TEXT PRIMARY KEY) WITHOUT ROWID")
    with (path / "witnesses.tsv").open(encoding="utf-8", newline="\n") as f:
        db.executemany("INSERT INTO ledger VALUES (?)", ((row,) for row in f))
    site_digest = hashlib.sha256()
    for entry in placements(db):
        text = encode(entry)
        if db.execute("DELETE FROM ledger WHERE line=?", (text,)).rowcount != 1:
            raise ValueError(("Missing witness", text))
        site_digest.update(text.encode())
    extra = db.execute("SELECT line FROM ledger LIMIT 1").fetchone()
    if extra is not None:
        raise ValueError(("Unexpected witness", extra))
    return claim_digest.hexdigest(), site_digest.hexdigest()


def report(db: Connection, rounds: list[Stage], path: Path) -> None:
    """Show the checks only after comparing the complete release."""
    claim_digest, site_digest = verify(db, path)
    print("round\tarticles\tnew_placements\tnew_claims\teligible_origins")
    for stage in rounds:
        print(*stage, sep="\t")
    print("first_claim\tfirst_observation\twitnesses")
    for row in db.execute("""
        SELECT p.stage,e.stage,count(*) FROM published AS p
        JOIN evidence AS e USING(x,y)
        GROUP BY p.stage,e.stage ORDER BY p.stage,e.stage
    """):
        print(*row, sep="\t")
    print("exchanges_sha256", claim_digest, sep="\t")
    print("witnesses_in_key_order_sha256", site_digest, sep="\t")


def main() -> None:
    """Keep the independent evidence database in a temporary directory."""
    WORK.mkdir(parents=True, exist_ok=True)
    with (
        tempfile.TemporaryDirectory(dir=WORK) as temp,
        closing(sqlite3.connect(Path(temp) / "audit.db")) as db,
    ):
        rounds = run(db, training)
        report(db, rounds, LEDGERS)


if __name__ == "__main__":
    main()
