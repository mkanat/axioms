"""Check placements and release both writers for comparison."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.returns.fixed.run import MODE
from ai.training.prose.run import compile_program, home


def issue(base: Path, split: str, *, again: bool = False) -> None:
    """Prepare corroboration records for the two rules at the same time."""
    writer = compile_program("returns/support/issue", base)
    folder = writer.parent
    destinations = [folder / f"{split}.{method}" for method in MODE]
    with TemporaryDirectory(dir=folder) as temporary:
        tmp = Path(temporary)
        if not again:
            scan = compile_program("returns/support/observe", base)
            paths = [tmp / m for m in MODE]
            subprocess.run([scan, base, split, *paths], check=True)
            for src, dest in zip(paths, destinations, strict=True):
                src.replace(dest)
        for file, rule in zip(destinations, MODE.values(), strict=True):
            out = tmp / "result"
            subprocess.run([writer, base, split, rule, file, out], check=True)
            out.replace(file.with_name(file.name + ".replies"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument(
        "--reuse", action="store_true", help="reuse existing support files"
    )
    a = parser.parse_args()
    if a.pilot and a.split == "test":
        parser.error("Use the pilot for dev only")
    issue(home(pilot=a.pilot), a.split, again=a.reuse)
