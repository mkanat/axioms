"""Compare sealed outputs after the writer has exited, checking all composite files."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.simple.write.prepare import GROUPS, PARTS, WORK
from ai.training.simple.write.run import HERE, digest, label, path


def validate(prefix: Path) -> None:
    """Recheck every source used by this job before reading outcomes."""
    with path(prefix, "sha256").open(encoding="utf-8") as stream:
        for line in stream:
            sha, filename = line.rstrip("\n").split("  ", 1)
            if digest(Path(filename)) != sha:
                raise ValueError(f"Changed file {filename}")


def score(part: str, group: str, *, pilot: bool) -> None:
    """Only score previously issued decisions."""
    folder = WORK / "pilot" if pilot else WORK
    prefix = folder / label(part, group)
    grade(prefix, WORK / f"{group}.pairs", WORK / f"{part}.questions")


def grade(prefix: Path, training: Path, questions: Path) -> None:
    """Compare each request with its own continuation after checking the seal."""
    folder = prefix.parent
    validate(prefix)
    with path(prefix, "words").open(encoding="utf-8") as f:
        path(prefix, "alpha").write_bytes(bytes(w.strip().isalpha() for w in f))
    with TemporaryDirectory(dir=folder) as name:
        binary = Path(name) / "score"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                HERE / "score.cpp",
                "-o",
                binary,
            ],
            check=True,
        )
        subprocess.run(
            [binary, prefix, training, questions],
            check=True,
        )
    print(path(prefix, "effects.tsv"), path(prefix, "exposure.tsv"))


def main() -> None:
    """Compare one cohort with all controls."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=PARTS)
    parser.add_argument("--group", choices=GROUPS, default="ordinary")
    parser.add_argument("--pilot", action="store_true")
    a = parser.parse_args()
    score(a.part, a.group, pilot=a.pilot)


if __name__ == "__main__":
    main()
