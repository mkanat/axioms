"""Certify two-hidden-layer ReLU networks over the continuous square [-1, 1]^2."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, product
from typing import TYPE_CHECKING

from ai.inference.compression.structural.core import (
    Hull,
    MatrixBlock,
    replay,
    require_subnormals,
    simplify,
)
from torch import nn

if TYPE_CHECKING:
    from ai.inference.compression.structural.core import Certificate
    from torch import Tensor

FACES = ((1, 0, -1), (1, 0, 1), (0, 1, -1), (0, 1, 1))
SQUARE = Hull(tuple(product((Fraction(-1), Fraction(1)), repeat=2)))


def after_relu(layer: nn.Linear) -> Hull:
    """Enclose hidden values by evaluating the vertices of every linear region."""
    require_subnormals()
    if layer.in_features != 2:
        raise ValueError("Expected two inputs")
    lines = [
        (
            Fraction(float(a)),
            Fraction(float(b)),
            Fraction(float(layer.bias[i].detach()))
            if layer.bias is not None
            else Fraction(0),
        )
        for i, (a, b) in enumerate(layer.weight.detach())
    ]
    faces = [tuple(Fraction(t) for t in row) for row in FACES]
    values = set()
    for (a, b, c), (d, e, f) in combinations(lines + faces, 2):
        det = a * e - d * b
        if det:
            x, y = (b * f - e * c) / det, (d * c - a * f) / det
            if abs(x) <= 1 and abs(y) <= 1:
                values.add(
                    tuple(max(Fraction(0), u * x + v * y + w) for u, v, w in lines)
                )
    return Hull(tuple(sorted(values)))


@dataclass(frozen=True)
class Pass:
    """Apply a certificate to one hidden layer, with current local indices."""

    layer: int
    proof: Certificate


def _dense(model: nn.Sequential, i: int) -> nn.Linear:
    layer = model[i]
    if type(layer) is not nn.Linear:
        raise ValueError("Expected a standard Linear layer")
    return layer


def layers(model: nn.Sequential) -> tuple[nn.Linear, nn.Linear, nn.Linear]:
    """Validate the fixed graph and return its three affine maps."""
    for layer in model.modules():
        attrs = vars(layer)
        if (
            "forward" in attrs
            or attrs.get("_forward_hooks")
            or attrs.get("_forward_pre_hooks")
        ):
            raise ValueError(
                "Forward hooks and overrides invalidate the layer equations"
            )
    if (
        type(model) is not nn.Sequential
        or len(model) != 5
        or any(
            type(layer) is not (nn.ReLU if i % 2 else nn.Linear)
            for i, layer in enumerate(model)
        )
        or _dense(model, 0).in_features != 2
    ):
        raise ValueError(
            "Expected two inputs, two dense ReLU layers and one dense output"
        )

    return _dense(model, 0), _dense(model, 2), _dense(model, 4)


def _block(model: nn.Sequential, i: int) -> tuple[MatrixBlock, Hull]:
    first, second = _dense(model, i), _dense(model, i + 2)
    return MatrixBlock(
        first.weight, second.weight, "relu", first.bias, second.bias
    ), SQUARE if i == 0 else after_relu(_dense(model, 0))


def linear(weight: Tensor, bias: Tensor | None) -> nn.Linear:
    """Install detached parameters without consuming random numbers."""
    out, inputs = weight.shape
    layer = nn.Linear(inputs, out, bias=bias is not None, device="meta")
    layer.weight = nn.Parameter(weight, requires_grad=False)
    if bias is not None:
        layer.bias = nn.Parameter(bias, requires_grad=False)
    return layer.eval()


def _install(model: nn.Sequential, i: int, block: MatrixBlock) -> None:
    model[i] = linear(block.input, block.bias)
    model[i + 2] = linear(block.output, block.offset)


def simplify_square(model: nn.Sequential) -> tuple[nn.Sequential, tuple[Pass, ...]]:
    """Iterate on both hidden layers, revisiting inputs after removing a consumer."""
    layers(model)
    reduced = deepcopy(model).eval().requires_grad_(requires_grad=False)
    operations: list[Pass] = []
    while True:
        before = len(operations)
        for i in (0, 2):
            block, domain = _block(reduced, i)
            result, proof = simplify(block, domain)
            if proof:
                operations.append(Pass(i, proof))
                _install(reduced, i, result)
        if before == len(operations):
            return reduced, tuple(operations)


def replay_square(model: nn.Sequential, operations: tuple[Pass, ...]) -> nn.Sequential:
    """Recompute each layer's input hull and verify a complete reduction."""
    layers(model)
    reduced = deepcopy(model).eval().requires_grad_(requires_grad=False)
    for op in operations:
        if op.layer not in {0, 2}:
            raise ValueError("Invalid layer index")
        block, domain = _block(reduced, op.layer)
        _install(reduced, op.layer, replay(block, op.proof, domain))
    return reduced


def pad_square(compact: nn.Sequential, operations: tuple[Pass, ...]) -> nn.Sequential:
    """Restore original matrix shapes by inserting zero rows and columns.

    Only the smaller network and its list of removed positions are required.
    This can reduce numerical changes due solely to different GEMM sizes.
    """
    layers(compact)
    expanded = deepcopy(compact).eval().requires_grad_(requires_grad=False)
    for op in reversed(operations):
        i = op.layer
        if i not in {0, 2}:
            raise ValueError("Invalid layer index")
        first, second = _dense(expanded, i), _dense(expanded, i + 2)
        width = first.out_features + len(op.proof)
        removed = {move.source for move in op.proof}
        rows = [j for j in range(width) if j not in removed]
        if len(rows) != first.out_features:
            raise ValueError("Invalid padding mask")
        w1 = first.weight.new_zeros(width, first.in_features)
        w2 = second.weight.new_zeros(second.out_features, width)
        w1[rows] = first.weight
        w2[:, rows] = second.weight
        b = None
        if first.bias is not None:
            b = first.bias.new_zeros(width)
            b[rows] = first.bias
        expanded[i] = linear(w1, b)
        expanded[i + 2] = linear(w2, second.bias)
    return expanded
