"""Compare both training sizes on the exact same development-only questions."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.revisions.movement.data import COHORTS, WORK, pairs
from ai.training.revisions.movement.frames import END, START
from ai.training.revisions.movement.run import Experiment
from ai.training.revisions.movement.score import outcome, read_choices
from ai.training.revisions.movement.write import Writer, surface

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.revisions.movement.data import Pair
    from ai.training.revisions.movement.score import Result


def selected(early: Experiment, late: Experiment) -> Iterator[tuple[Pair, str, str]]:
    """Validate that the small query panel is a byte-identical ordered subset."""
    with (
        early.paired("dev").open("rb") as first,
        early.ledger.open(encoding="ascii") as answers,
        late.paired("dev").open("rb") as second,
        late.ledger.open(encoding="ascii") as more,
    ):
        small = zip(first, answers, strict=True)
        entry = next(small, None)
        for i, (line, row) in enumerate(zip(second, more, strict=True)):
            if entry and line == entry[0]:
                if i != int(row.partition(" ")[0]):
                    raise ValueError("Different full-panel order")
                (pair,) = pairs((line.decode(),))
                yield pair, entry[1], row
                entry = next(small, None)
        if entry:
            raise ValueError("Incomplete overlap")


def chosen(w: Writer, pair: Pair, line: str) -> dict[str, Result | None]:
    """Use only the previously sealed decisions."""
    offers = read_choices(line, int(line.partition(" ")[0]))
    new = surface((START, *pair.new, END))
    keep = {}
    for method in ("all", "whole", "roles", "literal"):
        c = offers[method]
        keep[method] = outcome(w, c, pair, new, set()) if c else None
    primary = keep["all"]
    keep["majority"] = primary if primary and primary.majority else None
    return keep


def compare(cohort: str) -> dict[str, Counter[str]]:
    """Check hit recovery and copy losses on a fixed set of earlier openings or passages."""
    pilot = Experiment(cohort, pilot=True)
    full = Experiment(cohort)
    small = Writer(pilot.movements)
    large = Writer(full.movements)
    counts: defaultdict[str, Counter[str]] = defaultdict(Counter)
    for i, (pair, line, other) in enumerate(selected(pilot, full)):
        if int(line.partition(" ")[0]) != i:
            raise ValueError("Different small-panel order")
        before = chosen(small, pair, line)
        after = chosen(large, pair, other)
        copied = pair.old == pair.new
        for method, a in before.items():
            c = counts[method]
            b = after[method]
            c["rows"] += 1
            c["unchanged"] += copied
            for size, r in (("small", a), ("large", b)):
                c[size + "_offers"] += bool(r)
                c[size + "_moved"] += bool(r and r.hit)
                c[size + "_stayed"] += bool(r and r.stayed)
                c[size + "_fresh_hits"] += bool(r and r.hit and r.role != "seen")
                c[size + "_full"] += bool(r and r.whole)
                c[size + "_lost"] += bool(r and copied)
            x = a.whole if a else copied
            y = b.whole if b else copied
            c["full_up"] += y and not x
            c["full_down"] += x and not y
            c["both"] += bool(a and b)
            c["local_up_both"] += bool(a and b and b.hit and not a.hit)
            c["local_down_both"] += bool(a and b and a.hit and not b.hit)
    return dict(counts)


if __name__ == "__main__":
    with (WORK / "full/scale.tsv").open("w", encoding="ascii") as out:
        columns: list[str] = []
        for cohort in COHORTS:
            for name, results in compare(cohort).items():
                if not columns:
                    columns = list(results)
                    print("cohort", "method", *columns, sep="\t", file=out)
                print(
                    cohort, name, *(results[key] for key in columns), sep="\t", file=out
                )
