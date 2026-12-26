"""Print and read single-output circuits with one fewer NOT gate."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import pairwise
from typing import TYPE_CHECKING

from .books import Formula

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable, Sequence

    from .circuit import Gate


ONE_BIT = 2


@dataclass(frozen=True)
class Program:
    """Here n is the raw input count, possibly odd. Wires 0 and 1 are constants."""

    n: int
    gates: tuple[Gate, ...]
    output: int

    def __post_init__(self) -> None:
        """Check the tape before looking at the transcript."""
        if self.n <= 0 or not 0 <= self.output < self.n + 2 + len(self.gates):
            raise ValueError("Invalid program header")
        for k, (op, a, b) in enumerate(self.gates, self.n + 2):
            if op not in {"&", "|", "~"} or not (0 <= a < k and 0 <= b < k):
                raise ValueError("Invalid gate or reference")
            if op == "~" and a != b:
                raise ValueError("Expected one negation input repeated")

    @property
    def negations(self) -> int:
        """Count all NOTs, including any unused gates."""
        return sum(op == "~" for op, _, _ in self.gates)

    def packed(self, inputs: Iterable[int], ones: int) -> tuple[int, list[int]]:
        """Evaluate columns of bits at once. Record each input to a negation."""
        v = [0, ones, *inputs]
        if len(v) != self.n + 2:
            raise ValueError("Wrong input count")
        word = []
        for op, a, b in self.gates:
            if op == "~":
                word.append(v[a])
                v.append(ones ^ v[a])
            else:
                v.append(v[a] & v[b] if op == "&" else v[a] | v[b])
        return v[self.output], word

    def counter(self, x: int) -> int:
        """Read the NOT inputs, most significant first, followed by the output."""
        out, word = self.packed((x >> i & 1 for i in range(self.n)), 1)
        p = 0
        for bit in [*word, out]:
            p = p * 2 + bit
        return p

    def table(self) -> int:
        """Exponential oracle for the small tests only. Bit x is the output on x."""
        ones = (1 << (1 << self.n)) - 1
        inputs = (ones // ((1 << (1 << i)) + 1) << (1 << i) for i in range(self.n))
        return self.packed(inputs, ones)[0]


class Build:
    """Append actual fan-in-two gates and share repeated ones."""

    def __init__(self, n: int) -> None:
        """Assign consecutive indices to inputs from wire 2."""
        self.x = list(range(2, 2 + n))
        self.gates: dict[Gate, int] = {}

    def gate(self, op: str, a: int, b: int) -> int:
        """Record a gate. Fold constants to keep the finite tests small."""
        a, b = min(a, b), max(a, b)
        if op != "~":
            if a == b or a == int(op == "|"):
                return a
            if a <= 1:
                return b
        return self.gates.setdefault((op, a, b), len(self.x) + 2 + len(self.gates))

    def neg(self, a: int) -> int:
        """Spend one negation unless the same gate is already available."""
        return self.gate("~", a, a)

    def fold(self, op: str, args: Iterable[int]) -> int:
        """Combine a list of wires, including the empty list."""
        v = int(op == "&")
        for u in args:
            v = self.gate(op, v, u)
        return v

    def levels(self, xs: Iterable[int]) -> list[int]:
        """Return thresholds indexed from 0 to one more than the list length."""
        row = [1, 0]
        for x in xs:
            row = [
                1,
                *(self.gate("|", b, self.gate("&", x, a)) for a, b in pairwise(row)),
                0,
            ]
        return row

    def parity(self, thresholds: Sequence[int]) -> int:
        """Read the low bit. Negate the high bit and halve the range at each step."""
        if len(thresholds) == ONE_BIT:
            return thresholds[1]
        mid = 1 << ((len(thresholds) - 1).bit_length() - 1)
        low = self.neg(thresholds[mid])
        row = [1]
        for j in range(1, mid):
            upper = thresholds[mid + j] if mid + j < len(thresholds) else 0
            row.append(self.gate("|", upper, self.gate("&", thresholds[j], low)))
        return self.parity(row)

    def substitute(
        self, p: Program, x: Sequence[int], nx: Sequence[int], *, flip: bool = False
    ) -> int:
        """Build the two polarities of every wire without adding any NOTs."""
        pos, neg = [0, 1, *x], [1, 0, *nx]
        for op, a, b in p.gates:
            if op == "~":
                pos.append(neg[a])
                neg.append(pos[a])
            else:
                pos.append(self.gate(op, pos[a], pos[b]))
                neg.append(self.gate("|" if op == "&" else "&", neg[a], neg[b]))
        return (neg if flip else pos)[p.output]

    def finish(self, k: int) -> Program:
        """Keep the full gate list so no dead operation can escape the count."""
        return Program(len(self.x), tuple(self.gates), k)

    def test(self, f: Formula, literals: Sequence[int]) -> int:
        """Require a selected slot in each pair and a true literal in each row."""

        def literal(a: int) -> int:
            return literals[2 * (abs(a) - 1) + int(a > 0)]

        pairs = [self.gate("|", literal(i), literal(-i)) for i in range(1, f.n + 1)]
        clauses = [self.fold("|", map(literal, row)) for row in f.clauses]
        return self.fold("&", pairs + clauses)


def task(a: Formula, b: Formula) -> Program:
    """Alternate except at the failed tests on layers n and N-n."""
    if a.n != b.n or not a.n:
        raise ValueError(
            "Expected two formulas on the same positive number of variables"
        )
    n = a.n
    size = (1 << (4 * n).bit_length()) - 1
    t = Build(size)
    w = t.levels(t.x)
    low = t.test(a, t.x[: 2 * n])
    high = t.test(b, [t.neg(u) for u in t.x[2 * n : 4 * n]])
    left = t.fold("|", [t.neg(w[n]), w[n + 1], low])
    right = t.fold("|", [t.neg(w[size - n]), w[size - n + 1], high])
    good = t.gate("&", left, right)
    odd = t.parity(w[:-1])
    return t.finish(
        t.gate("|", t.gate("&", t.neg(odd), good), t.gate("&", odd, t.neg(good)))
    )


def compile_at(f: Program, d: int | None = None) -> Program:
    """Print a candidate for a wholly bad layer d. Without d, print the baseline."""
    n = f.n
    if d is not None and not 0 <= d <= n:
        raise ValueError("No such layer")
    t = Build(n)
    w = t.levels(t.x)
    others = [t.levels(t.x[:i] + t.x[i + 1 :]) for i in range(n)]
    thresholds = [1]
    for j in range(1, n + 2 if d is None else n + 1):
        # Both cases want f on odd j and its complement on even j.
        layer = j - 1 if d is None or j <= d else j
        nx = [row[layer] for row in others]
        boundary = t.substitute(f, t.x, nx, flip=(j % 2 == 0))
        thresholds.append(t.gate("|", w[layer + 1], t.gate("&", w[layer], boundary)))
    return t.finish(t.parity(thresholds))


def choose(n: int, c: Program | None) -> int:
    """Use zero as the arbitrary answer for missing or unsuitable tapes."""
    size = (1 << (4 * n).bit_length()) - 1
    if c is None or c.n != size or c.negations >= size.bit_length():
        return 0
    return int(c.counter((1 << (2 * n)) - 1) <= 2 * n)


def search(
    f: Formula, compiler: Callable[[Formula, Formula], Program | None]
) -> int | None:
    """Use a clocked promise compiler to search, then check the result independently."""
    rows = list(f.clauses)
    bits = 0
    for i in range(1, f.n + 1):
        a = Formula(f.n, (*rows, (-i, -i, -i)))
        b = Formula(f.n, (*rows, (i, i, i)))
        branch = choose(f.n, compiler(a, b))
        literal = i if branch else -i
        rows.append((literal, literal, literal))
        bits |= branch << (i - 1)
    return bits if f.satisfies(bits) else None


def from_cut(f: Program, cut: Program) -> Program:
    """Print the one-gate saving given a cut closed on adjacent good points."""
    n = f.n
    if n != cut.n or n & (n + 1):
        raise ValueError("Expected one critical input count for both programs")
    t = Build(n)
    w = t.levels(t.x)
    others = [t.levels(t.x[:i] + t.x[i + 1 :]) for i in range(n)]
    pairs = {
        (i, k): t.levels(v for a, v in enumerate(t.x) if a not in {i, k})
        for i in range(n)
        for k in range(i + 1, n)
    }
    thresholds = [1]
    for j in range(1, n + 1):
        nx = []
        for i in range(n):
            # When i is set to zero the only unknown layer has weight j-1.
            x = t.x.copy()
            x[i] = 0
            literals = [
                1 if i == k else pairs[(min(i, k), max(i, k))][j - 1] for k in range(n)
            ]
            u = t.substitute(f, x, literals, flip=(j % 2 == 0))
            layer = t.fold("&", [others[i][j - 1], u, t.substitute(cut, x, literals)])
            nx.append(t.gate("|", others[i][j], layer))
        # Substituting these monotone signals for negative literals preserves T_j.
        a = t.substitute(f, t.x, nx, flip=(j % 2 == 0))
        b = t.substitute(cut, t.x, nx)
        lower = t.fold("&", [w[j - 1], a, b])
        upper = t.gate("&", w[j], t.gate("|", a, b))
        thresholds.append(t.fold("|", [w[j + 1], lower, upper]))
    return t.finish(t.parity(thresholds))
