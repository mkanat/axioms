"""Rebuild all transfer checks for explicitly selected partitions from the fixed training index."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.simple.mobility.transfer import (
    alternate,
    construct,
    counts,
    report,
    run,
    score,
    signed,
    within,
)

if TYPE_CHECKING:
    from pathlib import Path

PROGRAMS = (
    "writer",
    "score",
    "questions",
    "assign",
    "tally",
    "joint",
    "refine",
    "compare",
    "construct",
    "readback",
    "within",
    "counts",
)


def replay(program: dict[str, Path], variant: report.Variant) -> None:
    """Keep one evaluation edition visible to each writer."""
    folder = variant.folder()
    source = run.HOME if variant.cohort == "same" else run.HOME / "different"
    side = variant.side
    out = run.OUT
    run.make_openings(source, out, side, variant.part, folder)
    run.issue(program["writer"], out, folder, side)
    score.score(program["score"], out, folder, side, source / f"{variant.part}.clean")
    signed.issue(program["questions"], program["assign"], out, folder, side)
    signed.tally(program["tally"], out, folder, side)
    alternate.joint(program["joint"], folder)
    alternate.refine(program["refine"], program["compare"], out, folder, side)
    construct.run(program["construct"], program["readback"], out, folder, side)
    counts.evaluate(program["counts"], out, folder, side)
    within.evaluate(program["within"], program["assign"], out, folder, side)


def main() -> None:
    """Compile once, run serially, then publish the chosen aggregate rows."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", nargs="+", choices=run.PARTS)
    args = parser.parse_args()
    score.verified(run.HERE / "training.sha256")
    score.verified(run.HERE / "index.sha256")
    program = {name: run.compile_tool(run.OUT, name) for name in PROGRAMS}
    for part in args.parts:
        for cohort in ("same", "different"):
            for side in run.EDITIONS:
                replay(program, report.Variant(part, cohort, side))
        report.output([part])


if __name__ == "__main__":
    main()
