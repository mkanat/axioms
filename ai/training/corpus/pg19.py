"""Prepare plain-text paragraph rows and book IDs from all 25 PG-19 shards."""

from __future__ import annotations

import argparse
import hashlib
import re
import shutil
from concurrent.futures import ProcessPoolExecutor
from importlib import import_module
from pathlib import Path

from ai.training.corpus.prepare import ROOT, fetch, number

BASE = "https://huggingface.co/datasets/emozilla/pg19/resolve/main/data"
DEST = ROOT / "pg19"
MANIFEST = Path(__file__).with_suffix(".sha256")
TOKEN = re.compile(r"[^\W_]+(?:['-][^\W_]+)*|--|[^\w\s]")
type Book = tuple[str, str, str, int, int]


def unpack(item: tuple[str, str]) -> list[Book]:
    """Tokenize books independently, so processing order never affects the split."""
    digest, name = item
    path = fetch(BASE, f"pg19/{name}", digest)
    part = {"validation": "dev", "train": "train", "test": "test"}[name.split("-")[0]]
    db = import_module("duckdb")
    cursor = db.connect(config={"threads": 1}).execute(
        "select url, text from read_parquet(?)", [str(path)]
    )
    books: list[Book] = []
    while block := cursor.fetchmany(20):
        for url, text in block:
            if not isinstance(text, str) or not isinstance(url, str):
                raise TypeError("Expected book text and URL")
            doc = "pg" + str(int(url.rsplit("/", 1)[1]))
            lines: list[str] = []
            n = 0
            for paragraph in re.split(
                r"\n\s*\n", text.translate(str.maketrans("\u2018\u2019", "''"))
            ):
                words: list[str] = TOKEN.findall(paragraph)
                if words:
                    lines.append(" ".join(words) + "\n")
                    n += len(words)
            content = "".join(lines).encode()
            sha = hashlib.sha256(content).hexdigest()
            (DEST / "parts" / doc).write_bytes(content)
            books.append((part, doc, sha, len(lines), n))
    print(name, len(books), sum(b[-1] for b in books), flush=True)
    return books


def merge(books: list[Book]) -> None:
    """Make nested training samples possible by permuting entire books once."""
    if len({b[1] for b in books}) != len(books):
        raise ValueError("Repeated book ID")
    known: set[str] = set()
    ledger = ["split\tid\trows\ttokens\tsha256\n"]
    for split in ("test", "dev", "train"):
        total = rows = count = 0
        with (
            (DEST / f"{split}.txt").open("wb") as text,
            (DEST / f"{split}.ids").open("wb") as ids,
        ):
            for part, doc, sha, length, n in sorted(books, key=lambda b: number(b[1])):
                if part != split or not length or sha in known:
                    continue
                known.add(sha)
                with (DEST / "parts" / doc).open("rb") as source:
                    shutil.copyfileobj(source, text)
                ids.write((doc + "\n").encode() * length)
                ledger.append(f"{part}\t{doc}\t{length}\t{n}\t{sha}\n")
                count += 1
                rows += length
                total += n
        print(split, count, rows, total, flush=True)
    (DEST / "books.tsv").write_text("".join(ledger), encoding="utf-8")
    (DEST / "ready").write_text("PG-19\n", encoding="utf-8")


def main() -> None:
    """Download on first use. Check all shard hashes before reading."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    (DEST / "parts").mkdir(parents=True, exist_ok=True)
    items: list[tuple[str, str]] = []
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        digest, name = line.split()
        items.append((digest, name))
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        merge([b for group in pool.map(unpack, items) for b in group])


if __name__ == "__main__":
    main()
