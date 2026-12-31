"""Choose article openings by fixed independent draws before reading any answers."""

from __future__ import annotations

import argparse
import hashlib
from bisect import bisect_right
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.prose.returns.fixed.run import LEDGER
from ai.training.prose.run import home

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

GROUPS = ("random", "dispute", "move")
CHOICE = 2


class Opening(NamedTuple):
    """Index of the prompt, article ordinal, paragraph ordinal and number visible."""

    n: int
    page: int
    row: int
    cut: int


def draw(domain: str, page: int, size: int) -> int:
    """Choose within a count or make the same partition assignment each time."""
    value = hashlib.sha256(f"free.prose.{domain}.{page}".encode()).digest()
    return int.from_bytes(value, "little") % size


def partition(page: int) -> str:
    """Assign each page to at most one panel before checking for a disagreement."""
    q = draw("article", page, 32)
    if q < 4:
        return "random"
    if q < 8:
        return "move"
    return "dispute" if q < 10 else ""


def pairs(path: Path) -> Iterator[tuple[int, tuple[int, ...]]]:
    """Read a sequence of changed votes."""
    with path.open("rb") as f:
        for block in iter(lambda: f.read(32768 * LEDGER.size), b""):
            for row in LEDGER.iter_unpack(block):
                yield row[0], row[1:]


def eligible(base: Path, split: str, *, pilot: bool) -> Iterator[tuple[int, bool]]:
    """Choose when the six reply differs from the default. No scoring table is used."""
    folder = base / "prose" / "combined"
    marks = (folder / f"{split}.six.decisions").read_bytes()
    kind = "short" if pilot else "strong"
    literal = iter(pairs(base / "prose" / "literal" / f"{split}.{kind}_six"))
    other, reply = next(literal, (len(marks), ()))
    for n, answer in pairs(folder / f"{split}.six"):
        if marks[n] == 1:
            continue
        while other < n:
            other, reply = next(literal, (len(marks), ()))
        if other != n or reply != answer:
            yield n, marks[n] == CHOICE


def choose(base: Path, split: str, *, pilot: bool) -> dict[str, list[Opening]]:
    """Select on whole articles. A short paragraph stays in the sample."""
    given = base / "prose" / split
    pages = memoryview(mapped(given / "pages")).cast("I")
    starts = memoryview(mapped(given / "starts")).cast("I")
    begin = [x - r - 2 for r, x in enumerate(starts)]
    groups = {g: list[Opening]() for g in GROUPS}

    def at(n: int) -> Opening:
        r = bisect_right(begin, n) - 1
        return Opening(n, pages[r], r, n - begin[r] + 1)

    for r, page in enumerate(pages):
        if r and pages[r - 1] == page:
            continue
        if pilot or partition(page) == "random":
            stop = begin[bisect_right(pages, page)]
            groups["random"].append(at(begin[r] + draw("any", page, stop - begin[r])))
    choices: dict[tuple[int, str], list[int]] = defaultdict(list)
    for n, move in eligible(base, split, pilot=pilot):
        page = pages[bisect_right(begin, n) - 1]
        group = partition(page)
        if (pilot or (move and group == "move")) and move:
            choices[(page, "move")].append(n)
        if pilot or group == "dispute":
            choices[(page, "dispute")].append(n)
    for (page, group), ids in sorted(choices.items()):
        groups[group].append(at(ids[draw(group, page, len(ids))]))
    return groups


def read(path: Path) -> Iterator[Opening]:
    """Read only the addresses of the prompts."""
    with path.open(encoding="ascii") as f:
        for line in f:
            yield Opening(*map(int, line.split()))


def write(path: Path, openings: Iterable[Opening]) -> None:
    """Publish the opening addresses, one per selected article."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="ascii") as f:
        for q in openings:
            print(*q, sep="\t", file=f)


def run(split: str, *, pilot: bool) -> None:
    """Keep the rehearsal separate from both full draws."""
    base = home(pilot=pilot)
    for group, openings in choose(base, split, pilot=pilot).items():
        path = base / "prose" / "free" / split / group / "openings.tsv"
        write(path, openings)
        if list(read(path)) != openings:
            raise ValueError("Incomplete publication")
        print(path, len(openings))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Use dev only for pilot")
    run(args.split, pilot=args.pilot)
