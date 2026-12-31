"""Issue separate grouping trials before reading any scoring information."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.returns.checks.grouping import DEST, ledger
from ai.training.prose.returns.checks.preflight import BASES

HERE = Path(__file__).parent


def issue(data: str, split: str) -> None:
    """Check shared records, then publish the new ballots atomically."""
    DEST.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=DEST) as tmp:
        exe = Path(tmp) / "group"
        table = Path(tmp) / "issued"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                HERE / "group.cpp",
                "-o",
                exe,
            ],
            check=True,
        )
        subprocess.run([exe, BASES[data], split, table], check=True)
        table.replace(ledger(data, split))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", choices=BASES.keys())
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    args = parser.parse_args()
    if args.split == "test" and args.data != "full":
        parser.error("The pilot and introductions use development only")
    issue(args.data, args.split)
