"""Apply the same fixed Wikipedia choices to observations trained only on books."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.books.prepare import BASE
from ai.training.prose.joint.run import WORK, program
from ai.training.prose.run import home


def study(*, pilot: bool) -> Path:
    """Use a separate copy of all generated files, including rehearsal outputs."""
    out = WORK / "books"
    if pilot:
        out /= "pilot"
    out.mkdir(exist_ok=True, parents=True)
    return out


def run(step: str, split: str, *, pilot: bool) -> None:
    """Never revise the fixed procedures on PG-19."""
    base = home(pilot=True) if pilot else BASE
    out = study(pilot=pilot)
    gap = out / split
    gap.mkdir(exist_ok=True)
    rows = out / f"{split}.rows"
    with TemporaryDirectory(dir=out) as tmp:
        pending = Path(tmp)
        if step == "observe":
            subprocess.run(
                [program("write"), base, split, pending / "rows", "1"], check=True
            )
            subprocess.run(
                [program("gap/write"), base, split, pending, "1"], check=True
            )
            for key in ("forecasts", "widths"):
                (pending / "0" / key).replace(gap / key)
            (pending / "rows").replace(rows)
        elif step == "issue":
            observations = gap / "forecasts"
            subprocess.run(
                [program("emit"), base, split, rows, "primary", pending / "primary"],
                check=True,
            )
            subprocess.run(
                [program("publish"), base, split, rows, observations, pending],
                check=True,
            )
            for name, mode, whole in (("firm", "column", "0"), ("main", "whole", "1")):
                label = f"{name}.{mode}"
                subprocess.run(
                    [
                        program("gap/emit"),
                        base,
                        split,
                        observations,
                        name,
                        whole,
                        pending / label,
                        pending / (label + ".changes"),
                    ],
                    check=True,
                )
                for key in (label, label + ".changes"):
                    (pending / key).replace(gap / key)
            for path in pending.iterdir():
                path.replace(out / f"{split}.{path.name}")
        elif step == "verify":
            spacing = "1" if pilot else "1021"
            subprocess.run(
                [program("verify"), base, rows, gap, split, spacing], check=True
            )
        else:
            raise ValueError(step)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("observe", "issue", "verify"))
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Pilot development only")
    run(args.step, args.split, pilot=args.pilot)
