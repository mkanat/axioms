"""Discover repeated interval occupants from independently ordered observations."""

from __future__ import annotations

import argparse
import subprocess
from typing import TYPE_CHECKING

from ai.training.corpus.editions.lookup import DEST
from ai.training.editions.discover.bridges import controls
from ai.training.editions.discover.common import (
    OUT,
    PRIMARY,
    compile_study,
    independent,
    pair,
)
from ai.training.editions.discover.multiple import write
from ai.training.editions.discover.occurrences import compare

if TYPE_CHECKING:
    from pathlib import Path


def run(program: Path, key: str, out: Path = OUT) -> None:
    """Record proposed training alignments and their origins. Never read addresses."""
    src = out / key / "train"
    src.mkdir(parents=True, exist_ok=True)
    paths = []
    for name in pair(key):
        path = src / (name + ".txt")
        independent(DEST / f"train.{name}.txt", path)
        paths.append(path)
    summary = src / "counts.txt"
    with summary.open("w", encoding="utf-8") as f:
        subprocess.run([program, *paths, src], stdout=f, check=True)
    write(src)
    controls(src, pair(key)[1])
    if key == PRIMARY:
        compare(src, key)
    print(key, summary.read_text(encoding="utf-8"), end="", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pair", nargs="*", default=[PRIMARY])
    command = compile_study("discover")
    for k in parser.parse_args().pair:
        run(command, k)
