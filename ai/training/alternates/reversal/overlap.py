"""Record prior paragraphs containing the learned opening mark for exclusion."""

from __future__ import annotations

import argparse
import hashlib
from typing import TYPE_CHECKING

from ai.training.alternates.common import ARTICLES, LINKS
from ai.training.alternates.reversal.prepare import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path


def key(row: bytes) -> bytes:
    """Use a folded whole-paragraph digest only for the duplicate screen."""
    return hashlib.sha256(row.decode().casefold().encode()).digest()[:16]


def record(files: Iterable[Path], destination: Path) -> None:
    """Include the 2023 training text and both previously evaluated partitions."""
    with destination.open("wb") as out:
        for source in files:
            count = 0
            with source.open("rb") as text:
                for row in text:
                    if b" (" in row:
                        out.write(key(row))
                        count += 1
            print(source, count, "screening digests", flush=True)


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    ROOT.mkdir(parents=True, exist_ok=True)
    record(
        (ARTICLES / "train.txt", LINKS / "dev.txt", LINKS / "test.txt"), ROOT / "prior"
    )
