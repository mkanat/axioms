"""Share repeated origin lookups and compare against direct positions when requested."""

from __future__ import annotations

import argparse
import filecmp
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.returns.fixed.run import MODE, emit
from ai.training.prose.run import compile_program, home


def run(base: Path, split: str, *, compare: bool = False) -> None:
    """Write paired evidence and replies or check all outputs against an earlier run."""
    program = compile_program("returns/fixed/batch", base)
    with TemporaryDirectory(dir=program.parent) as name:
        folder = Path(name)
        facts = [folder / f"{split}.{m}.facts" for m in MODE]
        subprocess.run([program, base, split, *facts], check=True)
        for source in facts:
            dest = program.parent / source.name
            if compare:
                if not filecmp.cmp(source, dest, shallow=False):
                    raise ValueError(f"Different evidence for {source.name}")
            else:
                source.replace(dest)
        for method in MODE:
            source = folder / f"{split}.{method}.replies"
            dest = program.parent / source.name
            emit(base, split, method, source)
            if compare:
                if not filecmp.cmp(source, dest, shallow=False):
                    raise ValueError(f"Different answers for {source.name}")
                print(method, "matches exactly", flush=True)
            else:
                source.replace(dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument(
        "--compare",
        action="store_true",
        help="verify existing direct results, leave these in place",
    )
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("No pilot test")
    run(home(pilot=args.pilot), args.split, compare=args.compare)
