"""Keep one introductory paragraph and a separate title for each Wikipedia page."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from contextlib import ExitStack
from importlib import import_module
from pathlib import Path

from ai.training.corpus.pg19 import TOKEN
from ai.training.corpus.prepare import ROOT, fetch, number

BASE = "https://huggingface.co/datasets/wikimedia/wikipedia/resolve/main/20231101.en"
MANIFEST = Path(__file__).with_suffix(".sha256")
DEST = ROOT / "encyclopedia"
SPLITS = ("train", "dev", "test")
EXT = ("ids", "titles", "txt")
QUOTES = str.maketrans("\u2018\u2019", "''")


def tokenize(text: str) -> str:
    """Use the same spelling convention as PG-19."""
    words: list[str] = TOKEN.findall(text.translate(QUOTES))
    return " ".join(words)


def read_shard(pair: tuple[str, str]) -> Path:
    """Read the first nonempty line only. Write source fields separately."""
    checksum, name = pair
    path = fetch(BASE, f"encyclopedia/{name}", checksum)
    db = import_module("duckdb")
    target = DEST / "parts" / (path.stem + ".tsv")
    count = empty = 0
    with (
        db.connect(config={"threads": 1}) as cursor,
        target.open("w", encoding="utf-8") as output,
    ):
        cursor.execute("select id, title, text from read_parquet(?)", [str(path)])
        while block := cursor.fetchmany(1000):
            for page, title, text in block:
                lead = tokenize(text.lstrip().partition("\n")[0])
                if not lead:
                    empty += 1
                    continue
                output.write(f"{page}\t{tokenize(title)}\t{lead}\n")
                count += 1
    print(name, count, "rows,", empty, "empty", flush=True)
    return target


def split(page: str) -> str:
    """Assign by immutable page ID, independent of title or paragraph."""
    bucket = number(page) % 100
    return {0: "dev", 1: "test"}.get(bucket, "train")


def prepare(paths: list[Path], destination: Path = DEST) -> None:
    """Keep the first copy of each case-folded opening across the snapshot."""
    totals: Counter[str] = Counter()
    seen: set[bytes] = set()
    with ExitStack() as files:
        streams = {
            (s, ext): files.enter_context(
                (destination / f"{s}.{ext}").open("w", encoding="utf-8")
            )
            for s in SPLITS
            for ext in EXT
        }
        for path in paths:
            with path.open(encoding="utf-8") as rows:
                for line in rows:
                    page, title, lead = line.rstrip("\n").split("\t")
                    digest = hashlib.sha256(lead.casefold().encode()).digest()
                    if digest in seen:
                        totals["repeated"] += 1
                        continue
                    seen.add(digest)
                    part = split(page)
                    for ext, field in zip(EXT, (page, title, lead), strict=True):
                        streams[(part, ext)].write(field + "\n")
                    totals[part] += 1
                    totals[part + "_tokens"] += lead.count(" ") + 1
    print(dict(totals), flush=True)


def main() -> None:
    """Download and verify each article shard before extracting it."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    tasks: list[tuple[str, str]] = []
    for row in MANIFEST.read_text(encoding="utf-8").splitlines():
        digest, name = row.split()
        tasks.append((digest, name))
    (DEST / "parts").mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        prepare(list(pool.map(read_shard, tasks)))


if __name__ == "__main__":
    main()
