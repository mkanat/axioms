"""Prepare ordered character and word observations from the shared paragraph pairs."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.revisions.spell import hidden, seams
from ai.training.revisions.spell.columns import readings
from ai.training.revisions.spell.echo import observe
from ai.training.revisions.spell.initials import learn

if TYPE_CHECKING:
    from collections.abc import Iterable


SOURCE = Path("tmp/symbols/revisions")
DATA = SOURCE / "spell"
PROGRAM = Path(__file__).with_name("collect.cpp")
ACTIONS = ("collect", "columns", "initials", "hidden", "seams", "echo")
BASE = {"pilot": DATA / "pilot", "train": DATA / "train"}


def pilot(folder: Path) -> None:
    """Reserve one development page in five for internal checks."""
    for which in ("leads", "pairs"):
        with (
            (SOURCE / f"dev.{which}.tsv").open("rb") as src,
            (folder / f"{which}.tsv").open("wb") as trial,
            (folder / f"known.{which}.tsv").open("wb") as earlier,
        ):
            for row in src:
                if int(row.partition(b"\t")[0]) % 5:
                    earlier.write(row)
                else:
                    trial.write(row)


def collect(src: Path, folder: Path, limit: int = 2_000_000) -> None:
    """Compile one exact text searcher in a private directory and check completion."""
    with TemporaryDirectory(dir=folder) as scratch:
        dest = Path(scratch)
        exe = dest / "collect"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-O3",
                PROGRAM,
                "-o",
                exe,
            ],
            check=True,
        )
        with (dest / "totals.tsv").open("w", encoding="ascii") as out:
            subprocess.run([exe, src, dest, str(limit)], stdout=out, check=True)
        for item in dest.iterdir():
            if item.suffix in {".tsv", ".idx", ".n"}:
                item.replace(folder / item.name)


def build(role: str, actions: Iterable[str]) -> None:
    """Prepare only training and the internal test made from development pages."""
    folder = BASE[role]
    folder.mkdir(parents=True, exist_ok=True)
    for action in actions:
        print(role, action, flush=True)
        if action == "collect":
            src = SOURCE / "train.pairs.tsv"
            if role == "pilot":
                pilot(folder)
                src = folder / "known.pairs.tsv"
            collect(src, folder)
        elif action == "columns":
            readings(folder)
        elif action == "initials":
            learn(folder)
        elif action == "hidden":
            hidden.learn(folder)
        elif action == "seams":
            seams.learn(folder)
        elif action == "echo":
            observe(folder)
        else:
            raise ValueError(action)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=tuple(BASE))
    parser.add_argument("--only", choices=ACTIONS)
    args = parser.parse_args()
    build(args.role, [args.only] if args.only else ACTIONS)
