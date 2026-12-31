"""Re-align adjacent correct predictions at the start of the proposed repetition."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.recurrence.ledger import DATA, SOURCE, records
from ai.training.recurrence.structure.collect import WORK
from ai.training.recurrence.structure.search import patterns_for

if TYPE_CHECKING:
    from ai.training.recurrence.ledger import Record, Seq
    from ai.training.recurrence.structure.collect import Pattern


@dataclass
class Events:
    """Count the earliest attempt per proposed return and repeated frames."""

    places: set[tuple[int, int, int]] = field(default_factory=set)
    frame: Counter[Seq] = field(default_factory=Counter)
    hits: Counter[Seq] = field(default_factory=Counter)
    types: set[Seq] = field(default_factory=set)
    pages: set[int] = field(default_factory=set)
    true_pages: set[int] = field(default_factory=set)
    suffix: int = 0
    paired: dict[str, Counter[tuple[int, int]]] = field(
        default_factory=lambda: defaultdict(Counter)
    )

    def add(self, d: Record, p: Pattern) -> None:
        """Freeze the position before grouping the successes."""
        for other in ("direct", "after", "suffix", "refresh"):
            self.paired[other][(int(d["correct"]), int(d[other]))] += 1
        page = int(d["row"])
        place = page, int(d["cut"]) + int(d["step"]), len(p.x)
        if place in self.places:
            return
        self.places.add(place)
        self.pages.add(page)
        key = p.middle[:2] + p.middle[-3:]
        self.frame[key] += 1
        self.suffix += int(d["suffix"])
        if d["correct"] == "1":
            self.hits[key] += 1
            self.types.add(p.x)
            self.true_pages.add(page)

    def show(self, label: str, forms: list[str]) -> None:
        """Describe how much the ten most common successful frames explain."""
        print(
            label,
            len(self.places),
            len(self.pages),
            len(self.frame),
            self.hits.total(),
            self.suffix,
            len(self.true_pages),
            len(self.types),
            len(self.hits),
            sum(c for c in self.hits.values() if c == 1),
            sum(c for _, c in self.hits.most_common(10)),
        )
        for key, n in self.hits.most_common(3):
            print(
                "  ",
                n,
                self.frame[key],
                *(forms[w] for w in key[:2]),
                "...",
                *(forms[w] for w in key[2:]),
            )


def run(split: str) -> None:
    """Group after results, leaving answers and all prior groups unchanged."""
    patterns = patterns_for(split)
    cases = (d for d in records(WORK / f"{split}.cases") if d["six"] == "1")
    groups: dict[str, Events] = defaultdict(Events)
    for d, r in zip(cases, records(WORK / f"{split}.detail"), strict=True):
        if any(d[k] != r[k] for k in ("row", "cut", "method", "correct")):
            raise ValueError("Inconsistent order")
        labels = r["categories"].split(",")
        if r["selected"] == "0" or "partial" in labels:
            continue
        for name in ("returns", "whole", "unseen-complete", "new", "new-X"):
            if name in labels:
                groups[name].add(d, patterns[int(d["number"])])
    forms = (SOURCE / "index" / "words").read_text(encoding="utf-8").splitlines()
    forms.extend((DATA / f"{split}.new").read_text(encoding="utf-8").splitlines())
    print(
        "group events pages frames hits suffix hit_pages hit_X hit_frames singleton_hits top_ten_hits"
    )
    for name, bucket in groups.items():
        bucket.show(name, forms)
    print("All complete selected cuts, including repeated attempts")
    print("group comparator both move_only other_only neither")
    for name, bucket in groups.items():
        for other, cells in bucket.paired.items():
            print(
                name, other, cells[(1, 1)], cells[(1, 0)], cells[(0, 1)], cells[(0, 0)]
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
