"""Assemble the open choices, count shared positions, choose replies, then score."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.joint.run import WORK, program
from ai.training.prose.run import home

BUILD = ("select", "observe", "rank", "report")


def directory(split: str, *, pilot: bool) -> Path:
    """Keep the forecast artifacts and pilot separate."""
    target = WORK / "shapes" / ("pilot" if pilot else split)
    target.mkdir(parents=True, exist_ok=True)
    return target


def run(action: str, split: str, *, pilot: bool = False) -> None:
    """Keep author outcomes separate through the first three stages."""
    base = home(pilot=pilot)
    work = directory(split, pilot=pilot)
    command = program("shapes/" + action)
    small = str(int(pilot))
    with TemporaryDirectory(dir=work) as temp:
        new = Path(temp)
        if action == "select":
            subprocess.run([command, base, split, new, small], check=True)
        elif action == "observe":
            text = base / "links" / "index" / "text"
            subprocess.run([command, text, work, new / "evidence"], check=True)
        elif action == "rank":
            subprocess.run([command, base, work, new / "choices"], check=True)
        elif action == "report":
            reference = base / "prose" / "literal" / f"{split}.strong_next"
            if pilot:
                reference = new / "empty"
                reference.touch()
            with (new / "report").open("w", encoding="utf-8") as out:
                subprocess.run(
                    [command, base, split, work, reference, small],
                    check=True,
                    stdout=out,
                )
        else:
            raise ValueError(action)
        for item in new.iterdir():
            if item.name != "empty":
                item.replace(work / item.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=BUILD)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Pilot development only")
    run(args.action, args.split, pilot=args.pilot)
