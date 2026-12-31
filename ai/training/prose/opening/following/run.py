"""Build every generated prefix before running the original live opening rule."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.completion.index import ROOT
from ai.training.prose.opening.ledger import CODE, DATA, PILOT
from ai.training.prose.opening.run import compile_cpp

HERE = CODE / "following"
VIEWS = ("edge", "beyond")


def write(
    source: Path, folder: Path, split: str, out: Path, programs: tuple[Path, Path]
) -> None:
    """Run the second pass on generated prompts and training files only."""
    replies, live = programs
    with (out / "generation").open("w", encoding="ascii") as report:
        subprocess.run([replies, source, split, folder, out], check=True, stdout=report)
    for view in VIEWS:
        with (
            (out / f"{view}.requests").open("rb") as prompts,
            (out / f"{view}.live").open("wb") as results,
        ):
            subprocess.run(
                [live, source, folder], check=True, stdin=prompts, stdout=results
            )


def generate(source: Path, folder: Path, split: str) -> None:
    """Publish the two views only after both passes completed successfully."""
    dest = folder / "following" / split
    dest.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=dest) as temp:
        out = Path(temp)
        replies = compile_cpp(HERE / "replies.cpp", out)
        live = compile_cpp(CODE / "live.cpp", out)
        write(source, folder, split, out, (replies, live))
        for path in out.iterdir():
            if path not in {replies, live}:
                path.replace(dest / path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Only development openings are in the pilot")
    generate(
        PILOT if args.pilot else ROOT,
        DATA / "pilot" if args.pilot else DATA,
        args.split,
    )
