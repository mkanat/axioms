"""Read external word relationships after saving every proposed pairing."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple, cast

from ai.training.corpus.entries.lookup import connect
from ai.training.corpus.entries.markup.scan import read as source_links
from ai.training.simple.mobility.corroborate import (
    HERE,
    assignments,
    lexicons,
    spelling,
)
from ai.training.simple.mobility.prefer import PREFER
from ai.training.simple.mobility.train import OUT, freeze

if TYPE_CHECKING:
    from collections.abc import Iterable
    from sqlite3 import Connection

    from ai.training.corpus.entries.markup.scan import Link
    from ai.training.simple.mobility.corroborate import Key

DEST = OUT / "dictionary"


class Fact(NamedTuple):
    """A directional lexical relation with its original attachment."""

    head: str
    target: str
    kind: str
    entry: int
    sense: int
    ordinal: int
    entry_source: int
    source: int


def key_files() -> list[Path]:
    """Require the same training outputs and switched assignments at both stages."""
    files = [
        HERE / "rivals.tsv",
        OUT / "weak.tsv",
        OUT / "exchanges.tsv",
        OUT / "strong" / "written.sha256",
        PREFER / "written.sha256",
    ]
    files.extend(
        OUT / name / "exchanges.tsv"
        for name in lexicons()
        if name not in {"paired", "weak"}
    )
    return files


def prepare() -> None:
    """Ask the lookup for the saved pairs and controls, ignoring their labels."""
    dest = DEST / "offers"
    dest.mkdir(parents=True, exist_ok=True)
    path = dest / "questions.tsv"
    asked = {spelling(e) for rows in lexicons().values() for e in rows}
    asked.update(k for r in assignments(HERE / "rivals.tsv") for k in r.switches())
    with path.open("w", encoding="utf-8") as f:
        for key in sorted(asked):
            print(*key, sep="\t", file=f)
    freeze(dest, [*key_files(), path])
    print(len(asked), "frozen questions", flush=True)


def requested() -> set[Key]:
    """Check the question list before reading any records."""
    folder = DEST / "offers"
    for line in (folder / "written.sha256").read_text(encoding="utf-8").splitlines():
        digest, path = line.split("  ", 1)
        with Path(path).open("rb") as f:
            if digest != hashlib.file_digest(f, "sha256").hexdigest():
                raise ValueError(f"Changed predictions in {path}")
    result = set()
    with (folder / "questions.tsv").open(encoding="utf-8") as f:
        for line in f:
            x, y = line.rstrip("\n").split("\t")
            result.update(((x, y), (y, x)))
    return result


def collect(db: Connection, keys: set[Key], folder: Path) -> None:
    """Retain the complete set of directed hits with source and attachment flags."""
    needed = {h for key in keys for h in key}
    exact: set[str] = set()
    broad: set[str] = set()
    heads = cast(
        "Iterable[tuple[str,str]]", db.execute("SELECT head,source FROM entries")
    )
    for head, marker in heads:
        if head.casefold() in needed:
            broad.add(head.casefold())
            if head in needed and not marker:
                exact.add(head)
    with (folder / "heads.tsv").open("w", encoding="utf-8") as f:
        for word in sorted(needed):
            print(word, int(word in exact), int(word in broad), sep="\t", file=f)
    query = """
        SELECT e.head,r.target,r.kind,r.entry,r.sense,r.ordinal,
               e.source != '', r.source != ''
        FROM relations AS r CROSS JOIN entries AS e ON e.id=r.entry
    """
    edges = cast("Iterable[tuple[str,str,str,int,int,int,int,int]]", db.execute(query))
    result = []
    for row in edges:
        if (row[0].casefold(), row[1].casefold()) in keys:
            result.append(Fact(*row))
    with (folder / "relations.tsv").open("w", encoding="utf-8") as f:
        for fact in sorted(result):
            print(*fact, sep="\t", file=f)
    print(
        len(exact),
        "local heads",
        len(broad),
        "folded heads",
        len(result),
        "directed relations",
        flush=True,
    )


def literal(links: Iterable[Link], keys: set[Key], folder: Path) -> None:
    """Check the archived original fields with exact spelling and no case folding."""
    n = 0
    with (folder / "literal.tsv").open("w", encoding="utf-8") as f:
        for r in links:
            if (r.head, r.target) in keys:
                print(
                    r.head,
                    r.target,
                    r.kind,
                    r.revision,
                    r.definition,
                    r.line,
                    sep="\t",
                    file=f,
                )
                n += 1
    print(n, "exact source markers", flush=True)


def read() -> None:
    """Perform one read-only scan with all questions already assigned."""
    keys = requested()
    with TemporaryDirectory(dir=DEST) as tmp:
        stage = Path(tmp)
        with connect() as db:
            collect(db, keys, stage)
        literal(source_links(), keys, stage)
        files = [p.replace(DEST / p.name) for p in sorted(stage.iterdir())]
        freeze(DEST, files)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "read"))
    if parser.parse_args().action == "prepare":
        prepare()
    else:
        read()
