"""Verify small matrices by trying every interval and every donor directly."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import product
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.opening.ledger import Site, Stats, Vote

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.prose.opening.ledger import Tokens

type Ends = tuple[Tokens, Tokens]
type Evidence = dict[Site, Tokens]
type FrameTable = dict[Ends, Evidence]


def widths(
    p: Tokens, alphabet: Sequence[int], frequency: Sequence[int], tier: int
) -> Iterator[int]:
    """Check each width independently, using the number of training occurrences."""
    for size in range(1, 6):
        if size + 5 > len(p):
            continue
        if not alphabet[p[0]] or not alphabet[p[size - 1]]:
            continue
        least = min(
            frequency[i] if i < len(frequency) else 0 for i in p[:size] if alphabet[i]
        )
        if least < (100000, 1000000)[tier]:
            yield size


def observations(
    rows: Sequence[Tokens], alphabet: Sequence[int], frequency: Sequence[int], tier: int
) -> FrameTable:
    """Read every position and width in training order, including failures to return."""
    groups: FrameTable = defaultdict(dict)
    for r, a in enumerate(rows):
        for q in range(6, len(a) + 1):
            p = a[:q]
            for w in widths(p, alphabet, frequency, tier):
                matching = [i for i in range(6) if a[q + i : q + i + w] == p[:w]]
                y = Site(
                    r,
                    q,
                    w,
                    min(matching, default=6),
                    int(w not in widths(p, alphabet, frequency, 0)),
                )
                groups[(p[w : w + 2], p[-3:])][y] = p[w:]
    return groups


def enough(a: Evidence, rows: Sequence[Tokens], pages: Sequence[int]) -> bool:
    """Count independent pages separately from distinct Collections."""
    positive = [s for s in a if s.step < 6]
    return (
        len({pages[s.row] for s in positive}) >= 3
        and len({rows[s.row][: s.width] for s in positive}) >= 3
    )


def lengths(p: Tokens, d: Tokens, b: int, c: int) -> Iterator[tuple[int, int]]:
    """Enumerate all nonoverlapping flanks of the two Collections."""
    size = min(len(p), len(d))
    for i in range(b, size - c + 1):
        if p[:i] != d[:i]:
            continue
        for j in range(c, size - i + 1):
            if p[-j:] == d[-j:]:
                yield i, j


def stats(g: Evidence, pages: Sequence[int]) -> Stats:
    """Tally the complete pool, counting distinct articles once."""
    return Stats(len(g), len({pages[k.row] for k in g}), sum(k.step < 6 for k in g))


class Aligned(NamedTuple):
    """One eligible origin and its full set of nearest sites."""

    width: int
    left: int
    right: int
    group: Evidence
    exact: int
    length: int
    best: Evidence


def align(
    p: Tokens,
    valid: Iterator[int],
    groups: FrameTable,
    rows: Sequence[Tokens],
    pages: Sequence[int],
) -> Aligned | None:
    """Choose all qualifying flanks, then compare them in priority order."""
    winner = None
    top = (0, 0, 0, 0)
    for w in valid:
        for b, c in product(range(2, 13), range(3, 13)):
            if w + b + c > len(p):
                continue
            left, right = p[w : w + b], p[-c:]
            options = groups.get((left[:2], right[-3:]), {})
            v = {
                s: d
                for s, d in options.items()
                if len(d) >= b + c and d[:b] == left and d[-c:] == right
            }
            if not enough(v, rows, pages):
                continue
            key = (b + c, c, stats(v, pages).returns, -w)
            if key > top:
                winner = (w, b, c, v)
                top = key
    if winner is None:
        return None
    w, b, c, v = winner
    quality = {
        s: (int(p[w:] == d), max(i + j for i, j in lengths(p[w:], d, b, c)))
        for s, d in v.items()
    }
    best = max(quality.values())
    closest = {s: d for s, d in v.items() if quality[s] == best}
    return Aligned(w, b, c, v, *best, closest)


def choose(
    v: Evidence, rows: Sequence[Tokens], width: int, *, column: bool
) -> tuple[Site, Vote]:
    """Resolve ties by finding the first site with the maximal count."""
    replies: dict[Site, Tokens] = {}
    for s in v:
        answer = (*rows[s.row][s.cut :], 0)
        if width and s.step < 6:
            answer = (
                answer[: s.step] + tuple(range(-width, 0)) + answer[s.step + s.width :]
            )
        replies[s] = answer[:6]
    tied = False
    alive = replies
    for i in range(6 if column else 1):
        if len(set(alive.values())) == 1:
            break
        names = {s: x[i : i + 1] if column else x for s, x in alive.items()}
        counts = Counter(names.values())
        high = max(counts.values())
        tied |= sum(n == high for n in counts.values()) > 1
        selected = next(y for y in names.values() if counts[y] == high)
        alive = {s: x for s, x in alive.items() if names[s] == selected}
    if len(set(alive.values())) != 1:
        raise ValueError("Did not converge")
    return next(iter(alive)), Vote(len(alive), int(tied), 0)
