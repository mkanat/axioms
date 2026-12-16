"""Exact resolution on a CNF, charging input lines and rechecking proof bytes.

Lines are I k ... 0 for input k or R i j x ... 0 for the resolvent of
lines i, j on positive x in i. All clause and parent indices start at 1.
No subformula conversion, truth-table inference or SAT calls are allowed.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from .books import Clause

type CNF = tuple[Clause, ...]
type State = frozenset[Clause]
type Proof = tuple[Line, ...]
MIN_RECORD = 3
RESOLUTION_FIELDS = 3


def _sort(xs: Iterable[int]) -> Clause:
    return tuple(sorted(set(xs), key=lambda x: (abs(x), x)))


def _legal(row: Clause) -> bool:
    return 0 not in row and len({abs(x) for x in row}) == len(row)


def normalize(rows: Iterable[Clause]) -> CNF:
    """Order literals, remove duplicates and omit tautologies. Preserve empty clauses."""
    first = set()
    for raw in rows:
        if 0 in raw:
            raise ValueError("Zero is not a literal")
        c = _sort(raw)
        if _legal(c):
            first.add(c)
    return tuple(sorted(first, key=lambda c: (len(c), c)))


@dataclass(frozen=True)
class Line:
    """The left parent is an input index if right and pivot are both zero."""

    left: int
    right: int
    pivot: int
    row: Clause

    def write(self) -> bytes:
        """Encode one record in canonical ASCII including the final newline."""
        fields = (self.left, self.right, self.pivot) if self.right else (self.left,)
        fields = (*fields, *self.row, 0)
        return (
            ("R " if self.right else "I ") + " ".join(map(str, fields)) + "\n"
        ).encode("ascii")


def encode(proof: Proof) -> bytes:
    """Serialize a proof or prefix."""
    return b"".join(x.write() for x in proof)


def _parse(raw: bytes) -> Line:
    fields = raw.split()
    if len(fields) < MIN_RECORD or fields[-1] != b"0":
        raise ValueError("Truncated record")
    ints = tuple(map(int, fields[1:-1]))
    if fields[0] == b"I":
        out = Line(ints[0], 0, 0, ints[1:])
    elif fields[0] == b"R" and len(ints) >= RESOLUTION_FIELDS:
        out = Line(ints[0], ints[1], ints[2], ints[RESOLUTION_FIELDS:])
    else:
        raise ValueError("Invalid line type")
    if out.write() != raw or _sort(out.row) != out.row or not _legal(out.row):
        raise ValueError("Non-canonical proof")
    return out


@dataclass(frozen=True)
class Replay:
    """The checker counts input bytes and literal slots inspected in line checks."""

    lines: Proof
    slots: int
    width: int


def replay(f: CNF, data: bytes, *, prefix: bool = False) -> Replay:
    """Check the full derivation independently of the proof searcher's transitions."""
    out: list[Line] = []
    slots = 0
    width = 0
    for raw in data.splitlines(keepends=True):
        line = _parse(raw)
        if out and not out[-1].row:
            raise ValueError("Records after the empty clause")
        slots += len(line.row)
        if not line.right:
            if not 1 <= line.left <= len(f) or f[line.left - 1] != line.row:
                raise ValueError("Not an input clause")
            slots += len(line.row)
        else:
            if not (1 <= line.left <= len(out) and 1 <= line.right <= len(out)):
                raise ValueError("Invalid parent")
            left = set(out[line.left - 1].row)
            right = set(out[line.right - 1].row)
            slots += len(left) + len(right)
            if line.pivot <= 0 or line.pivot not in left or -line.pivot not in right:
                raise ValueError("Missing complementary pivot")
            left.remove(line.pivot)
            right.remove(-line.pivot)
            if left | right != set(line.row):
                raise ValueError("Wrong resolvent")
        out.append(line)
        width = max(width, len(line.row))
    if not prefix and (not out or out[-1].row):
        raise ValueError("No empty final clause")
    return Replay(tuple(out), slots, width)


@dataclass
class Work:
    """Count search states, parent comparisons, novel proposals and cache hits."""

    states: int = 0
    pairs: int = 0
    proposals: int = 0
    hits: int = 0
    peak_lines: int = 0


def _resolve(a: Line, b: Line, i: int, j: int) -> Line | None:
    switches = [x for x in a.row if -x in b.row]
    if len(switches) != 1:
        return None
    v = switches[0]
    c = _sort(x for x in (*a.row, *b.row) if abs(x) != abs(v))
    return Line(i, j, v, c) if v > 0 else Line(j, i, -v, c)


def _offers(
    f: CNF, path: list[Line], seen: State, work: Work, width: int | None
) -> Iterator[Line]:
    proposed: set[Clause] = set()
    for (i, x), (j, y) in combinations(enumerate(path, 1), 2):
        work.pairs += 1
        line = _resolve(x, y, i, j)
        if not line or line.row in seen or line.row in proposed:
            continue
        if width is not None and len(line.row) > width:
            continue
        work.proposals += 1
        proposed.add(line.row)
        yield line
    for k, row in enumerate(f, 1):
        if row in seen or row in proposed or (width is not None and len(row) > width):
            continue
        work.proposals += 1
        yield Line(k, 0, 0, row)


def finish(
    f: CNF,
    limit: int,
    start: bytes = b"",
    *,
    width: int | None = None,
    cache: bool = True,
) -> tuple[bytes | None, Work]:
    """Exhaustively test completion of this checked line prefix within a total budget.

    There is no depth guess or timeout. Use this exponential routine on tiny inputs.
    Tautological lines are disallowed. A second copy of an available clause
    never helps a suffix, since all its consumers can use the earlier copy.
    """
    initial = replay(f, start, prefix=True)
    path = list(initial.lines)
    work = Work()
    memo: dict[State, int] = {}
    if len(path) > limit or (width is not None and initial.width > width):
        return None, work

    def solve(seen: State, remaining: int) -> bool:
        work.states += 1
        work.peak_lines = max(work.peak_lines, len(path))
        if () in seen:
            return True
        if remaining <= 0:
            return False
        if cache and memo.get(seen, -1) >= remaining:
            work.hits += 1
            return False
        for line in _offers(f, path, seen, work, width):
            if line.row and remaining == 1:
                continue
            path.append(line)
            if solve(seen | {line.row}, remaining - 1):
                return True
            path.pop()
        if cache:
            memo[seen] = remaining
        return False

    if not solve(frozenset(line.row for line in path), limit - len(path)):
        return None, work
    data = encode(tuple(path))
    replay(f, data)
    return data, work


def _retain(lines: list[Line]) -> bytes:
    """Remove unused lines from a finished saturation proof, then renumber."""
    keep: set[int] = set()
    stack = [len(lines)]
    while stack:
        i = stack.pop()
        if i not in keep:
            keep.add(i)
            line = lines[i - 1]
            if line.right:
                stack.extend((line.left, line.right))
    order = sorted(keep)
    rename = {k: i for i, k in enumerate(order, 1)}
    out: list[Line] = []
    for i in order:
        line = lines[i - 1]
        if line.right:
            line = Line(rename[line.left], rename[line.right], line.pivot, line.row)
        out.append(line)
    return encode(tuple(out))


def saturate(f: CNF, *, width: int | None = None) -> tuple[bytes | None, Work]:
    """Compute closure under resolution through a chosen width, including inputs."""
    work = Work()
    lines: list[Line] = []
    seen: set[Clause] = set()
    for k, c in enumerate(f, 1):
        if width is not None and len(c) > width:
            continue
        lines.append(Line(k, 0, 0, c))
        seen.add(c)
        work.peak_lines = len(lines)
        if not c:
            proof = _retain(lines)
            replay(f, proof)
            return proof, work
    j = 0
    while j < len(lines):
        work.states += 1
        for i in range(j):
            work.pairs += 1
            line = _resolve(lines[i], lines[j], i + 1, j + 1)
            if (
                not line
                or line.row in seen
                or (width is not None and len(line.row) > width)
            ):
                continue
            work.proposals += 1
            lines.append(line)
            seen.add(line.row)
            work.peak_lines = len(lines)
            if not line.row:
                proof = _retain(lines)
                replay(f, proof)
                return proof, work
        j += 1
    return None, work
