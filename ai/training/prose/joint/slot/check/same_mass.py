"""Compare supported and missing positions for identical candidate spellings."""

from __future__ import annotations

import argparse
import csv
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.joint.slot.check.pilot import WORK
from ai.training.prose.joint.slot.check.signed import Scores, offers
from ai.training.prose.run import home

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.prose.joint.slot.check.signed import Offer

FORMAT = Struct("<9I")
METHODS = ("exact", "other")
GROUPS = ("f_d", "f_d_u", "f_d_z")


class Record(NamedTuple):
    """One qualification in the two principal signed-position groups."""

    i: int
    method: int
    article: int
    f: int
    d: int
    u: int
    z: int
    positive: int
    answer: int

    def group(self, hold: str) -> tuple[int, int, int]:
        """Restrict to one of the three stated comparisons."""
        extra = {"f_d": 0, "f_d_u": self.u, "f_d_z": self.z}
        return self.f, self.d, extra[hold]


def diagnostic(scores: Scores, offer: Offer) -> Record | None:
    """Retain only the two signed groups. Encode F, Z or neither as outcome."""
    if offer.method not in METHODS:
        return None
    ok = "primary_supported" in offer.keys
    if not ok and "primary_missing" not in offer.keys:
        return None
    row = bisect_right(scores.starts, offer.i) - 1
    at = offer.i + row + 3
    u, truth = scores.text[at - 1 : at + 1]
    outcome = 1 if truth == offer.f else 2 if truth == offer.z else 0
    return Record(
        offer.i,
        METHODS.index(offer.method),
        scores.pages[row],
        offer.f,
        offer.d,
        u,
        offer.z,
        int(ok),
        outcome,
    )


def report(name: str) -> None:
    """Write the signed report and this diagnostic in the very same pass."""
    scores = Scores(name, home(pilot=name == "pilot"))
    with TemporaryDirectory(dir=WORK) as tmp:
        ledger = Path(tmp) / f"{name}.conditions"
        with ledger.open("wb") as file:
            for case in offers(name):
                scores.include(case)
                if row := diagnostic(scores, case):
                    file.write(FORMAT.pack(*row))
        result = Path(tmp) / f"{name}.signed.tsv"
        scores.save(result)
        result.replace(WORK / result.name)
        ledger.replace(WORK / ledger.name)


@dataclass(slots=True)
class Side:
    """Keep the number of openings and the two mutually exclusive successes."""

    n: int = 0
    f: int = 0
    z: int = 0


@dataclass(slots=True)
class Comparison:
    """A single candidate and distance, optionally conditioned on U or Z."""

    last: int = -1
    support: Side = field(default_factory=Side)
    missing: Side = field(default_factory=Side)

    def add(self, item: Record) -> None:
        """Take only the first opening for this article, before choosing a side."""
        if item.article < self.last:
            raise ValueError("Out-of-order articles")
        if item.article == self.last:
            return
        self.last = item.article
        group = self.support if item.positive else self.missing
        group.n += 1
        group.f += item.answer == 1
        group.z += item.answer == 2

    def count(self, totals: Counter[str]) -> None:
        """Measure all cross-article pairs by products of the marginal counts."""
        a, b = self.support, self.missing
        totals["kept_supported"] += a.n
        totals["kept_missing"] += b.n
        if not a.n or not b.n:
            return
        totals["matched_groups"] += 1
        totals["supported"] += a.n
        totals["missing"] += b.n
        totals["pairs"] += a.n * b.n
        totals["largest"] = max(totals["largest"], a.n * b.n)
        for name, x, y in (
            ("f", a.f, b.f),
            ("z", a.z, b.z),
            ("net", a.f - a.z, b.f - b.z),
        ):
            if name != "net":
                totals[name + "_supported"] += x
                totals[name + "_missing"] += y
                totals[name + "_up_pairs"] += x * (b.n - y)
                totals[name + "_down_pairs"] += y * (a.n - x)
            totals[name + "_up"] += x * b.n > y * a.n
            totals[name + "_down"] += x * b.n < y * a.n


def collect(items: Iterable[Record], hold: str) -> Counter[str]:
    """Count the retained subset as well as the raw and matched populations."""
    sets: dict[tuple[int, int, int], Comparison] = {}
    totals: Counter[str] = Counter()
    for item in items:
        totals["raw_supported" if item.positive else "raw_missing"] += 1
        sets.setdefault(item.group(hold), Comparison()).add(item)
    totals["groups"] = len(sets)
    for group in sets.values():
        group.count(totals)
    return totals


def items(path: Path, method: str) -> Iterator[Record]:
    """Read only the compact diagnostics from the existing score run."""
    with path.open("rb") as f:
        while data := f.read(FORMAT.size):
            r = Record(*FORMAT.unpack(data))
            if METHODS[r.method] == method:
                yield r


def run(name: str) -> None:
    """Use the same diagnostic file for all six comparisons."""
    ledger = WORK / f"{name}.conditions"
    fields = [
        "raw_supported",
        "raw_missing",
        "groups",
        "kept_supported",
        "kept_missing",
        "matched_groups",
        "supported",
        "missing",
        "pairs",
        "largest",
        "f_supported",
        "f_missing",
        "f_up_pairs",
        "f_down_pairs",
        "f_up",
        "f_down",
        "z_supported",
        "z_missing",
        "z_up_pairs",
        "z_down_pairs",
        "z_up",
        "z_down",
        "net_up",
        "net_down",
    ]
    dest = WORK / f"{name}.matching.tsv"
    with dest.open("w", encoding="ascii", newline="") as file:
        writer = csv.writer(file, delimiter="\t", lineterminator="\n")
        writer.writerow(["method", "hold", *fields])
        for method in METHODS:
            for hold in GROUPS:
                result = collect(items(ledger, method), hold)
                writer.writerow([method, hold, *(result[k] for k in fields)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("report", "match"))
    parser.add_argument("partition", choices=("pilot", "dev", "test"))
    args = parser.parse_args()
    if args.action == "report":
        report(args.partition)
    else:
        run(args.partition)
