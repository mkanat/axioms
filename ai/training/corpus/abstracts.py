"""Prepare one Wikipedia abstract for each page ID with the latest revision."""

from __future__ import annotations

import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from importlib import import_module
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import prepare, tokenize
from ai.training.corpus.prepare import ROOT
from ai.training.corpus.structured import DEST as RAW
from ai.training.corpus.structured import SHARDS

if TYPE_CHECKING:
    from pathlib import Path

DEST = ROOT / "structured"


def duplicates(paths: list[Path]) -> dict[str, set[int]]:
    """Identify superseded occurrences, breaking revision ties in source order."""
    skip: dict[str, set[int]] = defaultdict(set)
    db = import_module("duckdb")
    with db.connect(config={"threads": 4}) as cursor:
        cursor.execute(
            """
            select filename, file_row_number
            from read_parquet(?, filename=true, file_row_number=true)
            qualify row_number() over (
              partition by id order by revision desc, filename, file_row_number
            ) > 1
            """,
            [list(map(str, paths))],
        )
        for name, n in cursor.fetchall():
            skip[name].add(n)
    return skip


def extract(task: tuple[Path, set[int]]) -> Path:
    """Use all of each abstract as the row, including any paragraph breaks."""
    path, skip = task
    target = DEST / "parts" / (path.stem + ".tsv")
    db = import_module("duckdb")
    count = empty = 0
    with (
        db.connect(config={"threads": 1}) as cursor,
        target.open("w", encoding="utf-8") as output,
    ):
        cursor.execute(
            "select file_row_number, id, title, text "
            "from read_parquet(?, file_row_number=true) order by file_row_number",
            [str(path)],
        )
        while block := cursor.fetchmany(1000):
            for n, page, title, text in block:
                if n in skip:
                    continue
                lead = tokenize(text or "")
                if not lead:
                    empty += 1
                    continue
                output.write(f"{page}\t{tokenize(title)}\t{lead}\n")
                count += 1
    print(path.name, count, "rows,", empty, "empty", flush=True)
    return target


def main() -> None:
    """Read the projections produced by ai.training.corpus.structured."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    paths = [RAW / f"train-{i:05d}-of-{SHARDS:05d}.parquet" for i in range(SHARDS)]
    (DEST / "parts").mkdir(parents=True, exist_ok=True)
    skip = duplicates(paths)
    print(sum(map(len, skip.values())), "superseded rows", flush=True)
    tasks = [(path, skip[str(path)]) for path in paths]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        prepare(list(pool.map(extract, tasks)), DEST)


if __name__ == "__main__":
    main()
