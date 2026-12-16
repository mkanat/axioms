"""Compile strict integer linear forms into actual depth-two common-anchor records."""

from __future__ import annotations

from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

type Form = Counter[int]
type Step = tuple[int, ...]
PAIR, TRIPLE = 2, 3


@dataclass(frozen=True)
class Decision:
    """One strict reply at X, (X,Y) or ((X,Y),H). Names start at zero."""

    names: Step
    positive: bool

    def __post_init__(self) -> None:
        """Reject repeated individuals and deeper subjects."""
        if not 1 <= len(self.names) <= TRIPLE or len(set(self.names)) != len(
            self.names
        ):
            raise ValueError(f"Bad subject {self.names!r}")

    def holds(self, scores: Sequence[int]) -> bool:
        """Test the reply by measuring the actual point in the plane of §1.1."""

        # Both coordinates in units of one quarter. Scale everything by
        # another factor four to keep the two nested averages integral.
        def point(j: int) -> tuple[int, int]:
            return 4 * scores[j], 16 * (j + 1)

        x, y = point(self.names[0])
        for j in self.names[1:]:
            a, b = point(j)
            x, y = (x + a) // 2, (y + b) // 2
        to_a = (x - 16) ** 2 + y**2
        to_b = (x + 16) ** 2 + y**2
        return to_a < to_b if self.positive else to_b < to_a


@dataclass(frozen=True)
class Record:
    """Initial decisions and the additional individual to activate for each test."""

    count: int
    decisions: tuple[Decision, ...]
    ports: tuple[int, ...]

    def __post_init__(self) -> None:
        """All subjects must have declared names distinct from the two anchors."""
        if self.count < 0 or any(
            not 0 <= i < self.count
            for names in [self.ports, *(d.names for d in self.decisions)]
            for i in names
        ):
            raise ValueError("Undeclared name")

    def holds(self, scores: Sequence[int], active: Iterable[int]) -> bool:
        """Replay the given decisions and the requested additional ones."""
        return (
            len(scores) == self.count
            and all(d.holds(scores) for d in self.decisions)
            and all(
                Decision((self.ports[i],), positive=True).holds(scores) for i in active
            )
        )


class Builder:
    """Keep integer coefficients in binary throughout the construction."""

    def __init__(self, inputs: int) -> None:
        """Reserve the data individuals and keep the construction trace separately."""
        self.inputs = self.count = inputs
        self.steps: list[Step] = []
        self.decisions: list[Decision] = []
        self.ports: list[int] = []
        self.depth = 0

    def _node(self, step: Step) -> int:
        # A leaf is 0 or ±(i+1). An internal node names two prior outputs.
        self.steps.append(step)
        r = self.count
        self.count += 1
        if len(step) == 1 and step[0] <= 0:
            args = (r,) if not step[0] else (r, -step[0] - 1)
            self.decisions.append(Decision(args, positive=False))
        else:
            h = self.count
            self.count += 1
            terms = step if len(step) == PAIR else (step[0] - 1,)
            self.decisions.extend(
                (Decision((r, h), positive=False), Decision((*terms, h), positive=True))
            )
        return r

    def add(self, form: Form, *, optional: bool = False) -> None:
        """Print one strict positivity test, collapsing each constant interval."""
        stops: list[int] = []
        leaves: list[int] = []
        size = 0
        for i, w in sorted(form.items()):
            if not 0 <= i < self.inputs:
                raise ValueError("Undeclared input")
            if w:
                size += abs(w)
                leaves.append(i + 1 if w > 0 else -i - 1)
                stops.append(size)
        depth = (max(size, 1) - 1).bit_length()
        self.depth = max(self.depth, depth)
        leaves.append(0)
        stops.append(1 << depth)
        # Traverse in postorder. The explicit stack also works for coefficients
        # whose bit lengths exceed the interpreter's recursion limit.
        stack: list[tuple[int, int]] = [(0, 1 << depth)]
        parents: list[int] = []
        while stack:
            lo, hi = stack.pop()
            if lo == hi:
                b, a = parents.pop(), parents.pop()
                parents.append(self._node((a, b)))
                continue
            i = bisect_right(stops, lo)
            if hi <= stops[i]:
                parents.append(self._node((leaves[i],)))
            else:
                mid = (lo + hi) // 2
                stack.extend(((0, 0), (mid, hi), (lo, mid)))
        (root,) = parents
        if optional:
            self.ports.append(root)
        else:
            self.decisions.append(Decision((root,), positive=True))

    def finish(self) -> Record:
        """Discard the intermediate arithmetic expressions."""
        return Record(self.count, tuple(self.decisions), tuple(self.ports))

    def extend(self, data: Sequence[int]) -> list[int]:
        """Fill in the extra individuals, preserving all true integer inequalities."""
        if len(data) != self.inputs:
            raise ValueError("Wrong number of scores")
        # Each level loses at most three. Every positive integer row starts
        # with at least scale before the divisions by its padded length.
        scale = 4 * (self.depth + 1) * (1 << self.depth)
        scores = [scale * d for d in data]
        for step in self.steps:
            if len(step) == PAIR:
                bound = (scores[step[0]] + scores[step[1]]) // 2
            else:
                t = step[0]
                bound = 0 if not t else scores[t - 1] if t > 0 else -scores[-t - 1]
            r = bound - 2
            scores.append(r)
            if len(step) == PAIR or step[0] > 0:
                scores.append(-r - 1)
        return scores
