"""Write one proposal per rule for every input before reading the sentence links."""

from __future__ import annotations

import argparse
import hashlib
from typing import TYPE_CHECKING

from ai.training.rephrase.exchanges import DATA, OUT
from ai.training.rephrase.run import Edit, Inventory

if TYPE_CHECKING:
    from ai.training.rephrase.exchanges import Words
    from ai.training.rephrase.run import Choice

EXCHANGE = (
    "bare",
    "free_count",
    "free_coverage",
    "free",
    "free_other",
    "free_other_count",
    "shared",
    "position",
    "coverage",
    "apart",
    "letters",
    "case",
    "case_apart",
    "case_coverage",
    "letter_coverage",
    "other_raw",
    "other_position",
    "other_apart",
    "other_coverage",
)
OPTIONAL = (
    "optional",
    "optional_global",
    "optional_count",
    "optional_first",
    "main",
    "rest",
    "rest_global",
)
RULES = EXCHANGE + OPTIONAL


def record(value: Choice | None) -> str:
    """Save only what is needed to reproduce a proposal and diagnose support."""
    if not value:
        return "-"
    c = value.edit
    return f"{c.at},{len(c.old)},{value.local},{value.frames},{' '.join(c.new)}"


def parse(row: Words, field: str) -> tuple[Edit, int, int]:
    """Recover an edit without access to the generating evidence."""
    i, n, local, frames, text = field.split(",")
    start = int(i)
    return (
        Edit(start, row[start : start + int(n)], tuple(text.split())),
        int(local),
        int(frames),
    )


def generate(panel: str) -> None:
    """Use only the learned exchanges and one utterance at a time."""
    table = Inventory()
    print("Most frequent optional interval", table.main, flush=True)
    table.compact()
    file = OUT / f"{panel}.tsv"
    with (
        (DATA / f"{panel}.txt").open(encoding="utf-8") as texts,
        file.open("w", encoding="utf-8") as output,
    ):
        print(*RULES, file=output, sep="\t")
        for i, line in enumerate(texts, 1):
            row = tuple(line.casefold().split())
            proposals = table.proposals(row)
            if proposals.keys() - RULES:
                raise ValueError("Unknown proposal")
            print(
                *(record(proposals.get(rule)) for rule in RULES), file=output, sep="\t"
            )
            if i % 20000 == 0:
                print(i, flush=True)
    with file.open("rb") as stream:
        print(file, hashlib.file_digest(stream, "sha256").hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=["dev", "test"])
    generate(parser.parse_args().panel)
