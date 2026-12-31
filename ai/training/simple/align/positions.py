"""Compare placement among candidates with equal shared spelling inventories."""

from __future__ import annotations

import argparse
import csv
import hashlib
import struct
import subprocess
from collections import defaultdict
from dataclasses import asdict, dataclass
from itertools import groupby
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.align import ledger, prepare, score

if TYPE_CHECKING:
    from collections.abc import Iterator

LAYOUT = struct.Struct("<5I12B4H")
PROJECTIONS = ("visible", "hidden")
PANELS = (
    "first_differs",
    "different_starts",
    "no_six",
    "unmarked",
    "separate",
    "separate_unmarked",
)


class Record(NamedTuple):
    """One candidate and all independent controls, in positions.cpp field order."""

    question: int
    answer: int
    begin: int
    middle: int
    end: int
    total: int
    capitals: int
    digits: int
    prefix: int
    length: int
    visible: int
    words: int
    pairs: int
    rarity: int
    shift: int
    reflected: int
    adjacent: int
    order: int
    near: int
    signed_near: int
    reverse_near: int

    def primary(self) -> int:
        """Reconstruct the original main vote for checking against the paired ledger."""
        return (
            ((self.words + self.pairs) << 24)
            | (self.rarity << 16)
            | (self.shift << 8)
            | self.total
        )

    def values(self) -> dict[str, int]:
        """Only the query-conditioned intersections are held fixed in the main group."""
        return {
            "places": self.primary(),
            "length": self.length,
            "visible": self.visible,
            "origins": self.words + self.pairs,
            "shift": self.shift,
            "reflected": self.reflected,
            "adjacent": self.adjacent,
            "near": self.near,
            "order": self.order,
            "opposite_order": self.total * (self.total - 1) // 2 - self.order,
            "signed_near": self.signed_near,
            "reverse_near": self.reverse_near,
        }


def active(data: Path, part: str, language: str = "simple") -> bytes:
    """Identify question positions from the two row counts and the public shuffle."""

    def size(p: str) -> int:
        n = 0
        for source in (data, data / "different"):
            with (source / f"{p}.{language}.txt").open("rb") as f:
                n += sum(1 for _ in f)
        return n

    n = size("train")
    indices = sorted(range(n + size(part)), key=lambda i: prepare.order(language, i, 0))
    return bytes(int(i >= n) for i in indices)


def write(folder: Path, mask: bytes, program: Path) -> None:
    """Run both projections without supplying any answer labels."""
    out = folder / "positions"
    out.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=out) as temp:
        p = Path(temp)
        (p / "active").write_bytes(mask)
        subprocess.run([program, folder / "public", p / "active", p], check=True)
        with (p / "results.sha256").open("w", encoding="ascii") as f:
            for part in ("active", *PROJECTIONS):
                with (p / part).open("rb") as source:
                    code = hashlib.file_digest(source, "sha256").hexdigest()
                print(code, out / part, sep="  ", file=f)
        for file in p.iterdir():
            file.replace(out / file.name)


def stream(path: Path) -> Iterator[Record]:
    """Read in aligned blocks in the order in which candidates were made."""
    with path.open("rb") as f:
        while block := f.read(LAYOUT.size * 8192):
            for row in LAYOUT.iter_unpack(block):
                yield Record(*row)


def sets(
    true: Record, items: list[Record], groups: tuple[str, ...]
) -> Iterator[tuple[str, list[Record]]]:
    """Keep the query and labels fixed, including every eligible rival in each comparison."""
    if true.total < 2 or not true.words:
        return
    eligible = [
        x for x in items if x.answer != true.answer and x.words and x[5:9] == true[5:9]
    ]
    if not eligible:
        return
    yield "counts", eligible
    same = [x for x in eligible if x[2:5] == true[2:5]]
    if not same:
        return
    yield "spelling", same
    if true.total >= 3:
        yield "three", same
    for name, field in (
        ("length", slice(9, 10)),
        ("visible", slice(10, 11)),
        ("origins", slice(11, 14)),
    ):
        if rest := [x for x in same if x[field] == true[field]]:
            yield name, rest
    for label in PANELS:
        if label in groups:
            yield label, same


@dataclass(slots=True)
class Totals:
    """The counter for one projection, cohort, eligibility group and placement rule."""

    n: int = 0
    rivals: int = 0
    wins: int = 0
    ties_at_top: int = 0
    all_tie: int = 0
    credit: float = 0
    chance: float = 0
    pair_credit: float = 0
    above_reflected: float = 0
    below_reflected: float = 0

    def add(self, gold: int, others: list[int], control: float) -> None:
        """Compare one right answer to a nonempty list with tie-neutral credit."""
        size = len(others)
        above = sum(gold > x for x in others)
        same = others.count(gold)
        top = above + same == size
        credit = 1 / (same + 1) if top else 0
        self.n += 1
        self.rivals += size
        self.wins += top and not same
        self.ties_at_top += top and bool(same)
        self.all_tie += same == size
        self.credit += credit
        self.chance += 1 / (size + 1)
        self.pair_credit += (above + 0.5 * same) / size
        self.above_reflected += max(credit - control, 0)
        self.below_reflected += max(control - credit, 0)


type Results = defaultdict[tuple[str, str, str, str], Totals]


def evaluate(
    true: Record,
    items: list[Record],
    panel: tuple[str, str],
    groups: tuple[str, ...],
    result: Results,
) -> None:
    """Retain every eligible question independently of the resulting score."""
    for label, others in sets(true, items, groups):
        m = max(o.reflected for o in others)
        control = (
            1 / (1 + sum(o.reflected == true.reflected for o in others))
            if m <= true.reflected
            else 0
        )
        answers = [o.values() for o in others]
        for rule, x in true.values().items():
            result[(*panel, label, rule)].add(x, [a[rule] for a in answers], control)


def question(item: Record) -> int:
    """Group the ordered stream by the proposed question."""
    return item.question


def grade(
    folder: Path,
    mode: str,
    panels: dict[prepare.Name, tuple[str, ...]],
    result: Results,
) -> None:
    """Reconcile all proposals against the previously saved full ledger before grading."""
    path = folder / "positions"
    book = ledger.Book(folder, mode)
    answer = score.pairs(folder)
    mask = (path / "active").read_bytes()
    required = {j for j, name in enumerate(book.names["simple"]) if name in panels}
    if required != {j for j, x in enumerate(mask) if x}:
        raise ValueError("Unexpected active questions")
    base = book.votes["simple"]
    seen = 0
    for j, cases in groupby(stream(path / mode), key=question):
        choices = list(cases)
        if j not in required or len(choices) != base[(j + 1) * ledger.FIELDS - 1]:
            raise ValueError("Incorrect proposal set size")
        seen += len(choices)
        first = ledger.request(base, j, 0)
        if first.rank != max(x.primary() for x in choices):
            raise ValueError("Direct scores changed")
        winners = [x.answer for x in choices if x.primary() == first.rank]
        if min(winners) != first.row or len(winners) != first.ties:
            raise ValueError("Direct selection changed")
        true = next((x for x in choices if x.answer == answer[j]), None)
        if true is not None:
            name = book.names["simple"][j]
            evaluate(true, choices, (mode, name.cohort), panels[name], result)
    if seen != sum(base[(j + 1) * ledger.FIELDS - 1] for j in required):
        raise ValueError("Missing proposals")


def report(folder: Path, panels: dict[prepare.Name, tuple[str, ...]]) -> None:
    """Export totals, retaining enough precision for comparisons within a group."""
    results: Results = defaultdict(Totals)
    for mode in PROJECTIONS:
        grade(folder, mode, panels, results)
    with (folder / "positions.tsv").open("w", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["projection", "cohort", "condition", "rule", *asdict(Totals())])
        for key, total in sorted(results.items()):
            w.writerow([*key, *(round(x, 8) for x in asdict(total).values())])


def run(part: str, work: Path = prepare.WORK, data: Path = prepare.DATA) -> None:
    """Store decisions before computing the candidate-matched subsets."""
    folder = work / part
    write(folder, active(data, part), prepare.compile_program("positions", work))
    report(folder, score.inputs(part, data))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=prepare.PARTS[1:])
    run(parser.parse_args().part)
