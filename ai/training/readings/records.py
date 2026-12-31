"""Collect all earlier occurrences of the central spelling. Editors' labels stay separate."""

from __future__ import annotations

import argparse
import subprocess
from array import array
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.lookup import Articles
from ai.training.readings.corpus import OUT, RADIUS

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.corpus.articles.index import Shard


def encode(root: Path, prefix: str) -> None:
    """Give unseen Masses unique numbers just above the known vocabulary."""
    path = root / f"{prefix}.text"
    lines = [
        line.split()
        for line in path.read_text(encoding="utf-8").casefold().splitlines()
    ]
    if len(lines) % 4 or any(len(x) != 2 * RADIUS + 1 for x in lines):
        raise ValueError("Expected four equal-width uses per question")
    wanted = {word for line in lines for word in line}
    counts = memoryview((root / "counts").read_bytes()).cast("I")
    with (root / "words").open(encoding="utf-8") as f:
        ids = {w: i for i, s in enumerate(f) if (w := s.removesuffix("\n")) in wanted}
    ids.update(
        {w: i for i, w in enumerate(sorted(wanted - ids.keys()), start=len(counts))}
    )
    with (root / f"{prefix}.views").open("w", encoding="ascii") as out:
        print(len(lines) // 4, file=out)
        for line in lines:
            for w in line:
                k = ids[w]
                print(
                    k, counts[k] if k < len(counts) else 0, int(w.isalpha()), file=out
                )


def compile_program(name: str, out: Path = OUT) -> Path:
    """Build a position scan or a count comparison with C++20."""
    exe = out / name
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-march=native",
            "-O3",
            Path(__file__).with_name(name + ".cpp"),
            "-o",
            exe,
        ],
        check=True,
    )
    return exe


def pages(parts: Sequence[Shard]) -> None:
    """Write training page boundaries solely for a one-occurrence-per-page check."""
    source = Articles("train")
    for part in parts:
        starts = memoryview((part.directory / "starts").read_bytes()).cast("I")
        lo = source.by_row(part.first).number
        stop = lo + part.pages
        ends = array(
            "I", (starts[source.rows[i] - part.first] for i in range(lo + 1, stop + 1))
        )
        if ends[-1] != starts[-1]:
            raise ValueError("Misaligned article boundary")
        with (OUT / f"{part.name}.pages").open("wb") as f:
            ends.tofile(f)


def collect(prefix: str) -> None:
    """Save compact aligned windows, including all nonmatches."""
    parts = shards()
    pages(parts)
    encode(OUT, prefix)
    exe = compile_program("records")
    for part in parts:
        subprocess.run([exe, OUT, prefix, part.name, part.directory], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    collect(f"{args.split}.{args.seed}")
