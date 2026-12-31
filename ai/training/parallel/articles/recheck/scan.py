"""Verify the literal placement counts by a separate, sequential corpus read."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.prepare import DEST
from ai.training.parallel.articles.origins import OUT

if TYPE_CHECKING:
    from collections.abc import Sequence

WORK = OUT / "recheck"


def search(keys: Path, output: Path, pages: Path, indices: Sequence[Path]) -> None:
    """Match every token in the required order, retaining two distinct page IDs."""
    WORK.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK) as stage:
        binary = Path(stage) / "forward"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                Path(__file__).with_name("forward.cpp"),
                "-o",
                binary,
            ],
            check=True,
        )
        subprocess.run([binary, keys, output, pages, *indices], check=True)


def all_pages(keys: Path, output: Path) -> None:
    """Use all four original training shards in their fixed order."""
    search(
        keys,
        output,
        DEST / "locations" / "train" / "rows",
        [p.directory for p in shards()],
    )


def verify(split: str) -> None:
    """Require the same two article, paragraph and position records on every row."""
    source = OUT / f"{split}.admit"
    result = WORK / f"{split}.check"
    all_pages(source / "keys", result)
    if result.read_bytes() != (source / "places").read_bytes():
        raise ValueError("Forward and reverse placement records differ")
    print(split, "all literal placements verified")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    verify(cli.parse_args().split)
