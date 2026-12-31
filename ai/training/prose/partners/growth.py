"""Distinguish additional support from changed choices on a fixed set of cuts."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.partners.evaluate import write_table
from ai.training.prose.partners.outcomes import Paired, References
from ai.training.prose.partners.records import (
    DECISION,
    HEADER,
    MISSING,
    integers,
    panels,
    rules,
)

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.literal.audit import Words
    from ai.training.prose.partners.records import Panel

LEVELS = ((8, 16), (16, 32), (8, 32))
NESTED = (
    "pool",
    "repeated",
    "product",
    "product_repeated",
    "admitted_twice",
    "reciprocal",
)


class Samples:
    """Index the same decisions on the two nested article samples."""

    def __init__(self, work: Path, split: str) -> None:
        """Read only the extra ballot decisions. Donor sites never change."""
        names = rules(work)
        self.stride = HEADER.size + len(names) * DECISION.size
        self.offsets = {k: HEADER.size + names.index(k) * DECISION.size for k in NESTED}
        self.records = {
            k: integers(work / f"{split}.decisions.{k}").cast("B") for k in (8, 16)
        }

    def votes(self, p: Panel, index: int, rule: str) -> dict[int, Words]:
        """Reconstruct the winning continuation on each smaller sample."""
        choices = {32: p.choice(rule)}
        start = self.stride * index
        for cap, records in self.records.items():
            if HEADER.unpack_from(records, start)[0] != p.number:
                raise ValueError("Misaligned observations")
            j = int(DECISION.unpack_from(records, start + self.offsets[rule])[1])
            choices[cap] = p.donors[j - 1].words if j else MISSING
        return choices


def run(base: Path, split: str) -> None:
    """Compare the same rule with more independent article observations."""
    work = base / "prose" / "partners"
    samples = Samples(work, split)
    refs = References(base, split)
    comparisons: dict[tuple[int | str, ...], Paired] = defaultdict(Paired)
    for i, p in enumerate(panels(work, split)):
        if p.one.width != 1:
            continue
        case = refs.recover(p)
        for rule in NESTED:
            choices = samples.votes(p, i, rule)
            for small, large in LEVELS:
                first, last = choices[small], choices[large]
                if last == MISSING:
                    if first != MISSING:
                        raise ValueError(f"Lost eligibility for {rule} on {p.number}")
                    continue
                scope = "shared"
                if first == MISSING:
                    scope = "added"
                    first = p.choice("one")
                comparisons[(rule, small, large, scope)].add(case, first, last)
    write_table(work / f"{split}.growth.tsv", "rule smaller larger scope", comparisons)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(ROOT / "prose" / "pilot" if args.pilot else ROOT, args.split)
