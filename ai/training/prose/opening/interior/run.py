"""Apply the fixed interior comparisons to the chosen sites from opening/."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path

from ai.training.completion.index import ROOT
from ai.training.prose.opening.ledger import DATA, EARLIER, PILOT
from ai.training.prose.opening.run import compile_cpp

HERE = Path(__file__).parent
WORK = DATA / "interior"


def directories(kind: str) -> tuple[Path, Path, Path]:
    """Return the shared source, opening evidence and private destination."""
    if kind == "full":
        return ROOT, DATA, WORK
    if kind == "pilot":
        return PILOT, DATA / kind, WORK / kind
    if kind == "earlier":
        return EARLIER, DATA / kind, WORK / kind
    raise ValueError("Unknown sample")


def forecast(split: str, kind: str) -> None:
    """Publish the sparse ballots and complete set of overrides together."""
    source, data, output = directories(kind)
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output) as temp:
        folder = Path(temp)
        command = compile_cpp(HERE / "transfer.cpp", folder)
        subprocess.run([command, source, split, data, folder / split], check=True)
        for extension in ("tie", "ballots"):
            path = folder / f"{split}.{extension}"
            path.replace(output / path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument(
        "--sample", choices=("full", "pilot", "earlier"), default="full"
    )
    args = parser.parse_args()
    if args.split == "test" and args.sample != "full":
        parser.error("Smaller samples contain development only")
    forecast(args.split, args.sample)
