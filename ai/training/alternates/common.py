"""Build the exact position scans in a local scratch directory."""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from ai.training.completion.index import ROOT

HERE = Path(__file__).parent
DATA = ROOT / "alternates"
ARTICLES = ROOT / "articles"
LINKS = ROOT / "links"


def compile_scan(name: str, out: Path = DATA) -> Path:
    """Build a local command using only the standard C++ library."""
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out) as scratch:
        target = Path(scratch) / Path(name).name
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
                target,
            ],
            check=True,
        )
        return target.replace(out / (name.replace("/", "_") + ".bin"))
