"""Project descriptions by page and revision, preserving all page ordinals."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from contextlib import ExitStack
from importlib import import_module
from itertools import groupby
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.descriptions.lookup import DEST, OFFSET
from ai.training.corpus.encyclopedia import SPLITS, tokenize
from ai.training.corpus.links import fetch
from ai.training.corpus.links.plan import verify_ids
from ai.training.corpus.prepare import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from typing import BinaryIO

PRIORITY = ("test", "dev", "train")
MANIFEST = Path(fetch.__file__).with_name("prepared.sha256")
QID = re.compile(r"Q[1-9][0-9]*")


class Location(NamedTuple):
    """One eligible article and its half-open range of prepared paragraphs."""

    page: int
    revision: int
    shard: int
    row: int
    first: int
    stop: int


class Fields(NamedTuple):
    """The fields of the identical row in the original release."""

    location: Location
    entity: str | None
    description: str | None


def digest(path: Path) -> str:
    """Read the fixed digest for a prepared input."""
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        value, name = line.split()
        if path == Path(name):
            return value
    raise ValueError(f"Unknown input {path}")


def locations(split: str) -> Iterator[Location]:
    """Accept only the earlier page assignments, including pages without prose."""
    ledger = fetch.DEST / f"{split}.pages"
    seal = hashlib.sha256()
    prev = (-1, -1)
    stop = 0
    with (
        ledger.open("rb") as lines,
        (ROOT / "structured" / f"{split}.ids").open("rb") as ids,
    ):
        for line, page in zip(lines, ids, strict=True):
            seal.update(line)
            fields = line.split(b"\t", 6)
            row = Location(*map(int, fields[:6]))
            if (
                row.page != int(page)
                or row.first != stop
                or row.stop < row.first
                or (row.shard, row.row) <= prev
            ):
                raise ValueError("Page or interval mismatch")
            prev = (row.shard, row.row)
            stop = row.stop
            yield row
    if seal.hexdigest() != digest(ledger):
        raise ValueError(f"Different prepared metadata for {split}")


def rows(split: str, *, metadata: bool = False) -> Iterator[Fields]:
    """Project exactly the requested positions in physical order.

    The exclusion pass obtains only the other splits' entity identifiers.
    """
    config = {
        "threads": "1",
        "memory_limit": "400MB",
        "temp_directory": str(DEST / "duck"),
    }
    shards = fetch.shards()
    with import_module("duckdb").connect(config=config) as db:
        for n, part in groupby(locations(split), lambda p: p.shard):
            shard = shards[n]
            source = fetch.RAW / shard.name
            if source.stat().st_size != shard.size:
                raise ValueError(f"Unexpected file size for {source}")
            pages = list(part)
            vars_ = [str(source), [p.row for p in pages]]
            if metadata:
                query = """
                    SELECT file_row_number, identifier, version.identifier, main_entity.identifier, NULL
                    FROM read_parquet(?, file_row_number=true)
                    WHERE file_row_number IN (SELECT unnest(?))
                    ORDER BY file_row_number
                """
            else:
                query = """
                    SELECT file_row_number, identifier, version.identifier, main_entity.identifier, description
                    FROM read_parquet(?, file_row_number=true)
                    WHERE file_row_number IN (SELECT unnest(?))
                    ORDER BY file_row_number
                """
            values: list[tuple[int, int, int, str | None, str | None]] = db.execute(
                query, vars_
            ).fetchall()
            for location, item in zip(pages, values, strict=True):
                row, page, rev, entity, description = item
                if (row, page, rev) != (location.row, location.page, location.revision):
                    raise ValueError(f"Unmatched source page on shard {n}")
                if entity is not None and not QID.fullmatch(entity):
                    raise ValueError(f"Invalid entity identifier on shard {n}")
                yield Fields(location, entity, description)


def exclusions(split: str) -> set[str]:
    """Protect every identified entity, even if the corresponding description is absent."""
    return {
        r.entity
        for part in PRIORITY[: PRIORITY.index(split)]
        for r in rows(part, metadata=True)
        if r.entity
    }


class Table:
    """UTF-8 text and offsets measured in bytes, each with one entry per article."""

    def __init__(self, stack: ExitStack, stem: Path) -> None:
        """Start empty with the first record at offset zero."""
        self.text = stack.enter_context(stem.with_name(stem.name + ".txt").open("wb"))
        self.idx = stack.enter_context(stem.with_name(stem.name + ".idx").open("wb"))
        self.size = 0
        self.idx.write(OFFSET.pack(0))

    def add(self, line: bytes) -> None:
        """Accept at most one tokenized row, with one trailing LF."""
        if (
            not line.endswith(b"\n")
            or b"\n" in line[:-1]
            or b"\t" in line
            or b"\r" in line
        ):
            raise ValueError("Invalid tokenized row")
        self.text.write(line)
        self.size += len(line)
        self.idx.write(OFFSET.pack(self.size))


def first_prose(
    source: BinaryIO, ranges: Iterable[Fields], expected: str
) -> Iterator[tuple[Fields, bytes]]:
    """Retain the first nonempty paragraph in each group and verify the whole stream."""
    seal = hashlib.sha256()
    cursor = 0
    for data in ranges:
        where = data.location
        if cursor != where.first or where.stop < cursor:
            raise ValueError("Misaligned paragraph range")
        first = b"\n"
        for i in range(cursor, where.stop):
            paragraph = source.readline()
            if len(paragraph) < 2 or not paragraph.endswith(b"\n"):
                raise ValueError("Empty or incomplete paragraph")
            seal.update(paragraph)
            if i == cursor:
                first = paragraph
        cursor = where.stop
        yield data, first
    if source.read(1) or seal.hexdigest() != expected:
        raise ValueError("Incomplete or different paragraph stream")


def project(data: Fields, protected: set[str]) -> tuple[str, str]:
    """Resolve whole-entity protection before testing for missing descriptions."""
    if data.entity in protected:
        return "held", ""
    if data.description is None:
        return "null", ""
    output = tokenize(data.description)
    return ("present" if output else "empty"), output


def pair(
    dest: Path, split: str, entries: Iterable[tuple[Fields, bytes]], protected: set[str]
) -> Counter[str]:
    """Keep provenance separate and give each page a turn even with no pair."""
    totals: Counter[str] = Counter()
    with ExitStack() as stack:
        short = Table(stack, dest / split)
        long = Table(stack, dest / f"{split}.first")
        metadata = stack.enter_context(
            (dest / f"{split}.meta").open("w", encoding="utf-8")
        )
        for data, paragraph in entries:
            p = data.location
            status, label = project(data, protected)
            first = paragraph
            if status == "held":
                first = b"\n"
            metadata.write(f"{p.page}\t{p.revision}\t{data.entity or '-'}\t{status}\n")
            short.add(label.encode() + b"\n")
            long.add(first)
            totals["pages"] += 1
            totals[status] += 1
            totals["no_entity"] += data.entity is None
            totals["no_prose"] += p.first == p.stop
            totals["pairs"] += bool(label) and len(first) > 1
            totals["description_tokens"] += label.count(" ") + bool(label)
            totals["first_tokens"] += first.count(b" ") + (len(first) > 1)
            if totals["pages"] % 1_000_000 == 0:
                print(split, totals["pages"], "articles", flush=True)
    return totals


def build(split: str) -> None:
    """Complete all checks before publishing the tables for a single split."""
    DEST.mkdir(exist_ok=True, parents=True)
    verify_ids(ROOT / "structured")
    protected = exclusions(split)
    print(split, len(protected), "protected entities", flush=True)
    text = fetch.DEST / f"{split}.txt"
    with (
        TemporaryDirectory(dir=DEST) as folder,
        text.open("rb", buffering=2**20) as file,
    ):
        stage = Path(folder)
        totals = pair(
            stage, split, first_prose(file, rows(split), digest(text)), protected
        )
        totals["protected_entities"] = len(protected)
        (stage / f"{split}.json").write_text(
            json.dumps(totals, sort_keys=True) + "\n", encoding="utf-8"
        )
        for output in sorted(stage.iterdir()):
            output.replace(DEST / output.name)
        print(split, dict(totals), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    build(parser.parse_args().split)
