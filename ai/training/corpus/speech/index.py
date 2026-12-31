"""Build the standard folded train-only position index for speech."""

from __future__ import annotations

import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.completion import build_large
from ai.training.completion.index import Index
from ai.training.corpus.speech.prepare import DEST


def build(destination: Path = DEST) -> None:
    """Make one index row per turn without inserting annotations or speaker IDs."""
    target = destination / "index"
    build_large.prepare(destination / "train.txt", target)
    with TemporaryDirectory(dir=destination) as tmp:
        executable = Path(tmp) / "order"
        subprocess.run(
            [
                "g++",
                "-O3",
                "-std=c++20",
                Path(build_large.__file__).with_name("order.cpp"),
                "-o",
                executable,
            ],
            check=True,
        )
        subprocess.run([executable, target], check=True)
    build_large.audit(Index(target))


if __name__ == "__main__":
    build()
