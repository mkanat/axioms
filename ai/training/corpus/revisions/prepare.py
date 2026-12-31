"""Export first paragraphs and reciprocal matches from two English snapshots."""

from __future__ import annotations

import argparse
import hashlib
import subprocess
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence

HERE = Path(__file__).parent
ROOT = Path("tmp/symbols")
DEST = ROOT / "revisions"
SPLITS = ("dev", "train", "test")
EXPORTS = ("leads", "pairs", "evidence", "missing", "counts")
BLOCK = 128 << 20


def digest(path: Path) -> str:
    """Hash the exact bytes, including final line breaks."""
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def build(command: Path) -> None:
    """Build the exact byte comparisons with C++20."""
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Werror",
            HERE / "prepare.cpp",
            "-o",
            command,
        ],
        check=True,
    )


def run(
    command: Path,
    split: str,
    root: Path,
    *,
    block: int = BLOCK,
    early: bool = False,
) -> None:
    """Keep temporary article blocks and incomplete writes private to each run."""
    out = root / "revisions"
    out.mkdir(parents=True, exist_ok=True)
    if block < 1 or split not in SPLITS:
        raise ValueError("Invalid split or block size")
    leads = f"{split}.leads.tsv"
    with tempfile.TemporaryDirectory(dir=out) as temp:
        work = Path(temp)
        args = [command, root / "articles", root / "links", work, split, str(block)]
        if early:
            args.extend([root / "encyclopedia", out / leads])
        subprocess.run(args, check=True)
        if early and digest(work / leads) != digest(out / leads):
            raise ValueError("Early export disagrees with full articles")
        for name in EXPORTS:
            path = f"{split}.{name}.tsv"
            (work / path).replace(out / path)
    print((out / f"{split}.counts.tsv").read_text(encoding="ascii"), end="")


def main(args: Sequence[str] | None = None) -> None:
    """Accept one partition and optionally release the first paragraphs early."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    parser.add_argument("--early", action="store_true")
    options = parser.parse_args(args)
    DEST.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=DEST) as temp:
        command = Path(temp) / "prepare"
        build(command)
        run(command, options.split, ROOT, early=options.early)


if __name__ == "__main__":
    main()
