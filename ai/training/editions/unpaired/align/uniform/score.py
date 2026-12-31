"""Restore addresses after recording all choices in the unit-vote experiment."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.discover.bridges import read
from ai.training.editions.discover.common import project
from ai.training.editions.unpaired.align.recheck import projected, verify
from ai.training.editions.unpaired.align.uniform.run import METHODS
from ai.training.editions.unpaired.controls import Inventories
from ai.training.editions.unpaired.recovery import Adjudicator, groups
from ai.training.editions.unpaired.references import Truth

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.unpaired.controls import Slot, Slots

MAIN = ("first", "second", "order", "flat")
BEFORE = {
    "main_second": "main_first",
    "main_flat": "main_order",
    "second": "first",
    "third": "second",
    "topic": "first",
    "opposite": "first",
    "rotate": "first",
    "normalized": "first",
    "screened": "first",
}


class Result(NamedTuple):
    """Totals, selected subgroups and changes relative to an explicit comparator."""

    pair: str
    method: str
    n: int
    distinct: int
    links: int
    shared_links: int
    offered: int
    hits: int
    n_few_narrow: int
    few_narrow: int
    n_one_common: int
    one_common: int
    n_no_common: int
    no_common: int
    before: str
    gains: int
    losses: int
    wrong_gained: int
    wrong_lost: int


def shared(data: Inventories, slot: Slot) -> int:
    """Count distinct identical words without referring to their rarity."""
    i, j = slot
    return len(
        set(project(data.left[i], "full", 0)) & set(project(data.right[j], "full", 1))
    )


class Decisions(NamedTuple):
    """An offered set with its successful and unsuccessful parts."""

    hits: set[Slot]
    wrong: set[Slot]


def adjudicate(
    pair: str,
    auth: Adjudicator,
    offered: dict[str, Slots],
    links: dict[str, set[tuple[str, str]]],
) -> Iterator[Result]:
    """Count which uniquely worded addresses are gained or lost in each round."""
    distinct = [s for s in auth.oracle if not auth.repeated(s)]
    bands = groups(auth.data, distinct)
    overlap = {s: shared(auth.data, s) for s in distinct}
    chosen: dict[str, Decisions] = {}
    for name, pairs in offered.items():
        totals = auth.counts(pairs)
        hits = {s for s in pairs if auth.correct(s)}
        if totals.ambiguous or len(hits) != totals.hits:
            raise ValueError("Ambiguous or inconsistent reciprocal recovery")
        wrong = set(pairs) - hits
        chosen[name] = Decisions(hits, wrong)
        reference = BEFORE.get(name, name)
        prev = chosen[reference]
        yield Result(
            pair,
            name,
            totals.n,
            totals.distinct,
            len(links.get(name, set())),
            len(links.get(name, set()) & links["second"]),
            totals.offered,
            totals.hits,
            sum(g != "many" for g in bands.values()),
            sum(bands[s] != "many" for s in hits),
            sum(k == 1 for k in overlap.values()),
            sum(overlap[s] == 1 for s in hits),
            sum(k == 0 for k in overlap.values()),
            sum(overlap[s] == 0 for s in hits),
            reference,
            len(hits - prev.hits),
            len(prev.hits - hits),
            len(wrong - prev.wrong),
            len(prev.wrong - wrong),
        )


def results(pair: str, cohort: Path, trial: Path) -> Iterator[Result]:
    """Compare both procedures on exactly the two original anonymous inventories."""
    data = Inventories.open(cohort)
    main = cohort / "align"
    projected(data, main)
    projected(data, trial)
    offered = {f"main_{m}": verify(data, main, m) for m in MAIN}
    offered.update({m: verify(data, trial, m) for m in METHODS})
    links = {m: read(trial / f"{m}.words") for m in METHODS}
    if read(main / "edge.words") != links["screened"]:
        raise ValueError("Ordinary learned links failed to reproduce")
    links["main_second"] = links["main_flat"] = links["screened"]
    auth = Adjudicator(data, Truth.restore(pair, data))
    yield from adjudicate(pair, auth, offered, links)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pair", choices=("bbe-ylt", "one-two"))
    parser.add_argument("cohort", type=Path)
    parser.add_argument("trial", type=Path)
    args = parser.parse_args()
    print(*Result._fields, sep="\t")
    for record in results(args.pair, args.cohort, args.trial):
        print(*record, sep="\t")
