"""Find whole rows that change order and at most one Mass per side."""

from __future__ import annotations

import argparse
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

ROOT = Path("tmp/symbols")
DATA = ROOT / "tatoeba"
OUT = ROOT / "discover_movements"
LEAST = 4
MOST = 16
type Words = tuple[str, ...]
type Pattern = tuple[int, ...]
type Entry = tuple[int, Words]


class Order(NamedTuple):
    """Number consecutive Collections in source order, reserving zero for an edit."""

    before: Pattern
    after: Pattern
    remove: str
    add: str

    def inverse(self) -> Order:
        """Describe the same movement read from the other end."""
        names = {k: i for i, k in enumerate(filter(None, self.after), 1)}
        names[0] = 0
        return Order(
            tuple(names[i] for i in self.after),
            tuple(names[i] for i in self.before),
            self.add,
            self.remove,
        )

    def show(self) -> str:
        """Print the two orders with letters for the retained Collections."""

        def line(items: Pattern, mark: str) -> str:
            return " ".join(chr(64 + i) if i else f"[{mark}]" for i in items)

        return line(self.before, self.remove) + " → " + line(self.after, self.add)


class Aligned(NamedTuple):
    """Refer to each Collection by its one-based index in a reordering."""

    order: Order
    pieces: tuple[Words, ...]

    def prefix(self) -> Words:
        """Keep only target positions strictly before a new Mass."""
        j = self.order.after.index(0)
        return tuple(s for i in self.order.after[:j] for s in self.pieces[i - 1])

    def inverse(self) -> Aligned:
        """Swap source and destination while keeping all witnesses."""
        return Aligned(
            self.order.inverse(),
            tuple(self.pieces[i - 1] for i in self.order.after if i),
        )

    def rows(self) -> tuple[Words, Words]:
        """Reproduce both rows exactly."""

        def stitch(items: Pattern, mark: str) -> Words:
            return tuple(
                s for i in items for s in (self.pieces[i - 1] if i else (mark,))
            )

        x = self.order
        return stitch(x.before, x.remove), stitch(x.after, x.add)

    def canonical(self) -> Aligned:
        """Present the smaller of the two equally valid orientations first."""
        return min(self, self.inverse())


def signatures(source: Path, *, limit: int = MOST) -> dict[int, list[Entry]]:
    """Deduplicate after folding case, preserving token boundaries and marks."""
    seen: dict[Words, int] = {}
    with source.open(encoding="utf-8") as text:
        for i, line in enumerate(text):
            row = line.casefold().split()
            if LEAST <= len(row) <= limit:
                seen.setdefault(tuple(map(sys.intern, row)), i)
    result: dict[int, list[Entry]] = defaultdict(list)
    for words, i in seen.items():
        result[len(words)].append((i, words))
    return dict(result)


def grouped(rows: Sequence[Entry], size: int) -> Iterator[list[tuple[int, Words, str]]]:
    """Collect equal inventories after omitting zero or one position per row."""
    found: dict[Words, int | list[int]] = {}
    width = size + 2

    def offer(key: Words, index: int) -> None:
        old = found.get(key)
        if old is None:
            found[key] = index
        elif isinstance(old, int):
            found[key] = [old, index]
        else:
            old.append(index)

    for k, (_, words) in enumerate(rows):
        bag = tuple(sorted(words))
        if len(bag) == size:
            offer(bag, k * width)
            continue
        if len(bag) != size + 1:
            raise ValueError("Inconsistent size")
        for p, x in enumerate(bag):
            if p == 0 or x != bag[p - 1]:
                offer(bag[:p] + bag[p + 1 :], k * width + words.index(x) + 1)
    for matches in found.values():
        if isinstance(matches, list):
            group: list[tuple[int, Words, str]] = []
            for code in matches:
                k, p = divmod(code, width)
                i, row = rows[k]
                group.append((i, row, row[p - 1] if p else ""))
            yield group


def retained(row: Words, absent: str) -> set[Words]:
    """All possible orders when omitting one occurrence of the changed Mass."""
    if not absent:
        return {row}
    return {row[:i] + row[i + 1 :] for i, x in enumerate(row) if x == absent}


def displaced(
    group: list[tuple[int, Words, str]],
) -> Iterator[tuple[int, int, Words, Words, str, str]]:
    """Compare different retained orders, even when a Mass has two occurrences."""
    forms: dict[Words, list[tuple[int, Words, str, set[Words]]]] = defaultdict(list)
    for i, words, edit in group:
        kept = retained(words, edit)
        forms[min(kept)].append((i, words, edit, kept))

    for a, b in combinations(forms.values(), 2):
        for i, left, x, ka in a:
            for j, right, y, kb in b:
                if x and x == y:
                    # Identical inventories enter once, at full width.
                    continue
                if ka.isdisjoint(kb):
                    yield i, j, left, right, x, y


def compress(a: Words, b: Words, path: Pattern, x: str, y: str) -> Aligned:
    """Turn each maximal run of preserved adjacencies into a single Collection."""
    start = -1
    pieces: list[Words] = []
    first: list[int] = []
    second = [-1] * len(b)
    for i, p in enumerate(path):
        if p < 0:
            first.append(0)
        elif i == 0 or path[i - 1] < 0 or path[i - 1] + 1 != p:
            start = i
            first.append(len(pieces) + 1)
            second[p] = len(pieces) + 1
        if p >= 0 and (i + 1 == len(path) or path[i + 1] != p + 1):
            pieces.append(a[start : i + 1])
    if y:
        [pos] = set(range(len(b))) - set(path)
        second[pos] = 0
    out = Aligned(
        Order(tuple(first), tuple(p for p in second if p >= 0), x, y), tuple(pieces)
    )
    if out.rows() != (a, b):
        raise ValueError("Movement lost a witness")
    return out


def align(a: Words, b: Words, x: str, y: str) -> Aligned | None:
    """Keep a unique alignment using the fewest contiguous runs of shared Masses."""
    options: list[tuple[int, ...]] = [
        tuple(j for j, t in enumerate(b) if s == t) for s in a
    ]
    cap = len(a) + 1
    winner: Pattern | None = None
    path: list[int] = []

    def walk(used: int, runs: int, *, skipped: bool) -> None:
        nonlocal cap, winner
        if runs > cap:
            return
        i = len(path)
        if i == len(a):
            if skipped:
                winner = None if runs == cap else tuple(path)
                cap = runs
            return
        prev = path[-1] if path else -1
        for j in options[i]:
            flag = 1 << j
            if not used & flag:
                path.append(j)
                walk(
                    used | flag, runs + int(prev < 0 or prev + 1 != j), skipped=skipped
                )
                path.pop()
        if not skipped and a[i] == x:
            path.append(-1)
            walk(used, runs, skipped=True)
            path.pop()

    walk(0, 0, skipped=not x)
    return None if winner is None else compress(a, b, winner, x, y)


def inventory(source: Path, destination: Path, *, limit: int = MOST) -> None:
    """Keep row indices and positions so the complete table can be audited."""
    parts = signatures(source, limit=limit)
    with destination.open("w", encoding="utf-8") as file:
        for size in range(LEAST - 1, limit + 1):
            counts: Counter[str] = Counter()
            rows = [*parts.get(size, []), *parts.get(size + 1, [])]
            print("kept", size, "source", len(parts.get(size, [])), flush=True)
            for group in grouped(rows, size):
                counts["groups"] += 1
                for i, j, a, b, x, y in displaced(group):
                    counts["different"] += 1
                    alignment = align(a, b, x, y)
                    if alignment is None:
                        counts["ambiguous"] += 1
                        continue
                    order, pieces = alignment
                    fields = (
                        i,
                        j,
                        x,
                        y,
                        *(
                            ",".join(map(str, z))
                            for z in (order.before, order.after, map(len, pieces))
                        ),
                    )
                    print(*fields, sep="\t", file=file)
                    counts[
                        "exchanged" if x and y else "added" if x or y else "same"
                    ] += 1
            print(size, dict(counts), flush=True)


def read(source: Path, observations: Path) -> Iterator[tuple[int, int, Aligned]]:
    """Decode the position table and verify its links to source rows."""
    with observations.open(encoding="utf-8") as f:
        ids = {int(k) for line in f for k in line.split("\t", 2)[:2]}
    with source.open(encoding="utf-8") as f:
        rows = {
            i: tuple(line.casefold().split()) for i, line in enumerate(f) if i in ids
        }
    with observations.open(encoding="utf-8") as f:
        for line in f:
            left, right, x, y, *spec = line.rstrip("\n").split("\t")
            before, after, widths = (tuple(map(int, s.split(","))) for s in spec)
            a, b = rows[int(left)], rows[int(right)]
            start = 0
            chunks: list[Words] = []
            for k in before:
                if k:
                    chunks.append(a[start : start + widths[k - 1]])
                    start += widths[k - 1]
                else:
                    start += 1
            movement = Aligned(Order(before, after, x, y), tuple(chunks))
            if movement.rows() != (a, b):
                raise ValueError("Source and movement disagree")
            yield int(left), int(right), movement


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("train", "dev", "test"))
    part = parser.parse_args().part
    OUT.mkdir(exist_ok=True, parents=True)
    inventory(DATA / f"{part}.txt", OUT / f"{part}.tsv")
