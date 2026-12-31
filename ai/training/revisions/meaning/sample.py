"""Prepare an independent usage comparison from unchanged rows on separate pages."""

from __future__ import annotations

import argparse
import subprocess
from typing import TYPE_CHECKING

from ai.training.revisions.meaning.positions import DATA, PAIRS, ROW, build

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


def pages(folder: Path) -> set[int]:
    """Exclude every page that contributes an alignment."""
    with (folder / "edits").open("rb") as f:
        result: set[int] = set()
        while part := f.read(ROW.size * 131072):
            result.update(row[0] for row in ROW.iter_unpack(part))
        return result


def independent(data: Path, exclude: set[int]) -> Iterator[bytes]:
    """Emit the entire folded row, once, on pages that never supplied changes."""
    with data.open("rb") as f:
        for line in f:
            info, a, b = line.removesuffix(b"\n").rsplit(b"\t", 2)
            if a != b:
                continue
            page = info.partition(b"\t")[0]
            if int(page) not in exclude:
                yield page + b"\t" + a.decode().casefold().encode() + b"\n"


def gather(source: Path, folder: Path) -> None:
    """Count distinct unaffected pages and retain up to 64 rows per term."""
    binary = build("sample", folder)
    skip = pages(folder)
    path = folder / "usage"
    n = 0
    with (
        path.open("wb") as out,
        subprocess.Popen([binary, folder], stdin=subprocess.PIPE, stdout=out) as proc,
    ):
        if proc.stdin is None:
            raise RuntimeError("Missing input")
        for data in independent(source, skip):
            proc.stdin.write(data)
            n += 1
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("Sample writer failed")
        out.write(f"excluded_pages rows\n{len(skip)} {n}\n".encode())
    print(path.read_text(encoding="ascii"), end="")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("train", "dev"))
    split = parser.parse_args().split
    gather(PAIRS / f"{split}.pairs.tsv", DATA / split)
