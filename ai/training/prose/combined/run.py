"""Commit to the combined answers using only the visible observations."""

from __future__ import annotations

import argparse
import hashlib
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.run import compile_program, home


def mode(*, pilot: bool) -> str:
    """Use the short literal fallback on the small rehearsal."""
    return "pilot" if pilot else "full"


def stamp(paths: list[Path], destination: Path) -> None:
    """Record complete outputs before opening the authors' replies."""
    with destination.open("w", encoding="utf-8") as out:
        for p in paths:
            with p.open("rb") as source:
                digest = hashlib.file_digest(source, "sha256")
            print(digest.hexdigest(), p, sep="  ", file=out)


def write(split: str, *, pilot: bool = False, reuse: bool = False) -> None:
    """Prepare the visible information once and then combine the written ballots."""
    base = home(pilot=pilot)
    writer = compile_program("combined/write", base)
    folder = writer.parent
    with TemporaryDirectory(dir=folder) as tmp:
        stage = Path(tmp)
        if not reuse:
            initial = compile_program("combined/prior", base)
            subprocess.run([initial, base, split, stage / "prior"], check=True)
            (stage / "prior").replace(folder / f"{split}.prior")
        subprocess.run([writer, base, split, mode(pilot=pilot), stage], check=True)
        issued = []
        for key in ("next", "six", "next.decisions", "six.decisions"):
            issued.append((stage / key).replace(folder / f"{split}.{key}"))
        stamp(issued, stage / "sha256")
        (stage / "sha256").replace(folder / f"{split}.sha256")


def main() -> None:
    """Run one partition. No evaluation needed."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument(
        "--reuse",
        action="store_true",
        help="reuse the two initial literal replies and the preceding six",
    )
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Use only dev for the pilot")
    write(args.split, pilot=args.pilot, reuse=args.reuse)


if __name__ == "__main__":
    main()
