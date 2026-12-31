"""Choose between changing, inserting and deleting words, then revisit the row."""

from __future__ import annotations

import argparse
import hashlib
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import tokenize
from ai.training.rephrase.exchanges import DATA, OUT
from ai.training.rephrase.optional import slots
from ai.training.rephrase.positions import positions
from ai.training.rephrase.run import Inventory, fraction, here
from ai.training.rephrase.study import record

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.rephrase.exchanges import Words
    from ai.training.rephrase.optional import Slot
    from ai.training.rephrase.run import Choice, Edit

METHODS = ("either", "dominant", "second", "fixed", "repeat")


def independent(first: Edit, other: Edit, *, changed: bool) -> bool:
    """Protect the first interval, including the new gap after a deletion."""
    width = len(first.new if changed else first.old)
    if not width and not other.old and first.at == other.at:
        return False
    return other.at >= first.at + width or other.at + len(other.old) <= first.at


def transfer(first: Edit, second: Choice) -> Choice:
    """Place the old second choice in the revised row, allowing a length change."""
    if second.edit.at >= first.at + len(first.old):
        return here(second, second.edit.at + len(first.new) - len(first.old))
    return second


class Combined:
    """Compare coverage among alternates with the coverage of empty intervals."""

    def __init__(self) -> None:
        """Require three identical endpoint observations for an insertion."""
        bank = Inventory()
        self.exchange = bank.global_rules["free"]
        self.optional: dict[Slot, Choice] = {}
        self.dominant: dict[Slot, Choice] = {}
        counts = positions()
        for slot, offers in bank.changes.items():
            left, _, right = slot
            for item in offers:
                if item.local < 3:
                    continue
                count = counts[slot] + counts[(left, item.edit.new, right)]
                option = item._replace(share=item.local / (count - item.local))
                if slot not in self.optional or fraction(option) > fraction(
                    self.optional[slot]
                ):
                    self.optional[slot] = option
                if bank.main in {item.edit.old, item.edit.new}:
                    self.dominant[slot] = option

    def options(self, row: Words, *, main: bool = False) -> Iterator[Choice]:
        """Select from all positions without an indication of what to change."""
        changes = self.dominant if main else self.optional
        for i, slot in slots(row, empty=True):
            offer = self.exchange.get(slot[1])
            if offer:
                yield here(offer, i)
            opc = changes.get(slot)
            if opc:
                yield here(opc, i)

    def answer(self, row: Words) -> dict[str, Choice | None]:
        """Write one alternative and two possible follow-up exchanges."""
        initial = list(self.options(row))
        first = max(initial, key=fraction, default=None)
        dominant = max(self.options(row, main=True), key=fraction, default=None)
        if not first:
            return dict.fromkeys(METHODS)
        a = first.edit
        new = a.apply(row)
        old = max(
            (c for c in initial if independent(a, c.edit, changed=False)),
            key=fraction,
            default=None,
        )
        fixed = transfer(a, old) if old else None
        fresh = max(
            (c for c in self.options(new) if independent(a, c.edit, changed=True)),
            key=fraction,
            default=None,
        )
        return {
            "either": first,
            "dominant": dominant,
            "second": fresh,
            "fixed": fixed,
            "repeat": fresh if fresh and fresh.share >= 0.25 else None,
        }


def generate(panel: str) -> None:
    """Save edits, keeping second positions in the coordinates of the revised row."""
    system = Combined()
    file = OUT / f"{panel}.combined"
    with (
        (DATA / f"{panel}.txt").open(encoding="utf-8") as texts,
        file.open("w", encoding="utf-8") as f,
    ):
        print(*METHODS, sep="\t", file=f)
        for i, line in enumerate(texts, 1):
            row = tuple(line.casefold().split())
            proposals = system.answer(row)
            print(*(record(proposals[k]) for k in METHODS), sep="\t", file=f)
            if i % 20000 == 0:
                print(i, flush=True)
    with file.open("rb") as stream:
        print(file, hashlib.file_digest(stream, "sha256").hexdigest())


def demo(sentences: list[str]) -> None:
    """Print each exchange with its position, support and coverage."""
    system = Combined()
    for text in sentences:
        row = tuple(tokenize(text).casefold().split())
        answers = system.answer(row)
        first = answers["either"]
        print(text)
        if first:
            edited = first.edit.apply(row)
            print("first", " ".join(edited), first)
            for name in ("second", "fixed"):
                c = answers[name]
                if c:
                    print(name, " ".join(c.edit.apply(edited)), c)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--panel", choices=["dev", "test"])
    modes.add_argument("--text", nargs="+")
    args = parser.parse_args()
    if args.panel:
        generate(args.panel)
    else:
        demo(args.text)
