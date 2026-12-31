"""Collect leading continuations from two searches and align their future positions."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path

from ai.training.prose.opening.interior.resolve.run import DEST
from ai.training.prose.opening.interior.run import WORK, directories
from ai.training.prose.opening.run import compile_cpp

HERE = Path(__file__).parent
OUT = WORK / "mutual"


def write(split: str) -> None:
    """Publish both sets, all choices and the full override list atomically per file."""
    src, opening, original = directories("full")
    OUT.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=OUT) as temp:
        folder = Path(temp)
        collect = compile_cpp(HERE / "collect.cpp", folder)
        combine = compile_cpp(HERE / "combine.cpp", folder)
        offers, choices, override = (
            folder / f"{split}.{suffix}" for suffix in ("offers", "choices", "common")
        )
        subprocess.run([collect, src, split, opening, original, offers], check=True)
        subprocess.run(
            [combine, offers, DEST / f"{split}.both_tie", choices, override], check=True
        )
        for path in (offers, choices, override):
            path.replace(OUT / path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    write(parser.parse_args().split)
