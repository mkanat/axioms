"""Retain a column that recurs across different substituted Masses and articles."""

from __future__ import annotations

import argparse
from contextlib import ExitStack
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.partners.records import LEDGER, Followers, panels

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.literal.audit import Words
    from ai.training.prose.partners.records import Panel, Winner

METHODS = ("agreement", "unseen")
SOURCES = ("any", "across", "known")
ALTERNATIVES = (
    "pool",
    "repeated",
    "mirror",
    "split",
    "letters",
    "left",
    "right",
    "near",
    "hide",
    "first_k",
    "amount_k",
)


def enough(w: Winner, *, fixed: bool = False) -> bool:
    """Require the same first choice from multiple spellings on multiple articles."""
    if min(w.pages, w.forms) < 2:
        return False
    return w.first_votes == w.size if fixed else 2 * w.first_votes > w.size


def source(p: Panel, order: tuple[str, ...] = SOURCES, *, fixed: bool = False) -> str:
    """Take the first donor set with enough agreement, else defer to the literal."""
    if p.one.width == 1:
        for name in order:
            if enough(p.votes[name], fixed=fixed):
                return name
    return "one"


def choices(p: Panel, prior: Followers) -> dict[str, Words]:
    """After voting, distinguish pairs unseen anywhere from familiar placements."""
    if p.one.width != 1:
        return {}
    selected = p.choice(source(p))
    if selected[0] == p.choice("one")[0]:
        return {}
    result = {"agreement": selected}
    if not prior.has(p.x, selected[0]):
        result["unseen"] = selected
    return result


def run(base: Path, split: str) -> None:
    """Write changes from the literal column vote in increasing opening order."""
    work = base / "prose" / "partners"
    prior = Followers(work)
    with ExitStack() as stack:
        ledgers = {
            name: stack.enter_context((work / f"{split}.{name}").open("wb"))
            for name in METHODS
        }
        for p in panels(work, split):
            for key, words in choices(p, prior).items():
                ledgers[key].write(LEDGER.pack(p.number, *words))
        for key, stream in ledgers.items():
            print(key, stream.tell() // LEDGER.size, "changes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(ROOT / "prose" / "pilot" if args.pilot else ROOT, args.split)
