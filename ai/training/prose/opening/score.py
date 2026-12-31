"""Use the shared all-opening scorer on both transported rules and column choices."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.completion.index import ROOT
from ai.training.prose.opening.combine import COLUMN
from ai.training.prose.opening.ledger import CODE, DATA, PILOT
from ai.training.prose.opening.run import compile_cpp


def report(source: Path, out: Path, split: str, *, scaled: bool) -> None:
    """Score all horizon lengths and paired changes on every shared panel."""
    header = ""
    with TemporaryDirectory(dir=out) as tmp:
        exe = compile_cpp(CODE.parent / "score.cpp", Path(tmp))
        for name in ("scaled",) if scaled else ("primary", "column"):
            baseline = "one_col" if name in COLUMN else "one"
            cmd = [exe, source, split, baseline, "file", out / f"{split}.{name}"]
            start, *lines = subprocess.check_output(cmd, text=True).splitlines()
            if not header:
                header = start
                print("rule baseline", header)
            if start != header:
                raise ValueError("Inconsistent comparison columns")
            for line in lines:
                print(name, baseline, line)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--scaled", action="store_true")
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("The pilot has only a development partition")
    report(
        PILOT if args.pilot else ROOT,
        DATA / "pilot" if args.pilot else DATA,
        args.split,
        scaled=args.scaled,
    )
