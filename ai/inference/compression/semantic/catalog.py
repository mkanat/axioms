"""Lossless compilation of fixed-catalog pair decisions or binary32 score differences.

The encoder sees frozen model outputs. It never needs ground truth or training
examples. Indices start at zero. The first model output in each row is for
items (0, 1), the next for (0, 2), etc. True means the lower index wins.
"""

from __future__ import annotations

import argparse
import math
from array import array
from bisect import bisect_left
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from struct import Struct
from typing import TYPE_CHECKING
from zlib import crc32

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

_HEADER = Struct("<4sII")
_CHECK = Struct("<I")
_FLOAT = Struct("<f")
_RAW = b"BIT1"
_ORDER = b"ORD1"
_SCORES = b"F321"


def _wrap(kind: bytes, users: int, items: int, data: bytes | bytearray) -> bytes:
    if users < 1 or items < 2:
        raise ValueError("Need at least one user and two items")
    body = _HEADER.pack(kind, users, items) + data
    return body + _CHECK.pack(crc32(body))


def _unwrap(blob: bytes) -> tuple[bytes, int, int, bytes]:
    body, checksum = blob[:-4], blob[-4:]
    if len(body) < _HEADER.size or _CHECK.pack(crc32(body)) != checksum:
        raise ValueError("Invalid or damaged catalog")
    kind, users, items = _HEADER.unpack_from(body)
    if users < 1 or items < 2:
        raise ValueError("Invalid catalog dimensions")
    return kind, users, items, body[_HEADER.size :]


def _width(n: int) -> int:
    """Smallest fixed byte width for an integer in [0, n!)."""
    return ((math.factorial(n) - 1).bit_length() + 7) // 8


def _order_bytes(order: list[int]) -> bytes:
    remaining = list(range(len(order)))
    code = 0
    for item in order:
        digit = remaining.index(item)
        code = code * len(remaining) + digit
        remaining.pop(digit)
    return code.to_bytes(_width(len(order)), "little")


def _ranks(items: int, data: bytes) -> list[int]:
    code = int.from_bytes(data, "little")
    digits: list[int] = []
    for base in range(1, items + 1):
        code, digit = divmod(code, base)
        digits.append(digit)
    if code:
        raise ValueError("Invalid permutation")
    remaining = list(range(items))
    result = [0] * items
    for rank, digit in enumerate(reversed(digits)):
        result[remaining.pop(digit)] = rank
    return result


def _append_gap(data: bytearray, gap: int) -> None:
    """Store the distance forward from the last reversed pair."""
    while gap >= 128:
        data.append(128 + gap % 128)
        gap //= 128
    data.append(gap)


def _flips(data: bytes, limit: int) -> array[int]:
    previous = -1
    gap = shift = 0
    flips = array("Q")
    for value in data:
        gap += (value % 128) << shift
        shift += 7
        if gap > limit or shift > limit.bit_length() + 6:
            raise ValueError("Invalid exception gap")
        if value < 128:
            previous += gap
            if not value or previous >= limit:
                raise ValueError("Invalid exception index")
            flips.append(previous)
            gap = shift = 0
    if shift:
        raise ValueError("Incomplete exception gap")
    return flips


@dataclass(frozen=True)
class Compiled:
    """Two complete candidate files with diagnostics for the ranking rule."""

    ordered: bytes
    packed: bytes
    transitive: int
    exceptions: int

    @property
    def blob(self) -> bytes:
        """The smaller file, including headers."""
        return min(self.ordered, self.packed, key=len)


def compile_choices(items: int, rows: Iterable[Sequence[bool]]) -> Compiled:
    """Choose the smaller of a direct bit table and a ranking with exact exceptions."""
    if items < 2:
        raise ValueError("Need at least two items")
    size = math.comb(items, 2)
    raw, orders, gaps = bytearray(), bytearray(), bytearray()
    users = transitive = exceptions = 0
    previous = -1
    for row in rows:
        if len(row) != size:
            raise ValueError("Each user needs exactly one decision per pair")
        wins = [0] * items
        base = users * size
        for idx, (i, j) in enumerate(combinations(range(items), 2), base):
            won = row[idx - base]
            if not isinstance(won, bool):
                raise TypeError("Expected binary decisions as bool values")
            wins[i if won else j] += 1
            if idx % 8 == 0:
                raw.append(0)
            if won:
                raw[-1] |= 1 << (idx % 8)
        order = sorted(range(items), key=wins.__getitem__, reverse=True)
        orders.extend(_order_bytes(order))
        # Stable ordering puts the lower ID first when win counts tie.
        for idx, (i, j) in enumerate(combinations(range(items), 2), base):
            if (wins[i] >= wins[j]) != row[idx - base]:
                _append_gap(gaps, idx - previous)
                previous = idx
                exceptions += 1
        transitive += previous < base
        users += 1
    ordered = _wrap(_ORDER, users, items, orders + gaps)
    packed = _wrap(_RAW, users, items, raw)
    return Compiled(ordered, packed, transitive, exceptions)


def _validate(users: int, items: int, user: int, left: int, right: int) -> None:
    if not (0 <= user < users and 0 <= left < items and 0 <= right < items):
        raise IndexError("Unknown user or item")
    if left == right:
        raise ValueError("Expected two different items")


class Choices:
    """Answer hard choices from the encoded file alone."""

    def __init__(self, blob: bytes):
        """Expand permutation codes once to support constant-time rank lookup."""
        kind, self.users, self.items, data = _unwrap(blob)
        self.pairs = math.comb(self.items, 2)
        count = self.users * self.pairs
        self.ranks = array("B" if self.items <= 256 else "I")
        self.exceptions = array("Q")
        self.packed = b""
        if kind == _RAW:
            if len(data) != (count + 7) // 8:
                raise ValueError("Invalid bit table length")
            self.packed = data
        elif kind == _ORDER:
            if self.users * (self.items - 1) > 8 * len(data):
                raise ValueError("Missing order data")
            width = _width(self.items)
            end = self.users * width
            if end > len(data):
                raise ValueError("Truncated permutation")
            for offset in range(0, end, width):
                self.ranks.extend(_ranks(self.items, data[offset : offset + width]))
            self.exceptions = _flips(data[end:], count)
        else:
            raise ValueError("Not a choice catalog")

    def buffer_bytes(self) -> int:
        """Count the decoded array payload, excluding Python object overhead."""
        return (
            len(self.packed)
            + len(self.ranks) * self.ranks.itemsize
            + len(self.exceptions) * self.exceptions.itemsize
        )

    def pick(self, user: int, left: int, right: int) -> int:
        """Return the winning item ID. Reversing the presentation keeps the winner."""
        _validate(self.users, self.items, user, left, right)
        i, j = (left, right) if left < right else (right, left)
        idx = user * self.pairs + i * (2 * self.items - i - 1) // 2 + j - i - 1
        if self.packed:
            won = bool(self.packed[idx // 8] & (1 << (idx % 8)))
        else:
            base = user * self.items
            won = self.ranks[base + i] < self.ranks[base + j]
            if self.exceptions:
                pos = bisect_left(self.exceptions, idx)
                if pos < len(self.exceptions) and self.exceptions[pos] == idx:
                    won = not won
        return i if won else j


def compile_scores(items: int, rows: Iterable[Sequence[float]]) -> bytes:
    """Retain exact binary32 scores for models with an additive comparison head."""
    users = 0
    scores = bytearray()
    for row in rows:
        if len(row) != items or items < 2:
            raise ValueError("Expected one score per item and at least two items")
        for score in row:
            if not math.isfinite(score) or abs(score) >= 2**128:
                raise ValueError("Non-finite binary32 score")
            try:
                raw = _FLOAT.pack(score)
            except OverflowError as exc:
                raise ValueError("Score outside binary32 range") from exc
            if _FLOAT.unpack(raw)[0] != score:
                raise ValueError("Encoding as binary32 would change a score")
            scores.extend(raw)
        try:
            _FLOAT.pack(max(row) - min(row))
        except OverflowError as exc:
            raise ValueError("Score difference outside binary32 range") from exc
        users += 1
    return _wrap(_SCORES, users, items, scores)


class Scores:
    """Retain model margins as well as choices for a scalar scoring model."""

    def __init__(self, blob: bytes):
        """Keep the score table in its packed binary32 format."""
        kind, self.users, self.items, self.data = _unwrap(blob)
        if kind != _SCORES or len(self.data) != 4 * self.items * self.users:
            raise ValueError("Not a valid score table")

    def logit(self, user: int, left: int, right: int) -> float:
        """Subtract two stored scores and round the result to binary32."""
        _validate(self.users, self.items, user, left, right)
        base = user * self.items
        (a,) = _FLOAT.unpack_from(self.data, 4 * (base + left))
        (b,) = _FLOAT.unpack_from(self.data, 4 * (base + right))
        value: float = _FLOAT.unpack(_FLOAT.pack(a - b))[0]
        return value


def main() -> None:
    """Read a deployed catalog and print one winner ID or scalar logit."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("user", type=int)
    parser.add_argument("left", type=int)
    parser.add_argument("right", type=int)
    args = parser.parse_args()
    try:
        blob = args.catalog.read_bytes()
        if blob.startswith(_SCORES):
            print(Scores(blob).logit(args.user, args.left, args.right))
        else:
            print(Choices(blob).pick(args.user, args.left, args.right))
    except (OSError, ValueError, IndexError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
