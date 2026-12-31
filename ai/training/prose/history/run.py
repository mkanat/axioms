"""Compare earlier and current paragraphs at every visible position."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path

from ai.training.prose.prepare import DATA
from ai.training.prose.run import home

HERE = Path(__file__).parent
STAGES = (
    "local",
    "write",
    "revisit",
    "slots",
    "restrict",
    "extract",
    "tie",
    "elect",
    "roles",
    "clues",
    "score",
    "focus",
    "replay",
    "probe",
    "repeat",
    "ballots",
    "placed",
    "layers",
    "signals",
)


def workspace(*, pilot: bool) -> Path:
    """Keep the pilot replies separate from replies using the full training text."""
    out = DATA / "history"
    return out / "pilot" if pilot else out


def build(stage: str, folder: Path) -> Path:
    """Compile a single pass into the private work area."""
    binary = folder / stage
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Werror",
            HERE / f"{stage}.cpp",
            "-o",
            binary,
        ],
        check=True,
    )
    return binary


def run(binary: Path, root: Path, split: str, work: Path) -> None:
    """Publish ledgers only after a successful run."""
    work.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=work) as folder:
        out = Path(folder)
        subprocess.run([binary, root, split, work, out], check=True)
        for item in sorted(out.glob(f"{split}.*")):
            item.replace(work / item.name)


def main(stage: str, split: str, *, pilot: bool) -> None:
    """Use the shared text index and keep intermediate files in ignored scratch."""
    if pilot and split != "dev":
        raise ValueError("Pilot input is available only for development")
    work = workspace(pilot=pilot)
    work.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=work) as folder:
        for name in STAGES if stage == "all" else (stage,):
            run(build(name, Path(folder)), home(pilot=pilot), split, work)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=[*STAGES, "all"])
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    main(args.stage, args.split, pilot=args.pilot)
