"""Try the graph as a sufficient test when most decisions reduce to orders.

Compare on fresh draws, including thinned graphs that cannot settle every
question and a control with mostly unrelated decisions.
"""

# ruff: file-ignore[private-member-access]  # Share the original generators and normal form.
from __future__ import annotations

from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING, override

from ai.inference.experiments.algorithms.combinations.runner import run
from ai.inference.experiments.algorithms.linear import Linear
from ai.inference.experiments.algorithms.propagation import disjoint
from ai.inference.experiments.algorithms.selection import balanced
from ai.inference.experiments.algorithms.selection.dispatch import Selector, select
from ai.inference.experiments.algorithms.selection.mixed import Mixed

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.benchmark import Suite
    from ai.inference.experiments.algorithms.cases import Case, Query
    from ai.inference.experiments.algorithms.geometry import Row

SEED = 12457781


class Retain(Mixed):
    """Keep the ordinary graph for proofs on a nearly ordered batch."""

    _partial: disjoint._Closure | None = None

    @override
    def _prepare(self) -> None:
        super()._prepare()
        if self._orders or not self._balanced or self._count < 2:
            return
        edges: list[disjoint.Edge] = []
        for row, sign in self._rows:
            if len(row) == 2:
                (a, direction), (b, _) = row.items()
                edges.append((a, b, sign * direction))
        if len(edges) < 10000 and 4 * len(edges) >= 3 * len(self._rows):
            self._partial = disjoint._Closure(edges)

    @override
    def _finish(self, q: Query, target: Row, deadline: float) -> frozenset[int]:
        if self._partial is not None and len(target) == 2 and not sum(target.values()):
            (a, direction), (b, _) = target.items()
            if direction < 0:
                a, b = b, a
            forward = self._partial.reachable(a, b)
            reverse = self._partial.reachable(b, a)
            if forward or reverse:
                self.route = "Partial graph"
                return frozenset({int(reverse) - int(forward)})
        return super()._finish(q, target, deadline)


class RetainingSelector(Selector):
    """Use the extra graph check with the adaptive dispatcher."""

    mixed_solver = Retain


def _thin(seed: int, keep: int) -> Case:
    case = balanced._grid(seed, ordered=True, extra=True)
    # The final decision resists conversion to an order. Keep it in all trials.
    case.facts = [*case.facts[:keep], case.facts[-1]]
    case.complete = keep == 119
    return case


def suites() -> dict[str, Suite]:
    """Measure setup, cold answers and all fallbacks on the same fresh cases."""
    design = balanced.suites()
    return {
        name: (
            make,
            {
                "Adaptive": partial(select, adaptive=True),
                "Retain": lambda c: RetainingSelector(
                    c.facts, len(c.questions), adaptive=True
                ),
                "Disjoint": lambda c: disjoint.Disjoint(c.facts),
                "Linear": lambda c: Linear(c.facts),
            },
        )
        for name, make in (
            ("all", partial(_thin, keep=119)),
            ("most", partial(_thin, keep=110)),
            ("half", partial(_thin, keep=60)),
            ("random", design["grid"][0]),
        )
    }


if __name__ == "__main__":
    run(suites(), Path(__file__).with_suffix(".csv"), SEED)
