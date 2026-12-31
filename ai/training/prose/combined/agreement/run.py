"""Record unchanged offers as well as changes. Require sealed outputs for scoring."""

from __future__ import annotations

import argparse
import csv
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.combined.run import mode, stamp
from ai.training.prose.run import compile_program, home

KEYS = ("next", "six")


def confirm(path: Path) -> None:
    """Check that the two kinds of comparison reconcile exactly."""
    with path.open(encoding="utf-8") as f:
        data = list(csv.DictReader(f, delimiter="\t"))
    for h in ("1", "6", "_full"):
        baseline = int(data[0]["trial" + h])
        for r in data:
            before = int(r["base" + h])
            after = int(r["trial" + h])
            if after - before != int(r["win" + h]) - int(r["lose" + h]):
                raise ValueError("Unpaired")
            if r["comparison"] == "agreement" and before != baseline:
                raise ValueError("Different experiment")
        if baseline != sum(
            int(r["trial" + h]) for r in data if r["slice"].startswith("via_")
        ):
            raise ValueError("Missing assignment")
    print(path, [data[0]["trial" + h] for h in ("1", "6", "_full")])


def run(split: str, *, pilot: bool, measure: bool, reuse: bool = False) -> None:
    """One mode writes from observations, the other compares with original paragraphs."""
    base = home(pilot=pilot)
    root = "combined/agreement/"
    what = "score" if measure else "write"
    program = compile_program(root + what, base)
    folder = program.parent
    done = folder / f"{split}.sha256"
    files = [folder / f"{split}.{key}{ext}" for key in KEYS for ext in ("", ".actions")]
    args = [base, split, mode(pilot=pilot)]
    with TemporaryDirectory(dir=folder) as d:
        stage = Path(d)
        if measure:
            stamp(files, stage / "issued.sha256")
            if done.read_bytes() != (stage / "issued.sha256").read_bytes():
                raise ValueError("Changed decisions")
            for key in KEYS:
                where = stage / (key + ".tsv")
                with where.open("wb") as out:
                    subprocess.run([program, *args, key], stdout=out, check=True)
                confirm(where)
                where.replace(folder / f"{split}.{key}.tsv")
            return
        if not reuse:
            active = compile_program(root + "active", base)
            subprocess.run([active, *args, stage / "active"], check=True)
            (stage / "active").replace(folder / f"{split}.active")
        subprocess.run([program, *args, stage], check=True)
        for key in KEYS:
            for name in (key, key + ".actions"):
                (stage / name).replace(folder / f"{split}.{name}")
        stamp(files, stage / "issued.sha256")
        (stage / "issued.sha256").replace(done)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--score", action="store_true")
    parser.add_argument(
        "--reuse", action="store_true", help="Use an existing eligibility ledger."
    )
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Pilot only has dev")
    run(args.split, pilot=args.pilot, measure=args.score, reuse=args.reuse)
