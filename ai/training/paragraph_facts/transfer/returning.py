"""Move to the other side of the learned intervening symbol, then move back."""

from __future__ import annotations

import argparse
from array import array
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.paragraph_facts.transfer.clauses import seeds as clause_seeds
from ai.training.paragraph_facts.transfer.discover import FOLDER
from ai.training.paragraph_facts.transfer.pairs import SOURCE

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

LIMIT = 3
UNSEEN = 255
BASES = ("prompt", "clause")


def columns(source: str) -> Path:
    """Keep separate results for differently established initial occupants."""
    return FOLDER / f"{source}-rounds.tsv"


def middle(source: str) -> Path:
    """Locate the ranked intervening symbols for one set of initial positions."""
    return FOLDER / f"{source}-middle.tsv"


def direct() -> dict[str, set[str]]:
    """Load first discoveries and the alternative endings."""
    result: dict[str, set[str]] = defaultdict(set)
    with (FOLDER / "occupants.tsv").open(encoding="utf-8") as stream:
        for line in stream:
            task, name, _ = line.rstrip("\n").split("\t")
            result[task].add(name)
    return result


def records(path: Path) -> Iterator[tuple[int, str, str, str]]:
    """Stream only first visits within each page."""
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            page, first, mid, last = line.rstrip("\n").split("\t")
            yield int(page), first, mid, last


def connectors(path: Path, firsts: set[str]) -> list[tuple[str, int]]:
    """Keep one vote per page per intervening Mass following a known occupant."""
    counts: Counter[str] = Counter()
    latest: dict[str, int] = {}
    for page, first, mid, _ in records(path):
        if first in firsts and latest.get(mid) != page:
            counts[mid] += 1
            latest[mid] = page
    return sorted(counts.items(), key=lambda p: (-p[1], p[0]))


class Evidence(NamedTuple):
    """Parallel tables of page and name positions for one connector."""

    pages: array[int]
    firsts: array[int]
    lasts: array[int]

    def displace(self) -> Evidence:
        """Rotate the last name by half the observations without changing counts."""
        cut = len(self.lasts) // 2
        return Evidence(self.pages, self.firsts, self.lasts[cut:] + self.lasts[:cut])


def aligned(path: Path, mid: str, names: dict[str, int]) -> Evidence:
    """Give names a common identifier in their two possible positions."""
    rows = Evidence(array("I"), array("I"), array("I"))
    for page, a, symbol, b in records(path):
        if symbol == mid:
            rows.pages.append(page)
            rows.firsts.append(names.setdefault(a, len(names)))
            rows.lasts.append(names.setdefault(b, len(names)))
    return rows


class Rounds(NamedTuple):
    """Record the first visit to each position. Further visits add no support."""

    first: bytearray
    last: bytearray


def outward(rows: Evidence, marks: Rounds, step: int) -> None:
    """Require at least two different prior names across at least two pages."""
    n = len(marks.first)
    first_page = array("I", [0]) * n
    first_name = array("I", [0]) * n
    diverse = bytearray(n)
    a, b = marks
    for page, u, v in zip(*rows, strict=True):
        if a[u] >= step or b[v] != UNSEEN:
            continue
        if not first_page[v]:
            first_page[v] = page
            first_name[v] = u
        else:
            if u != first_name[v]:
                diverse[v] = 1
            if diverse[v] and page != first_page[v]:
                b[v] = step


def back(rows: Evidence, marks: Rounds, step: int) -> None:
    """Return to a first name supported on at least two different pages."""
    first_page = array("I", [0]) * len(marks.first)
    a, b = marks
    for page, u, v in zip(*rows, strict=True):
        if b[v] > step or a[u] != UNSEEN:
            continue
        if not first_page[u]:
            first_page[u] = page
        elif page != first_page[u]:
            a[u] = step


def visits(rows: Evidence, initial: bytearray) -> Rounds:
    """Do three complete passes, without reusing new names in the same half pass."""
    result = Rounds(initial.copy(), bytearray([UNSEEN]) * len(initial))
    for step in range(1, LIMIT + 1):
        outward(rows, result, step)
        back(rows, result, step)
        print(step, result.first.count(step), result.last.count(step), flush=True)
    return result


def learn(source: str) -> None:
    """Compare repeated changes of origin with a frequency-preserving displacement."""
    seeds = direct()["prompt"] if source == "prompt" else clause_seeds()
    print(source, len(seeds), "initial names", flush=True)
    names = {name: i for i, name in enumerate(sorted(seeds))}
    table = connectors(SOURCE, seeds)
    print("intervening symbols", table[:8], flush=True)
    with middle(source).open("w", encoding="utf-8") as stream:
        for symbol, count in table:
            print(symbol, count, sep="\t", file=stream)
    rows = aligned(SOURCE, table[0][0], names)
    print(len(rows.pages), "observations", len(names), "distinct names", flush=True)
    known = bytearray(len(seeds)) + bytearray([UNSEEN]) * (len(names) - len(seeds))
    real = visits(rows, known)
    shifted = visits(rows.displace(), known)
    with columns(source).open("w", encoding="utf-8") as stream:
        for name, i in names.items():
            values = [x[i] for x in (*real, *shifted)]
            if min(values) != UNSEEN:
                print(name, *values, sep="\t", file=stream)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=BASES)
    learn(parser.parse_args().source)
