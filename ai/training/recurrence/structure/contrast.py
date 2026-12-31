"""Pair the Exact first decisions with the same observations counted literally."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
from typing import TYPE_CHECKING

from ai.training.recurrence.ledger import load, numbers, records, trials
from ai.training.recurrence.novel import exposures
from ai.training.recurrence.policy import prefer
from ai.training.recurrence.structure.collect import WORK
from ai.training.recurrence.structure.score import Panel

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.ledger import Record, Seq, Trial
    from ai.training.recurrence.novel import Exposure

ARMS = ("literal", "after", "move", "column", "after_step", "step")


def verify(t: Trial, old: Record, new: Record) -> None:
    """Require the same opening, pool, winning training site and six-token answer."""
    origin = ("row", "cut", "frame", "w", "b", "c")
    if any(t.data[k] != new[k] for k in origin) or any(
        t.data[k] != new["pool_" + k] for k in ("sites", "pages", "repeats")
    ):
        raise ValueError("Different visible origin or support")
    exact = old["gap"] == "0"
    if any(old[k] != new[k] for k in ("row", "cut")) or (new["exact"] == "1") != exact:
        raise ValueError("Mismatch with earlier alignment")
    site = old["chosen" if exact else "ends_site"]
    if (
        numbers(new["move_vote"])[2] != int(site)
        or new["move"] != old["move" if exact else "ends"]
    ):
        raise ValueError("Change in an earlier decision")
    if exact:
        vote = tuple(int(old[k]) for k in ("votes", "tied", "chosen", "step"))
        if (
            old["count"] != new["sites"]
            or old["first"] != new["first"]
            or vote != numbers(new["move_vote"])
            or old["raw"] != new["literal"]
            or numbers(new["literal_vote"])[2] != int(old["plain"])
        ):
            raise ValueError("Mismatch on an exact P")
    if new["sites"] == new["pool_sites"] and any(new[k] != t.data[k] for k in ARMS):
        raise ValueError("Changed decision on identical observations")


def answers(t: Trial, old: Record, new: Record) -> dict[str, Seq]:
    """Only the treatments of the rows aligned at both ends differ here."""
    a = t.replies
    suffix = a["end_whole"]
    return {
        "suffix": suffix,
        "prefer": prefer(t.vote("move"), a["move"], suffix),
        "nearest": numbers(old["move"]),
        "ends": numbers(old["ends"]),
        **{k: numbers(new[k]) for k in ARMS},
    }


@dataclass
class Groups(Panel):
    """Record paired differences on six-token requests, including losses."""

    def pair(self, t: Trial, p: dict[str, Seq]) -> None:
        """Compare each response to the moving whole reply of Exact first."""
        n = len(t.answer) - (0 in t.answer)
        for k in (1, 2, 3, 6):
            self.n[k] += k == 1 or n >= k
        if n == 6:
            self.pages.add(t.row)
        for k, value in p.items():
            self.scores[k].add(t.row, n, t.answer, value, p["move"])


def groups(
    t: Trial, d: Record, position: str, previous: int, seen: dict[Seq, Exposure]
) -> Iterator[str]:
    """Keep the paired diagnostic sets common to all methods."""
    yield "eligible"
    yield "exact" if d["exact"] == "1" else "inexact"
    if previous != t.row:
        yield "first"
    if t.clear:
        yield "clear"
    if numbers(position)[0] < 0:
        yield "absent-P"
        if seen[t.visible[: int(d["w"])]].paragraph < 0:
            yield "both-absent"
    if 0 not in t.answer and seen[t.answer].paragraph < 0:
        yield "unseen-target"
    if numbers(d["move_vote"])[3] < 6:
        yield "inserted"


def run(split: str) -> None:
    """Confirm the post-test decomposition against the original decisions."""
    original = records(WORK / f"{split}.nearest")
    new = records(WORK / f"{split}.exact.tsv")
    panels: dict[str, Groups] = defaultdict(Groups)
    seen = exposures(split)
    previous = -1
    with (WORK / f"{split}.replay").open(encoding="utf-8") as f:
        for t, old, d, position in zip(
            trials(split, load(split)), original, new, f, strict=True
        ):
            verify(t, old, d)
            options = answers(t, old, d)
            for label in groups(t, d, position, previous, seen):
                panels[label].pair(t, options)
            previous = t.row
    print("group one two three six end_included")
    panels["eligible"].all_openings(split, 1)
    panels["clear"].all_openings(split, 2)
    print("group pages one two three six")
    print(
        "method one two three six end_included changes wins losses pages+ pages- versus Exact first Move"
    )
    for label, panel in panels.items():
        panel.show(label)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
