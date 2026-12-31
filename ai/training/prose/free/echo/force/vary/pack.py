"""Save all relevant training placements in one forward read of the shared text."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.combined.run import stamp
from ai.training.prose.free.echo.force.run import NAME, verify, workspace
from ai.training.prose.run import compile_program, home


def pack(split: str, *, pilot: bool) -> None:
    """Preserve supplied sites and every intervening position before any scoring."""
    folder = workspace(split, pilot=pilot)
    cache = folder.parent.parent / "natural" / folder.name / "cache"
    target = folder / "vary"
    target.mkdir(parents=True, exist_ok=True)
    base = home(pilot=pilot)
    verify(cache, "cache", ("questions", "answers", "sites"))
    with TemporaryDirectory(dir=target) as temp:
        stage = Path(temp)
        writer = compile_program(NAME + "/vary/pack")
        subprocess.run([writer, base, cache / "sites", stage / "witnesses"], check=True)
        item = (stage / "witnesses").replace(target / "witnesses")
        stamp([item], stage / "packed.sha256")
        (stage / "packed.sha256").replace(target / "packed.sha256")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    pack(args.split, pilot=args.pilot)
