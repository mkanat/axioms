"""Compare eleven direct ballots with their unrestricted spelling equivalents."""

from __future__ import annotations

import argparse
import csv
import struct
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.align import (
    compare,
    exchange,
    ledger,
    positions,
    prepare,
    rivals,
    score,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

RULES = (
    "places",
    "bag",
    "start",
    "numbers",
    "uppercase",
    "single",
    "pair",
    "seldom",
    "anywhere",
    "origin_count",
    "positioned_singles",
)
LAYOUT = struct.Struct("<II" + "QII" * len(RULES))
ROW_LIMIT = 1 << 20
type Tape = tuple[int, ...]


def active(folder: Path, lang: str, keep: set[int]) -> dict[int, Tape]:
    """Load the public openings participating in the evaluation after choices."""
    data = compare.little(folder / "public" / lang)
    i = j = 0
    result = {}
    while i < len(data):
        k = i + 1 + data[i]
        if j in keep:
            result[j] = tuple(data[i + 1 : k])
        i = k
        j += 1
    if i != len(data) or result.keys() != keep:
        raise ValueError("Missing active paragraph")
    return result


def rank(a: int, b: int = 0, c: int = 0, d: int = 0) -> int:
    """Reserve twenty bits for the expanded rarity comparison."""
    return (a << 36) | (b << 16) | (c << 8) | d


def votes(
    en: Tape, simple: Tape, strength: dict[int, int], *, hidden: bool
) -> dict[str, int]:
    """Compute the scores by a direct intersection, including all zeroes."""
    a = rivals.Mass(rivals.project(en, hidden=hidden))
    b = rivals.Mass(rivals.project(simple, hidden=hidden))
    common = a.first.keys() & b.first.keys()
    adjacent = {x for x in a.origins & b.origins if x >= prepare.MASS}
    w, p = len(common), len(adjacent)
    single = max((strength[x] for x in common), default=0)
    pair = max((strength[x] for x in adjacent), default=0)
    both = max(single, pair)
    direct = Counter(a.first[x] - b.first[x] for x in common)
    shift = max(direct.values(), default=0)
    opening = 0
    for x, y in zip(a.raw, b.raw, strict=False):
        if not x or x != y:
            break
        opening += 1
    numbers = sum(bool(a.flags[a.first[x]] & prepare.DIGIT) for x in common)
    caps = sum(
        bool(a.flags[a.first[x]] & b.flags[b.first[x]] & prepare.UPPER) for x in common
    )
    return {
        "places": rank(w + p, both, shift, w),
        "bag": rank(w),
        "start": rank(opening),
        "numbers": rank(numbers),
        "uppercase": rank(caps),
        "single": rank(w, single, w),
        "pair": rank(p, pair, w) if p else 0,
        "seldom": rank(both, w + p, w),
        "anywhere": rank(w + p, both, w),
        "origin_count": rank(w + p, w),
        "positioned_singles": rank(w, single, shift, w),
    }


class Ballot(NamedTuple):
    """Store the top answers and the unrestricted candidate count."""

    index: int
    candidates: int
    methods: list[ledger.Decision]


def read(path: Path) -> Iterator[Ballot]:
    """Read the three fields of each full-inventory choice."""
    for record in LAYOUT.iter_unpack(path.read_bytes()):
        methods = [
            ledger.Decision(*record[i : i + 3]) for i in range(2, len(record), 3)
        ]
        yield Ballot(int(record[0]), int(record[1]), methods)


@dataclass(slots=True)
class Totals:
    """Track the extra opportunities and their effects on previously reachable rows."""

    n: int = 0
    alternatives: int = 0
    before: int = 0
    after: int = 0
    admitted: int = 0
    attempted: int = 0
    ties: int = 0
    split_credit: float = 0
    unique: int = 0
    unique_hit: int = 0
    gain: int = 0
    gain_omitted: int = 0
    loss: int = 0

    def add(
        self,
        previous: int,
        entry: tuple[ledger.Decision, int, int],
        gold: int,
        *,
        omitted: bool,
    ) -> None:
        """Require the target and the recorded decision to agree at the winning score."""
        choice, truth, candidates = entry
        new = gold == choice.row
        high = truth > 0 and truth == choice.rank
        absent = not new and high and choice.ties == 1
        if truth > choice.rank or (new and not high) or absent:
            raise ValueError("Full rank disagrees with candidate")
        self.n += 1
        self.alternatives += candidates
        self.before += previous == gold
        self.after += new
        self.admitted += truth > 0
        self.attempted += choice.rank > 0
        self.ties += choice.ties > 1
        if high:
            self.split_credit += 1 / choice.ties
        self.unique += choice.ties == 1
        self.unique_hit += choice.ties == 1 and new
        self.gain += new and previous != gold
        self.gain_omitted += new and omitted
        self.loss += not new and previous == gold


type Results = defaultdict[tuple[str, str, str, str], Totals]


def support(path: Path) -> dict[int, int]:
    """Unpack the saved frequencies without using a pairing key."""
    return {
        x // ROW_LIMIT: x % ROW_LIMIT for x in memoryview(path.read_bytes()).cast("Q")
    }


def grade(folder: Path, mode: str, part: str, result: Results) -> None:
    """Reconstruct gold positions from their own articles only after the published answers."""
    book = ledger.Book(folder, mode)
    mask = {j for j, name in enumerate(book.names["simple"]) if name.part == part}
    answer = score.pairs(folder)
    s = active(folder, "simple", mask)
    en = active(folder, "en", {answer[j] for j in mask})
    old = compare.little(folder / "key" / f"{mode}.truth")
    path = folder / "unrestricted"
    incidence = support(path / f"{mode}.support")
    seen: set[int] = set()
    for record in read(path / mode):
        j = record.index
        seen.add(j)
        i = answer[j]
        name = book.names["simple"][j]
        true = votes(en[i], s[j], incidence, hidden=mode == "hidden")
        omitted = not old[j * len(ledger.METHODS)]
        for method, decision in zip(RULES, record.methods, strict=True):
            previous = ledger.request(
                book.votes["simple"], j, ledger.METHODS.index(method)
            )
            for label in ("all", "omitted" if omitted else "available"):
                result[(mode, name.cohort, label, method)].add(
                    previous.row,
                    (decision, true[method], record.candidates),
                    i,
                    omitted=omitted,
                )
    if seen != mask:
        raise ValueError("Wrong question roster")


def run(part: str, work: Path = prepare.WORK, data: Path = prepare.DATA) -> None:
    """Evaluate both representations against the entire ordinary English pile."""
    folder = work / part
    mask = folder / "full-mask"
    mask.write_bytes(positions.active(data, part))
    exchange.issue(
        folder, [mask], prepare.compile_program("unrestricted", work), "unrestricted"
    )
    compare.check(folder, "unrestricted")
    results: Results = defaultdict(Totals)
    for mode in ("visible", "hidden"):
        grade(folder, mode, part, results)
    with (folder / "unrestricted.tsv").open("w", encoding="utf-8") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(["projection", "cohort", "group", "rule", *asdict(Totals())])
        for name, row in sorted(results.items()):
            if row.after - row.before != row.gain - row.loss:
                raise ValueError("Invalid change count")
            row.split_credit = round(row.split_credit, 8)
            writer.writerow([*name, *asdict(row).values()])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=prepare.PARTS[1:])
    run(parser.parse_args().part)
