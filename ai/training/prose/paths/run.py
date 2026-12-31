"""Repeat the width bounds, issued-answer comparison and joint support trial."""

from __future__ import annotations

import argparse
import subprocess

from ai.training.prose.paths import nested
from ai.training.prose.paths.cycles import analyze
from ai.training.prose.paths.matrix import closure, measure
from ai.training.prose.paths.matrix.verify import audit
from ai.training.prose.paths.sample import score
from ai.training.prose.paths.verify import (
    check_pilot,
    extensions,
    sample_totals,
    totals,
)
from ai.training.prose.prepare import DATA
from ai.training.prose.run import compile_program, home


def main() -> None:
    """Use the shared corpus preparation and keep all output under paths/."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("partition", choices=("pilot", "dev", "test"))
    parser.add_argument(
        "--part",
        choices=("bounds", "routes", "issue", "score", "nested", "matrix", "check"),
    )
    parser.add_argument(
        "--chains", action="store_true", help="compare with combined/chains"
    )
    args = parser.parse_args()
    pilot = args.partition == "pilot"
    split = "dev" if pilot else args.partition
    base = home(pilot=pilot)
    out = DATA / "paths" / args.partition
    out.mkdir(parents=True, exist_ok=True)

    for name in ("bounds", "routes"):
        if args.part in {None, name}:
            program = compile_program(f"paths/{name}")
            with (out / f"{name}.tsv").open("wb") as data:
                arguments = [program, base, split]
                if name == "routes":
                    arguments.append(out)
                subprocess.run(arguments, stdout=data, check=True)
    if args.part in {None, "issue"}:
        program = compile_program("paths/issue")
        subprocess.run(
            [program, base, split, "pilot" if pilot else "full", out],
            check=True,
        )
    if args.part in {None, "score"}:
        score(base, split, out, pilot=pilot)
        analyze(base, split, out)
        sample_totals(out)
    if args.part in {None, "nested"}:
        program = compile_program("paths/nested")
        subprocess.run(
            [program, base, split, "pilot" if pilot else "full", out],
            check=True,
        )
        nested.analyze(base, split, out, pilot=pilot)
    if args.part in {None, "matrix"}:
        program = compile_program("paths/matrix/cells")
        subprocess.run(
            [program, base, split, "pilot" if pilot else "full", out], check=True
        )
        measure.report(out)
        measure.score(base, split, out, pilot=pilot)
        closure.report(base, split, out)
        if pilot:
            print("Matrix openings replayed", audit(base, out))
    if args.part in {None, "check"}:
        chain = DATA / "combined" / "chains" / args.partition / "runs.tsv"
        totals(out, chain if args.chains else None)
        extensions(out)
        if pilot:
            print("Pilot openings replayed", check_pilot(base, out))


if __name__ == "__main__":
    main()
