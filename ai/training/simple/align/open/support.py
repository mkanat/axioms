"""Check fixed decisions against independent calculations on the linked rows."""

from __future__ import annotations

import struct
from collections import Counter
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.align.ledger import FIELDS, METHODS, MISSING, Decision, request
from ai.training.simple.align.prepare import DIGIT, HIDDEN, MASS, MAX, UPPER

if TYPE_CHECKING:
    from pathlib import Path

ORIGIN = struct.Struct("<Q4I")
ROW = struct.Struct("<" + "QII" * len(METHODS) + "II")
NUMBER = MASS - 1
RULES = {
    "paired": 0,
    "fixed_base": 1,
    "fixed": 1,
    "scaled_base": 2,
    "scaled": 2,
    "dropout": 3,
}
type Tokens = tuple[int, ...]
type Weights = dict[int, tuple[int, ...]]


class Ballots(NamedTuple):
    """Every method's best rank and the reverse confirmation for places."""

    votes: tuple[Decision, ...]
    links: int
    mutual: bool


def load(folder: Path, key: str, size: int) -> list[Ballots]:
    """Keep the complete packed ranks, ties and independently chosen row."""
    raw = (folder / key).read_bytes()
    if len(raw) != size * ROW.size:
        raise ValueError("Incomplete search output")
    result = []
    for fields in ROW.iter_unpack(raw):
        votes = tuple(
            Decision(*fields[j : j + 3]) for j in range(0, 3 * len(METHODS), 3)
        )
        for rank, row, ties in votes:
            if bool(rank) != bool(ties) or bool(rank) != (row != MISSING):
                raise ValueError("Inconsistent vote")
        result.append(Ballots(votes, fields[-2], bool(fields[-1])))
    return result


def direct(
    ballot: Ballots, index: int, simple: memoryview[int], english: memoryview[int]
) -> None:
    """Require exact agreement with the original search in its original pool."""
    if ballot.links != simple[(index + 1) * FIELDS - 1]:
        raise ValueError("Proposal counts changed")
    for k, vote in enumerate(ballot.votes):
        prior = request(simple, index, k)
        components = prior.rank.to_bytes(4, "big")
        if vote != Decision(pack(*components), prior.row, prior.ties):
            raise ValueError(f"Changed direct decision on {index} for {METHODS[k]}")
    leader = ballot.votes[0]
    reverse = False
    if leader.ties == 1:
        back = request(english, leader.row, 0)
        reverse = back.ties == 1 and back.row == index
    if reverse != ballot.mutual:
        raise ValueError("Reverse decision changed")


def selected(folder: Path, language: str, indices: list[int]) -> list[Tokens]:
    """Read only selected paired texts into memory for the support audit."""
    positions = memoryview((folder / "public" / language).read_bytes()).cast("I")
    wanted = set(indices)
    result: dict[int, Tokens] = {}
    offset = ordinal = 0
    while offset < len(positions):
        size = positions[offset]
        if size > MAX:
            raise ValueError("Oversized row")
        if ordinal in wanted:
            result[ordinal] = tuple(positions[offset + 1 : offset + size + 1])
        offset += size + 1
        ordinal += 1
    if offset != len(positions) or len(result) != len(indices):
        raise ValueError("Missing or repeated targets")
    return [result[i] for i in indices]


def spelling(tokens: Tokens, *, hidden: bool) -> Tokens:
    """Preserve all coordinates and the case flags on retained tokens."""
    if not hidden:
        return tokens
    return tuple(t if t & HIDDEN else 0 for t in tokens)


def origins(tokens: Tokens) -> set[int]:
    """Deduplicate every spelling and adjacent pair within a paragraph."""
    ids = [word & NUMBER for word in tokens]
    result = {word for word in ids if word}
    result.update(a * MASS + b for a, b in pairwise(ids) if a and b)
    return result


def first(tokens: Tokens) -> dict[int, int]:
    """Take the first surviving position of each folded spelling."""
    result: dict[int, int] = {}
    for i, word in enumerate(tokens):
        if word:
            result.setdefault(word & NUMBER, i)
    return result


def pack(a: int, b: int = 0, c: int = 0, d: int = 0) -> int:
    """Use four 16-bit digits when comparing evidence lexicographically."""
    return (a << 48) | (b << 32) | (c << 16) | d


class Agreement(NamedTuple):
    """Measures shared by all candidate conditions."""

    count: int
    leading: int
    digits: int
    capitals: int
    forward: int
    backward: int


def evidence(a: Tokens, b: Tokens) -> Agreement:
    """Use the common first occurrences in each direction."""
    ap, bp = first(a), first(b)
    common = ap.keys() & bp.keys()
    count = len(common)
    leading = 0
    for x, y in zip(a, b, strict=False):
        if not x or x & NUMBER != y & NUMBER:
            break
        leading += 1
    digits = sum(bool(a[ap[w]] & DIGIT) for w in common)
    capitals = sum(bool(a[ap[w]] & b[bp[w]] & UPPER) for w in common)
    direct = Counter(ap[w] - bp[w] for w in common)
    reflected = Counter(ap[w] + bp[w] for w in common)
    forward = max(direct.values(), default=0)
    backward = max(reflected.values(), default=0)
    return Agreement(count, leading, digits, capitals, forward, backward)


def target(a: Tokens, b: Tokens, weights: Weights) -> tuple[tuple[int, ...], ...]:
    """Score a specified English and Simple pair by explicit set intersections."""
    d = evidence(a, b)
    shared = origins(a) & origins(b) & weights.keys()
    results: list[tuple[int, ...]] = []
    for k in range(4):
        words = [weights[t][k] for t in shared if t < MASS and weights[t][k]]
        pairs = [weights[t][k] for t in shared if t >= MASS and weights[t][k]]
        n = len(words) + len(pairs)
        if not n:
            results.append((0,) * len(METHODS))
            continue
        rw, rp = max(words, default=0), max(pairs, default=0)
        rarity = max(rw, rp)
        results.append(
            (
                pack(n, rarity, d.forward, d.count),
                pack(d.count),
                pack(d.leading),
                pack(d.digits),
                pack(d.capitals),
                pack(len(words), rw, d.count) if words else 0,
                pack(len(pairs), rp, d.count) if pairs else 0,
                pack(rarity, n, d.count),
                pack(n, rarity, d.count),
                pack(n, rarity, d.backward, d.count),
                pack(d.forward, d.count),
                pack(d.backward, d.count),
                pack(n, d.count),
                pack(len(words), rw, d.forward, d.count) if words else 0,
            )
        )
    return tuple(results)


def read_weights(path: Path) -> Weights:
    """Look up the strengths fixed during the blinded search."""
    raw = path.read_bytes()
    result = {row[0]: row[1:] for row in ORIGIN.iter_unpack(raw)}
    if len(result) * ORIGIN.size != len(raw):
        raise ValueError("Duplicate origins")
    return result
