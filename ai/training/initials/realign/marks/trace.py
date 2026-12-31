"""Explain changed predictions on a few test openings selected after scoring."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.initials.collect import sign
from ai.training.initials.controls import marked
from ai.training.initials.inventory import following
from ai.training.initials.novel import locations
from ai.training.initials.realign.marks.assign import HERE, recover
from ai.training.initials.realign.marks.write import background, masks, readout
from ai.training.initials.scan import examples
from ai.training.initials.write import EMPTY, Lookup, Reading

if TYPE_CHECKING:
    from ai.training.initials.realign.marks.assign import Marks

EXAMPLES = {(4306, 25), (33953, 62), (42624, 184), (60882, 3), (1363585, 9)}
type CompareKey = tuple[str, bool]


def changed(words: tuple[str, ...], keys: Marks) -> set[str]:
    """Find visible spellings that changed signs on this particular opening."""
    return {
        w
        for w in words[-8:]
        if sign(w) != "." and (w in keys["near"]) != (w in keys["cross"])
    }


class Explanation:
    """Inspect lexical concentration even when several signs change together."""

    def __init__(self) -> None:
        """Load the frozen training counts."""
        self.skip = recover()
        prompts = {
            (e.row, e.column): e.prior
            for e in examples("test")
            if (e.row, e.column) in EXAMPLES
        }
        archive = Lookup.prepare(prompts.values())
        self.literal = {
            i: Reading(p, archive).literal("pair") for i, p in prompts.items()
        }
        self.seen = background()
        self.signs = {k: masks("cross", k) for k in ("near", "cross")}
        self.differences: dict[CompareKey, Counter[int]] = defaultdict(Counter)
        self.words: dict[tuple[str, str], Counter[int]] = defaultdict(Counter)

    def audit(self, mode: str, local: set[str], old: str, new: str, goal: str) -> None:
        """Contrast changes on a visible word with changes elsewhere in training."""
        if old == new or not goal:
            return
        result = int(new == goal) - int(old == goal)
        self.differences[(mode, bool(local))][result] += 1
        for w in local:
            self.words[(mode, w)][result] += 1

    def run(self) -> None:
        """Trace each chosen opening and compare all changed answers."""
        with (HERE / "test.outputs").open(encoding="utf-8") as f:
            next(f)
            for line, e, loc in zip(
                f, examples("test"), locations("test"), strict=True
            ):
                index, plain, choices = readout(line)
                if index != (loc.row, loc.col) or index != (e.row, e.column):
                    raise ValueError("Different opening")
                old = choices["cross-near"]
                new = choices["cross-cross"]
                if old == new and plain["near"] == plain["cross"]:
                    continue
                local = changed(e.prior, self.skip)
                pair = following(e.later, 2)
                before = old.outputs(*plain["near"], old=False)[4]
                after = new.outputs(*plain["cross"], old=False)[4]
                self.audit("given", local, old.text, new.text, e.answer())
                self.audit("prefer", local, before, after, pair)
                if index not in EXAMPLES:
                    continue
                print("page row column changed_words", loc.page, *index, *sorted(local))
                print("literal continuation", self.literal[index])
                print(
                    "old and new proposals, open outputs, reference",
                    old.text,
                    new.text,
                    repr(before),
                    repr(after),
                    repr(pair),
                )
                for k in ("near", "cross"):
                    key = marked(e.prior, self.skip[k])
                    cell = self.signs[k].get(key, EMPTY)
                    total = self.seen[k]["z"].get(key, EMPTY).total
                    print(
                        k,
                        key,
                        cell.text,
                        cell.support,
                        total,
                        "prefer",
                        int(choices["cross-" + k].pair_checked),
                    )
        print("mode changed_sign changed wins losses")
        for (mode, local), counts in sorted(self.differences.items()):
            print(mode, local, counts.total(), counts[1], counts[-1])
        print("mode word changed_including_word gains losses")
        for (mode, w), counts in sorted(self.words.items()):
            if counts[1] or counts[-1]:
                print(mode, w, counts.total(), counts[1], counts[-1])


if __name__ == "__main__":
    Explanation().run()
