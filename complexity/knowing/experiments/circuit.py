"""A Boolean circuit printer. Only AND, OR, NOT, input bits and constants survive."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import TYPE_CHECKING

from .books import FALSE, FREE, TRUE

if TYPE_CHECKING:
    from collections.abc import Iterable

    from .books import Pins

type Gate = tuple[str, int, int]


def _bit(x: int) -> int:
    """Index the negative and positive literals of each variable consecutively."""
    return 2 * (abs(x) - 1) + int(x > 0)


def _apply(op: str, *, a: bool, b: bool) -> bool:
    match op:
        case "&":
            return a and b
        case "|":
            return a or b
        case "~":
            return not a
        case _:
            raise ValueError("Unknown operation")


@dataclass(frozen=True)
class Circuit:
    """Wires 0 and 1 are constants. Wires 2 to 2n+1 carry the pin masks."""

    n: int
    gates: tuple[Gate, ...]
    output: int

    @property
    def base(self) -> int:
        """The index of the first internal wire."""
        return 2 + 2 * self.n

    def __post_init__(self) -> None:
        """Reject forward references and out-of-range output wires."""
        if self.n < 0 or not 0 <= self.output < self.base + len(self.gates):
            raise ValueError("Invalid circuit output")
        for wire, (op, a, b) in enumerate(self.gates, self.base):
            if op not in {"&", "|", "~"} or not (0 <= a < wire and 0 <= b < wire):
                raise ValueError("Invalid operation or wire")
            if op == "~" and a != b:
                raise ValueError("A NOT record repeats its input wire")

    def dumps(self) -> str:
        """Print the complete circuit, including all indices, as compact JSON."""
        return json.dumps((self.n, self.gates, self.output), separators=(",", ":"))

    def _inputs(self, pins: Pins) -> list[bool]:
        if len(pins) != self.n or any(not 0 <= pin <= FREE for pin in pins):
            raise ValueError("Each target needs two permission bits")
        return [False, True, *(bool(p & b) for p in pins for b in (FALSE, TRUE))]

    def evaluate(self, pins: Pins) -> bool:
        """Evaluate in topological order using a flat array of bits."""
        bits = self._inputs(pins)
        for op, a, b in self.gates:
            bits.append(_apply(op, a=bits[a], b=bits[b]))
        return bits[self.output]

    def witness(self, pins: Pins) -> int | None:
        """Recover a solution using at most one more evaluation per free variable."""
        if not self.evaluate(pins):
            return None
        masks = list(pins)
        for i, pin in enumerate(pins):
            if pin == FREE:
                masks[i] = FALSE
                if not self.evaluate(tuple(masks)):
                    masks[i] = TRUE
        return sum(1 << i for i, pin in enumerate(masks) if pin == TRUE)

    def replay(self, pins: Pins) -> bool:
        """Independently fire explicit forward rules on two flags per wire."""
        facts = set(enumerate(self._inputs(pins)))
        for i, (op, a, b) in enumerate(self.gates, self.base):
            fired = 0
            for u in (False, True):
                for v in (u,) if op == "~" else (False, True):
                    if (a, u) in facts and (b, v) in facts:
                        facts.add((i, _apply(op, a=u, b=v)))
                        fired += 1
            if fired != 1:
                raise ArithmeticError("Expected exactly one enabled truth-table entry")
        return (self.output, True) in facts

    def live_bits(self) -> int:
        """Count peak logical values if each wire is freed after its last use."""
        uses = [0] * (self.base + len(self.gates))
        uses[self.output] = 1
        for _, a, b in self.gates:
            uses[a] += 1
            uses[b] += 1
        live = peak = sum(bool(u) for u in uses[: self.base])
        for _, a, b in self.gates:
            live += 1
            peak = max(peak, live)
            for v in {a, b}:
                uses[v] -= 1
                if not uses[v]:
                    live -= 1
        return peak

    def shared_inputs(self) -> tuple[int, int]:
        """Count AND gates with intersecting supports and the largest intersection."""
        support = [0, 0, *(1 << i for i in range(2 * self.n))]
        total = worst = 0
        for op, a, b in self.gates:
            if op == "&":
                common = (support[a] & support[b]).bit_count()
                total += int(bool(common))
                worst = max(worst, common)
            support.append(support[a] | support[b])
        return total, worst


@dataclass
class Work:
    """Counters for attempted operations, including those discarded by rewriting."""

    attempts: int = 0
    reuse: int = 0
    rewrites: int = 0
    visits: int = 0
    checks: int = 0
    entries: int = 0
    created: int = 0
    width: int = 0
    peak_rows: int = 0
    profile_visits: int = 0
    profile: tuple[tuple[int, int, int], ...] = ()


class Printer:
    """Build shared circuits. Signed target leaves must be gone at export."""

    def __init__(self, n: int, *, factor: bool = True) -> None:
        """Keep pin leaves separate from the temporary strict target leaves."""
        self.n = n
        self.target = 2 + 2 * n
        self.base = 2 + 4 * n
        self.gates: list[Gate] = []
        self.index: dict[Gate, int] = {}
        self.scope: list[int] = [0] * self.target + [
            1 << i for i in range(n) for _ in range(2)
        ]
        self.factor = factor
        self.work = Work()

    def pin(self, x: int) -> int:
        """Test whether the signed literal x is allowed."""
        if not 1 <= abs(x) <= self.n:
            raise ValueError("Invalid target")
        return 2 + _bit(x)

    def literal(self, x: int) -> int:
        """Create a strict variable to be eliminated later."""
        return self.pin(x) + 2 * self.n

    def _intern(self, gate: Gate) -> int:
        if gate in self.index:
            self.work.reuse += 1
            return self.index[gate]
        _, u, v = gate
        i = self.base + len(self.gates)
        self.index[gate] = i
        self.gates.append(gate)
        self.scope.append(self.scope[u] | self.scope[v])
        self.work.created += 1
        return i

    def invert(self, a: int) -> int:
        """Negate, folding constants, target literals and double negations."""
        self.work.attempts += 1
        if a in {0, 1} or self.target <= a < self.base:
            self.work.rewrites += 1
            return a ^ 1
        if a >= self.base and self.gates[a - self.base][0] == "~":
            self.work.rewrites += 1
            return self.gates[a - self.base][1]
        return self._intern(("~", a, a))

    def _parts(self, op: str, v: int) -> tuple[int, ...]:
        if v < self.base:
            return ()
        kind, a, b = self.gates[v - self.base]
        return (a, b) if kind == op else ()

    def _simplify(self, op: str, a: int, b: int) -> int | None:
        zero = int(op == "|")
        if a == b:
            return a
        if zero in {a, b}:
            return zero
        if 1 - zero in {a, b}:
            return b if a == 1 - zero else a
        if self.target <= a < self.base and a ^ 1 == b:
            return zero
        if not self.factor:
            return None
        return self._factor(op, a, b)

    def _factor(self, op: str, a: int, b: int) -> int | None:
        dual = "|" if op == "&" else "&"
        left, right = self._parts(dual, a), self._parts(dual, b)
        if a in right:
            return a
        if b in left:
            return b
        for i, u in enumerate(left):
            for j, v in enumerate(right):
                if u == v:
                    other = self.join(op, left[1 - i], right[1 - j])
                    return self.join(dual, u, other)
        return None

    def join(self, op: str, a: int, b: int) -> int:
        """Canonicalize order, fold constants, absorb and factor shared children."""
        if op not in {"&", "|"}:
            raise ValueError("Expected AND or OR")
        self.work.attempts += 1
        if a > b:
            a, b = b, a
        result = self._simplify(op, a, b)
        if result is not None:
            self.work.rewrites += 1
            return result
        return self._intern((op, a, b))

    def fold(self, op: str, values: Iterable[int]) -> int:
        """Use a balanced binary tree, including the empty conjunction and disjunction."""
        level = list(values)
        if not level:
            return int(op == "&")
        while len(level) > 1:
            pairs = [
                self.join(op, level[i], level[i + 1])
                for i in range(0, len(level) - 1, 2)
            ]
            if len(level) % 2:
                pairs.append(level[-1])
            level = pairs
        return level[0]

    def restrict(self, root: int, v: int, *, value: bool) -> int:
        """Rebuild each affected subcircuit at most once in this branch."""
        mask = 1 << (v - 1)
        known = {self.literal(v): int(value), self.literal(-v): int(not value)}
        stack = [(root, False)]
        while stack:
            k, returning = stack.pop()
            self.work.visits += 1
            if k in known:
                continue
            if not self.scope[k] & mask:
                known[k] = k
                continue
            op, a, b = self.gates[k - self.base]
            if returning:
                known[k] = (
                    self.invert(known[a])
                    if op == "~"
                    else self.join(op, known[a], known[b])
                )
            else:
                stack.extend(((k, True), (a, False), (b, False)))
        return known[root]

    def checkpoint(self, roots: Iterable[int]) -> None:
        """Measure live distinct internal gates, work attempts and cumulative creations."""
        stack = list(roots)
        live: set[int] = set()
        while stack:
            v = stack.pop()
            self.work.profile_visits += 1
            if v < self.base or v in live:
                continue
            live.add(v)
            _, a, b = self.gates[v - self.base]
            stack.extend((a, b))
        self.work.profile += ((len(live), self.work.attempts, self.work.created),)

    def export(self, root: int) -> Circuit:
        """Discard dead gates and renumber live wires. No formula travels with them."""
        live: set[int] = set()
        stack = [root]
        while stack:
            k = stack.pop()
            self.work.visits += 1
            if k < self.target or k in live:
                continue
            if k < self.base:
                raise ValueError("Uneliminated target")
            live.add(k)
            _, a, b = self.gates[k - self.base]
            stack.extend((a, b))
        renumber = {k: k for k in range(self.target)}
        gates: list[Gate] = []
        for k in sorted(live):
            op, a, b = self.gates[k - self.base]
            renumber[k] = self.target + len(gates)
            gates.append((op, renumber[a], renumber[b]))
        if (
            self.work.attempts
            != self.work.reuse + self.work.rewrites + self.work.created
        ):
            raise ArithmeticError("Not all circuit-building attempts are accounted for")
        return Circuit(self.n, tuple(gates), renumber[root])
