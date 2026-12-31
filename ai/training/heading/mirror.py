"""Read a concealed heading from its body, then give it a turn as the next origin."""

from __future__ import annotations

import argparse
import json
import mmap
from bisect import bisect_left
from typing import TYPE_CHECKING, NamedTuple

from ai.training.heading.openings import sample
from ai.training.heading.predict import rotate
from ai.training.heading.validation import WORK
from ai.training.heading.writer import (
    DIRECT,
    LATER,
    LINE,
    MINIMUM,
    Writer,
)

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path

    from ai.training.heading.writer import (
        Opening,
        Vote,
        Words,
    )

LEAD = 1 << 31
WIDTH = 7
BODY = ("body", "previous", "lead", "paired", "rotate")
METHODS = ("old", *BODY, "union", "rotated_union")


class Column(NamedTuple):
    """Two candidate lines from the same observations and the same opening cue."""

    cue: int
    origin: int
    total: int
    ends: int
    here: int
    here_count: int
    after: int
    after_count: int

    def choice(self, *, after: bool) -> tuple[int, int, int]:
        """Use the same denominator as the forward writer for each question."""
        if after:
            return self.after, self.after_count, self.total - self.ends
        return self.here, self.here_count, self.total


class Proposal(NamedTuple):
    """Read an intermediate line, then write the next line in two ways."""

    here: int
    via: int
    direct: int


class Table:
    """Retrieve matching body and lead or body and prior positions."""

    def __init__(self, folder: Path = WORK) -> None:
        """Open only training records."""
        with (folder / "mirror").open("rb") as f:
            self.data: memoryview[int] = memoryview(
                mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
            ).cast("I")
        self.labels = self.data[::WIDTH]
        self.blocks: dict[int, tuple[int, int]] = {}
        pos = 0
        with (folder / "mirror.tsv").open(encoding="utf-8") as f:
            for line in f:
                cue, first, stop = map(int, line.split())
                if pos != first or first >= stop or self.labels[first]:
                    raise ValueError("Misaligned columns")
                self.blocks[cue] = first, stop
                pos = stop
        if WIDTH * pos != len(self.data):
            raise ValueError("Invalid table size")

    def rows(self, q: Opening, body: Sequence[int]) -> Iterator[Column]:
        """Identify columns without referring to the concealed line."""
        keys = [0, q.prior or LATER, *(c | LEAD for c in q.cues)]
        for cue in body:
            if cue not in self.blocks:
                continue
            first, stop = self.blocks[cue]
            for k in keys:
                i = bisect_left(self.labels, k, first, stop)
                if i < stop and self.labels[i] == k:
                    yield Column(cue, *self.data[i * WIDTH : (i + 1) * WIDTH])


def decide(rows: list[Column], *, after: bool) -> int:
    """Choose only from repeated observed alignments, or return zero."""
    winner = 0
    rank = (0.0, 0, 0, 0)
    for r in rows:
        code, support, n = r.choice(after=after)
        if not code or n < MINIMUM:
            continue
        key = (support / n, n, -r.cue, -r.origin)
        if key > rank:
            winner, rank = code, key
    return winner


def sources(t: Table, q: Opening, body: Sequence[int]) -> dict[str, list[Column]]:
    """Separate body alone, each second origin and their union."""
    rows = list(t.rows(q, body))
    return {
        "body": [r for r in rows if not r.origin],
        "previous": [r for r in rows if 0 < r.origin < LEAD],
        "lead": [r for r in rows if r.origin >= LEAD],
        "paired": [r for r in rows if r.origin],
    }


def following(w: Writer, q: Opening, h: int) -> int:
    """Use one full spelling as an origin, replacing the concealed paragraph."""
    return w.align(DIRECT, h or LATER, q.cues).choose(LINE).code


def combined(rows: list[Column], v: Vote, *, after: bool) -> int:
    """Let the old alignment keep its vote in the expanded set of columns."""
    old = Column(0, v.cue, v.openings, 0, v.code, v.votes, v.code, v.votes)
    return decide([old, *rows], after=after) or v.code


def infer(
    w: Writer, t: Table, q: Opening, body: Words, donor: Words
) -> dict[str, Proposal]:
    """Generate with and without the inferred line. Never use that line's identity."""
    columns = sources(t, q, w.origins(body))
    other = sources(t, q, w.origins(donor))
    a = w.direct(q).choose(LINE)
    b = w.align(DIRECT, LATER, q.cues).choose(LINE)
    result = {"old": Proposal(a.code, following(w, q, a.code), b.code)}
    for name, pool in (("union", columns), ("rotated_union", other)):
        h = combined(pool["paired"], a, after=False)
        result[name] = Proposal(
            h, following(w, q, h), combined(pool["paired"], b, after=True)
        )
    for method in BODY:
        used = other if method == "rotate" else columns
        rows = used["paired" if method == "rotate" else method]
        base = used["body"]
        here = decide(rows, after=False) or decide(base, after=False) or a.code
        direct = decide(rows, after=True) or decide(base, after=True) or b.code
        result[method] = Proposal(here, following(w, q, here), direct)
    return result


def write(split: str) -> None:
    """Write a continuation after every exposed body, even at the end of a page."""
    table, w = Table(), Writer()
    items = []
    words = []
    for entry in sample(w, split):
        if entry.outcome.after:
            items.append((entry.page, entry.cut, entry.prompt))
            words.append(entry.outcome.after)
    order = rotate(items)
    print("bodies", len(items), "fixed", sum(i == j for i, j in order.items()))
    with (WORK / f"mirror.{split}.jsonl").open("w", encoding="utf-8") as out:
        for i, (page, cut, q) in enumerate(items):
            answers = infer(w, table, q, words[i], words[order[i]])
            out.write(
                json.dumps(
                    [page, cut, q, words[i], answers],
                    ensure_ascii=False,
                    separators=(",", ":"),
                )
                + "\n"
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    write(parser.parse_args().split)
