"""Check every first-prefix forecast with the independent 512-document engine."""

from __future__ import annotations

import subprocess
from array import array

from ai.training.allpairs.condition.run import compile_engine, read

from .prepare import TMP


def check() -> None:
    """Convert the 304-article prefix back to plain integers and compare."""
    exe = TMP / "original"
    compile_engine(exe)
    path = TMP / "first.txt"
    remaining = int(read(TMP / "sizes")[0].split()[1])
    with (TMP / "train.bin").open("rb") as data, path.open("w") as out:
        while remaining:
            header = array("i")
            header.fromfile(data, 2)
            doc, n = header
            row = array("i")
            row.fromfile(data, n)
            print(doc, *row, file=out)
            remaining -= n
    with (TMP / "prompts").open("rb") as prompts:
        result = subprocess.run(
            [exe, path], stdin=prompts, capture_output=True, check=True
        )
    if result.stdout != (TMP / "1M").read_bytes():
        raise ValueError("Original engine disagrees")


if __name__ == "__main__":
    check()
