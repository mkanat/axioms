"""Generate positions using only the visible words, then score the saved decisions."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.prepare import DATA
from ai.training.prose.run import compile_program, home

HERE = Path(__file__).parent
WORK = DATA / "joint"


def folder(*, pilot: bool) -> Path:
    """Keep all outputs under a single study directory."""
    dest = WORK / "pilot" if pilot else WORK
    dest.mkdir(parents=True, exist_ok=True)
    return dest


def program(name: str) -> Path:
    """Build in the private result directory."""
    return compile_program("joint/" + name)


def write(split: str, threads: int, *, pilot: bool) -> None:
    """Group by the one chosen Mass, then publish in request order."""
    base = home(pilot=pilot)
    out = folder(pilot=pilot)
    with TemporaryDirectory(dir=out) as tmp:
        dest = Path(tmp) / "rows"
        subprocess.run([program("write"), base, split, dest, str(threads)], check=True)
        dest.replace(out / f"{split}.rows")


def emit(split: str, rule: str, *, pilot: bool) -> None:
    """Supply the changed replies in the shared exchange format."""
    base = home(pilot=pilot)
    out = folder(pilot=pilot)
    rows = out / f"{split}.rows"
    with TemporaryDirectory(dir=out) as tmp:
        dest = Path(tmp) / "changes"
        subprocess.run([program("emit"), base, split, rows, rule, dest], check=True)
        dest.replace(out / f"{split}.{rule}")


def main() -> None:
    """Use independent ledgers for writing and scoring."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("write", "emit"))
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--threads", type=int, default=2, choices=range(1, 9))
    parser.add_argument("--rule", default="primary")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("No pilot test")
    if args.action == "write":
        write(args.split, args.threads, pilot=args.pilot)
    else:
        emit(args.split, args.rule, pilot=args.pilot)


if __name__ == "__main__":
    main()
