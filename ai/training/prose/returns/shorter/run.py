"""Run the shorter-ending searches and their audits in separate stages."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.completion.index import ROOT
from ai.training.prose.prepare import HERE
from ai.training.prose.run import compile_program, home

SEARCHES = ("look", "check", "reopen", "recheck", "reverse", "carry")
EXPLORATION = ("marked", "opened", "distance", "retained", "screen")
FINAL = (
    "issue",
    "exposure",
    "measure",
    "match",
    "bench",
    "survive",
    "score",
    "trace",
    "follow",
    "links",
)
STAGES = SEARCHES + EXPLORATION + FINAL


def directory(*, pilot: bool) -> Path:
    """Keep all results and binaries in the shorter study's private directory."""
    dest = ROOT / "prose" / "returns" / "shorter"
    if pilot:
        dest /= "pilot"
    dest.mkdir(parents=True, exist_ok=True)
    return dest


def report(args: list[str | Path], path: Path) -> None:
    """Publish the scoring output separately from each decision."""
    with path.open("wb") as stream:
        subprocess.run(args, check=True, stdout=stream)


def shared(base: Path, split: str, dest: Path, temp: Path) -> None:
    """Compare all combined decisions to One with the common prose scorer."""
    exe = temp / "score"
    subprocess.run(
        ["g++", "-std=c++20", "-O3", HERE / "score.cpp", "-o", exe],
        check=True,
    )
    report(
        [exe, base, split, "one", "file", dest / f"{split}.replies"],
        temp / f"{split}.score.txt",
    )


def run(step: str, split: str, *, pilot: bool) -> None:
    """Finish a stage before making any new table available for another."""
    base = home(pilot=pilot)
    dest = directory(pilot=pilot)
    program = "explore" if step in {"marked", "opened"} else step
    mode = "pilot" if pilot else "full"
    with TemporaryDirectory(dir=dest) as scratch:
        temp = Path(scratch)
        if step == "score":
            shared(base, split, dest, temp)
        else:
            exe = compile_program("returns/shorter/" + program)
            args: list[str | Path] = [exe, base, split]
            result = temp / f"{split}.{step}.tsv"
            if step in {"look", "reopen", "check", "recheck"}:
                suffix = "facts" if step in {"look", "check"} else "reopened"
                table = f"{split}.{suffix}"
                if step in {"look", "reopen"}:
                    subprocess.run([*args, temp / table], check=True)
                else:
                    report([*args, dest / table, mode], result)
            elif step in {"reverse", "carry", "issue", "trace"}:
                paths = {
                    "reverse": (dest / f"{split}.facts", temp / f"{split}.reverse"),
                    "carry": (dest / f"{split}.reopened", temp / f"{split}.carried"),
                    "issue": (dest, temp / split),
                    "trace": (dest / split, temp / f"{split}.trace"),
                }
                subprocess.run([*args, *paths[step]], check=True)
            elif step == "links":
                subprocess.run([*args, dest, ROOT / "links", temp / split], check=True)
            elif step == "exposure":
                subprocess.run(
                    [
                        exe,
                        base,
                        dest / f"{split}.additions",
                        temp / f"{split}.exposure",
                    ],
                    check=True,
                )
            else:
                writers: dict[str, list[str | Path]] = {
                    "measure": [dest / split, temp / f"{split}.clusters.tsv"],
                    "survive": [dest / split],
                    "follow": [dest / split],
                    "explore": [dest, step],
                }
                report([*args, *writers.get(program, [dest])], result)
        for path in temp.iterdir():
            path.replace(dest / path.name)


def main() -> None:
    """Use the shared index, or the separate smaller index for pilot checks."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=STAGES)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    a = parser.parse_args()
    if a.split == "test" and (a.pilot or a.step in EXPLORATION):
        parser.error("Use development for the pilot and exploration")
    run(a.step, a.split, pilot=a.pilot)


if __name__ == "__main__":
    main()
