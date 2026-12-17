"""Independent tests for the two exceptional storage branches."""

from __future__ import annotations

import argparse
from itertools import combinations_with_replacement
from math import comb, factorial
from random import Random
from typing import TYPE_CHECKING

from . import probes, two_classes, weighted_walks, xor_multisets
from .check import equal
from .degree_weights import Weight, root
from .digits import ones, require
from .joint_degrees import System
from .matrix import mirror, permute, unpack, upper
from .parity_graphs import Parity, extend

if TYPE_CHECKING:
    from .palette import Graph


TWO_CLASSES = 2


def _graph(m: int, i: int) -> Graph:
    return tuple(mirror(unpack(i, upper(m))))


def _xor(values: tuple[int, ...]) -> int:
    mask = 0
    for v in values:
        mask ^= v
    return mask


def multisets() -> int:
    """Check coverage and uniqueness for every target, including empty strings."""
    total = 0
    for w, bound in enumerate([6, 6, 6, 6, 4]):
        q = 1 << w
        for b in range(bound + 1):
            seen: list[set[int]] = [set() for _ in range(q)]
            for values in combinations_with_replacement(range(q), b):
                t = _xor(values)
                digit = xor_multisets.rank(w, values)
                equal(digit.size, xor_multisets.count(w, b, t))
                equal(xor_multisets.restore(w, b, t, digit.value), values)
                seen[t].add(digit.value)
                total += 1
            for t, group in enumerate(seen):
                equal(group, set(range(xor_multisets.count(w, b, t))))
    return total


def _answers(g: Graph, rows: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(_xor(tuple(rows[v] for v in ones(x))) for x in g)


def _accept(g: Graph, test: System) -> bool:
    return all(
        not (x ^ y) or (x ^ y) == ((test.free >> j & 1) << (test.k - 1))
        for j, (x, y) in enumerate(
            zip(test.answers, _answers(g, test.rows), strict=True)
        )
    )


def degrees() -> int:
    """Compare rank elimination and joint degree counts with full enumeration."""
    rng = Random(20)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - seeded samples
    total = 0
    for n in range(1, 7):
        graphs = [_graph(n, v) for v in range(1 << comb(n, 2))]
        for i in range(44):
            k = rng.randint(1, n)
            rows = tuple(rng.randrange(1 << k) for _ in range(n))
            target = _answers(rng.choice(graphs), rows)
            free = rng.randrange(1 << n)
            if i % 4 == 1:
                target = (target[0] ^ 1, *target[1:])
            test = System(rows, target, k, free)
            accepted = [g for g in graphs if _accept(g, test)]
            equal(test.unrestricted(), len(accepted))
            sample = rng.sample(range(n), rng.randint(1, min(4, n)))
            cuts = {j: rng.randrange(1, n + 1) for j in sample}
            direct = sum(
                all(g[j].bit_count() < d for j, d in cuts.items()) for g in accepted
            )
            equal(test.count(cuts), direct)
            total += 1
    return total


def weights() -> None:
    """Compare the initial star count and the elimination model for each d."""
    for m in range(1, 16):
        for e in range(m % 2 + 1):
            for d in range(e, m + 1, 2):
                test = Weight(m, e, d)
                labels = (1 - e,) * d + (e,) * (m - d)
                query = System((1,) * m, labels, 1)
                offsets = tuple(test.offset(x) for x in labels)
                equal(test.initial(), test.mass(query, offsets, 0))
    for m in (50, 100, 200):
        scale = 1 << comb(m, 2)
        amount = int(root(m, 0) * factorial(m + 1) * 1000 / scale)
        print("Weighted width in thousandths of 2^M/(m+1)!", m, amount)


def rounds() -> tuple[int, int]:
    """Check every parity graph and every two-class stop through six vertices."""
    parity = two = 0
    for n in range(1, 7):
        for e in range(2 - n % 2):
            for k in range(n):
                code = Parity(n, e, k)
                for x in range(1 << comb(n - 1, 2)):
                    graph = extend(_graph(n - 1, x), e)
                    digit, order = code.save(graph)
                    equal(code.load(digit.value), permute(graph, order))
                    parity += 1
        for x in range(1 << comb(n, 2)):
            graph = _graph(n, x)
            if probes.trace(graph, 3)[1] == TWO_CLASSES:
                digit, order = two_classes.save(graph)
                equal(two_classes.load(n, digit.value), permute(graph, order))
                two += 1
    return parity, two


def distinct(*, slow: bool) -> None:
    """Force distinct walk labels on deleting a minimum-degree vertex."""
    samples = [(11, 10299823903039794), (12, 12611413760199235066)]
    if slow:
        # The degree-six case uses nonconstant fourth-moment weights.
        samples.append((11, 28704370971766443))
    for m, x in samples:
        graph = _graph(m, x)
        index, decoded, order = weighted_walks.follow(m, 0, 5, graph)
        require(index < int(root(m, 0)), "Weighted index outside range")
        equal(decoded, permute(graph, order))
        equal(weighted_walks.follow(m, 0, 5, index)[:2], (index, decoded))
        print("Distinct table", m, index)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--slow", action="store_true", help="Include the full weighted round trip"
    )
    slow = parser.parse_args().slow
    print("Multisets", multisets())
    print("Linear systems", degrees())
    weights()
    print("Parity and two-class round trips", rounds())
    distinct(slow=slow)
