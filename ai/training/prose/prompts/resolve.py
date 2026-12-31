"""Recover the key for already predicted role locations and count exact assignments."""

from __future__ import annotations

import json
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.prose.prompts import assign, locations
from ai.training.prose.prompts.audit import bundle
from ai.training.prose.prompts.locations import keys as location_keys
from ai.training.prose.prompts.source import SLOTS
from ai.training.prose.prompts.tables import REPORTS, Table, tsv

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.prompts.assign import Guess
    from ai.training.prose.prompts.locations import PositionKey, Triple

type Markings = dict[tuple[str, str], Guess]
PRIMARY = (
    "shared",
    "column",
    "shared+column",
    "shared+signed",
    "shared+pieces",
    "shared+article",
    "shared+paragraph",
    "shared+column+paragraph",
)
COMPARE = {
    "column": ("shared", "reverse", "start", "rotate", "suffix"),
    "signed": ("ordered", "absolute", "reflected", "adjacent"),
    "shared+column": ("shared",),
    "shared+signed": ("shared", "shared+ordered"),
    "shared+pieces": ("shared", "shared+ending"),
    "shared+paragraph": (
        "shared",
        "shared+rotation",
        "shared+raw",
        "shared+article",
        "shared+pieces",
    ),
    "shared+column+paragraph": ("shared+column", "shared+paragraph"),
    "paragraph": ("rotation", "article", "raw"),
}


def answers() -> dict[str, Markings]:
    """Bind the sealed measurements to the anonymized inputs and verify every guess."""
    bundle()
    if (
        json.loads(assign.SEAL.read_text(encoding="utf-8")) != assign.signature()
        or locations.UNNAMED.read_text(encoding="utf-8") != locations.sheets()
        or locations.PREFERENCES.read_text(encoding="utf-8") != locations.label_hash()
    ):
        raise ValueError("Altered assignments")
    table: dict[str, Markings] = defaultdict(dict)
    with assign.OUT.open(encoding="utf-8") as stream:
        for line, again in zip(stream, assign.lines(), strict=True):
            if line != again:
                raise ValueError("Assignment did not replay")
            code, rule, mode, *cells = line.strip().split("\t")
            request = tuple(frozenset(map(int, col)) for col in cells)
            if (
                len(request) != 3
                or not all(x and x <= set(SLOTS) for x in request)
                or (rule, mode) in table[code]
            ):
                raise ValueError((code, rule, mode))
            table[code][(rule, mode)] = request
    if len(table) != 144:
        raise ValueError("Incomplete key")
    return table


def hits(r: Triple, g: Guess) -> int:
    """Require one determinate location."""
    return sum(choices == {target} for choices, target in zip(g, r, strict=True))


def tally(t: Table, unit: PositionKey, marks: Markings) -> None:
    """Count separate questions and perfect sets of three."""
    task = unit.problem
    for (method, mode), g in marks.items():
        tag = (unit.style, method, mode)
        t.add((*tag, "all"), n=3, families=1, perfect=hits(unit.assignment, g) == 3)
        for i, opts in enumerate(g):
            target = unit.assignment[i]
            groups = ["all"]
            if method in PRIMARY and unit.style == "reword":
                groups.extend(
                    (
                        "same_last"
                        if task.requests[i][-1] == task.statements[target][-1]
                        else "changed_last",
                        "overlap_decides"
                        if len(marks[("shared", "direct")][i]) == 1
                        else "overlap_ties",
                    )
                )
            for group in groups:
                label = (*tag, group)
                if group != "all":
                    t.add(label, n=1)
                t.add(
                    label,
                    unique=len(opts) == 1,
                    hits=opts == {target},
                    wrong=len(opts) == 1 and target not in opts,
                    ambiguous=len(opts) > 1,
                    possible=target in opts,
                    sixths=6 // len(opts) if target in opts else 0,
                )


def delta(
    t: Table, key: tuple[str, ...], right: Triple, left: Guess, trial: Guess
) -> None:
    """Report each direction separately and track unjustified changes."""
    a, b = hits(right, left), hits(right, trial)
    t.add(
        key,
        families=1,
        better=b > a,
        worse=a > b,
        perfect_gain=b == 3 and a != 3,
        perfect_loss=a == 3 and b != 3,
    )
    for target, x, y in zip(right, left, trial, strict=True):
        t.add(
            key,
            n=1,
            changed=x != y,
            gain=y == {target} and x != y,
            loss=x == {target} and x != y,
            resolved=len(y) == 1 and len(x) > 1,
            right_after_tie=y == {target} and len(x) > 1,
            wrong_after_tie=target not in y and len(y) == 1 and len(x) > 1,
            different_clear=len(y) == len(x) == 1 and x != y,
        )


def contrasts(t: Table, unit: PositionKey, marks: Markings) -> None:
    """Separate knowledge of the permutation from evidence for the chosen placement."""
    if unit.style != "reword":
        return
    for trial, bases in COMPARE.items():
        for base in bases:
            for mode in ("direct", "joint"):
                delta(
                    t,
                    (trial, mode, base, mode),
                    unit.assignment,
                    marks[(base, mode)],
                    marks[(trial, mode)],
                )
    for method in PRIMARY:
        for mode, base in (
            ("mutual", "direct"),
            ("iterate", "mutual"),
            ("iterate", "direct"),
            ("joint", "direct"),
        ):
            delta(
                t,
                (method, mode, method, base),
                unit.assignment,
                marks[(method, base)],
                marks[(method, mode)],
            )


def measure(data: dict[str, Markings], dest: Path = REPORTS) -> None:
    """Aggregate over the 72 independent record assignments."""
    summary = Table("wording", "evidence", "access", "scope")
    paired = Table("evidence", "access", "comparator", "prior_access")
    by_case = []
    for unit in location_keys():
        entries = data[unit.problem.code()]
        tally(summary, unit, entries)
        contrasts(paired, unit, entries)
        if unit.style == "reword":
            for k in PRIMARY:
                by_case.append(
                    (
                        unit.family,
                        k,
                        *(
                            hits(unit.assignment, entries[(k, mode)])
                            for mode in assign.STYLES
                        ),
                    )
                )
    summary.save(dest, "locations")
    paired.save(dest, "location_changes")
    tsv(dest / "location_items.tsv", ("family", "evidence", *assign.STYLES), by_case)


if __name__ == "__main__":
    measure(answers())
