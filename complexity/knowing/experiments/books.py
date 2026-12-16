"""Read and write the Lean tapes and check small instances without a solver."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

type Row = tuple[int, int, int]
type Clause = tuple[int, ...]
type Pins = tuple[int, ...]
FALSE, TRUE, FREE = 1, 2, 3
SLOTS, HEADER = 3, 2
REPLIES = (1, 0, -1)


def unary(n: int) -> str:
    """Print one unary token, including its zero terminator."""
    return "1" * n + "0"


def _tokens(rows: Iterable[Row]) -> Iterator[int]:
    for row in rows:
        for literal in row:
            yield abs(literal) - 1
            yield int(literal > 0)


def _encode(rows: Iterable[Row]) -> str:
    return "".join(map(unary, _tokens(rows)))


@dataclass(frozen=True)
class Formula:
    """Signed literals number variables from 1 in memory and from 0 on tape."""

    n: int
    clauses: tuple[Row, ...]

    def __post_init__(self) -> None:
        """Reject out-of-range names before constructing a book."""
        if self.n < 0 or any(
            not 0 < abs(x) <= self.n for row in self.clauses for x in row
        ):
            raise ValueError("Invalid variable index")

    @classmethod
    def padded(cls, n: int, clauses: Iterable[Clause]) -> Formula:
        """Repeat the last entry when a clause has fewer than three slots."""
        rows: list[Row] = []
        for c in clauses:
            if not 1 <= len(c) <= SLOTS:
                raise ValueError("Expected a nonempty clause of length at most three")
            rows.append((c[0], c[min(1, len(c) - 1)], c[-1]))
        return cls(n, tuple(rows))

    @property
    def free(self) -> Pins:
        """Leave all targets unpinned."""
        return (FREE,) * self.n

    @property
    def rows(self) -> tuple[Row, ...]:
        """Write the actual pair of selector rows for each clause occurrence."""
        q = self.n + 1
        out: list[Row] = []
        for y, (a, b, c) in enumerate(self.clauses, q + 1):
            out.extend(((a, b, y), (-y, c, q)))
        return tuple(out)

    def input_bits(self) -> str:
        """Match Computability.encodeThreeSAT."""
        return unary(self.n) + _encode(self.clauses)

    def book_bits(self) -> str:
        """Match Knowing.Book.write, including the clause-count header."""
        return unary(self.n) + unary(len(self.clauses)) + _encode(self.rows)

    def satisfies(self, bits: int) -> bool:
        """Test a strict assignment. Bit zero belongs to the first target."""
        return all(
            any(bool(bits & (1 << (abs(x) - 1))) == (x > 0) for x in row)
            for row in self.clauses
        )

    def solutions(self) -> tuple[int, ...]:
        """Enumerate complete strict solutions for the small-instance oracle."""
        return tuple(bits for bits in range(1 << self.n) if self.satisfies(bits))


def parse(tape: str) -> Formula | None:
    """Extract the three original consequences, then validate by reprinting."""
    if not tape.endswith("0") or set(tape) - {"0", "1"}:
        return None
    fields = [len(token) for token in tape[:-1].split("0")]
    if len(fields) < HEADER:
        return None
    n, m = fields[:2]
    if len(fields) != 2 + 12 * m:
        return None
    rows: list[Row] = []
    for start in range(2, len(fields), 12):

        def read(offset: int, base: int = start) -> int:
            v, sign = fields[base + offset : base + offset + 2]
            return (v + 1) * (1 if sign == 1 else -1)

        row = (read(0), read(2), read(8))
        if any(abs(x) > n for x in row):
            return None
        rows.append(row)
    f = Formula(n, tuple(rows))
    return f if f.book_bits() == tape else None


def compatible(bits: int, pins: Pins) -> bool:
    """Test the two permission flags for every target, including isolated ones."""
    return all(pin & (1 << ((bits >> i) & 1)) for i, pin in enumerate(pins))


def truth(solutions: tuple[int, ...], pins: Pins) -> bool:
    """Compute extension independently of all circuit constructors."""
    return any(compatible(bits, pins) for bits in solutions)


def answers(f: Formula, pins: Pins, *, expand: bool = False) -> set[int]:
    """Try all target replies, optionally trying the private selectors too."""
    if len(pins) != f.n or any(p not in {FALSE, TRUE, FREE} for p in pins):
        raise ValueError("A partial book uses only legal pins")
    allowed = {FALSE: (-1,), TRUE: (1,), FREE: REPLIES}
    choices = [allowed[p] for p in pins] + [REPLIES] * (1 + len(f.clauses))
    rows = f.rows
    found: set[int] = set()
    for v in product(*choices):
        if expand:
            for sources in product(REPLIES, repeat=len(rows)):
                if all(
                    v[abs(lit) - 1] * lit > 0
                    for source, row in zip(sources, rows, strict=True)
                    for key, lit in zip(REPLIES, row, strict=True)
                    if source == key
                ):
                    found.add(v[f.n])
                    break
        elif all(any(v[abs(x) - 1] * x > 0 for x in row) for row in rows):
            found.add(v[f.n])
    return found


def check_plane(signs: tuple[int, ...]) -> bool:
    """Test the drawing in Knowing.Geometry using integer squared distances."""
    points = [(1, 0), (-1, 0), *((s, i) for i, s in enumerate(signs, 1))]
    if len(set(points)) != len(points):
        return False
    for i, s in enumerate(signs, 1):
        a, b = (s - 1) ** 2 + i * i, (s + 1) ** 2 + i * i
        if (b > a) - (b < a) != s:
            return False
    return True
