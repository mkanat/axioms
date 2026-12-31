"""Pass alternate anonymous alignments to the unchanged writer in both directions."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.editions.unpaired.align.recheck import projected, verify
from ai.training.editions.unpaired.align.uniform.run import METHODS
from ai.training.editions.unpaired.cohort import OUT, ROOT, reverse
from ai.training.editions.unpaired.controls import Inventories, exchange, shuffle
from ai.training.editions.unpaired.seal import checksum
from ai.training.editions.unpaired.write.run import (
    HEADER,
    Job,
    compile_program,
    seal,
    write,
)

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.editions.unpaired.controls import Slots

BASE = ROOT / "align"
PAIRS = ("bbe-ylt", "one-two")
ARMS = (*METHODS, "main_flat", "quota_main", "quota_first", "quota_second", "shuffle")


def controls(
    data: Inventories, main: Slots, first: Slots, second: Slots
) -> dict[str, Slots]:
    """Use a common sample size and a target displacement preserving the inventory."""
    n = min(len(main), len(first), len(second))
    return {
        "quota_main": data.sample(main, n),
        "quota_first": data.sample(first, n),
        "quota_second": data.sample(second, n),
        "shuffle": shuffle(second, *data),
    }


def jobs(pair: str, root: Path) -> tuple[Job, Job]:
    """Give these forecasts their own pair files, slots, results and manifest."""
    left, right = root / pair, root / reverse(pair)
    return (
        Job(pair, left, left / "ledgers", ARMS),
        Job(reverse(pair), right, right / "ledgers", ARMS),
    )


def prepare(pair: str, cohort: Path, trial: Path) -> tuple[Job, Job]:
    """Require each incoming index to identify its complete text before writing."""
    ordinary = cohort / pair / "align"
    uniform = trial / "uniform"
    data = Inventories.open(cohort / pair)
    projected(data, ordinary)
    projected(data, uniform)
    selected = {name: verify(data, uniform, name) for name in METHODS}
    selected["main_flat"] = verify(data, ordinary, "flat")
    original = verify(data, ordinary, "second")
    selected.update(controls(data, original, selected["first"], selected["second"]))
    if tuple(selected) != ARMS:
        raise ValueError("Changed supplement conditions")
    a, b = jobs(pair, trial / "write")
    for name, pairs in selected.items():
        path = data.save(a.root, name, pairs)
        data.swap().save(b.root, name, exchange(pairs))
        if name in METHODS and path.read_bytes() != (uniform / path.name).read_bytes():
            raise ValueError("Writer received a different discovery")
    return a, b


def unpaired(first: Path, shuffled: Path) -> None:
    """Require both unpaired writers to ignore the assignment of partners."""
    with first.open(encoding="utf-8") as a, shuffled.open(encoding="utf-8") as b:
        if a.readline() != HEADER or b.readline() != HEADER:
            raise ValueError("Changed writer schema")
        for s, t in zip(a, b, strict=True):
            if s.rsplit("\t", 2)[-2:] != t.rsplit("\t", 2)[-2:]:
                raise ValueError("Unpaired writer changed when associations changed")


def issue(pair: str, cohort: Path = OUT, base: Path = BASE) -> None:
    """Generate and seal both directions. Never read evaluation or address keys."""
    trial = base / pair
    work = trial / "write"
    tasks = prepare(pair, cohort, trial)
    program = compile_program(work)
    records = []
    for job in tasks:
        prompts = cohort / job.direction / "requests.tsv"
        for name in job.conditions:
            write(program, job.train(name), prompts, job.ledger(name))
            print(job.direction, name, flush=True)
        unpaired(job.ledger("second"), job.ledger("shuffle"))
        seal(job, prompts=prompts)
        records.append(checksum(job.out / "forecasts.sha256"))
    (work / "issued.sha256").write_text("\n".join(records) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pair", choices=PAIRS)
    issue(parser.parse_args().pair)
