"""Count aligned books again from the open prompts, dropping one interior at a time."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.lexicon.opposites.recursive import entries
from ai.training.lexicon.opposites.screen import OUT

if TYPE_CHECKING:
    from collections.abc import Iterator

EVENT = Struct("=6I")


class Mass(NamedTuple):
    """A PG-19 spelling ID with the number of surviving uses."""

    code: int
    book_tokens: int
    utterance_tokens: int
    positions: int


def vocabulary() -> dict[str, Mass]:
    """Keep just the words with eligible shared positions and answer proposals."""
    result = {}
    with (OUT / "words").open() as f:
        for line in f:
            word, code, b, a, n = line.split()
            if int(n):
                result[word] = Mass(int(code), int(b), int(a), int(n))
    return result


def alternatives() -> dict[tuple[int, int], int]:
    """Find the unordered inventory entry for each order."""
    v = vocabulary()
    result = {}
    with (OUT / "occupants").open() as f:
        for line in f:
            pair, x, y, _, _ = line.split()
            a, b = v[x].code, v[y].code
            result[(a, b)] = result[(b, a)] = int(pair)
    return result


def events() -> Iterator[tuple[int, int, int, int, int, int]]:
    """Feed the observations in document order."""
    with (OUT / "pg.events").open("rb") as f:
        while buf := f.read(EVENT.size * 65536):
            yield from EVENT.iter_unpack(buf)


@dataclass
class Expansions:
    """Record the set of interiors for each pair on one book at a time."""

    total: Counter[int] = field(default_factory=Counter)
    count: Counter[int] = field(default_factory=Counter)
    active: dict[int, int] = field(default_factory=dict)
    only: Counter[tuple[int, int]] = field(default_factory=Counter)

    def enter(self, pair: int, gap: int) -> None:
        """Mark occurrences of X M Y in either order."""
        self.active[pair] = self.active.get(pair, 0) | (1 << gap)
        self.total[pair] += 1

    def finish(self) -> None:
        """Only a book with a single gap loses support when we exclude that gap."""
        for i, bits in self.active.items():
            self.count[i] += 1
            if bits.bit_count() == 1:
                self.only[(i, bits.bit_length() - 1)] += 1
        self.active.clear()


def run() -> None:
    """Check book counts and prepare a contrast across different intervals."""
    inventory = alternatives()
    total, joint = Expansions(), Expansions()
    last = -1
    for doc, _, x, g, m, y in events():
        if doc != last:
            if doc < last:
                raise ValueError("Books out of order")
            total.finish()
            joint.finish()
            last = doc
        if i := inventory.get((x, y)):
            total.enter(i, g)
            if m:
                joint.enter(i, g)
    total.finish()
    joint.finish()
    for row in entries():
        i = row.index
        for name, panel in (("inside", total), ("joint", joint)):
            if (
                panel.total[i] != row.measures[name]
                or panel.count[i] != row.measures[name + "_books"]
            ):
                raise ValueError(f"Inconsistent count {i} {name}")
    with (OUT / "excluding").open("w") as f:
        for i, g in sorted(total.only.keys() | joint.only.keys()):
            print(i, g, total.only[(i, g)], joint.only[(i, g)], file=f)
    print("inside", total.total.total(), total.count.total())
    print("joint", joint.total.total(), joint.count.total())


if __name__ == "__main__":
    run()
