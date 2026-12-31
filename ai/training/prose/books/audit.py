"""Replay book ballots by direct scans and recount tractable training ballots."""

from __future__ import annotations

import argparse
from bisect import bisect_left, bisect_right
from typing import TYPE_CHECKING

from ai.training.prose.books.prepare import BASE
from ai.training.prose.books.run import work
from ai.training.prose.history.audit import Window, data
from ai.training.prose.literal.audit import SILENT, Reply, count

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.literal.audit import Words

LIMIT = 25_000
STEP = 32_768
DEPTHS = (1, 10, 100)


def record(view: memoryview[int], offset: int) -> Reply:
    """Read all eight fields, including earliest positions and ties."""
    return Reply(*view[offset : offset + 8])


class Training:
    """Recover sites from the prior two positions, independent of the batch writer."""

    def __init__(self, base: Path) -> None:
        """Map the tables without loading them into Python lists."""
        folder = base / "links" / "index"
        self.text = data(folder / "text")
        self.starts = data(folder / "starts")
        self.counts = data(folder / "counts")
        self.occurrences = data(folder / "positions")
        self.books = data(base / "prose" / "train" / "pages")

    def candidates(self, cue: Words) -> Words | None:
        """Return sorted matching sites, skipping very common projections."""
        if max(cue) >= len(self.counts) - 1:
            return ()
        lo = self.counts[cue[-1]]
        hi = self.counts[cue[-1] + 1]
        if len(cue) > 1:
            # Sites for a Mass are grouped by the previous one then the one
            # before it. An earlier paragraph cannot extend the prefix.
            def key(p: int) -> tuple[int, int]:
                a = self.text[p - 1]
                return a, self.text[p - 2] if a and len(cue) > 2 else 0

            required = (cue[-2], cue[-3] if len(cue) > 2 else 0)
            lo = bisect_left(self.occurrences, required, lo, hi, key=key)
            hi = bisect_right(self.occurrences, required, lo, hi, key=key)
        if hi - lo > LIMIT:
            return None
        return tuple(
            sorted(
                p
                for p in self.occurrences[lo:hi]
                if p >= len(cue) - 1
                and tuple(self.text[p - len(cue) + 1 : p + 1]) == cue
            )
        )

    def represented(self, sites: Words) -> int:
        """Count distinct training books."""
        return len({self.books[bisect_right(self.starts, p) - 1] for p in sites})

    def recount(self, cue: Words, d: Reply, need: int) -> bool:
        """Check maximality, support and both votes for a training decision."""
        if d.width > len(cue):
            raise ValueError("Alignment before start")
        if d.width < len(cue):
            more = self.candidates(cue[-d.width - 1 :])
            if more is None:
                return False
            if self.represented(more) >= need:
                raise ValueError("Higher width available")
        if not d.width:
            if d != SILENT.choice:
                raise ValueError("Inconsistent abstention")
            return True
        witnesses = self.candidates(cue[-d.width :])
        if witnesses is None:
            return False
        books = self.represented(witnesses)
        if books < need or d != count(self.text, witnesses, d.width, books):
            raise ValueError("Different training votes")
        return True


class Replay:
    """Read only the local ledgers and observable paragraph boundaries."""

    def __init__(self, base: Path, split: str) -> None:
        """Map one partition, preserving its dense book ordinals."""
        output = work(base)
        source = base / "prose" / split
        self.text = data(source / "text")
        self.rows = data(source / "starts")
        self.pages = data(source / "pages")
        self.starts = [
            r for r, p in enumerate(self.pages) if not r or p != self.pages[r - 1]
        ]
        self.tables = [data(output / f"{split}.{letter}") for letter in "epjs"]
        self.mixed = data(output / f"{split}.permuted")
        self.recent = data(output / f"{split}.recent")
        self.numbers = [p - r - 2 for r, p in enumerate(self.rows)]

    def sample(self) -> set[int]:
        """Take first, middle and last requests of every book plus a fixed stride."""
        requested = set(range(0, self.numbers[-1], STEP))
        for n, start in enumerate(self.starts):
            stop = self.starts[n + 1] if n + 1 < len(self.starts) else len(self.pages)
            first, last = self.numbers[start], self.numbers[stop] - 1
            requested.update((first, (first + last) // 2, last))
        return requested

    def backing(self, i: int, window: Window, visible: Words) -> None:
        """Check first-column support even when later votes break a tie."""
        _, sites = window.match(visible, 6)
        winner = record(self.tables[2], 8 * i).column
        votes = [p for p in sites if self.text[p + 1] == self.text[winner + 1]]
        backing = (votes[0], votes[-1]) if votes else (0, 0)
        if backing != tuple(self.recent[26 * i + 24 : 26 * i + 26]):
            raise ValueError(f"First column mismatch at {i}")

    def check(self, i: int) -> Words:
        """Return this prompt after replaying every local source."""
        row = bisect_right(self.numbers, i) - 1
        current, book = self.rows[row], self.starts[self.pages[row]]
        pos = i + row + 2
        visible = tuple(self.text[current : pos + 1])
        windows = (
            Window(self.text, self.rows, self.rows[book], current),
            Window(self.text, self.rows, current, pos + 1),
            Window(self.text, self.rows, self.rows[book], pos + 1),
            Window(self.mixed, self.rows, self.rows[book], current),
        )
        for window, table in zip(windows, self.tables, strict=True):
            if window.full(visible) != record(table, 8 * i):
                raise ValueError(f"Local ballot mismatch at {i}")
        for j, n in enumerate(DEPTHS):
            limited = Window(
                self.text, self.rows, self.rows[max(book, row - n)], pos + 1
            )
            if limited.full(visible) != record(self.recent, 26 * i + 8 * j):
                raise ValueError(f"Window mismatch for {n} paragraphs at {i}")
        self.backing(i, windows[2], visible)
        return visible


def audit(base: Path, split: str) -> dict[str, int]:
    """Check every local source and affordable training vote on matched openings."""
    replay = Replay(base, split)
    requested = replay.sample()
    training = Training(base)
    kinds = ("one", "three")
    ballots = [data(base / "prose" / "literal" / f"{split}.{k}") for k in kinds]
    checked = dict.fromkeys(kinds, 0)
    for i in sorted(requested):
        visible = replay.check(i)
        for name, table, need in zip(kinds, ballots, (1, 3), strict=True):
            checked[name] += training.recount(visible, record(table, 8 * i), need)
    return {"books": len(replay.starts), "requests": len(requested), **checked}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    print(audit(BASE, parser.parse_args().split))
