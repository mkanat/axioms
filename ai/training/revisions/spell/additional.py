"""Let an established correspondence support a new one at either endpoint."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from string import ascii_letters
from typing import TYPE_CHECKING

from ai.training.revisions.spell.hidden import Pages, cases, seed
from ai.training.revisions.spell.initials import reciprocal, relations, strongest
from ai.training.revisions.spell.prepare import BASE
from ai.training.revisions.spell.scale import FRACTIONS
from ai.training.revisions.spell.stability import REPEATS, quarter, shifts
from ai.training.revisions.spell.trace import sample

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.spell.hidden import Example
    from ai.training.revisions.spell.initials import Counts, Relation
    from ai.training.revisions.spell.stability import Schedule

type Relations = set[tuple[str, str]]


def admit(examples: list[Example], known: Relations, occupied: set[str]) -> Relation:
    """Require one open position as before. Require one previously unused endpoint."""
    votes: dict[tuple[str, str], Pages] = defaultdict(Pages)
    for e in examples:
        missing = None
        for a, b, _ in e.positions:
            if (a, b) in known:
                continue
            if missing or (a in occupied and b in occupied):
                break
            missing = a, b
        else:
            if missing:
                votes[missing].add(e)
    matrix: Counts = defaultdict(Counter)
    for (a, b), record in votes.items():
        if n := record.count():
            matrix[a][b] = n
    return reciprocal(strongest(matrix))


def rounds(examples: list[Example], known: Relation) -> Iterator[Relation]:
    """Keep all earlier links in place, adding at least one new symbol per pair."""
    used = set(known)
    edges = set(known.items())
    while extra := admit(examples, edges, used):
        if not extra.keys() - used:
            raise ValueError("No new endpoint")
        yield extra
        used.update(extra)
        edges.update(extra.items())


def discover(
    order: int, counts: Counts, pool: set[str], evidence: list[Example]
) -> tuple[Schedule, list[Relation]]:
    """Record the first partner of each hidden glyph under its own mask."""
    output = {}
    seeds = []
    for h in range(4):
        hide = {a for a in pool if quarter(order, a) == h}
        known = seed(counts, hide)
        seeds.append(known)
        for rank, links in enumerate(rounds(evidence, known), 1):
            for a in links.keys() & hide:
                output.setdefault(a, (rank, links[a]))
    return output, seeds


def previous(folder: Path) -> dict[tuple[int, int], Relation]:
    """Read the results of the original mutually exclusive choices."""
    out: dict[tuple[int, int], Relation] = defaultdict(dict)
    with (folder / "alternate.tsv").open(encoding="utf-8") as f:
        for line in f:
            d, order, _, a, b = line.rstrip("\n").split("\t")
            out[(int(d), int(order))][a] = b
    return out


def conflicts(
    order: int, seeds: list[Relation], baseline: Relation, current: Schedule
) -> tuple[int, int, int, int]:
    """Score only now. Check which desired partners were already occupied."""
    blocked = repaired = new = lost = 0
    for a in ascii_letters:
        b = a.swapcase()
        conflict = b in seeds[quarter(order, a)]
        fixed = current.get(a, (0, ""))[1] == b
        blocked += conflict
        repaired += conflict and fixed
        new += fixed and baseline.get(a) != b
        lost += not fixed and baseline.get(a) == b
    return blocked, repaired, new, lost


def learn(folder: Path) -> None:
    """Expose the same evidence as under the original disjoint-pair test."""
    records = list(cases(folder))
    letters = {a for e in records for u, v, _ in e.positions for a in (u, v)}
    held = previous(folder)
    with (
        (folder / "additional.tsv").open("w", encoding="utf-8") as raw,
        (folder / "conflicts.tsv").open("w", encoding="utf-8") as out,
    ):
        print(
            "divide",
            "order",
            "early",
            "early_errors",
            "late",
            "late_errors",
            "all",
            "last_pass",
            "blocked",
            "repaired",
            "gain",
            "loss",
            sep="\t",
            file=out,
        )
        for d in FRACTIONS:
            source = folder if d == 1 else folder / str(d)
            counts = relations(source)["start"]
            pool = letters | counts.keys()
            for partner in counts.values():
                pool.update(partner)
            local = records if d == 1 else [e for e in records if sample(e.page, d)]
            for order in range(REPEATS + 1):
                found, starts = discover(order, counts, pool, local)
                for a, (t, b) in sorted(found.items()):
                    print(d, order, t, a, b, sep="\t", file=raw)
                delta = conflicts(order, starts, held[(d, order)], found)
                print(d, order, *shifts(found), *delta, sep="\t", file=out)
            print("done", d, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=tuple(BASE))
    args = parser.parse_args()
    learn(BASE[args.role])
