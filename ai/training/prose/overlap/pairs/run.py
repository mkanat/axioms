"""Collect signed pair witnesses and their readings at each selected position."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.audit import Records
from ai.training.prose.overlap.pairs.prepare import (
    WRITERS,
    assign,
    authors,
    draw,
    literals,
)
from ai.training.prose.overlap.run import compile_scan


def run(root: Path, split: str, *, pilot: bool, author_only: bool) -> None:
    """Collect the pairs in the assigned and exchanged six-position answers."""
    data = Records(root, split)
    directory = root / "prose" / "overlap" / "pairs"
    directory.mkdir(parents=True, exist_ok=True)
    work = directory / split
    writers = () if author_only else WRITERS
    with TemporaryDirectory(dir=directory) as temp:
        stage = Path(temp)
        (stage / "pairs").mkdir()
        cuts = draw(data, 3 if pilot else 7)
        assign(cuts, stage)
        authors(data, stage, cuts)
        if writers:
            literals(data, stage, cuts)
        subprocess.run(
            [
                compile_scan("pairs/observe", stage),
                data.train / "text",
                stage,
                "author",
                *writers,
            ],
            check=True,
        )
        work.mkdir(exist_ok=True)
        for path in stage.iterdir():
            if path.is_file():
                path.replace(work / path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--author-only", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("The pilot includes only development pages")
    base = ROOT / "prose" / "pilot" if args.pilot else ROOT
    run(base, args.split, pilot=args.pilot, author_only=args.author_only)
