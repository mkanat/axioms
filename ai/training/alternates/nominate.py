"""Ask every training spelling which other spellings share its positions."""

from __future__ import annotations

import argparse
import subprocess
from typing import TYPE_CHECKING, NamedTuple

from ai.training.alternates.common import DATA, compile_scan

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


RULES = (
    "aligned",
    "loose",
    "straddle",
    "adjacent",
    "one_side",
    "order",
    "mirror",
    "narrow",
    "wider",
)
MODES = ("near", "complete", "far")


class Winner(NamedTuple):
    """Only a unique positive score can nominate a spelling."""

    partner: int
    score: int
    ties: int


class Search(NamedTuple):
    """One spelling, with both spelling restrictions reported separately."""

    unit: int
    level: int
    rivals: int
    choices: dict[str, Winner]


def forecasts(mode: str, folder: Path = DATA) -> Iterator[Search]:
    """Parse the predictions in complete training inventory order."""
    with (folder / f"{mode}.proposals").open(encoding="ascii") as lines:
        for i, line in enumerate(lines):
            u, s, n, *fields = map(int, line.split())
            if (u, s) != divmod(i, 2):
                raise ValueError("Unexpected nomination order")
            results = {
                rule: Winner(*fields[j : j + 3])
                for rule, j in zip(RULES, range(0, len(fields), 3), strict=True)
            }
            if any(
                (a.partner >= 0) != (a.ties == 1) or bool(a.ties) != bool(a.score)
                for a in results.values()
            ):
                raise ValueError("A winner must be unique")
            yield Search(u, s, n, results)


def produce(folder: Path, modes: tuple[str, ...]) -> None:
    """Write and search each window, always using just the training observations."""
    groups = compile_scan("groups", folder)
    search = compile_scan("nominate", folder)
    for mode in modes:
        subprocess.run([groups, folder, mode], check=True)
        subprocess.run([search, folder, mode], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("window", nargs="?", choices=MODES)
    window = parser.parse_args().window
    produce(DATA, (window,) if window else MODES)
