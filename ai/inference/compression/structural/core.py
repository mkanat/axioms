"""Find and replay hidden-unit eliminations for two affine maps and a nonlinearity.

Certificates concern the mathematical function over real inputs. Rounding in a
different matrix multiplication can change floating-point results.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import permutations
from typing import TYPE_CHECKING, Literal

import torch
from torch.nn import functional

if TYPE_CHECKING:
    from torch import Tensor

type Activation = Literal["relu", "gelu", "gelu_tanh", "silu"]
type Point = tuple[Fraction, ...]


def require_subnormals() -> None:
    """Check that float conversion and arithmetic preserve the lowest set bit."""
    for integer, real in ((torch.int32, torch.float32), (torch.int64, torch.float64)):
        least = torch.tensor(1, dtype=integer, device="cpu").view(real)
        if not float(least) or not float(least + least):
            raise ValueError(
                "Cannot certify exact weights while flushing subnormal values"
            )


def _exact(row: Tensor) -> Point:
    return tuple(Fraction(float(x)) for x in row.detach())


def affine_row(weight: Tensor, bias: Tensor | None, i: int) -> Point:
    """Read an augmented row without rounding its CPU coefficients."""
    return (
        *_exact(weight[i]),
        Fraction(float(bias[i].detach())) if bias is not None else Fraction(0),
    )


def dot(x: Point, y: Point) -> Fraction:
    """Accumulate a rational dot product."""
    return sum((a * b for a, b in zip(x, y, strict=True)), start=Fraction(0))


@dataclass(frozen=True)
class Hull:
    """A domain consisting of all convex combinations of given exact points."""

    points: tuple[Point, ...]

    def __post_init__(self) -> None:
        """Reject empty, ragged or inexact input descriptions."""
        if not self.points or any(
            len(p) != len(self.points[0]) or any(not isinstance(v, Fraction) for v in p)
            for p in self.points
        ):
            raise ValueError("Expected a nonempty matrix of Fraction coordinates")

    def nonpositive(self, coeffs: Point) -> bool:
        """Bound an affine function by checking its value at every vertex."""
        return all(dot(coeffs[:-1], p) + coeffs[-1] <= 0 for p in self.points)


@dataclass(frozen=True)
class LayerNorm:
    """All outputs of LayerNorm with these exact affine parameters, epsilon > 0."""

    scale: Point
    shift: Point

    def __post_init__(self) -> None:
        """Reject malformed affine parameters."""
        if (
            not self.scale
            or len(self.scale) != len(self.shift)
            or any(not isinstance(v, Fraction) for v in self.scale + self.shift)
        ):
            raise ValueError("Expected equal nonempty vectors of Fractions")

    def nonpositive(self, coeffs: Point) -> bool:
        """Bound on the centered ball with radius sqrt(d) by Cauchy-Schwarz."""
        c = coeffs[-1] + dot(coeffs[:-1], self.shift)
        if c > 0:
            return False
        v = tuple(w * g for w, g in zip(coeffs[:-1], self.scale, strict=True))
        return c * c >= len(v) * dot(v, v) - sum(v) ** 2

    @classmethod
    def from_tensors(cls, scale: Tensor, shift: Tensor) -> LayerNorm:
        """Read gain and bias from a LayerNorm operating on the last axis."""
        require_subnormals()
        return cls(_exact(scale), _exact(shift))


type Domain = Hull | LayerNorm | None


@dataclass(frozen=True)
class MatrixBlock:
    """Compute output @ (activation(input @ x + bias) * optional_up(x)) + offset."""

    input: Tensor
    output: Tensor
    activation: Activation
    bias: Tensor | None = None
    offset: Tensor | None = None
    up: Tensor | None = None
    up_bias: Tensor | None = None

    @property
    def hidden(self) -> int:
        """Number of intermediate activations."""
        return self.input.size(0)

    @property
    def params(self) -> int:
        """Count stored scalars, including all biases."""
        return sum(x.numel() for x in self.tensors() if x is not None)

    def tensors(self) -> tuple[Tensor | None, ...]:
        """List tensors in canonical order, including absent entries."""
        return self.input, self.output, self.bias, self.offset, self.up, self.up_bias

    def check(self) -> None:
        """Reject incompatible weights before attempting any transformations."""
        require_subnormals()
        if (
            self.activation not in {"relu", "gelu", "gelu_tanh", "silu"}
            or self.input.ndim != 2
            or self.output.ndim != 2
        ):
            raise ValueError("Expected two matrices and a supported activation")
        if self.up is None and self.up_bias is not None:
            raise ValueError("An up bias requires a parallel up matrix")
        if self.input.dtype not in {
            torch.float16,
            torch.bfloat16,
            torch.float32,
            torch.float64,
        }:
            raise ValueError("Expected floating-point weights")
        h, d = self.input.shape
        out = self.output.size(0)
        shapes = [(h, d), (out, h), (h,), (out,), (h, d), (h,)]
        for value, shape in zip(self.tensors(), shapes, strict=True):
            if value is None:
                continue
            if (
                value.shape != shape
                or value.dtype != self.input.dtype
                or value.device.type != "cpu"
                or value.layout != torch.strided
                or not torch.isfinite(value).all()
            ):
                raise ValueError(
                    "Expected finite CPU weights with matching shapes and dtype"
                )

    def __call__(self, x: Tensor) -> Tensor:
        """Run the block in PyTorch, with its usual floating-point rounding."""
        y = functional.linear(x, self.input, self.bias)
        if self.activation == "relu":
            y = torch.relu(y)
        elif self.activation == "silu":
            y = functional.silu(y)
        else:
            y = functional.gelu(
                y, approximate="tanh" if self.activation == "gelu_tanh" else "none"
            )
        if self.up is not None:
            y = torch.mul(y, functional.linear(x, self.up, self.up_bias))
        return functional.linear(y, self.output, self.offset)


@dataclass(frozen=True)
class Step:
    """Drop a dead unit or combine it with a representative, using original indices."""

    source: int
    target: int | None = None


type Certificate = tuple[Step, ...]


def _dead(block: MatrixBlock, i: int, col: Tensor, domain: Domain) -> bool:
    if not any(_exact(col)):
        return True
    if block.up is not None and not any(affine_row(block.up, block.up_bias, i)):
        return True
    row = affine_row(block.input, block.bias, i)
    if not any(row):
        return True
    if block.activation != "relu":
        return False
    return (not any(row[:-1]) and row[-1] <= 0) or (
        domain is not None and domain.nonpositive(row)
    )


def _ratio(x: Point, y: Point) -> Fraction | None:
    """Prove x = scale*y by cross-checking every coordinate."""
    k = next((a / b for a, b in zip(x, y, strict=True) if b), None)
    if k and all(a == k * b for a, b in zip(x, y, strict=True)):
        return k
    return None


def _merge(
    block: MatrixBlock, i: int, j: int, src: Tensor, dst: Tensor
) -> Tensor | None:
    """Return an exactly representable combined output column, if one exists."""
    k = _ratio(
        affine_row(block.input, block.bias, i), affine_row(block.input, block.bias, j)
    )
    if k is None or k <= 0 or (block.activation != "relu" and k != 1):
        return None
    if block.up is not None:
        s = _ratio(
            affine_row(block.up, block.up_bias, i),
            affine_row(block.up, block.up_bias, j),
        )
        if s is None:
            return None
        k *= s
    values = tuple(a * k + b for a, b in zip(_exact(src), _exact(dst), strict=True))
    maximum = torch.finfo(src.dtype).max
    if any(abs(a) > maximum for a in values):
        return None
    candidate = torch.tensor([float(v) for v in values], dtype=src.dtype)
    return candidate if _exact(candidate) == values else None


def _candidates(block: MatrixBlock, domain: Domain) -> list[int]:
    """Use cheap array predicates to avoid examining most dense rows in Python."""
    dead = ~block.output.any(0) | ~block.input.any(1)
    if block.up is not None:
        dead |= ~block.up.any(1)
    if block.activation == "relu" and domain is not None:
        return list(range(block.hidden))
    return [int(i) for i in dead.nonzero().flatten()]


def _buckets(block: MatrixBlock) -> list[list[int]]:
    """Index row prefixes. Every proposed match must pass the full exact test."""
    groups: dict[tuple[float, ...], list[int]] = {}
    rows: list[list[float]] = block.input[:, :16].tolist()  # pyrefly: ignore[partially-unknown-type]
    for i, row in enumerate(rows):
        scale = (
            (max(map(abs, row), default=0.0) or 1.0)
            if block.activation == "relu"
            else 1.0
        )
        groups.setdefault(tuple(v / scale for v in row), []).append(i)
    return [group for group in groups.values() if len(group) > 1]


def _search(block: MatrixBlock, domain: Domain) -> Certificate:
    block.check()
    changed: dict[int, Tensor] = {}
    removed: set[int] = set()
    steps: list[Step] = []

    def column(i: int) -> Tensor:
        return changed[i] if i in changed else block.output[:, i]

    for i in _candidates(block, domain):
        if _dead(block, i, column(i), domain):
            removed.add(i)
            steps.append(Step(i))
    for group in _buckets(block):
        live = [i for i in group if i not in removed]
        while True:
            for i, j in permutations(live, 2):
                combined = _merge(block, i, j, column(i), column(j))
                if combined is None:
                    continue
                steps.append(Step(i, j))
                live.remove(i)
                changed[j] = combined
                if not combined.any():
                    steps.append(Step(j))
                    live.remove(j)
                break
            else:
                break
    return tuple(steps)


def _select(x: Tensor | None, rows: list[int]) -> Tensor | None:
    return x[rows] if x is not None else None


def replay(
    block: MatrixBlock, proof: Certificate, domain: Domain = None
) -> MatrixBlock:
    """Check a certificate on the supplied weights and return its reconstruction."""
    block.check()
    if type(domain) not in {Hull, LayerNorm, type(None)}:
        raise ValueError("Unknown input domain")
    if isinstance(domain, Hull) and len(domain.points[0]) != block.input.size(1):
        raise ValueError("Hull and input dimensions differ")
    if isinstance(domain, LayerNorm) and len(domain.scale) != block.input.size(1):
        raise ValueError("LayerNorm and input dimensions differ")
    if not proof:
        return block
    columns = dict(enumerate(block.output.unbind(1)))
    for step in proof:
        i, j = step.source, step.target
        if i not in columns or i == j or (j is not None and j not in columns):
            raise ValueError("Unknown, repeated or self-referencing unit")
        src = columns.pop(i)
        if j is None:
            if not _dead(block, i, src, domain):
                raise ValueError("Unit is not certified dead")
        else:
            merged = _merge(block, i, j, src, columns[j])
            if merged is None:
                raise ValueError("Unproved or unrepresentable merge")
            columns[j] = merged
    rows = list(columns)
    output = torch.stack(list(columns.values()), 1) if columns else block.output[:, []]
    return MatrixBlock(
        block.input[rows],
        output,
        block.activation,
        _select(block.bias, rows),
        block.offset,
        _select(block.up, rows),
        _select(block.up_bias, rows),
    )


def simplify(
    block: MatrixBlock, domain: Domain = None
) -> tuple[MatrixBlock, Certificate]:
    """Iterate until no more certified removals or merges remain in any bucket."""
    proof = _search(block, domain)
    return replay(block, proof, domain), proof
