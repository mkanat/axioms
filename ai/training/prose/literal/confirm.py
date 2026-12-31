"""Check all claims and preserve additional literal decisions without scoring."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path

from ai.training.completion.index import ROOT
from ai.training.prose.literal.prior import EARLIER
from ai.training.prose.literal.write import HERE


def tool(folder: Path, name: str) -> Path:
    """Build one local program."""
    exe = folder / name
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-pthread",
            "-O3",
            HERE / (name + ".cpp"),
            "-o",
            exe,
        ],
        check=True,
    )
    return exe


def options(description: str | None) -> argparse.ArgumentParser:
    """Name the corpus and partition explicitly."""
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("split", choices=["dev", "test"])
    which = parser.add_mutually_exclusive_group()
    which.add_argument(
        "--pilot", action="store_const", dest="base", const=ROOT / "prose" / "pilot"
    )
    which.add_argument("--earlier", action="store_const", dest="base", const=EARLIER)
    parser.set_defaults(base=ROOT)
    return parser


def run(base: Path, split: str, workers: int) -> None:
    """Require both ledgers and witness streams, then publish new decisions."""
    output = base / "prose" / "literal"
    with tempfile.TemporaryDirectory(dir=output) as temp:
        folder = Path(temp)
        table = folder / "extra"
        subprocess.run(
            [tool(folder, "confirm"), base, split, table, str(workers)], check=True
        )
        table.replace(output / f"{split}.extra")


if __name__ == "__main__":
    argparser = options(__doc__)
    argparser.add_argument("--workers", type=int, choices=range(1, 5), default=4)
    args = argparser.parse_args()
    run(args.base, args.split, args.workers)
