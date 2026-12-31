"""Recount sampled forecasts from the numeric development paragraphs and postings."""

from __future__ import annotations

import argparse
import mmap
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import takewhile
from typing import TYPE_CHECKING

from .bounds import PACKED, region
from .policies import rules
from .replay import (
    DECISION,
    EMPTY,
    GAP,
    HEADER,
    LIMIT,
    METHODS,
    PILOT,
    Anchor,
    Decision,
    Site,
    affordable,
    ballots,
)

if TYPE_CHECKING:
    from pathlib import Path

    from .replay import Words

STRIDE = 4093
FIRST = 421
RECORD = HEADER.size + len(METHODS) * DECISION.size


def table(path: Path) -> memoryview[int]:
    """Open a read-only table without loading every element."""
    with path.open("rb") as f:
        return memoryview(mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)).cast("I")


class Source:
    """Look up complete projections by the preceding two IDs packed in one number."""

    def __init__(self, directory: Path) -> None:
        """Read the training text and check the number of physical positions."""
        self.text = table(directory / "text")
        self.offsets = table(directory / "counts")
        self.sites = table(directory / "positions")
        self.radix = len(self.offsets) - 1
        if self.offsets[-1] != len(self.sites):
            raise ValueError("Incomplete training postings")
        self.cache: dict[Words, memoryview[int]] = {}

    def pair(self, p: int) -> int:
        """Encode prior words, stopping at the paragraph boundary."""
        previous = self.text[p - 1]
        return previous * self.radix + self.text[p - 2] if previous else 0

    def occurrences(self, key: Words) -> memoryview[int]:
        """Find all physical positions ending in the given one to three IDs."""
        if key not in self.cache:
            if max(key) >= self.radix:
                return self.sites[:0]
            lo, hi = self.offsets[key[-1] : key[-1] + 2]
            if len(key) > 1:
                first = key[-2] * self.radix
                if len(key) == 3:
                    first += key[0]
                stop = first + (self.radix if len(key) == 2 else 1)
                lo = bisect_left(self.sites, first, lo, hi, key=self.pair)
                hi = bisect_left(self.sites, stop, lo, hi, key=self.pair)
            self.cache[key] = self.sites[lo:hi]
        return self.cache[key]

    def anchors(self, q: Words) -> list[Anchor]:
        """Enumerate all contiguous subcollections within a proposed ending."""
        return [
            Anchor(i, j, len(self.occurrences(q[i:j])))
            for i in range(len(q))
            for j in range(i + 1, min(i + 3, len(q)) + 1)
        ]

    def check_width(self, q: Words, w: int, p: int) -> None:
        """Require an actual literal witness at width w and none one longer."""
        if (
            bool(p) != bool(w)
            or w > len(q)
            or (w and tuple(self.text[p + 1 - w : p + 1]) != q[-w:])
        ):
            raise ValueError("Bad literal witness")
        if w == len(q):
            return
        longer = q[-w - 1 :]
        a = min(self.anchors(longer), key=lambda a: a.n)
        for address in self.occurrences(longer[a.left : a.stop]):
            start = address + 1 - a.stop
            if tuple(self.text[start : start + len(longer)]) == longer:
                raise ValueError("Nonmaximal literal width")

    def align(self, q: Words, lower: int) -> list[Site]:
        """Assign each possible difference to its cheapest intact projection."""
        if not lower:
            return []
        ending = q[-lower:]
        groups: dict[Anchor, set[int]] = defaultdict(set)
        anchors = sorted(self.anchors(ending), key=lambda a: a.n)
        for i in range(lower):
            anchor = next(a for a in anchors if a.excludes(i))
            if anchor.n > LIMIT:
                raise ValueError("No affordable projection")
            groups[anchor].add(i)
        found: list[Site] = []
        for anchor, indices in groups.items():
            key = ending[anchor.left : anchor.stop]
            for address in self.occurrences(key):
                start = address + 1 - anchor.stop
                stop = start + lower
                if start < 2 or stop >= len(self.text):
                    continue
                actual = self.text[start:stop]
                if 0 in actual:
                    continue
                changes = [i for i in range(lower) if actual[i] != ending[i]]
                if len(changes) != 1 or changes[0] not in indices:
                    continue
                n = lower
                while n < len(q) and self.text[stop - n - 1] == q[-n - 1]:
                    n += 1
                found.append(Site(stop - 1, n, lower - changes[0]))
        if len(found) != len({s.p for s in found}):
            raise ValueError("Duplicate placement")
        return sorted(found)

    def reply(self, p: int) -> Words:
        """Stop at the next boundary, including an immediate stop."""
        seen = tuple(takewhile(bool, self.text[p + 1 : p + 7]))
        return seen + (0,) * (6 - len(seen))


class Sparse:
    """Binary records ordered by request number."""

    def __init__(self, path: Path, size: int) -> None:
        """Require exact record boundaries."""
        self.data = table(path)
        self.width = size // 4
        self.count, remainder = divmod(len(self.data), self.width)
        if remainder:
            raise ValueError(f"Incomplete ledger {path}")

    def lookup(self, i: int) -> bytes:
        """Find the unique record or return an explicit absence."""
        k = self.width
        j = bisect_left(range(self.count), i, key=lambda j: self.data[j * k])
        record = self.data[k * j : k * (j + 1)]
        if record and record[0] == i:
            if j + 1 < self.count and self.data[k * (j + 1)] == i:
                raise ValueError(f"Duplicate record at {i}")
            return record.tobytes()
        return b""


class Ledger:
    """Compare one full and sparse pair to the reconstructed pilot rules."""

    def __init__(self, path: Path, name: str) -> None:
        """Choose a recorded rule and its corresponding voting convention."""
        label, mode = name.split(".")
        self.whole = mode == "whole"
        if mode not in {"column", "whole"} or label not in rules(
            (EMPTY,) * len(METHODS), EMPTY, whole=self.whole
        ):
            raise ValueError(f"Unknown rule {name}")
        self.name = name
        self.label = label
        self.full = Sparse(path / name, PACKED.size)
        self.changed = Sparse(path / (name + ".changes"), PACKED.size)

    def check(
        self, i: int, source: Source, one: Decision, group: tuple[Decision, ...]
    ) -> tuple[bool, bool]:
        """Check both the full reply and the change against the saved literal vote."""
        p = rules(group, one, whole=self.whole)[self.label]
        full = changed = b""
        if p:
            response = source.reply(p)
            full = PACKED.pack(i, *response)
            old = one.whole if self.whole else one.column
            if not old or source.reply(old) != response:
                changed = full
        if self.full.lookup(i) != full or self.changed.lookup(i) != changed:
            raise ValueError(f"Unexpected {self.name} reply at {i}")
        return bool(full), bool(changed)


class Inputs:
    """Expose each prefix and its serialized decisions, omitting future positions."""

    def __init__(self, name: str, ledgers: list[str]) -> None:
        """Restrict the sample to the pilot or development partition."""
        if name not in {"dev", "pilot"}:
            raise ValueError("Only development observations may be audited here")
        root = PILOT if name == "pilot" else PILOT.parent.parent
        data = root / "prose"
        self.words = table(data / "dev" / "text")
        self.starts = table(data / "dev" / "starts")
        self.one = table(data / "literal" / "dev.one")
        records = GAP / name
        self.lower = (records / "widths").read_bytes()
        self.forecasts = Sparse(records / "forecasts", RECORD)
        self.ledgers = [Ledger(records, label) for label in ledgers]
        if (
            len(self.lower) != self.start(len(self.starts) - 1)
            or len(self.one) != len(self.lower) * 8
        ):
            raise ValueError("Inconsistent source tables")
        self.source = Source(root / "links" / "index")

    def start(self, row: int) -> int:
        """Remove boundaries when finding a row's first request number."""
        return self.starts[row] - 2 - row

    def prefix(self, i: int) -> Words:
        """Read only the positions of this paragraph visible at the given cut."""
        row = bisect_right(range(len(self.starts)), i, key=self.start) - 1
        return tuple(self.words[self.starts[row] : i + 3 + row])

    def literal(self, i: int) -> Decision:
        """Move the saved One columns into the independent vote convention."""
        w, n, _, whole, votes, column, first, flags = self.one[i * 8 : (i + 1) * 8]
        return Decision(w, 0, column, whole, n, first, votes, flags)

    def check(self, i: int, tally: Counter[str]) -> None:
        """Verify the chosen lower bound and all fields of the five decisions."""
        source = self.source
        source.cache.clear()
        q = self.prefix(i)
        one = self.literal(i)
        w = one.length
        source.check_width(q, w, one.whole)
        lower, _ = affordable(source, q, w)
        if lower != self.lower[i]:
            raise ValueError(f"Different minimum at {i}")
        tally["cuts"] += 1
        tally[region(len(q), lower, w + 2)] += 1
        sites = source.align(q, lower)
        expected = b""
        group = (EMPTY,) * len(METHODS)
        if sites:
            tally["issued"] += 1
            tally["sites"] += len(sites)
            expected = HEADER.pack(i, lower)
            group = tuple(ballots(source, sites, w))
            for label, result in zip(METHODS, group, strict=True):
                expected += DECISION.pack(*result)
                tally[label] += bool(result.n)
        if self.forecasts.lookup(i) != expected:
            raise ValueError(f"Changed ballot at {i}")
        for ledger in self.ledgers:
            full, changed = ledger.check(i, source, one, group)
            tally[ledger.name] += full
            tally[ledger.name + ".changes"] += changed


def run(name: str, ledgers: list[str]) -> None:
    """Use every pilot cut and a fixed stride through development cut numbers."""
    data = Inputs(name, ledgers)
    selected = (
        range(len(data.lower))
        if name == "pilot"
        else range(FIRST, len(data.lower), STRIDE)
    )
    tally: Counter[str] = Counter()
    for i in selected:
        data.check(i, tally)
    for key, n in sorted(tally.items()):
        print(key, n)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=("pilot", "dev"))
    parser.add_argument("ledgers", nargs="*")
    args = parser.parse_args()
    run(args.dataset, args.ledgers)
