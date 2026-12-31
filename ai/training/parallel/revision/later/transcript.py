"""Use signed positions and aligned names in two versions of an exchange."""

from __future__ import annotations

from collections import defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING

from ai.training.parallel.align import tokenize, winners
from ai.training.parallel.compose import extend
from ai.training.parallel.revision.blocks import examples, project, rank
from ai.training.parallel.revision.choose import events
from ai.training.parallel.revision.signals import locate

if TYPE_CHECKING:
    from ai.training.parallel.align import Row, Span
    from ai.training.parallel.revision.signals import Signal

type Labels = tuple[str, str, str, str]
type Register = tuple[Row, ...]


def make(
    labels: Labels,
    *,
    depth: int,
    flip: bool = False,
    reverse: bool = False,
    remove: bool = False,
) -> Register:
    """Generate the additional prompt evidence independently of any request."""
    x, y, u, v = labels
    names = (("Lira", "Pera"), ("Doro", "Thal"), ("Jano", "Reva"))
    a, b = names[0]
    c, d = names[depth]
    if flip:
        x, y, u, v = y, x, v, u
    lines = [
        f"{a} wrote {x} to {b}.",
        f"{b} wrote {y} to {a}.",
        f"{c} wrote {u} to {d}.",
        f"{d} wrote {v} to {c}.",
    ]
    if not remove:
        for i in range(depth):
            left = names[i]
            right = names[i + 1]
            if i == 0 and reverse:
                right = right[::-1]
            lines.extend(
                f"The other name for {p} was {q}."
                for p, q in zip(left, right, strict=True)
            )
    return tuple(
        tokenize(row.casefold())
        for row in sorted(lines, key=lambda s: sha256(s.encode()).digest())
    )


def aligned(rows: Register, s: Signal) -> dict[int, set[Span]]:
    """Keep the differing occupants of the same signed position."""
    u, v = (events(rows, (w,)) for w in (s.first, s.second))
    result: dict[int, set[Span]] = defaultdict(set)
    for i, x in u - v:
        for j, y in v - u:
            if i == j:
                result[i].add(((x,), (y,)))
    return dict(result)


def follow(rows: Register, s: Signal, *, depth: int, absolute: bool = False) -> int:
    """Carry a position through changes inferred in separate records."""
    records = [row for row in rows if not any(w in row for w in s)]
    later = events(rows, (s.new,))
    vote = 0
    for d, original in aligned(rows, s).items():
        current = original
        known = original.copy()
        for _ in range(depth):
            current = extend(records, known, current)
            known |= current
        for x, y in current:
            if len(x) != 1 or len(y) != 1:
                continue
            for offset in (d, -d) if absolute else (d,):
                vote += int((offset, x[0]) in later) - int((offset, y[0]) in later)
    return vote


def write(
    text: str, rows: Register, *, depth: int, absolute: bool = False
) -> list[Row]:
    """Select among candidate endings using only the supplied observations."""
    records = examples(text)
    proposals = [project(r, separate=False) for r in records]
    scores = [rank(r)["whole"] for r in records]
    top = [i for i, n in enumerate(scores) if n == max(scores)]
    if len(top) == 2:
        a, b = top
        found = locate(records[a], records[b])
        result = sum(follow(rows, s, depth=depth, absolute=absolute) for s in found)
        if result:
            return [proposals[a if result > 0 else b]]
    return winners([proposals[i] for i in top])
