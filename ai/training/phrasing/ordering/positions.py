"""Discover changes of position between two introductions from other title pairs."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.definitions.run import WIDTH, rare
from ai.training.phrasing.placements import Name, neighbors

if TYPE_CHECKING:
    from array import array
    from collections.abc import Iterator, Sequence

    from ai.training.completion.index import Index
    from ai.training.definitions.run import Corpus

type Pair = tuple[int, int]
SCOPE = 8
OPENING = 40
LIMIT = 65_536


class Origin(NamedTuple):
    """Keep the edges between the visible span, an origin and the last position."""

    code: int
    before: int
    visible: int
    final: int

    def place(self, preceding: int, interval: Sequence[int]) -> int:
        """Match one visible title after this origin, taking the other from the row."""
        if self.visible:
            # The known span also lay to the right. It can recover this title
            # if its adjacent Mass survives between the origin and the title.
            return -1 if self.visible in interval else 1
        # Only the open slot lay to the right. Require the same two edges.
        if self.before and self.before != preceding:
            return 0
        return int(bool(interval) and interval[-1] == self.final)


def origin(table: Index, prompt: list[int], start: int, stop: int) -> Origin | None:
    """Take a distinctive Mass closest to either edge of the visible span."""
    anchors = rare(table, prompt[:start] + prompt[stop:])
    choices = [
        (max(start - i, i - stop + 1), table.frequency(code), i)
        for i, code in enumerate(prompt)
        if (i < start or i >= stop) and code in anchors and distinctive(table, code)
    ]
    if not choices:
        return None
    _, _, i = min(choices)
    if i < start:
        return Origin(prompt[i], 0, prompt[start - 1], prompt[-1])
    return Origin(prompt[i], prompt[i - 1] if i > stop else 0, 0, prompt[-1])


def distinctive(table: Index, code: int) -> bool:
    """Use the same frequency limit as the phrasing study."""
    return (
        code > 0
        and table.words[code].isalnum()
        and 1000 * table.frequency(code) <= len(table.positions)
    )


def witnesses(book: Corpus, case: array[int], at: Origin) -> Iterator[Pair]:
    """Map pairs of article numbers into the order of the prompt's two slots."""
    t = book.table
    places = t.witnesses([at.code], 1)
    stride = 1 + (len(places) - 1) // LIMIT
    breaks = {t.ids[x] for x in (".", "?", "!") if x in t.ids}
    for p in places[:: max(1, stride)]:
        row = t.row(p)
        owner = book.names[row]
        if not owner or (at.before and t.text[p - 1] != at.before):
            continue
        stop = min(t.starts[row + 1] - 1, p + SCOPE + WIDTH)
        words = tuple(t.text[p:stop])
        for name in neighbors(book, case, words, Name("", 0, 1)):
            if name.title == owner:
                continue
            middle = words[1 : name.start]
            if name.start > SCOPE or breaks.intersection(middle):
                break
            sign = at.place(t.text[p - 1], middle)
            other = book.pages[name.title]
            if sign:
                yield (row, other) if sign > 0 else (other, row)
            break


class Shift(NamedTuple):
    """Two left neighbors and the count of distinct Masses taking each placement."""

    first: int
    second: int
    direct: int
    reverse: int


def placements(table: Index, row: int) -> dict[int, int]:
    """For each distinctive Mass record its immediate left neighbor at first use."""
    left, right = table.starts[row : row + 2]
    result = {}
    for p in range(left, min(right - 1, left + OPENING)):
        w = table.text[p]
        if distinctive(table, w):
            result.setdefault(w, table.text[p - 1] if p > left else 0)
    return result


def shift(table: Index, pairs: Sequence[Pair]) -> Shift:
    """Count each shared Mass just once for a given change of neighbors."""
    seen: dict[Pair, set[int]] = defaultdict(set)
    for a, b in pairs:
        x, y = placements(table, a), placements(table, b)
        for w in x.keys() & y.keys():
            u, v = x[w], y[w]
            if u != v and u and v:
                seen[(u, v)].add(w)

    def difference(uv: Pair) -> int:
        u, v = uv
        return len(seen[uv]) - len(seen.get((v, u), ()))

    if not seen:
        return Shift(0, 0, 0, 0)
    u, v = max(sorted(seen), key=difference)
    return Shift(u, v, len(seen[(u, v)]), len(seen.get((v, u), ())))


def rotate(pairs: Sequence[Pair]) -> list[Pair]:
    """Break the pairing while keeping each side's observed titles intact."""
    n = len(pairs)
    return [(a, pairs[(i + n // 2) % n][1]) for i, (a, _) in enumerate(pairs)]
