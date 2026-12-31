"""Score an already hashed set of unpaired prefix decisions against its withheld suffixes."""

from __future__ import annotations

import argparse
import csv
import hashlib
import subprocess
from pathlib import Path

from ai.training.simple.mobility.transfer.run import (
    EDITIONS,
    HOME,
    OUT,
    PARTS,
    compile_tool,
    digest,
)


def verified(manifest: Path) -> None:
    """Check every file before replaying its positions."""
    with manifest.open(encoding="utf-8") as rows:
        for line in rows:
            expected, filename = line.rstrip("\n").split("  ", 1)
            with Path(filename).open("rb") as data:
                actual = hashlib.file_digest(data, "sha256").hexdigest()
            if actual != expected:
                raise ValueError(f"Changed decisions or data at {filename}")


def score(program: Path, dest: Path, folder: Path, side: str, clean: Path) -> None:
    """Replay all receipts against their target words in order."""
    verified(folder / "issued.sha256")
    subprocess.run([program, dest, folder, side, clean], check=True)
    digest(
        [folder / f for f in ("writer.tsv", "pages.tsv", "actions.tsv")],
        folder / "scored.sha256",
    )


def display(folder: Path, subset: str) -> None:
    """Summarize changes at the next position and across six held-out words."""
    with (folder / "writer.tsv").open(encoding="utf-8") as data:
        print(folder, subset)
        print(
            "writer          relative           next        n   changes   gains losses    exact     six"
        )
        for row in csv.DictReader(data, delimiter="\t"):
            if row["subset"] == subset:
                print(
                    f"{row['method']:<16}{row['base']:<15}",
                    *(
                        f"{row[field]:>8}"
                        for field in (
                            "next",
                            "n",
                            "changed",
                            "gain",
                            "loss",
                            "exact",
                            "six",
                        )
                    ),
                )


def main() -> None:
    """Run only on previously saved decisions."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=PARTS)
    parser.add_argument("--side", choices=EDITIONS)
    parser.add_argument("--different", action="store_true")
    parser.add_argument("--subset", default="all")
    parser.add_argument("--show", action="store_true")
    args = parser.parse_args()
    dest = OUT / "different" if args.different else OUT
    source = HOME / "different" if args.different else HOME
    if not args.show:
        verified(OUT / "train.sha256")
        program = compile_tool(OUT, "score")
    else:
        program = None
    for side in (args.side,) if args.side else EDITIONS:
        folder = dest / f"{args.part}.{side}"
        if program:
            score(program, OUT, folder, side, source / f"{args.part}.clean")
        display(folder, args.subset)


if __name__ == "__main__":
    main()
