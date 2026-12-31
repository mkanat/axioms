"""Keep one aligned row per opening and one row per eligible exchange."""

from __future__ import annotations

from array import array
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.scale.reach.facts import (
    BITS,
    DRAWS,
    FULL,
    A,
    B,
    Facts,
    H,
    records,
)
from ai.training.prose.scale.reach.questions import HALVES, RULES
from ai.training.prose.scale.shared import TAGS

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.live.names import Words
    from ai.training.prose.scale.reach.questions import Case

type Measures = dict[Words, Facts]

# One integer per set of questions. Bit 0 of byte i tells whether question i
# belongs to the set. All other bits stay clear so intersections, differences
# and cardinalities are exact even for overlapping article screens.
TRANSLATE = tuple(bytes((x >> i) & 1 for x in range(256)) for i in range(8))
CRITERIA = (
    "mass",
    "known",
    "context",
    "seam",
    "adjacent",
    "internal",
    "cross",
    "signed",
    "triples",
    "combined",
    "target",
    "one",
    "whole",
)
EMPTY = Facts(*(0 for _ in Facts._fields))
TRAIN = (1 << 15) - 1


class Column:
    """Store 27 source conditions, or a similarly aligned set of indicators."""

    def __init__(self) -> None:
        """Accumulate unsigned little-endian records as the ledger is read."""
        self.values = array("I")
        if self.values.itemsize != 4:
            raise ValueError("Requires four-byte Mass IDs")
        self.cache: dict[int, int] = {}

    def add(self, mask: int) -> None:
        """Insert a row while constructing the panel."""
        if self.cache:
            raise ValueError("Panel has already been queried")
        self.values.append(mask)

    def take(self, bit: int) -> int:
        """Deliver the requested bit for every row at once."""
        if bit not in self.cache:
            b, i = divmod(bit, 8)
            raw = memoryview(self.values).cast("B")[b::4].tobytes()
            self.cache[bit] = int.from_bytes(raw.translate(TRANSLATE[i]), "little")
        return self.cache[bit]

    def on(self, draw: str) -> int:
        """Return the questions with complete evidence on this draw."""
        return self.take(DRAWS.index(draw))


class Table:
    """Parallel columns with no missing rows. Multiple criteria can overlap."""

    def __init__(self, names: tuple[str, ...] = CRITERIA) -> None:
        """Keep only the necessary criteria for each contrast."""
        self.fields = {k: Column() for k in names}

    def add(self, f: Facts) -> None:
        """Add a single observation to every column."""
        for name, column in self.fields.items():
            column.add(getattr(f, name))

    def mask(self, field: str, draw: str) -> int:
        """Get an aligned bit for each record."""
        return self.fields[field].on(draw)


class Peer(NamedTuple):
    """One half of an exchange, after requiring different real responses."""

    page: int
    clear: bool
    new: bool
    goal: Words
    other: Words
    actual: Facts
    swap: Facts


CONTROLS = ("cross", "reverse", "either", "nearby")


class Exchange:
    """Keep both presentations together even when the partner occurs much later."""

    def __init__(self) -> None:
        """Retain only the facts needed for outstanding partners."""
        self.pending: dict[int, Peer] = {}
        self.actual = Table(CONTROLS)
        self.swap = Table(CONTROLS)
        self.sample = Column()

    def add(self, c: Case, p: Peer) -> None:
        """Pair within a final Mass once. Verify what the swap must preserve."""
        n = c.opening.n
        if n < c.partner:
            self.pending[n] = p
            return
        other = self.pending.pop(c.partner)
        if p.page == other.page or p.goal != other.other or p.other != other.goal:
            raise ValueError("Invalid matched assignment")

        def join(x: Facts, y: Facts) -> Facts:
            return Facts(*(a & b & TRAIN for a, b in zip(x, y, strict=True)))

        a = join(p.actual, other.actual)
        b = join(p.swap, other.swap)
        if (a.seam, a.internal, a.adjacent, a.known, a.target) != (
            b.seam,
            b.internal,
            b.adjacent,
            b.known,
            b.target,
        ):
            raise ValueError("Swapping changed shared evidence")
        self.actual.add(a)
        self.swap.add(b)
        smallest = BITS[A[0]] | BITS[B[0]]
        self.sample.add(
            1
            | int(p.clear and other.clear) << 1
            | int(p.new and other.new) << 2
            | int(a.known & smallest == smallest) << 3
        )

    def screens(self, depth: int) -> Iterator[tuple[str, int]]:
        """Use the same retained pairs at every size."""
        if self.pending:
            raise ValueError("Unpaired proposals")
        for bit, label in enumerate(("all", "clear", "new", "known_smallest")):
            if depth == 6 or label != "new":
                yield label, self.sample.take(bit)


class Output:
    """The writer's own proposal in three training sources."""

    def __init__(self) -> None:
        """Retain observed facts even for responses with an early End."""
        self.out = Table()
        self.flags = Column()

    def add(self, y: Words, goal: Words, pooled: Words, f: Measures) -> None:
        """Mark the exact proposal, whether short or long, separate from abstention."""
        self.flags.add(
            int(not y)
            | int(bool(y and y[-1] == 0)) << 1
            | int(y == goal) << 2
            | int(y == pooled) << 3
        )
        self.out.add(f[y] if y else EMPTY)


class Panel:
    """Maintain author, writer, and exchange evidence on the same openings."""

    def __init__(self, depth: int) -> None:
        """Use the column ballots for the next position and whole ballots for six."""
        self.depth = depth
        self.rules = RULES[:2] if depth == 1 else RULES[2:]
        self.sample = Column()
        self.pages: array[int] = array("I")
        self.truth = Table()
        self.hits = {rule: Column() for rule in self.rules}
        self.links = Exchange()
        self.issued = {(tag, rule): Output() for tag in HALVES for rule in self.rules}

    def add(self, c: Case, f: Measures) -> None:
        """Accumulate one trial including complete and short replies."""
        goal = c.goal[: self.depth]
        actual = f[goal]
        real = goal[-1] != 0
        novel = (
            real
            and c.clear
            and bool(actual.mass & FULL)
            and not actual.target & (FULL | H)
        )
        self.pages.append(c.opening.page)
        self.sample.add(
            1
            | int(c.main) << 1
            | int(real) << 2
            | int(c.first) << 3
            | int(c.clear) << 4
            | int(novel) << 5
            | int(c.alphabetic) << 6
        )
        self.truth.add(actual)
        for rule in self.rules:
            hits = sum(BITS[tag] for tag in TAGS if c.issued[(tag, rule)] == goal)
            if hits & ~(actual.mass >> 16):
                raise ValueError(
                    "Author hit without any source for one of its spellings"
                )
            if rule.startswith("short_") and hits & ~actual.one:
                raise ValueError("Literal hit without observed site")
            self.hits[rule].add(hits)
        # The paired assignment and emitted-answer study use primary rows only.
        if c.main:
            for item, out in self.issued.items():
                out.add(c.issued[item], goal, c.issued[("full", item[1])], f)
        other = c.other[: self.depth]
        if other and real and other[-1] != 0 and goal != other:
            self.links.add(
                c, Peer(c.opening.page, c.clear, novel, goal, other, actual, f[other])
            )

    def exposures(self) -> Iterator[tuple[str, str, str, int]]:
        """Primary and dense samples stay separate at every horizon."""
        all_cases = self.sample.take(0)
        main = self.sample.take(1)
        real = self.sample.take(2)
        first = self.sample.take(3)
        earlier = self.truth.mask("target", "h")
        label, ending, through = (
            ("one", "end", "next") if self.depth == 1 else ("six", "early", "through")
        )
        for name, rows in (("main", main), ("dense", all_cases & ~main)):
            yield name, through, "all", rows
            yield name, ending, "all", rows & ~real
            yield name, label, "all", rows & real
            for key, screen in (
                ("clear", self.sample.take(4)),
                ("first", first),
                ("later", ~first),
                ("in_article", earlier),
                ("absent_article", ~earlier),
            ):
                yield name, label, key, rows & real & screen
            if self.depth == 6:
                new = rows & self.sample.take(5)
                yield name, label, "new", new
                yield name, label, "new_letters", new & self.sample.take(6)

    def main_screens(self) -> Iterator[tuple[str, int]]:
        """Match the emitted-answer tests to real author opportunities."""
        screen = self.sample.take(1)
        for panel, task, key, rows in self.exposures():
            if (
                panel == "main"
                and task in {"one", "six"}
                and key in {"all", "clear", "new"}
            ):
                yield key, compress(rows, screen)


def compress(rows: int, screen: int) -> int:
    """Project a column to the main request order without reordering it."""
    n = (screen.bit_length() + 7) // 8
    retain = screen.to_bytes(n, "little")
    vals = rows.to_bytes(n, "little")
    return int.from_bytes(
        bytes(x for x, take in zip(vals, retain, strict=True) if take), "little"
    )


def load(base: Path, split: str, path: Path) -> tuple[Panel, Panel]:
    """Re-read the original answers and the determined placements in lockstep."""
    panels = Panel(1), Panel(6)
    for c, f in records(base, split, path):
        for p in panels:
            p.add(c, f)
    return panels
