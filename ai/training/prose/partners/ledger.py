"""Issue compact changes to the literal writer from completed ballots alone."""

from __future__ import annotations

import argparse
from contextlib import ExitStack
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.partners.records import LEDGER, MISSING, panels

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.literal.audit import Words
    from ai.training.prose.partners.records import Panel

METHODS = {
    "replies": "product_repeated",
    "slot": "product",
    "novel": "reciprocal",
}


def changes(p: Panel) -> dict[str, Words]:
    """Keep the literal continuation whenever the first choice is unchanged."""
    if p.one.width != 1:
        return {}
    current = p.choice("one")
    result: dict[str, Words] = {}
    for label, rule in METHODS.items():
        proposal = p.choice(rule)
        if proposal != MISSING and proposal[0] != current[0]:
            result[label] = proposal
    return result


def run(base: Path, split: str) -> None:
    """Write increasing request numbers with the replacement six positions."""
    work = base / "prose" / "partners"
    with ExitStack() as scope:
        ledgers = {
            name: scope.enter_context((work / f"{split}.{name}").open("wb"))
            for name in METHODS
        }
        for p in panels(work, split):
            for key, words in changes(p).items():
                ledgers[key].write(LEDGER.pack(p.number, *words))
        for key, stream in ledgers.items():
            print(key, stream.tell() // LEDGER.size, "changes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(ROOT / "prose" / "pilot" if args.pilot else ROOT, args.split)
