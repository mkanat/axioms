"""Compare retaining an exchange with choosing again after the initial six."""

from __future__ import annotations

import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.combined.checks.report import numbers, rows
from ai.training.prose.combined.checks.run import Trial

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.combined.checks.report import Row


def successful(records: Iterator[Row]) -> dict[int, Row]:
    """Extract all exact sixes absent from T, E and P in the independent runs."""
    matched = {}
    for r in records:
        number = int(r["number"])
        n = int(r["combined_whole_6"].split(".")[0])
        if n >= 6 and all(int(r[k]) < 6 for k in ("training", "earlier", "prefix")):
            if number in matched:
                raise ValueError("Repeated chain")
            matched[number] = r
    return matched


class Prefixes(NamedTuple):
    """Position of the first error or twelve if still matching then."""

    restart: int
    finish: int
    following: int
    fixed: int


class Reopen:
    """Query the whole writer only after an exact match on every earlier position."""

    def __init__(self, t: Trial) -> None:
        """Read the independently reconstructed and verified whole answers."""
        self.sparse = numbers(t.work / "replay.six")
        self.keys = self.sparse[::7]
        self.one = numbers(t.home / "prose" / "literal" / f"{t.split}.one")[3::8]
        self.train = numbers(t.home / "links" / "index" / "text")
        self.starts = numbers(t.inputs / "starts")
        self.text = numbers(t.inputs / "text")

    def ballot(self, number: int) -> memoryview[int]:
        """Recover the next whole offer without discarding leading End."""
        k = bisect_left(self.keys, number)
        if k < len(self.keys) and self.keys[k] == number:
            return self.sparse[7 * k + 1 : 7 * k + 7]
        last = self.one[number]
        if last:
            return self.train[last + 1 : last + 7]
        return self.train[0:0]

    def extend(self, r: Row, length: int) -> int:
        """Compare a single new vote after keeping at least the first six Masses."""
        exact = int(r["moved_equal"])
        if exact < length or length >= 12:
            return exact
        if int(r["available"]) < length:
            if exact != 12:
                raise ValueError("Unmatched earlier End")
            return 12
        q = int(r["cut"]) + length
        pos = q + int(r["row"]) + 3
        ballot = self.ballot(q)
        if not ballot:
            return length
        for j, word in enumerate(ballot, start=length):
            if j >= 12:
                break
            if self.text[pos] != word:
                return j
            if not word:
                return 12
            pos += 1
        return 12

    def compare(self, r: Row, independent: dict[int, Row] | None) -> Prefixes:
        """Verify every shared +6 opening and both possible continuation endpoints."""
        cut, row = int(r["cut"]), int(r["row"])
        end_x = int(r["h"]) + int(r["w"])
        result = Prefixes(
            self.extend(r, 6),
            self.extend(r, max(6, end_x)),
            self.extend(r, max(6, end_x + 1)),
            int(r["moved_equal"]),
        )
        if independent is not None and int(r["exact"]):
            check = independent.pop(cut)
            n, reason = map(int, check["combined_whole_6"].split("."))
            expected = 12 if reason == 4 else min(12, n)
            if (
                r["page"] != check["page"]
                or row != int(check["row"])
                or cut + row + 3 - self.starts[row] != int(check["visible"])
                or result.restart != expected
            ):
                raise ValueError((r, check, result))
        return result


def group(r: Row, *, first: bool) -> Iterator[str]:
    """Label starts using only observations at the initial cut except for exact."""
    yield "all"
    if first:
        yield "first"
    if int(r["exact"]):
        yield "exact"
        yield "exact_" + r["source"]
        end = int(r["h"]) + int(r["w"])
        yield (
            "exact_inside"
            if end < 6
            else "exact_boundary"
            if end == 6
            else "exact_partial"
        )
        yield "exact_equal" if r["w"] == r["v"] else "exact_unequal"
        if first:
            yield "exact_first"
        if int(r["clear"]):
            yield "exact_clear"


@dataclass(slots=True)
class Comparison:
    """Count effects against the same reopening on matched requests."""

    n: int = 0
    old: int = 0
    new: int = 0
    up: int = 0
    down: int = 0
    by_page: Counter[int] = field(default_factory=Counter)

    def add(self, page: int, baseline: int, other: int, goal: int) -> None:
        """Count exact prefixes and pair all effects on one article."""
        before = int(baseline >= goal)
        after = int(other >= goal)
        self.n += 1
        self.old += before
        self.new += after
        self.up += after and not before
        self.down += before and not after
        self.by_page[page] += after - before

    def totals(self) -> tuple[int, ...]:
        """Report article signs and the net change outside the best article."""
        values = self.by_page.values()
        return (
            self.n,
            self.old,
            self.new,
            self.up,
            self.down,
            len(values),
            sum(v > 0 for v in values),
            sum(v < 0 for v in values),
            self.new - self.old - max(0, max(values, default=0)),
        )


def run(t: Trial, reference: Path | None) -> None:
    """Match all receipts and report scores including and excluding early End."""
    result: defaultdict[tuple[str, str, str], Comparison] = defaultdict(Comparison)
    lookup = Reopen(t)
    events = successful(rows(reference)) if reference else None
    last = -1
    verified = len(events) if events is not None else None
    for r in rows(t.work / "flanks.tsv"):
        sizes = lookup.compare(r, events)
        page = int(r["page"])
        for label in group(r, first=page != last):
            for goal in (7, 12):
                tests = ["through_" + str(goal)]
                if goal <= int(r["available"]):
                    tests.append(str(goal))
                for key in tests:
                    for k, count in enumerate(sizes[1:], start=1):
                        name = Prefixes._fields[k]
                        result[(label, key, name)].add(page, sizes.restart, count, goal)
        last = page
    if events:
        raise ValueError("Missing independent events")
    with (t.work / "chains.tsv").open("w", encoding="ascii") as f:
        print(
            "group\tlength\tmethod\tn\trestart\tafter\tgains\tlosses\tpages\tup\tdown\twithout_best",
            file=f,
        )
        for key, item in sorted(result.items()):
            print(*key, *item.totals(), sep="\t", file=f)
    if verified is not None:
        print(verified, "exact new starts checked against the independent chains")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    trial = Trial(args.split, args.pilot)
    run(
        trial,
        trial.work.parent.parent / "chains" / trial.work.name / "events.tsv",
    )
