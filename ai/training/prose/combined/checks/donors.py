"""Recount new sixes by receiving and donor articles and by exact exchange locations."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from heapq import nlargest
from typing import TYPE_CHECKING

from ai.training.prose.combined.checks.report import numbers, rows
from ai.training.prose.combined.checks.run import Trial

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.combined.checks.report import Row, Seq


@dataclass(slots=True)
class Selection:
    """Keep each position at most once on the sides requested."""

    seen: set[Seq] = field(default_factory=set)
    used_left: set[Seq] = field(default_factory=set)
    used_right: set[Seq] = field(default_factory=set)
    hits: Counter[Seq] = field(default_factory=Counter)
    count: int = 0
    eligible: int = 0
    exact: int = 0
    first: int = 0
    first_eligible: int = 0
    first_hits: int = 0

    def add(self, left: Seq, right: Seq, r: Row, *, distinct: bool = False) -> None:
        """Reserve identities before checking how many words remain or the hit flag."""
        key = left + right
        selected = key not in self.seen
        self.seen.add(key)
        if distinct:
            selected = left not in self.used_left and right not in self.used_right
            if selected:
                self.used_left.add(left)
                self.used_right.add(right)
        eligible = int(r["available"]) >= 6
        hit = int(r["exact"])
        self.count += 1
        self.eligible += eligible
        self.exact += hit
        if hit:
            self.hits[key] += 1
        if selected:
            self.first += 1
            self.first_eligible += eligible
            self.first_hits += hit

    def totals(self) -> Seq:
        """Measure concentration of hits separately from first-use performance."""
        ten = nlargest(10, self.hits.values())
        return (
            self.count,
            self.eligible,
            self.exact,
            len(self.seen),
            len(self.hits),
            max(ten, default=0),
            sum(ten),
            self.first,
            self.first_eligible,
            self.first_hits,
        )


class Identities:
    """Find complete spans including those with X longer than the remaining horizon."""

    def __init__(self, t: Trial) -> None:
        """Use physical addresses and each paragraph's article identity."""
        self.starts = numbers(t.home / "links" / "index" / "starts")
        self.pages = numbers(t.home / "prose" / "train" / "pages")

    def keys(self, r: Row) -> Iterator[tuple[str, Seq, Seq]]:
        """Yield article pairs and the repeated physical exchange positions."""
        site = int(r["donor"])
        donor_row = bisect_right(self.starts, site) - 1
        yield "articles", (int(r["page"]),), (self.pages[donor_row],)
        h = int(r["h"])
        receiver = (int(r["row"]), int(r["cut"]) + h + 1, int(r["w"]))
        donor = (site + h + 1, int(r["v"]))
        if sum(donor) > self.starts[donor_row + 1] - 1:
            raise ValueError("Exchange crosses training End")
        yield "locations", receiver, donor


def run(t: Trial) -> None:
    """Compare four ways of retaining the first example in actual reading order."""
    ids = Identities(t)
    counts: defaultdict[tuple[str, str, str], Selection] = defaultdict(Selection)
    last = -1
    for r in rows(t.work / "flanks.tsv"):
        if int(r["cut"]) <= last:
            raise ValueError("Nonmonotonic cuts")
        last = int(r["cut"])
        for unit, left, right in ids.keys(r):
            for label in ("all", r["source"]):
                counts[(label, unit, "recipient")].add(left, (), r)
                counts[(label, unit, "donor")].add((), right, r)
                counts[(label, unit, "pairs")].add(left, right, r)
                counts[(label, unit, "distinct")].add(left, right, r, distinct=True)
    for r in rows(t.work / "new.tsv"):
        if r["trial"] != "six" or (r["group"], "articles", "recipient") not in counts:
            continue
        order = counts[(r["group"], "articles", "recipient")].totals()
        standard = (
            "written",
            "eligible",
            "exact",
            "pages",
            "hit_pages",
            "best_page",
            "ten_pages",
            "pages",
            None,
            "first_hit",
        )
        for key, n in zip(standard, order, strict=True):
            if key and int(r[key]) != n:
                raise ValueError((key, n, r))
    with (t.work / "donors.tsv").open("w", encoding="ascii") as out:
        print(
            "group\tunit\tselection\tproposals\teligible\thits\tidentities\twith_hits\tbest\tten\tfirst\tfirst_eligible\tfirst_hits",
            file=out,
        )
        for key, counts_by_unit in sorted(counts.items()):
            print(*key, *counts_by_unit.totals(), sep="\t", file=out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(Trial(args.split, args.pilot))
