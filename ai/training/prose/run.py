"""Compile position comparisons in a private directory next to their output."""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from ai.training.completion.index import ROOT
from ai.training.prose.prepare import DATA, HERE


def home(*, pilot: bool) -> Path:
    """Get the base of the small or full experiment."""
    return DATA / "pilot" if pilot else ROOT


def compile_program(name: str, base: Path = ROOT) -> Path:
    """Build a standalone command atomically so two runs cannot interrupt each other."""
    out = base / "prose" / name
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        binary = Path(temp) / "writer"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-pthread",
                HERE / (name + ".cpp"),
                "-o",
                binary,
            ],
            check=True,
        )
        binary.replace(out)
    return out
