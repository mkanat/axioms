"""Separate inventory preparation, anonymous discovery, control construction and writing."""

from __future__ import annotations

import argparse
from hashlib import file_digest
from typing import TYPE_CHECKING, override

from ai.training.editions.unpaired import cohort
from ai.training.editions.unpaired.align.run import discover
from ai.training.editions.unpaired.parts.design import CASES, OUT, PAIRS, inputs
from ai.training.editions.unpaired.parts.evidence import bind, conditions
from ai.training.editions.unpaired.write import run as writer

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.editions.unpaired.parts.design import Case


class Job(writer.Job):
    """Read shared requests but keep the training evidence local to this trial."""

    @override
    def train(self, name: str) -> Path:
        """Find only the supplied pairs for this trial and condition."""
        return self.out.parent / "pairs" / f"{name}.tsv"


def jobs(pair: str) -> Iterator[tuple[Case, Job]]:
    """Use identical prompts across all levels for each direction."""
    for direction in cohort.directions((pair,)):
        for case in CASES:
            target = OUT / pair / case.name / direction / "issued"
            yield case, Job(direction, cohort.OUT / direction, target, conditions(case))


def align(pair: str) -> None:
    """Pass only two text files to the usual three rounds of discovery."""
    for case in CASES:
        folder = OUT / pair / case.name
        selected = discover(
            folder / "left.txt", folder / "right.txt", folder / "aligned", core=True
        )
        print(case.name, *(len(rows) for rows in selected.values()), flush=True)


def write(pair: str) -> None:
    """Issue all answers and their checksums before requesting any evaluation text."""
    base = OUT / pair
    program = writer.compile_program(base)
    with (base / "issued.sha256").open("w", encoding="utf-8") as issued:
        for case, job in jobs(pair):
            for name in job.conditions:
                writer.write(program, job.train(name), job.requests, job.ledger(name))
            writer.seal(job)
            path = job.out / "forecasts.sha256"
            with path.open("rb") as file:
                digest = file_digest(file, "sha256").hexdigest()
            print(digest, path, sep="  ", file=issued, flush=True)
            print(job.direction, case.name, *job.conditions, flush=True)


if __name__ == "__main__":
    stages = {"inputs": inputs, "align": align, "bind": bind, "write": write}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=PAIRS)
    parser.add_argument("stage", choices=stages)
    args = parser.parse_args()
    stages[args.stage](PAIRS[args.group])
