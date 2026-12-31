"""Produce exactly the same position index using bounded-size working files."""

from __future__ import annotations

import argparse
import subprocess
from array import array
from bisect import bisect_left
from itertools import accumulate
from pathlib import Path

from ai.training.completion.index import END, ROOT, Index


def prepare(source: Path, destination: Path, limit: int | None = None) -> None:
    """Store integer Masses and offsets incrementally, preserving first-seen IDs."""
    destination.mkdir(parents=True, exist_ok=True)
    vocabulary = {"": END}
    counts: list[int] = [0]
    starts: array[int] = array("I")
    chunk: array[int] = array("I", [END, END])
    total = 0
    with (
        source.open(encoding="utf-8") as rows,
        (destination / "text").open("wb") as stream,
    ):
        for row in rows:
            starts.append(total + len(chunk))
            for word in row.casefold().split():
                code = vocabulary.setdefault(word, len(vocabulary))
                if code == len(counts):
                    counts.append(0)
                chunk.append(code)
                counts[code] += 1
            chunk.append(END)
            if limit and total + len(chunk) - 2 - len(starts) >= limit:
                break
            if len(chunk) >= 16_000_000:
                total += len(chunk)
                chunk.tofile(stream)
                chunk = array("I")
                print(total, "positions", flush=True)
        starts.append(total + len(chunk))
        chunk.tofile(stream)
    with (destination / "starts").open("wb") as stream:
        starts.tofile(stream)
    with (destination / "counts").open("wb") as stream:
        array("I", accumulate(counts, initial=0)).tofile(stream)
    (destination / "words").write_text("\n".join(vocabulary) + "\n", encoding="utf-8")


def audit(index: Index) -> None:
    """Check a spread of signed columns and row boundaries after a large build."""
    size = len(index.positions)
    for i in range(0, size, max(size // 10_000, 1)):
        p = index.positions[i]
        word = index.text[p]
        row = index.row(p)
        start, stop = index.starts[row : row + 2]
        if not (
            index.counts[word] <= i < index.counts[word + 1]
            and start <= p < stop - 1
            and index.text[stop - 1] == END
        ):
            raise ValueError("Invalid origin")
        projection = index.text[max(start, p - 2) : p + 1]
        witnesses = index.witnesses(projection, len(projection))
        if len(projection) == 3 and witnesses[bisect_left(witnesses, p)] != p:
            raise ValueError("Incorrect position order")
    print(
        len(index.starts) - 1, "rows,", size, "tokens,", len(index.words) - 1, "Masses"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "corpus",
        choices=["pg19", "wiki", "books", "brown", "encyclopedia", "structured"],
    )
    parser.add_argument("--sort-only", action="store_true")
    parser.add_argument("--millions", type=int, choices=[1, 10, 100, 1000])
    args = parser.parse_args()
    directory = ROOT / args.corpus
    target = directory / "index"
    if args.millions:
        if args.corpus != "pg19":
            parser.error("Scale checkpoints use PG-19")
        directory = ROOT / f"pg{args.millions}m"
        target = directory / "index"
    if not args.sort_only:
        prepare(
            ROOT / args.corpus / "train.txt",
            target,
            args.millions * 1_000_000 if args.millions else None,
        )
    executable = directory / "order"
    subprocess.run(
        [
            "g++",
            "-O3",
            "-std=c++20",
            Path(__file__).with_name("order.cpp"),
            "-o",
            executable,
        ],
        check=True,
    )
    subprocess.run([executable, target], check=True)
    audit(Index(target))
