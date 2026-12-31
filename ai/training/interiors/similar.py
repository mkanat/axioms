"""Test whether exchanged intervals have similar columns beyond this alignment."""

from __future__ import annotations

import argparse
import mmap
from functools import lru_cache
from heapq import heappush, heapreplace
from typing import TYPE_CHECKING, NamedTuple

from ai.training.beyond.run import Writer
from ai.training.corpus.encyclopedia import tokenize
from ai.training.interiors.run import (
    OUT,
    align,
    intervals,
    novel,
    sources,
    topic,
)

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.completion.index import Index
    from ai.training.interiors.run import (
        Change,
        Ends,
        Rank,
        Topic,
    )

WIDTH = 128
HALF = WIDTH * 8
MISSING = 2**32 - 1


def open_table(path: Path) -> mmap.mmap:
    """Read the two outputs of columns.cpp."""
    with path.open("rb") as data:
        return mmap.mmap(data.fileno(), 0, access=mmap.ACCESS_READ)


class Bars(NamedTuple):
    """Each direction has one bar per frequent origin and one for the edge."""

    left: int
    right: int
    height: int


class Agreement(NamedTuple):
    """The common parts of the two records, with or without reversing signs."""

    direct: float
    flip: float


class Columns:
    """Look up recorded positions. No candidate set enters this comparison."""

    def __init__(self, path: Path = OUT) -> None:
        """Use one index per corpus."""
        self.ids = memoryview(open_table(path / "mapping")).cast("I")
        self.flags = open_table(path / "bars")
        if len(self.flags) != 2 * HALF * sum(i != MISSING for i in self.ids):
            raise ValueError("Incomplete set of columns")
        self.bars = lru_cache(maxsize=32768)(self._bars)
        self.agree = lru_cache(maxsize=65536)(self._agree)

    def _bars(self, mass: int) -> Bars:
        j = self.ids[mass]
        if j == MISSING:
            return Bars(0, 0, 0)
        start = j * 2 * HALF
        u = int.from_bytes(self.flags[start : start + HALF], "little")
        v = int.from_bytes(self.flags[start + HALF : start + 2 * HALF], "little")
        return Bars(u, v, u.bit_count() + v.bit_count())

    def _agree(self, x: int, y: int) -> Agreement:
        a = self.bars(x)
        b = self.bars(y)
        most = max(a.height, b.height, 1)
        same = (a.left & b.left).bit_count() + (a.right & b.right).bit_count()
        flip = (a.right & b.left).bit_count() + (a.left & b.right).bit_count()
        return Agreement(same / most, flip / most)

    def test(self, c: Change) -> Agreement:
        """Use the least agreement anywhere in the replacement."""
        a = b = 1.0
        for j, y in enumerate(c.replaced, c.start):
            pair = self.agree(c.source.words[j], y)
            a, b = min(a, pair.direct), min(b, pair.flip)
        return Agreement(a, b)


BUDGET = 8192
CAP = 2048
CHECKS = ("both", "mobility", "topic", "reflected")


def prioritise(c: Change, match: Agreement) -> dict[str, Rank]:
    """Compare two sorts of evidence under the same agreement on the prompt."""
    w = min(c.source.width, 3)
    u, v = match
    b = c.strength
    tail = (
        c.source.aligned,
        c.before + c.after,
        -abs(c.at - c.cue),
        -c.source.at,
        -c.at,
        -c.start,
    )
    return {
        "both": (w, u * b, u, *tail),
        "mobility": (w, u, *tail),
        "topic": (w, b, *tail),
        "reflected": (w, v * b, v, *tail),
    }


def supported(table: Index, trial: Change) -> bool:
    """Verify every four-word Collection affected by the change."""
    body = trial.body()
    for j in range(
        max(0, trial.start - 3), min(len(body) - 3, trial.start + len(trial.replaced))
    ):
        if not table.contains(body[j : j + 4]):
            return False
    return True


class Opening(NamedTuple):
    """Hold the visible prompt and the candidates it supplies fixed."""

    prompt: list[int]
    ends: Ends


type Head = list[tuple[Rank, Change]]


def shortlist(
    writer: Writer,
    cols: Columns,
    request: Opening,
    other: Topic,
    *,
    displaced: bool,
) -> dict[str, Head]:
    """Hold a bounded number of proposals for the full occurrence tests."""
    visible = set(other.cues)
    blocked = visible.union(request.prompt)
    methods = ("both",) if displaced else CHECKS
    best: dict[str, Head] = {m: [] for m in methods}
    for change in intervals(writer.table, request.ends, other):
        if not blocked.isdisjoint(change.replaced) or not visible.isdisjoint(
            change.source.words
        ):
            continue
        ranks = prioritise(change, cols.test(change))
        for view, head in best.items():
            item = ranks[view], change
            if len(head) < CAP:
                heappush(head, item)
            elif item > head[0]:
                heapreplace(head, item)
    return best


def choose(
    writer: Writer,
    cols: Columns,
    request: Opening,
    other: Topic,
    *,
    displaced: bool = False,
) -> dict[str, Change]:
    """No proposal, including an ablation, may violate the novelty limit."""
    groups = shortlist(writer, cols, request, other, displaced=displaced)
    selected: dict[str, Change] = {}
    for method, head in groups.items():
        for _, c in sorted(head, reverse=True):
            if method != "both" and not supported(writer.table, c):
                continue
            if not novel(writer.table, c.body()):
                continue
            if method == "both":
                selected.setdefault("unrestricted", c)
                if not supported(writer.table, c):
                    continue
            selected[method] = c
            break
    return selected


def show(writer: Writer, cols: Columns, prompt: str) -> None:
    """Compare all rules on one prefix."""
    words = writer.table.encode(tokenize(prompt).split())
    left = align(sources(writer, words, BUDGET), 1024)
    other = topic(writer, words, BUDGET)
    print(
        prompt, len(left.all), [writer.table.words[x] for x in other.cues], flush=True
    )
    if left.all:
        print("copy", writer.display(left.all[0].words))
    chosen = choose(writer, cols, Opening(words, left), other)
    for name in (*CHECKS, "unrestricted"):
        if name not in chosen:
            print(name, "[no proposal]")
            continue
        c = chosen[name]
        print(name, writer.display(c.body()), "from", writer.display(c.source.words))
        print(
            "  origin positions",
            c.source.at,
            c.cue,
            "new interval",
            c.at,
            len(c.replaced),
            "scores",
            cols.test(c),
            c.strength,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt", nargs="+")
    args = parser.parse_args()
    writer = Writer.open()
    cols = Columns()
    for prompt in args.prompt:
        show(writer, cols, prompt)
