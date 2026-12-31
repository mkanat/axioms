"""Exchange the positional evidence for the last visible Mass with a matched control."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT

if TYPE_CHECKING:
    from typing import BinaryIO

    from ai.training.prose.partners.records import Panel

SOURCE = Path(__file__).with_suffix(".cpp")
TRIALS = 3
RULES = ("across", "repeated", "hide")
RECORD = Struct("<42I")


class Decision(NamedTuple):
    """Number of donors, one-based winning index and majority status."""

    size: int
    winner: int
    majority: int


class Pair(NamedTuple):
    """Equal evidence sizes, alternative origin, two sets of choices."""

    other: int
    fresh: Decision
    actual: tuple[Decision, ...]
    alternative: tuple[Decision, ...]


def read(stream: BinaryIO, p: Panel, draw: int) -> Pair:
    """Collect an independently drawn control in the same opening order."""
    number, index, other, *data = RECORD.unpack(stream.read(RECORD.size))
    if number != p.number or index != draw:
        raise ValueError("Unexpected matched sample index")
    votes = tuple(Decision._make(data[k : k + 3]) for k in range(0, len(data), 3))
    return Pair(other, votes[0], votes[1:7], votes[7:])


def run(base: Path, split: str) -> None:
    """Apply the same treatment to these unlabelled training observations."""
    with tempfile.TemporaryDirectory(dir=base / "prose" / "partners") as where:
        exe = Path(where) / "matched"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                SOURCE,
                "-o",
                exe,
            ],
            check=True,
        )
        subprocess.run([exe, base, split], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(ROOT / "prose" / "pilot" if args.pilot else ROOT, args.split)
