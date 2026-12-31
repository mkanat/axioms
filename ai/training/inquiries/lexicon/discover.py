"""Read questions and passages, learn lexical alignments and publish counts."""

from __future__ import annotations

import argparse
import csv
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.inquiries.data import training
from ai.training.inquiries.lexicon.elections import (
    Ledger,
    elect,
    evidence,
    literal,
    pool,
    second,
    third,
)
from ai.training.inquiries.lexicon.observations import GROUPS, Bank, observe, unplaced
from ai.training.inquiries.lexicon.read import STOCK, TURNS, Support, table

if TYPE_CHECKING:
    from ai.training.inquiries.lexicon.observations import Families, Origins

CONTROLS = (
    "topic",
    "reverse",
    "farther",
    "wider",
    "both",
    "left",
    "right",
    "count",
    "single",
    "three",
    "five",
    "reuse",
    "rotated_seed",
)
NAMES = (*TURNS, *CONTROLS)


def publish(folder: Path, name: str, rows: list[Support]) -> None:
    """Record a complete one-to-one table in spelling order."""
    with (folder / (name + ".tsv")).open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(("question", "passage", "N", "A", "B"))
        writer.writerows(rows)
    if table(name, folder) != rows:
        raise ValueError("Different table after writing")


def record(
    bank: Bank,
    folder: Path,
    name: str,
    data: Ledger,
    elected: Origins | None = None,
) -> Origins:
    """Report every elected pair together with its evidence."""
    winners = elect(data) if elected is None else elected
    answers = sorted(
        Support(bank.terms[x], bank.terms[winners[x]], n, a, b)
        for x, (n, a, b) in evidence(data, winners).items()
    )
    publish(folder, name, answers)
    print(name, len(data.votes), len(answers), flush=True)
    return winners


def recurrent(bank: Bank, folder: Path, *, controls: bool) -> None:
    """Build all the primary inventories from disjoint groups of paragraphs."""
    counts = literal(bank)
    first = pool(bank, counts)
    root = record(bank, folder, "first", first)
    second_origins = second(bank, counts)
    third_origins = third(bank, counts)

    def reapply(name: str, origins: Families) -> None:
        current = observe(bank, GROUPS, origins)
        if not current >= first.votes:
            raise ValueError("Lost observed matching positions")
        data = Ledger(first.offered, first.available, current)
        record(bank, folder, name, data)

    reapply("second", second_origins)
    reapply("third", third_origins)
    if controls:
        record(bank, folder, "count", first, elect(first, raw=True))
        record(bank, folder, "single", first, elect(first, 1))
        record(bank, folder, "three", first, elect(first, 3))
        record(bank, folder, "five", first, elect(first, 5))
        reapply("reuse", dict.fromkeys(GROUPS, root))
        reapply(
            "rotated_seed", {g: rotated(bank, t) for g, t in second_origins.items()}
        )


def rotated(bank: Bank, prior: Origins) -> Origins:
    """Keep the same spelling inventories at the two ends but rotate their pairing."""
    order = sorted(prior, key=lambda x: bank.terms[x])
    if len(order) < 2:
        return {}
    return {
        x: prior[y]
        for x, y in zip(order, order[1:] + order[:1], strict=True)
        if x != prior[y]
    }


def comparisons(bank: Bank, folder: Path) -> None:
    """Repeat the initial election after changing which positions can be aligned."""
    a, b = bank.margins()
    for mode in ("reverse", "farther", "wider", "both", "left", "right"):
        record(bank, folder, mode, Ledger(a, b, observe(bank, GROUPS, {}, mode)))
    record(bank, folder, "topic", Ledger(a, b, unplaced(bank)))


def train(bank: Bank, folder: Path, *, controls: bool = True) -> None:
    """Prepare only training information. Never open held-out questions."""
    folder.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=folder) as scratch:
        stage = Path(scratch)
        recurrent(bank, stage, controls=controls)
        if controls:
            comparisons(bank, stage)
        manifest = "stock.sha256" if controls else "main.sha256"
        with (stage / manifest).open("w", encoding="utf-8") as f:
            for name in NAMES if controls else TURNS:
                path = stage / (name + ".tsv")
                target = folder / path.name
                if target.exists() and path.read_bytes() != target.read_bytes():
                    raise ValueError(f"Conflicting inventory {target}")
                path.replace(target)
                print(
                    hashlib.sha256(target.read_bytes()).hexdigest(),
                    target,
                    sep="  ",
                    file=f,
                )
        (stage / manifest).replace(folder / manifest)


def bank_from_training() -> Bank:
    """Build an observation record of the visible rows of this corpus only."""
    bank = Bank()
    bank.build(x.prompt for x in training())
    return bank


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--main",
        action="store_true",
        help="Build only first, second and third inventories",
    )
    args = parser.parse_args()
    train(bank_from_training(), STOCK, controls=not args.main)
