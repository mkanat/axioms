"""Preserve every aggregate row and the checksums of the sealed predictions."""

from __future__ import annotations

import argparse
import lzma
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.simple.align.open.cache import STUDY
from ai.training.simple.align.open.check import check
from ai.training.simple.align.open.search import TRIALS

RESULTS = Path(__file__).parent / "results"


def publish(part: str) -> None:
    """Copy verified aggregate reports without page metadata or individual text."""
    check(part)
    source = STUDY / part
    RESULTS.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=STUDY) as d:
        stage = Path(d)
        for stem in ("report", "transitions"):
            rows = (source / f"{stem}.tsv").read_bytes()
            target = stage / f"{part}.{stem}.tsv.xz"
            target.write_bytes(lzma.compress(rows, preset=3))
            if lzma.decompress(target.read_bytes()) != rows:
                raise ValueError("Aggregate report changed during compression")
        with (
            (source / "out" / "sealed.sha256").open(encoding="ascii") as hashes,
            (stage / f"{part}.answers.sha256").open("w", encoding="ascii") as out,
        ):
            for record in hashes:
                digest, name = record.rstrip("\n").split("  ", 1)
                print(digest, source / "out" / name, sep="  ", file=out)
        for path in stage.iterdir():
            path.replace(RESULTS / path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=TRIALS)
    args = parser.parse_args()
    publish(args.part)
