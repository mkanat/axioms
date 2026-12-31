"""Select the original book positions behind the utterance comparisons."""

from __future__ import annotations

import os
from array import array
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.tables import PG
from ai.training.lexicon.opposites.blind import BLIND, PACKET, key
from ai.training.lexicon.opposites.continue_pairs import patterns
from ai.training.lexicon.opposites.exclude import events, vocabulary
from ai.training.lexicon.opposites.screen import OUT
from ai.training.lexicon.opposites.write import evidence

if TYPE_CHECKING:
    from collections.abc import Iterator

BOOK = OUT / "passages"
CLIP = 14
type Edge = tuple[int, int]


class Passage(NamedTuple):
    """One ordered pair of actual token positions on one book."""

    doc: int
    start: int
    x: int
    gap: int
    marker: int
    y: int

    def intersects(self, other: Passage) -> bool:
        """Avoid a shared endpoint or nearby passage within a packet."""
        return (
            self.x in {other.x, other.y}
            or self.y in {other.x, other.y}
            or (self.doc == other.doc and abs(self.start - other.start) < 100)
        )


def edge(x: int, y: int) -> Edge:
    """Coalesce both directions for initial selection only."""
    return (x, y) if x < y else (y, x)


def required() -> dict[Edge, int]:
    """Verify any repeated spelling pair is assigned the same book condition."""
    ids = vocabulary()
    expected: dict[Edge, bool] = {}
    with (BLIND / "paths").open() as f:
        for line in f:
            group, _, x, y, *_ = line.split()
            pair = edge(ids[x].code, ids[y].code)
            if expected.setdefault(pair, group != "control") != (group != "control"):
                raise ValueError("Inconsistent treatment")
    result = {
        edge(ids[x].code, ids[y].code): d["initial"]
        for x, y, d in evidence()
        if edge(ids[x].code, ids[y].code) in expected
    }
    if {pair: bool(n) for pair, n in result.items()} != expected:
        raise ValueError("Wrong eligibility")
    return result


def select() -> Iterator[tuple[Passage, Passage | None]]:
    """Match X, Y, their order and M on a second book without any qualifying U."""
    planned = required()
    active = {i for p in planned for i in p}
    first = {}
    others: dict[tuple[int, int, int], list[Passage]] = {}
    for raw in events():
        if raw[2] not in active or raw[5] not in active:
            continue
        t = Passage(*raw)
        p = edge(t.x, t.y)
        if p not in planned:
            continue
        if bool(t.marker) == bool(planned[p]):
            first.setdefault(p, t)
        if planned[p] and not t.marker:
            seen = others.setdefault((t.x, t.gap, t.y), [])
            if not seen or (len(seen) == 1 and seen[0].doc != t.doc):
                seen.append(t)
    for p, target in sorted(planned.items()):
        a = first[p]
        if target and a.start != target:
            raise ValueError("Wrong source position")
        b = next(
            (item for item in others.get((a.x, a.gap, a.y), []) if item.doc != a.doc),
            None,
        )
        yield a, b


def windows(passages: list[Passage]) -> dict[Passage, str]:
    """Show up to fourteen positions on each side without leaving a paragraph."""
    gaps = {r.gap // 2: r.after for r in patterns()}
    with (PG / "index/words").open() as f:
        names = [s.removesuffix("\n").replace("[", "(").replace("]", ")") for s in f]
    out = {}
    with (PG / "index/text").open("rb") as f:
        for t in passages:
            middle = gaps[t.gap]
            length = len(middle) + 2
            start = max(t.start - CLIP, 0)
            data: array[int] = array(
                "I", os.pread(f.fileno(), 4 * (length + 2 * CLIP), 4 * start)
            )
            i = t.start - start
            if tuple(data[i : i + length]) != (t.x, *middle, t.y):
                raise ValueError("Wrong endpoints")
            before = list(data[:i][::-1])
            after = list(data[i + length : i + length + CLIP])
            left = before[: before.index(0)] if 0 in before else before
            right = after[: after.index(0)] if 0 in after else after
            phrase = [
                *(names[k] for k in reversed(left)),
                f"[{names[t.x]}]",
                *(names[k] for k in middle),
                f"[{names[t.y]}]",
                *(names[k] for k in right),
            ]
            out[t] = " ".join(phrase)
    return out


def packets(items: list[Passage], reader: int) -> list[list[Passage]]:
    """Give neither member of a pair to the session seeing its other use."""
    count = (len(items) + PACKET - 1) // PACKET
    chunks: list[list[Passage]] = [[] for _ in range(count)]
    for t in sorted(items, key=lambda item: key("group", reader, *item)):
        available = [
            j
            for j, row in enumerate(chunks)
            if len(row) < PACKET and not any(t.intersects(old) for old in row)
        ]
        if not available:
            chunks.append([])
            available = [len(chunks) - 1]
        j = min(available, key=lambda i: (len(chunks[i]), key("chunk", reader, *t, i)))
        chunks[j].append(t)
    for part in chunks:
        part.sort(key=lambda t: key("position", reader, *t))
    return chunks


def run() -> None:
    """Publish positions and responses only in the ignored directory."""
    BOOK.mkdir(exist_ok=True)
    selected = list(select())
    items = []
    with (BOOK / "pairs").open("w") as out:
        for primary, other in selected:
            items.append(primary)
            print(*primary, *(other or ()), file=out)
            if other:
                items.append(other)
    if len(set(items)) != len(items):
        raise ValueError("Repeated book passage")
    print("initial", len(selected), "with controls", len(items) - len(selected))
    text = windows(items)
    n = 0
    with (BOOK / "keys").open("w") as out:
        for reader in (0, 1):
            chunks = packets(items, reader)
            print("reader", reader, Counter(map(len, chunks)))
            for chunk in chunks:
                n += 1
                with (BOOK / f"{n:02d}.txt").open("w") as dest:
                    for i, t in enumerate(chunk, 1):
                        print(i, text[t], sep="\t", file=dest)
                        print(n, i, reader, *t, key("passage", text[t]), file=out)
    print("packets", n)


if __name__ == "__main__":
    run()
