"""Reproduce the evidence and answers in a private working directory."""

from __future__ import annotations

import argparse
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.opening.combine import generate
from ai.training.prose.opening.ledger import CODE, DATA, EARLIER, PILOT
from ai.training.prose.prepare import letters

if TYPE_CHECKING:
    from collections.abc import Sequence


def compile_cpp(program: Path, work: Path) -> Path:
    """Compile one standalone C++20 program."""
    exe = work / program.stem
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-pthread",
            program,
            "-o",
            exe,
        ],
        check=True,
    )
    return exe


def alphabet(source: Path, out: Path, split: str) -> None:
    """Provide the same spellings in the earlier run and both live partitions."""
    dest = out / f"{split}.letters"
    src = source / "prose" / split / "letters"
    if src.exists():
        shutil.copyfile(src, dest)
        return
    with (source / "links" / "index" / "words").open(encoding="utf-8") as f:
        if split == "train":
            letters((w.rstrip("\n") for w in f), dest)
        else:
            with (source / "prose" / split / "new").open(encoding="utf-8") as new:
                letters((w.rstrip("\n") for stream in (f, new) for w in stream), dest)


def run(args: Sequence[str | Path], output: Path) -> None:
    """Keep machine-readable counts separate from ordinary progress messages."""
    with output.open("w", encoding="utf-8") as log:
        subprocess.run(args, stdout=log, check=True)


def stage(
    paths: tuple[Path, Path], action: str, split: str, workers: int, *, scaled: bool
) -> None:
    """Publish completed outputs only, using fresh private buffers for each pass."""
    source, out = paths
    out.mkdir(exist_ok=True, parents=True)
    prefix = split + (".scaled" if scaled else "")
    with TemporaryDirectory(dir=out) as tmp:
        work = Path(tmp)
        if action == "train":
            alphabet(source, work, "train")
            scratch = work / "bins"
            scratch.mkdir()
            exe = compile_cpp(CODE / "train.cpp", work)
            run([exe, source, work, scratch], work / "train.txt")
        elif action == "select":
            alphabet(source, out, split)
            exe = compile_cpp(CODE / "select.cpp", work)
            run(
                [exe, source, out, split, str(int(scaled)), work / f"{prefix}.choices"],
                work / f"{prefix}.select",
            )
        elif action == "write":
            exe = compile_cpp(CODE / "write.cpp", work)
            run(
                [
                    exe,
                    source,
                    out,
                    split,
                    str(int(scaled)),
                    out / f"{prefix}.choices",
                    work / f"{prefix}.votes",
                    str(workers),
                    work / f"{prefix}.ties",
                ],
                work / f"{prefix}.write",
            )
        elif action == "combine":
            generate(source, out, work, split, scaled=scaled)
        else:
            raise ValueError(action)
        for item in work.iterdir():
            if item.is_file() and not item.stat().st_mode & 0o111:
                item.replace(out / item.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "stage", choices=["train", "select", "write", "combine", "forecast"]
    )
    parser.add_argument("split", nargs="?", default="dev", choices=["dev", "test"])
    variant = parser.add_mutually_exclusive_group()
    variant.add_argument("--earlier", action="store_true")
    variant.add_argument("--pilot", action="store_true")
    parser.add_argument("--scaled", action="store_true")
    parser.add_argument("--workers", type=int, choices=range(1, 5), default=2)
    args = parser.parse_args()
    if (args.earlier or args.pilot) and args.split != "dev":
        parser.error("Only development is used in the earlier and pilot checks")
    source, dest = (
        (EARLIER, DATA / "earlier")
        if args.earlier
        else (PILOT, DATA / "pilot")
        if args.pilot
        else (ROOT, DATA)
    )
    if args.stage == "train" and (args.scaled or args.split != "dev"):
        parser.error("Training is shared. Run train once without split or --scaled")
    actions = (
        ("select", "write", "combine") if args.stage == "forecast" else (args.stage,)
    )
    for operation in actions:
        stage((source, dest), operation, args.split, args.workers, scaled=args.scaled)
