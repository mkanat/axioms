"""Separate changing the observations from choosing to return X."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass, field

from ai.training.recurrence.ledger import load, numbers, records, trials
from ai.training.recurrence.measure import Score
from ai.training.recurrence.policy import use
from ai.training.recurrence.structure.collect import WORK


@dataclass
class Pair:
    """Compare Exact first Move to Prefer at the same test positions."""

    cuts: int = 0
    old: int = 0
    score: Score = field(default_factory=Score)

    def counts(self) -> tuple[int, ...]:
        """Report all six-token pairs and net pages in each direction."""
        result = self.score.counts()
        return self.cuts, self.old, self.score.six, *result[5:]


def run(split: str) -> None:
    """Read all six-token opportunities and partition by each writer's decision."""
    groups: dict[tuple[str, str], Pair] = defaultdict(Pair)
    paired = records(WORK / f"{split}.exact.tsv")
    for t, d in zip(trials(split, load(split)), paired, strict=True):
        if (t.row, t.cut) != (int(d["row"]), int(d["cut"])):
            raise ValueError("Mismatched trials")
        if 0 in t.answer:
            continue
        chosen = use(t.vote("move"))
        returned = numbers(d["move_vote"])[3] < 6
        key = ("return" if chosen else "suffix", "return" if returned else "literal")
        original = t.replies["move" if chosen else "end_whole"]
        value = numbers(d["move"])
        if chosen and returned and int(d["w"]) != int(t.data["w"]):
            raise ValueError("Different X")
        bucket = groups[key]
        bucket.cuts += 1
        bucket.old += original == t.answer
        bucket.score.add(t.row, 6, t.answer, value, original)
    print(
        "Prefer Exact_first cuts Prefer_hits Exact_first_hits changed gained lost pages+ pages-"
    )
    for key, pair in sorted(groups.items()):
        print(*key, *pair.counts())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
