"""Repeat the frozen label attachment using an independent TSV parser."""

from __future__ import annotations

import argparse
import filecmp
import subprocess
import tempfile
from pathlib import Path

from ai.training.prose.opening.interior.meaning.run import FOLDER, HERE
from ai.training.prose.opening.interior.run import directories
from ai.training.prose.opening.run import compile_cpp


def independent(temp: Path) -> Path:
    """Replace the parser only, preserving the comparison code and inputs."""
    source = (HERE / "labels.cpp").read_text(encoding="ascii")
    for old, new in (
        ("../../../returns/shorter/labels.hpp", "independent.hpp"),
        ("format.hpp", "format.hpp"),
    ):
        tag = f'#include "{old}"'
        if source.count(tag) != 1:
            raise ValueError("Missing scorer include")
        source = source.replace(tag, f'#include "{(HERE / new).resolve()}"')
    copy = temp / "independent.cpp"
    copy.write_text(source, encoding="utf-8")
    return compile_cpp(copy, temp)


def check(split: str) -> None:
    """Require byte agreement on every interval with a fully enclosed author label."""
    root, opening, _ = directories("full")
    expected = FOLDER / f"{split}.labels"
    source = FOLDER / f"{split}.align"
    with tempfile.TemporaryDirectory(dir=FOLDER) as temp:
        folder = Path(temp)
        dest = folder / "labels"
        command = [independent(folder), root, split, opening, source, dest]
        subprocess.run(command, check=True)
        if not filecmp.cmp(dest, expected, shallow=False):
            raise ValueError("Different references attached")
        print(split, dest.stat().st_size, "label bytes identical")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    check(parser.parse_args().split)
