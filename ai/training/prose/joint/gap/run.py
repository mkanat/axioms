"""Find exact one-position differences, keeping every recorded reply available."""

from __future__ import annotations

import argparse
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.joint.run import WORK, program
from ai.training.prose.run import home


def directory(split: str, *, pilot: bool) -> Path:
    """Keep binary forecasts in a separate study directory."""
    target = WORK / "gap" / ("pilot" if pilot else split)
    target.mkdir(parents=True, exist_ok=True)
    return target


def write(split: str, workers: int, *, pilot: bool) -> None:
    """Prepare one increasing sequence of accepted cuts and search widths."""
    base = home(pilot=pilot)
    dest = directory(split, pilot=pilot)
    with TemporaryDirectory(dir=dest) as tmp:
        work = Path(tmp)
        subprocess.run(
            [program("gap/write"), base, split, work, str(workers)], check=True
        )
        for name in ("forecasts", "widths"):
            with (work / name).open("wb") as f:
                for j in range(workers):
                    with (work / str(j) / name).open("rb") as part:
                        shutil.copyfileobj(part, f, 1 << 20)
            (work / name).replace(dest / name)


def emit(split: str, rule: str, *, pilot: bool, whole: bool) -> None:
    """Export assignments and the compact difference against One."""
    base = home(pilot=pilot)
    dest = directory(split, pilot=pilot)
    label = rule + (".whole" if whole else ".column")
    with TemporaryDirectory(dir=dest) as tmp:
        work = Path(tmp)
        change = label + ".changes"
        subprocess.run(
            [
                program("gap/emit"),
                base,
                split,
                dest / "forecasts",
                rule,
                str(int(whole)),
                work / label,
                work / change,
            ],
            check=True,
        )
        for name in (label, change):
            (work / name).replace(dest / name)


def main() -> None:
    """Separate the search for witnesses from their two voting rules."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("write", "emit"))
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--workers", type=int, choices=range(1, 9), default=2)
    parser.add_argument("--whole", action="store_true")
    parser.add_argument("--rule")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Pilot development only")
    if args.action == "write":
        write(args.split, args.workers, pilot=args.pilot)
    else:
        emit(
            args.split,
            args.rule or ("main" if args.whole else "firm"),
            pilot=args.pilot,
            whole=args.whole,
        )


if __name__ == "__main__":
    main()
