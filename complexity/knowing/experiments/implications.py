"""Replay checked implications while pruning a SAT search.

Two example certificates are accepted. One is a resolution proof about
one question. The other maps any solution of one question to a solution
of a different question, with no need to decide either.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from .books import Formula
from .resolution import normalize, replay

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable


class RejectedError(ValueError):
    """A run that supplies no proof about the original formula."""


@dataclass(frozen=True)
class Refutation:
    """A derivation of the empty clause from the designated question."""

    index: int
    data: bytes


@dataclass(frozen=True)
class MapSolution:
    """For each target variable give a signed source variable."""

    index: int
    target: int
    literals: tuple[int, ...]


type Packet = Refutation | MapSolution
type Batch = tuple[Formula, ...]
type Supply = Callable[[Batch], Packet | None]


def maps(source: Formula, target: Formula, literals: tuple[int, ...]) -> bool:
    """Each mapped clause is tautological or follows from one source clause."""
    if len(literals) != target.n or any(not 0 < abs(x) <= source.n for x in literals):
        return False
    old = [set(c) for c in normalize(source.clauses)]
    for clause in target.clauses:
        new = {literals[x - 1] if x > 0 else -literals[-x - 1] for x in clause}
        if not any(-x in new for x in new) and not any(c <= new for c in old):
            return False
    return True


def permits(q: Batch, packet: Packet) -> bool:
    """Check that the designated position cannot be the sole yes."""
    if not 0 <= packet.index < len(q):
        return False
    source = q[packet.index]
    if isinstance(packet, Refutation):
        try:
            replay(normalize(source.clauses), packet.data)
        except ValueError:
            return False
        return True
    j = packet.target
    return 0 <= j < len(q) and j != packet.index and maps(source, q[j], packet.literals)


def restrict(f: Formula, prefix: int, length: int) -> Formula:
    """Force the low bits by adding unit clauses."""
    if not 0 <= length <= f.n or not 0 <= prefix < 1 << length:
        raise ValueError("Invalid prefix")
    pins = [((i + 1) if prefix >> i & 1 else -(i + 1),) for i in range(length)]
    return Formula.padded(f.n, (*f.clauses, *pins))


def play(f: Formula, m: int, supply: Supply) -> int | None:
    """Return a witness or certify emptiness. Refuse to proceed on a failed check."""
    if m < 1:
        raise ValueError("A positive batch size is required")
    live = [0]
    for i in range(f.n):
        live += [x | (1 << i) for x in live]
        while len(live) >= m:
            batch = tuple(restrict(f, x, i + 1) for x in live[:m])
            packet = supply(batch)
            if packet is None or not permits(batch, packet):
                raise RejectedError("Missing or invalid implication")
            del live[packet.index]
    return next((x for x in live if f.satisfies(x)), None)


def verify(f: Formula, m: int, transcript: Iterable[Packet]) -> bool:
    """Accept an exact transcript only if the entire final list fails."""
    packets = iter(transcript)
    try:
        result = play(f, m, lambda _: next(packets, None))
    except RejectedError:
        return False
    return result is None and next(packets, None) is None
