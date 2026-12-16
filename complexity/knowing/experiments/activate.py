"""Simulate a shared Boolean circuit with one positive decision per pin and count bit."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from .books import FALSE, FREE, TRUE
from .depth import Builder

if TYPE_CHECKING:
    from .books import Pins
    from .circuit import Circuit


def charges(pins: Pins) -> tuple[int, ...]:
    """Return the positions of the added decisions, including the unpinned count."""
    if any(p not in {FALSE, TRUE, FREE} for p in pins):
        raise ValueError("The weighted reduction uses legal requests")
    active = [2 * i + j for i, p in enumerate(pins) for j in (0, 1) if not (p >> j) & 1]
    n = len(pins)
    free = n - len(active)
    active.extend(2 * n + j for j in range(n.bit_length()) if free >> j & 1)
    return tuple(active)


def weights(n: int) -> list[int]:
    """Each missing permission costs one and each marker costs its binary place value."""
    return [1] * (2 * n) + [1 << j for j in range(n.bit_length())]


CONSTANTS = 2


def _inputs(tree: Builder, c: Circuit, w: list[int]) -> None:
    first = 1 + len(w)
    for wire in range(c.base):
        for polarity in (0, 1):
            z = first + 2 * wire + polarity
            bound = Counter({z: 1})
            if wire < CONSTANTS:
                if wire == polarity:
                    bound[0] += 1
            elif polarity:
                # The negation of the permission is the active bit.
                bound[wire - 1] -= 1
                bound[0] += 1
            else:
                bound[0] += c.n
                for i, weight in enumerate(w, 1):
                    if i != wire - 1:
                        bound[i] -= weight
            tree.add(bound)


def compile_record(c: Circuit) -> Builder:
    """Compile once. Use consecutive scores for each wire and its complement."""
    w = weights(c.n)
    first = 1 + len(w)
    data = first + 2 * (c.base + len(c.gates))
    tree = Builder(data)
    # The scale is individual 0. The next individuals are u_i.
    tree.add(Counter({0: 1}))
    for i in range(1, first):
        tree.add(Counter({i: 1}))
        tree.add(Counter({i: 1, 0: -1}), optional=True)

    _inputs(tree, c, w)
    for wire, (op, left, right) in enumerate(c.gates, c.base):
        for polarity in (0, 1):
            z = first + 2 * wire + polarity
            a = first + 2 * left + polarity
            b = first + 2 * right + polarity
            if op == "~":
                tree.add(Counter({z: 1, first + 2 * left + (1 - polarity): -1}))
            elif (op == "&") != bool(polarity):
                bound = Counter({z: 1})
                bound.subtract((a, b))
                tree.add(bound)
            else:
                tree.add(Counter({z: 1, a: -1}))
                tree.add(Counter({z: 1, b: -1}))
    # The circuit answers E_F, so require the score for its negation to be negative.
    tree.add(Counter({first + 2 * c.output + 1: -1}))
    return tree


def completion(c: Circuit, pins: Pins) -> list[int]:
    """Construct the scores for the linear system when the circuit accepts."""
    if len(pins) != c.n:
        raise ValueError("Wrong request length")
    active = set(charges(pins))
    w = weights(c.n)
    if sum(w[i] for i in active) != c.n:
        raise ArithmeticError("Inconsistent total")
    bits = [False, True, *(bool(p & b) for p in pins for b in (FALSE, TRUE))]
    for op, a, b in c.gates:
        if op == "~":
            bits.append(not bits[a])
        elif op == "&":
            bits.append(bits[a] and bits[b])
        else:
            bits.append(bits[a] or bits[b])
    if not bits[c.output]:
        raise ValueError("The circuit rejected the request")
    unit = sum(w) + 1
    scale = unit * 3**c.output + 1
    values = [scale, *(1 + scale * int(i in active) for i in range(len(w)))]
    for v in bits:
        values.extend((unit - int(not v) * scale, unit - int(v) * scale))
        unit *= 3
    return values
