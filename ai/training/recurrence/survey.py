"""Count repeated Collections in the unlabelled text of the training introductions."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path

from ai.training.completion.index import ROOT

HERE = Path(__file__).parent
DIRECTORY = ROOT / "recurrence"


def compile_program(name: str, root: Path = DIRECTORY) -> Path:
    """Compile a scan using only the standard C++20 library."""
    output = root / name
    output.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        binary = Path(tmp) / "program"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-O3",
                HERE / (name + ".cpp"),
                "-o",
                binary,
            ],
            check=True,
        )
        binary.replace(output)
    return output


def prepare(index: Path, out: Path) -> None:
    """Mark alphabetic spellings in the shared token numbering."""
    out.mkdir(exist_ok=True, parents=True)
    with (index / "words").open(encoding="utf-8") as f:
        (out / "characters").write_bytes(bytes(w.rstrip("\n").isalpha() for w in f))


def run(name: str) -> None:
    """Keep raw counts for every combination of start, extent and exposure."""
    index = ROOT / name / "index"
    out = DIRECTORY / name
    prepare(index, out)
    exe = compile_program("survey")
    with (out / "survey.txt").open("w", encoding="utf-8") as f:
        subprocess.run([exe, index, out], stdout=f, check=True)
    print((out / "survey.txt").read_text(encoding="utf-8"), end="")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "name",
        choices=["encyclopedia", "pg19", "wiki", "brown", "tatoeba", "speech"],
        default="encyclopedia",
        nargs="?",
    )
    run(parser.parse_args().name)
