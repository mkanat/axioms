"""Project modification dates from the pinned Parquet files for checks after scoring."""

from __future__ import annotations

import argparse
from contextlib import ExitStack
from heapq import merge
from importlib import import_module
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.links.fetch import DEST as PROSE
from ai.training.corpus.links.fetch import RAW, shards
from ai.training.corpus.revisions.prepare import DEST, SPLITS

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Mapping, Sequence
    from typing import TextIO


class Address(NamedTuple):
    """Recover exact (file, row) followed by article and revision."""

    shard: int
    row: int
    page: int
    revision: int


def wanted(split: str) -> Iterator[tuple[Address, str]]:
    """Yield the original source address of each retained page in file order."""
    with (PROSE / f"{split}.pages").open(encoding="utf-8") as pages:
        for line in pages:
            page, revision, shard, row, _ = line.split("\t", 4)
            yield Address(int(shard), int(row), int(page), int(revision)), split


def dates() -> Iterator[tuple[Address, str]]:
    """Open metadata only and follow the same physical order as the prose release."""
    with import_module("duckdb").connect(config={"threads": 1}) as db:
        for i, file in enumerate(shards()):
            path = RAW / file.name
            if path.stat().st_size != file.size:
                raise ValueError(f"Unexpected size at {path}")
            db.execute(
                """
                SELECT file_row_number, identifier, version.identifier,
                       CAST(CAST(date_modified AS DATE) AS VARCHAR)
                FROM read_parquet(?, file_row_number=true)
                """,
                [str(path)],
            )
            expected = 0
            while block := db.fetchmany(32768):
                for n, page, revision, date in block:
                    if n != expected:
                        raise ValueError(f"Out of order at {i} row {n}")
                    expected += 1
                    yield Address(i, n, page, revision), date


def join(
    source: Iterable[tuple[Address, str]],
    targets: Iterable[tuple[Address, str]],
    writers: Mapping[str, TextIO],
) -> None:
    """Join on source location and independently check both page and revision."""
    requests = iter(targets)
    next_item = next(requests, None)
    for address, day in source:
        if not next_item:
            return
        ref, key = next_item
        if address[:2] < ref[:2]:
            continue
        if address != ref or not day:
            raise ValueError(f"Missing integrity match for {ref!r}")
        print(address.page, address.revision, day, sep="\t", file=writers[key])
        next_item = next(requests, None)
    if next_item:
        raise ValueError("Missing source record")


def main(args: Sequence[str] | None = None) -> None:
    """Only release metadata for the requested partitions."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", nargs="+", choices=SPLITS)
    splits: list[str] = parser.parse_args(args).split
    DEST.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=DEST) as temp:
        paths = {s: Path(temp) / f"{s}.dates.tsv" for s in splits}
        with ExitStack() as scope:
            outputs = {
                s: scope.enter_context(path.open("w", encoding="ascii"))
                for s, path in paths.items()
            }
            join(dates(), merge(*(wanted(s) for s in paths)), outputs)
        for path in paths.values():
            path.replace(DEST / path.name)


if __name__ == "__main__":
    main()
