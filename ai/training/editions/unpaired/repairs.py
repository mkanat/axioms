"""Cross the effects of three repairs on the same already-scored requests."""

from __future__ import annotations

from collections import Counter
from itertools import product
from typing import TYPE_CHECKING

from ai.training.editions.unpaired.cohort import OUT, PILOT, TEST, directions, selection
from ai.training.editions.unpaired.recovery import table
from ai.training.editions.unpaired.report import Reading
from ai.training.editions.unpaired.write.reference import (
    FIRST,
    FULL,
    PANELS,
    SIX,
    Key,
    Masks,
)
from ai.training.editions.unpaired.write.run import HEADER, Job
from ai.training.editions.unpaired.write.run import OUT as LEDGERS
from ai.training.editions.unpaired.write.score import Answer

if TYPE_CHECKING:
    from collections.abc import Iterator

type Counts = Counter[tuple[str, int, int, int, int]]
BASES = ("first", "second", "oracle")
FIXES = ("verified", "source", "target")
NAMES = (
    "none",
    "verified",
    "source",
    "verified_source",
    "target",
    "verified_target",
    "source_target",
    "all",
)
QUESTIONS = (
    "new",
    "six",
    "hard",
    "start_changed",
    "start_two_new",
    "k6_full",
    "k6_two_new",
)


def masks(job: Job, name: str, key: Key) -> dict[int, int]:
    """Record exact outcomes for each of three lengths with no new issuance."""
    first, six, full = (Masks(len(key.requests)) for _ in range(3))
    with job.ledger(name).open(encoding="utf-8") as f:
        if next(f) != HEADER:
            raise ValueError(f"Unexpected fields in {name}")
        field = HEADER.split().index("strong")
        for i, (given, row) in enumerate(zip(key.requests, f, strict=True)):
            fields = row.split("\t", field + 1)
            if int(fields[0]) != given.k:
                raise ValueError("Wrong opening length")
            reply = Answer.read(fields[field], given.k)
            if reply.first == given.first:
                first.add(i)
            if given.six and reply.six == given.six:
                six.add(i)
            if given.full and reply.full == given.full:
                full.add(i)
    return {FIRST: first.packed(), SIX: six.packed(), FULL: full.packed()}


def cross(panel: str, eligible: int, methods: dict[str, int]) -> Counts:
    """Build eight disjoint repair outcomes inside each original result cell."""
    counts: Counts = Counter()
    for values in product(range(2), repeat=len(methods)):
        chosen = eligible
        for correct, name in zip(values, (*BASES, *FIXES), strict=True):
            chosen &= methods[name] if correct else ~methods[name]
        before, second, known, v, s, t = values
        counts[(panel, before, second, known, v + 2 * s + 4 * t)] = chosen.bit_count()
    if counts.total() != eligible.bit_count():
        raise ValueError("Lost a repair outcome")
    return counts


def direction(key: str) -> Counts:
    """Verify the marginal scores before comparing exact identities of hits."""
    job = Job(key, OUT / key, LEDGERS / key, (*BASES, *FIXES))
    totals = Reading.read(job.out, key).totals
    truth = Key.read(job)
    answers = {name: masks(job, name, truth) for name in job.conditions}
    result: Counts = Counter()
    for panel in QUESTIONS:
        possible = truth.panels[panel]
        subset = {name: hits[PANELS[panel]] for name, hits in answers.items()}
        for name, mask in subset.items():
            if (possible & mask).bit_count() != totals[(name, panel)]:
                raise ValueError("Repair analysis disagrees with original score")
        result.update(cross(panel, possible, subset))
    return result


def rows(groups: dict[str, Counts]) -> Iterator[tuple[object, ...]]:
    """Repeat the table for the original and pooled directions."""
    for group, counts in groups.items():
        for panel in QUESTIONS:
            for i, j, k in product(range(2), repeat=3):
                n = tuple(counts[(panel, i, j, k, z)] for z in range(len(NAMES)))
                yield group, panel, i, j, k, sum(n), *n


def results(pairs: tuple[str, ...]) -> None:
    """Separate the new-to-new study from mixed and pilot comparisons."""
    groups = {key: direction(key) for key in directions(pairs)}
    if pairs == TEST:
        groups["fresh"] = sum((groups[k] for k in directions(TEST[:1])), Counter())
        groups["mixed"] = sum((groups[k] for k in directions(TEST[1:])), Counter())
    elif pairs == PILOT:
        groups["pilot"] = sum(groups.values(), Counter())
    table(
        OUT / ("pilot.repairs.tsv" if pairs == PILOT else "test.repairs.tsv"),
        ("direction", "panel", *BASES, "n", *NAMES),
        rows(groups),
    )


if __name__ == "__main__":
    results(selection(__doc__))
