"""CLIQUE compression with a safe negative answer and an exact graph branch."""

from __future__ import annotations

from dataclasses import dataclass
from math import comb
from typing import TYPE_CHECKING

from complexity.clique.codec.codec import validate
from complexity.clique.codec.digits import Digit, multiset, require, restore_multiset
from complexity.clique.codec.matrix import bits, mirror, permute, unpack, upper

from .integer import decode, encode
from .witness import GRID, maximum, shifted

if TYPE_CHECKING:
    from complexity.clique.codec.palette import Graph

type Order = tuple[int, ...]


def anchors(v: int) -> int:
    """Count the vertices whose incident edges will supply sorting keys."""
    return min(v, 3 * (v - 1).bit_length())


def _gamma(x: int) -> str:
    y = x + 1
    return "0" * (y.bit_length() - 1) + f"{y:b}"


def _field(digit: Digit) -> str:
    width = (digit.size - 1).bit_length()
    return f"{digit.value:0{width}b}" if width else ""


@dataclass
class Reader:
    """Read fixed fields and gamma codes from a binary string."""

    text: str
    offset: int = 0

    def get(self, width: int) -> int:
        """Extract a field of known length."""
        self.offset += width
        require(self.offset <= len(self.text), "Truncated field")
        return int(self.text[self.offset - width : self.offset], 2) if width else 0

    def gamma(self) -> int:
        """Undo the self-delimiting code of a nonnegative integer."""
        zeros = self.text.index("1", self.offset) - self.offset
        self.offset += zeros
        return self.get(zeros + 1) - 1


def _sorted(graph: Graph, k: int) -> tuple[Order, Graph, str]:
    mask = (1 << k) - 1
    keys = tuple(row & mask for row in graph)
    order = (*range(k), *sorted(range(k, len(graph)), key=keys.__getitem__))
    sorted_graph = permute(graph, order)
    sub = tuple(row >> k for row in sorted_graph[k:])
    internal = bits(sorted_graph[:k], upper(k))
    external = multiset(1 << k, [row & mask for row in sorted_graph[k:]])
    return order, sub, _field(internal) + _field(external)


def _pack(graph: Graph, cut: int) -> str:
    best = maximum(graph, cut)
    if best is None:
        return ""
    sign, _, vec = best
    limit = 1024 * len(graph) ** 2
    candidates = []
    for shift, w in enumerate(shifted(vec)):
        b, x = encode(graph, sign, w)
        candidates.append(
            str(int(sign < 0))
            + _field(Digit(shift, GRID))
            + _field(Digit(b + limit, 2 * limit + 1))
            + f"{x:b}"
        )
    return min(candidates, key=len)


def compress(graph: Graph, t: int) -> tuple[str, Order]:
    """Send only the string. The optional order lets tests verify reconstruction."""
    validate(graph)
    require(t >= 0, "Negative clique size")
    v = len(graph)
    if t > v:
        return "0", ()
    sizes = _gamma(v) + _gamma(t)
    k = anchors(v)
    if t > k + 1:
        order, sub, data = _sorted(graph, k)
        result = _pack(sub, t - k - 1)
        if not result:
            return "0", ()
        if len(data) + len(result) < comb(v, 2):
            return "11" + sizes + data + result, order
    return "10" + sizes + _field(bits(graph, upper(v))), tuple(range(v))


def _unpack(reader: Reader, n: int) -> Graph:
    sign = 1 - 2 * reader.get(1)
    shift = reader.get((GRID - 1).bit_length())
    limit = 1024 * n**2
    b = reader.get((2 * limit).bit_length()) - limit
    remaining = len(reader.text) - reader.offset
    require(b <= limit and remaining > 0, "Invalid spectral header")
    return decode(n, sign, shift, b, reader.get(remaining))


def decompress(code: str) -> tuple[Graph, int] | None:
    """Recover a CLIQUE instance or return None when a negative answer is certain."""
    if code == "0":
        return None
    require(set(code) <= {"0", "1"} and code.startswith("1"), "Invalid code")
    reader = Reader(code, 1)
    packed = reader.get(1)
    v, t = reader.gamma(), reader.gamma()
    require(t <= v <= len(code), "Invalid instance sizes")
    if not packed:
        raw = reader.get(comb(v, 2))
        require(reader.offset == len(code), "Trailing data")
        return tuple(mirror(unpack(raw, upper(v)))), t
    k = anchors(v)
    n = v - k
    require(t > k + 1, "No spectral branch for this threshold")
    first = unpack(reader.get(comb(k, 2)), upper(k))
    count = comb((1 << k) + n - 1, n)
    keys = restore_multiset(1 << k, n, reader.get((count - 1).bit_length()))
    sub = _unpack(reader, n)
    rows = mirror([*first, *keys])
    for i, row in enumerate(sub, k):
        rows[i] |= row << k
    return tuple(rows), t
