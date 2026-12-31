"""Keep every interior comparison separate from the subsequent label check."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path

from ai.training.prose.opening.interior.run import WORK, directories
from ai.training.prose.opening.run import compile_cpp

HERE = Path(__file__).parent
FOLDER = WORK / "meaning"


def compute(split: str, stage: str) -> None:
    """Run just one stage and publish after all counts are closed."""
    root, opening, prior = directories("full")
    FOLDER.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=FOLDER) as temp:
        scratch = Path(temp)
        exe = compile_cpp(HERE / f"{stage}.cpp", scratch)
        source = prior if stage == "align" else FOLDER / f"{split}.align"
        out = scratch / f"{split}.{stage}"
        subprocess.run([exe, root, split, opening, source, out], check=True)
        out.replace(FOLDER / out.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("stage", choices=("align", "labels"))
    choice = parser.parse_args()
    compute(choice.split, choice.stage)
