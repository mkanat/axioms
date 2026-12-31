"""Prepare marker tables, all book openings and the all-position lexical comparisons."""

from __future__ import annotations

import argparse
import subprocess
from array import array
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.bridges.tables import PG
from ai.training.lexicon.opposites import discover, forms, inventory, recursive
from ai.training.lexicon.opposites.screen import OUT

if TYPE_CHECKING:
    from collections.abc import Sequence

HERE = Path(__file__).parent


def compile_program(name: str, destination: Path = OUT) -> Path:
    """Build the indicated program in the ignored local directory."""
    destination.mkdir(parents=True, exist_ok=True)
    executable = destination / name
    subprocess.run(
        [
            "g++",
            "-O3",
            "-std=c++20",
            "-Wall",
            "-Wextra",
            "-Werror",
            HERE / (name + ".cpp"),
            "-o",
            executable,
        ],
        check=True,
    )
    return executable


def positions() -> None:
    """Measure only screened book positions and unlabelled utterances."""
    inventory.prepare()
    subprocess.run(
        [
            compile_program("scan"),
            PG / "index/text",
            OUT / "starts",
            OUT / "pairs",
            OUT / "intervals",
            OUT / "keep",
        ],
        check=True,
    )
    discover.run()
    forms.write()
    subprocess.run([compile_program("count"), OUT], check=True)
    recursive.run()


def channels() -> None:
    """Use one ID per interior, with separate IDs for exact earlier origins."""
    with (OUT / "rules").open() as source, (OUT / "channels").open("w") as dest:
        cores: dict[tuple[int, ...], int] = {}
        for line in source:
            i, mask, n, m, *p = map(int, line.split())
            if not mask & 1:
                continue
            k = tuple(p[n:])
            if len(k) != m or p[0] == 0:
                raise ValueError("Wrong interval")
            g = cores.setdefault(k, len(cores) + 1)
            print(i, g, n, m, *p, file=dest)
    print("interiors", len(cores))


def numbers(path: Path) -> list[int]:
    """Read single-column unsigned integers."""
    return [int(n) for n in path.read_text(encoding="utf-8").split()]


def divisions(path: Path, stops: Sequence[int], selected: Sequence[int]) -> None:
    """Preserve original book and article IDs, even for skipped books."""
    if len(stops) != len(selected) + 1 or stops[0] != 2:
        raise ValueError("Missing boundaries")
    # First two zero marks precede every index. Each document has one stop.
    with path.open("wb") as f:
        data: array[int] = array("I")
        for j, allowed in enumerate(selected):
            if allowed not in {0, 1} or stops[j] >= stops[j + 1]:
                raise ValueError("Invalid boundary or source selection")
            data.extend((stops[j + 1], allowed))
        data.tofile(f)


def openings() -> None:
    """Gather exact opening supports for unrestricted and eligible words."""
    channels()
    divisions(OUT / "pg.ends", numbers(OUT / "starts"), numbers(OUT / "keep"))
    subprocess.run(
        [
            compile_program("gather"),
            OUT,
            PG / "index/text",
            OUT / "pg.ends",
            OUT / "pg.events",
        ],
        check=True,
    )
    subprocess.run([compile_program("literal"), OUT], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["positions", "openings"])
    if parser.parse_args().phase == "positions":
        positions()
    else:
        openings()
