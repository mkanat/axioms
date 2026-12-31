"""Supply the first six positions written by the same procedure as a new opening."""

from __future__ import annotations

import argparse
from pathlib import Path

from ai.training.editions.unpaired.write.run import (
    COHORT,
    OUT,
    Job,
    compile_program,
    safe,
    seal,
    write,
)

HERE = Path(__file__).parent
CONDITIONS = ("second", "oracle", "shuffle")


def arguments(doc: str | None) -> Job:
    """Use the same common cohorts as the main writing study."""
    parser = argparse.ArgumentParser(description=doc)
    parser.add_argument("direction")
    ns = parser.parse_args()
    if not safe(ns.direction):
        parser.error("Expected a direction")
    return Job(
        ns.direction,
        COHORT / ns.direction,
        OUT / ns.direction / "resume",
        CONDITIONS,
    )


def starts(requests: Path, prompts: Path) -> None:
    """Keep only empty target openings, without consulting evaluation rows."""
    with (
        requests.open(encoding="utf-8") as source,
        prompts.open("w", encoding="utf-8") as dest,
    ):
        for line in source:
            if not line.endswith("\t\n"):
                break
            dest.write(line)
    if not prompts.stat().st_size:
        raise ValueError("Expected empty target openings first")


def run(job: Job) -> None:
    """Compile, write and record forecasts prior to comparing with the references."""
    job.out.mkdir(parents=True, exist_ok=True)
    exe = compile_program(job.out, source=HERE / "program.cpp")
    prompts = job.out / "starts.tsv"
    starts(job.requests, prompts)
    for condition in job.conditions:
        write(exe, job.train(condition), prompts, job.ledger(condition))
        print(job.direction, "resume", condition, flush=True)
    seal(job, prompts=prompts)


if __name__ == "__main__":
    run(arguments(__doc__))
