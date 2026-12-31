"""Prepare signed positions, collect earlier openings and transfer followers."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path

from ai.training.completion.index import ROOT

HERE = Path(__file__).parent
STEPS = ("observe", "collect", "write")


def compile_stage(stage: str, folder: Path) -> Path:
    """Compile one stage against the shared table definitions."""
    if stage not in STEPS:
        raise ValueError(stage)
    exe = folder / stage
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-O3",
            HERE / f"{stage}.cpp",
            "-o",
            exe,
        ],
        check=True,
    )
    return exe


def run(base: Path, stage: str, split: str | None = None, cap: int = 32) -> None:
    """Run one stage after its source files are complete."""
    if (stage == "observe") != (split is None):
        raise ValueError("Use a partition for collect or write only")
    if cap != 32 and (stage != "write" or not 2 <= cap <= 32):
        raise ValueError("Use a smaller cap with write only")
    work = base / "prose" / "partners"
    work.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=work) as folder:
        exe = compile_stage(stage, Path(folder))
        args = [split] if split else []
        if stage == "write":
            args.append(str(cap))
        subprocess.run([exe, base, *args], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=STEPS)
    parser.add_argument("split", nargs="?", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--cap", type=int, default=32)
    args = parser.parse_args()
    if args.pilot and args.split == "test":
        parser.error("The pilot has no test split")
    run(
        ROOT / "prose" / "pilot" if args.pilot else ROOT,
        args.stage,
        args.split,
        args.cap,
    )
