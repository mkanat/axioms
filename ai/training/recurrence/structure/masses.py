"""Distinguish unfamiliar word spellings from unfamiliar combinations in X."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.corpus.articles.index import shards
from ai.training.recurrence.ledger import load, numbers, records, trials
from ai.training.recurrence.novel import exposures
from ai.training.recurrence.policy import use
from ai.training.recurrence.structure.collect import WORK

if TYPE_CHECKING:
    from ai.training.recurrence.ledger import Record, Seq, Trial
    from ai.training.recurrence.openings import Vocab


def absent(v: Vocab) -> set[int]:
    """Check every novel lead spelling against all training vocabularies."""
    pending = set(v.words[v.first_new :])
    for part in shards():
        with (part.directory / "words").open(encoding="utf-8") as f:
            pending.difference_update(line.rstrip("\n") for line in f)
    return {v.ids[w] for w in pending}


@dataclass
class Bucket:
    """Count complete returns, requiring six subsequent real positions."""

    cuts: int = 0
    hits: int = 0
    direct: int = 0
    after: int = 0
    suffix: int = 0
    pages: set[int] = field(default_factory=set)
    hit_pages: set[int] = field(default_factory=set)
    moved: set[Seq] = field(default_factory=set)
    unknown: set[int] = field(default_factory=set)

    def add(self, t: Trial, d: Record, x: Seq, new: set[int]) -> None:
        """Require an exact match of all six positions, including each Mass in X."""
        self.cuts += 1
        self.pages.add(t.row)
        self.direct += numbers(d["literal"]) == t.answer
        self.after += numbers(d["after"]) == t.answer
        self.suffix += t.replies["end_whole"] == t.answer
        if numbers(d["move"]) == t.answer:
            self.hits += 1
            self.hit_pages.add(t.row)
            self.moved.add(x)
            self.unknown.update(new)

    def counts(self) -> tuple[int, ...]:
        """Keep repeated page and name occurrences visible in the totals."""
        return (
            self.cuts,
            len(self.pages),
            self.hits,
            self.direct,
            self.after,
            self.suffix,
            len(self.hit_pages),
            len(self.moved),
            len(self.unknown),
        )


def selections(t: Trial, d: Record, strict: set[tuple[int, int]]) -> dict[str, Record]:
    """Compare observed returns with the same diagnostics on Exact first."""
    w = int(d["w"])
    h = numbers(d["move_vote"])[3]
    v = t.vote("move")
    out = {}
    if h + w <= 6:
        out["exact-first"] = d
    if use(v) and v.step + w <= 6:
        out["selected"] = t.data
        if (t.row, t.cut) in strict:
            out["new"] = t.data
    return out


def run(split: str) -> None:
    """Group the same proposals by prior observations of X and its members."""
    v = load(split)
    new = absent(v)
    seen = exposures(split)
    groups: dict[tuple[str, str], Bucket] = defaultdict(Bucket)
    strict = {
        (int(z["row"]), int(z["cut"]))
        for z in records(WORK / f"{split}.detail")
        if z["selected"] == "1" and "new" in z["categories"].split(",")
    }
    paired = records(WORK / f"{split}.exact.tsv")
    for t, d in zip(trials(split, v), paired, strict=True):
        if (t.row, t.cut) != (int(d["row"]), int(d["cut"])):
            raise ValueError("Different positions")
        if 0 in t.answer:
            continue
        x = t.visible[: int(d["w"])]
        missing = new.intersection(x)
        if missing and seen[x].paragraph >= 0:
            raise ValueError("A witnessed X contains an unknown spelling")
        kind = (
            "spelling"
            if missing
            else "combination"
            if seen[x].paragraph < 0
            else "seen"
        )
        for group, answer in selections(t, d, strict).items():
            groups[(group, kind)].add(t, answer, x, missing)
    print(
        "group exposure cuts pages hits literal after suffix hit_pages hit_X hit_missing_spellings"
    )
    for key, case in sorted(groups.items()):
        print(*key, *case.counts())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
