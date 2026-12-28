"""Exhaustive checks of what complete token Similarity judgments identify."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from graphlib import TopologicalSorter
from itertools import combinations, product
from math import comb

type Vector = tuple[int, ...]
type Pairs = tuple[tuple[int, int], ...]


def _questions(n: int) -> Pairs:
    tokens = range(n)
    edges = {pair: i for i, pair in enumerate(combinations(tokens, 2))}

    def edge(a: int, b: int) -> int:
        return edges[(min(a, b), max(a, b))]

    return tuple(
        (edge(a, b), edge(a, c))
        for a in tokens
        for b, c in combinations(tokens, 2)
        if a not in {b, c}
    )


def _answers(x: Vector, questions: Pairs) -> Vector:
    return tuple((x[i] > x[j]) - (x[i] < x[j]) for i, j in questions)


@dataclass(frozen=True)
class _Graph:
    classes: Vector
    arcs: Pairs

    def bounds(self, size: int, edges: Vector, values: Vector) -> tuple[Vector, Vector]:
        low = [0] * len(self.classes)
        high = [size - 1] * len(self.classes)
        for i, x in zip(edges, values, strict=True):
            low[self.classes[i]] = high[self.classes[i]] = x
        for i, j in self.arcs:
            low[j] = max(low[j], low[i] + 1)
        for i, j in reversed(self.arcs):
            high[i] = min(high[i], high[j] - 1)
        return tuple(low[i] for i in self.classes), tuple(high[i] for i in self.classes)

    def pins(self, size: int, x: Vector) -> set[int]:
        tight = [(i, j) for i, j in self.arcs if x[i] + 1 == x[j]]
        sources = set(self.classes) - {j for _, j in tight}
        sinks = set(self.classes) - {i for i, _ in tight}
        needed = {i for i in sources if x[i] > 0}
        needed.update(i for i in sinks if x[i] < size - 1)
        return needed


def _graph(m: int, questions: Pairs, answers: Vector) -> _Graph:
    # Build solely from the judgments. The verifier only supplies realizable inputs.
    facts = tuple(zip(questions, answers, strict=True))
    classes = list(range(m))
    for (i, j), sign in facts:
        if not sign:
            a, b = sorted((classes[i], classes[j]))
            classes = [a if c == b else c for c in classes]
    arcs = {
        (classes[i], classes[j]) if sign < 0 else (classes[j], classes[i])
        for (i, j), sign in facts
        if sign
    }
    dag = TopologicalSorter[int]()
    for i, j in arcs:
        dag.add(j, i)
    order = tuple(dag.static_order())
    return _Graph(tuple(classes), tuple(sorted(arcs, key=lambda e: order.index(e[0]))))


def _check_orders(graph: _Graph, orders: list[Vector]) -> None:
    reachable: list[set[int]] = [set() for _ in graph.classes]
    for i, j in reversed(graph.arcs):
        reachable[i].add(j)
        reachable[i].update(reachable[j])
    for i, j in combinations(range(len(graph.classes)), 2):
        a, b = graph.classes[i], graph.classes[j]
        possible = {-1, 0, 1}
        if a == b:
            possible = {0}
        elif b in reachable[a]:
            possible = {-1}
        elif a in reachable[b]:
            possible = {1}
        if possible != {(x[i] > x[j]) - (x[i] < x[j]) for x in orders}:
            raise AssertionError("Transitive closure disagrees with the weak orders")


def orderings() -> dict[int, int]:
    """Count four-token answer sheets by how many weak orders each permits."""
    questions = _questions(4)
    groups: defaultdict[Vector, list[Vector]] = defaultdict(list)
    for x in product(range(6), repeat=6):
        # A weak order has exactly one numbering with ranks 0 through max(x).
        if len(set(x)) == max(x) + 1:
            groups[_answers(x, questions)].append(x)
    for answers, orders in groups.items():
        graph = _graph(6, questions, answers)
        _check_orders(graph, orders)
        # In unrestricted reals, perturb each class in one realization per sheet.
        for c in set(graph.classes):
            moved = tuple(
                2 * rank + (i == c)
                for rank, i in zip(orders[0], graph.classes, strict=True)
            )
            if _answers(moved, questions) != answers:
                raise AssertionError("A free real class could not move")
    return dict(sorted(Counter(map(len, groups.values())).items()))


def _check_bounds(low: Vector, high: Vector, completions: list[Vector]) -> None:
    if low not in completions or high not in completions:
        raise AssertionError("Predicted extreme assignments are not feasible")
    if len(completions) > 1:
        for i, column in enumerate(zip(*completions, strict=True)):
            if set(column) != set(range(low[i], high[i] + 1)):
                raise AssertionError("Predicted interval differs from feasible ranks")


def _check_subsets(graph: _Graph, group: list[Vector], size: int) -> None:
    low, high = graph.bounds(size, (), ())
    uniform = {c for c in graph.classes if low[c] != high[c]}
    frozen = {x: graph.pins(size, x) for x in group}
    edges = range(len(graph.classes))
    for count in range(len(edges) + 1):
        for selected in combinations(edges, count):
            known = {graph.classes[i] for i in selected}
            # The oracle sees only the sheet, observed pair identities and values.
            parts: defaultdict[Vector, list[Vector]] = defaultdict(list)
            for x in group:
                parts[tuple(x[i] for i in selected)].append(x)
            if (uniform <= known) != (len(parts) == len(group)):
                raise AssertionError(
                    "Uniform identification disagrees with enumeration"
                )
            for values, completions in parts.items():
                low, high = graph.bounds(size, selected, values)
                _check_bounds(low, high, completions)
                for x in completions:
                    if (frozen[x] <= known) != (len(completions) == 1):
                        raise AssertionError(
                            "Frozen identification disagrees with enumeration"
                        )


def verify(n: int, size: int) -> tuple[int, int, int, int]:
    """Count assignments, sheets, sheets fixing every score and subset checks."""
    if n < 3 or size < 1:
        raise ValueError("Need three tokens and a nonempty alphabet")
    m = comb(n, 2)
    questions = _questions(n)
    groups: defaultdict[Vector, list[Vector]] = defaultdict(list)
    for x in product(range(size), repeat=m):
        groups[_answers(x, questions)].append(x)
    for answers, group in groups.items():
        _check_subsets(_graph(m, questions, answers), group, size)
    identified = sum(len(group) == 1 for group in groups.values())
    return size**m, len(groups), identified, size**m * 2**m


if __name__ == "__main__":
    print("Weak order counts and frequencies", orderings())
    for dimensions in ((3, 3), (4, 4), (4, 6)):
        print(dimensions, verify(*dimensions))
