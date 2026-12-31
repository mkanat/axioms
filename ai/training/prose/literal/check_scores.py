"""Independently replay the pilot's literal switches, totals and paired changes."""

from __future__ import annotations

import csv
from collections import Counter
from dataclasses import dataclass, field
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.literal.audit import HORIZON, RECORD, Reply, binary

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path

    from ai.training.prose.literal.audit import Words

EXTRA = Struct("<10I")
TIES = Struct("<6I")


def choices(a: Reply, b: Reply, counts: Words, ranks: Words) -> dict[str, int]:
    """Apply the declared conditions once per ballot type."""
    result = {
        "one": a.whole,
        "one_col": a.column,
        "three": b.whole,
        "three_col": b.column,
        "two": counts[5],
        "two_col": counts[6],
        "sites": counts[8],
        "sites_col": counts[9],
        "one_tie": counts[0],
        "one_first": counts[1],
        "three_tie": counts[2],
        "three_first": counts[3],
        "short_one": ranks[0],
        "short_one_col": ranks[1],
        "short_three": ranks[3],
        "short_three_col": ranks[4],
        "priority_one": counts[0] if a.width <= 1 else ranks[2],
        "priority_three": counts[2] if b.width <= 1 else ranks[5],
    }
    gap = a.width - b.width
    for col in (True, False):
        suffix = "_col" if col else ""
        bit = 4 if col else 1
        votes = a.first_votes if col else a.votes
        shorter = b.first_votes if col else b.votes
        candidate = bool(b.width and gap and votes == 1)
        defer = candidate and gap == 1
        majority = 2 * shorter > b.sites
        lead = candidate and (gap <= 2 or bool(a.flags & bit)) and majority
        unique = candidate and (gap == 1 or bool(a.flags & bit)) and not (b.flags & bit)
        a0, b0 = result["one" + suffix], result["three" + suffix]
        a1 = result["short_one_col" if col else "priority_one"]
        b1 = result["short_three_col" if col else "priority_three"]
        result["fallback" + suffix] = b0 or a0
        result["extra" + suffix] = b0 if defer else a0
        result["majority" + suffix] = b0 if defer and majority else a0
        result["extra_short_col" if col else "extra_priority"] = b1 if defer else a1
        result["majority_short_col" if col else "majority_priority"] = (
            b1 if defer and majority else a1
        )
        result["leader" + suffix] = b1 if lead else a1
        result["distinct" + suffix] = b1 if lead or unique else a1
    return result


def reply(text: Sequence[int], p: int) -> Words:
    """Keep an earlier End and no trailing positions."""
    if not p:
        return ()
    values = tuple(text[p + 1 : p + HORIZON + 1])
    return values[: values.index(0) + 1] if 0 in values else values


@dataclass
class Paired:
    """The two primary paired outcomes on unequal widths."""

    depth: int
    seen: set[int] = field(default_factory=set)
    balance: Counter[int] = field(default_factory=Counter)
    score: Counter[str] = field(default_factory=Counter)

    def take(
        self, page: int, left: int, want: Words, before: Words, after: Words
    ) -> None:
        """Pick the first change even if its reference is too short."""
        d = self.depth
        change = before[:d] != after[:d]
        first = change and page not in self.seen
        if first:
            self.seen.add(page)
        if d > 1 and left < d:
            return
        a, b = before[:d] == want[:d], after[:d] == want[:d]
        self.balance[page] += int(b) - int(a)
        self.score.update(
            n=1,
            changed=int(change),
            before=int(a),
            after=int(b),
            gains=int(b and not a),
            losses=int(a and not b),
            first_changed=int(first),
            first_gains=int(first and b),
            first_losses=int(first and a),
        )

    def totals(self) -> Counter[str]:
        """Include one direction per page with an eligible cut."""
        self.score["pages"] = len(self.balance)
        self.score["up"] = sum(x > 0 for x in self.balance.values())
        self.score["down"] = sum(x < 0 for x in self.balance.values())
        return self.score

    def check(self, data: dict[str, str]) -> None:
        """Verify page-level directions too."""
        self.totals()
        if any(int(data[k]) != v for k, v in self.score.items()):
            raise ValueError(("Different paired result", data, self.score))


def opening(target: Path) -> Iterator[tuple[int, int, Words]]:
    """Recover each author's reply and the number of real positions available."""
    text = binary(target / "text")
    starts = binary(target / "starts")
    pages = binary(target / "pages")
    for r, start in enumerate(starts[:-1]):
        end = starts[r + 1] - 1
        for p in range(start, end):
            yield pages[r], end - p - 1, reply(text, p)


def add(
    totals: dict[str, Counter[str]],
    answer: dict[str, int],
    replies: dict[int, Words],
    n: int,
    want: Words,
) -> None:
    """Count exact runs directly through End or the required horizon."""
    for rule, origin in answer.items():
        trial = replies[origin]
        counts = totals.setdefault(rule, Counter())
        counts["n"] += 1
        counts["covered"] += int(bool(origin))
        counts["next"] += trial[:1] == want[:1]
        counts["end"] += trial == (0,)
        counts["end_correct"] += trial == want == (0,)
        counts["full"] += trial == want
        for d, key in ((2, "two"), (3, "three"), (HORIZON, "six")):
            if n >= d:
                counts[f"n{d}"] += 1
                counts[key] += trial[:d] == want[:d]


def run() -> None:
    """Compare every literal aggregate for all positions in the pilot."""
    root = ROOT / "prose" / "pilot"
    out = root / "prose" / "literal"
    train = binary(root / "links" / "index" / "text")
    data = {
        k: (out / ("dev." + k)).read_bytes() for k in ("one", "three", "extra", "ties")
    }
    totals: dict[str, Counter[str]] = {}
    paired = {"next": Paired(1), "six": Paired(HORIZON)}
    i = 0
    for page, n, want in opening(out.parent / "dev"):
        high = Reply._make(RECORD.unpack_from(data["one"], i * RECORD.size))
        low = Reply._make(RECORD.unpack_from(data["three"], i * RECORD.size))
        answer = choices(
            high,
            low,
            EXTRA.unpack_from(data["extra"], i * EXTRA.size),
            TIES.unpack_from(data["ties"], i * TIES.size),
        )
        replies = {x: reply(train, x) for x in set(answer.values())}
        add(totals, answer, replies, n, want)
        if high.width > low.width:
            paired["next"].take(
                page, n, want, replies[low.column], replies[high.column]
            )
            paired["six"].take(page, n, want, replies[low.whole], replies[high.whole])
        i += 1
    with (out / "dev.totals.tsv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if row["scope"] == "all":
                counts = totals.pop(row["rule"])
                if any(v != int(row[k]) for k, v in counts.items()):
                    raise ValueError(("Different total", row, counts))
    with (out / "dev.paired.tsv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if row["scope"] == "all" and row["group"] == "width_change":
                paired.pop(row["objective"]).check(row)
    if totals or paired:
        raise ValueError("Missing results")
    print(i, "pilot openings match all scores and primary paired changes")


if __name__ == "__main__":
    run()
