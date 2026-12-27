"""Store a two-hidden-layer ReLU network using provably inactive coordinates.

Contract: binary32 round-to-nearest, gradual underflow, fixed dot-product
evaluation order, and ReLU returning positive zero on negative input. See README.
"""

from __future__ import annotations

import struct
from fractions import Fraction
from io import BytesIO
from typing import TYPE_CHECKING

import torch
from ai.inference.compression.structural.core import affine_row, dot, require_subnormals
from ai.inference.compression.structural.square import (
    SQUARE,
    after_relu,
    layers,
    linear,
)
from torch import nn

if TYPE_CHECKING:
    from torch import Tensor

type Mask = tuple[bool, ...]
MAGIC = b"SQ32"
U = Fraction(1, 2**24)
TINY = Fraction(1, 2**149)


def _require_rounding() -> None:
    """Reject flushing, directed rounding and mixed precision on the reference path."""
    require_subnormals()
    one = torch.tensor(1.0, dtype=torch.float32, device="cpu")
    if (
        torch.is_autocast_enabled("cpu")
        or not torch.equal(one + 2**-24, one)
        or not torch.equal(one - 2**-25, one)
    ):
        raise ValueError("Expected round-to-nearest-even CPU binary32 evaluation")


def _check_layer(layer: nn.Linear, inputs: int) -> None:
    width = layer.out_features
    if layer.in_features != inputs or not 1 <= width <= 255 or layer.bias is None:
        raise ValueError("Expected three biased layers with widths 1 to 255")
    for x, shape in [(layer.weight, (width, inputs)), (layer.bias, (width,))]:
        if (
            x.shape != shape
            or x.dtype != torch.float32
            or x.device.type != "cpu"
            or not x.isfinite().all()
        ):
            raise ValueError("Expected finite binary32 CPU weights")


def _prove(model: nn.Sequential) -> list[Mask]:
    """Recompute strict-negative margins, including propagated rounding errors."""
    _require_rounding()
    first, second, last = layers(model)
    masks: list[Mask] = [(True, True)]
    # Each pair bounds the magnitude of the ideal value and the absolute error.
    bounds = [(Fraction(1), Fraction(0))] * 2
    for index, layer in enumerate((first, second, last)):
        _check_layer(layer, len(bounds))
        hull = after_relu(first) if index == 1 else SQUARE
        growth = (1 + U) ** (2 * len(bounds) + 1) - 1
        live = []
        new = []
        for i in range(layer.out_features):
            *w, b = affine_row(layer.weight, layer.bias, i)
            total = abs(b)
            error = Fraction(0)
            for a, (v, e) in zip(w, bounds, strict=True):
                total += abs(a) * (v + e)
                error += abs(a) * e
            rounding = (total + TINY / U) * growth
            if total + rounding >= 2**127:
                raise ValueError("Cannot exclude overflow")
            if index == 2:
                live.append(True)
                continue
            maximum = max(b + dot(tuple(w), x) for x in hull.points)
            error += rounding
            live.append(maximum + error >= 0)
            new.append(
                (max(Fraction(0), maximum), error)
                if live[-1]
                else (Fraction(0), Fraction(0))
            )
        masks.append(tuple(live))
        bounds = new
    return masks


def _bits(flags: Mask) -> bytes:
    return sum(int(b) << i for i, b in enumerate(flags)).to_bytes(
        (len(flags) + 7) // 8, "little"
    )


def pack(model: nn.Sequential) -> bytes:
    """Return the shape, certified masks, signed dummies and surviving weights."""
    masks = _prove(model)
    payload = bytearray(MAGIC + bytes(map(len, masks[1:])))
    for layer, ins, outs in zip(layers(model), masks[:-1], masks[1:], strict=True):
        payload.extend(_bits(outs))
        for i, keep in enumerate(outs):
            if keep:
                values = [float(layer.bias[i].detach())]
                signs = []
                for coefficient, active in zip(
                    layer.weight[i].detach(), ins, strict=True
                ):
                    if active:
                        values.append(float(coefficient))
                    else:
                        signs.append(bool(coefficient.signbit()))
                payload.extend(_bits(tuple(signs)))
                payload.extend(struct.pack(f"<{len(values)}f", *values))
    if len(payload) >= sum(p.numel() * 4 for p in model.parameters()):
        raise ValueError("No reduction in stored bytes")
    result = bytes(payload)
    restore(result, original=model)
    return result


def _read(stream: BytesIO, n: int) -> bytes:
    value = stream.read(n)
    if len(value) != n:
        raise ValueError("Truncated square data")
    return value


def _flags(stream: BytesIO, n: int) -> Mask:
    bits = int.from_bytes(_read(stream, (n + 7) // 8), "little")
    if bits >> n:
        raise ValueError("Invalid mask padding")
    return tuple(bool(bits >> i & 1) for i in range(n))


def restore(payload: bytes, *, original: nn.Sequential | None = None) -> nn.Sequential:
    """Rebuild at the original shape. Supplying the source checks the certificate."""
    _require_rounding()
    stream = BytesIO(payload)
    if _read(stream, 4) != MAGIC:
        raise ValueError("Incorrect square format")
    widths = _read(stream, 3)
    if not all(widths):
        raise ValueError("Invalid layer width")
    masks: list[Mask] = [(True, True)]
    blocks: list[nn.Module] = []
    for i, width in enumerate(widths):
        ins = masks[-1]
        outs = _flags(stream, width)
        masks.append(outs)
        w = torch.zeros(width, len(ins), dtype=torch.float32, device="cpu")
        b = w.new_full((width,), -1)
        fmt = struct.Struct(f"<{1 + sum(ins)}f")
        for j, keep in enumerate(outs):
            if keep:
                signs = iter(_flags(stream, len(ins) - sum(ins)))
                values = iter(fmt.unpack(_read(stream, fmt.size)))
                b[j] = next(values)
                for k, active in enumerate(ins):
                    w[(j, k)] = next(values) if active else (-1 if next(signs) else 1)
        if not w.isfinite().all() or not b.isfinite().all():
            raise ValueError("Nonfinite square data")
        blocks.append(linear(w, b))
        if i < 2:
            blocks.append(nn.ReLU())
    if stream.read(1) or not all(masks[-1]):
        raise ValueError("Malformed square data")
    restored = nn.Sequential(*blocks).eval()
    if original is not None:
        _verify(original, restored, masks)
    return restored


def _verify(source: nn.Sequential, restored: nn.Sequential, masks: list[Mask]) -> None:
    if _prove(source) != masks:
        raise ValueError("Unproved mask")
    for a, b, ins, outs in zip(
        layers(source), layers(restored), masks[:-1], masks[1:], strict=True
    ):
        keep = torch.tensor(outs, device="cpu")
        signed = torch.copysign(torch.ones_like(a.weight), a.weight)
        expected = torch.where(torch.tensor(ins, device="cpu"), a.weight, signed)
        expected[~keep] = 0
        for actual, target in [
            (b.weight, expected),
            (b.bias, torch.where(keep, a.bias, -1)),
        ]:
            if not torch.equal(actual.view(torch.int32), target.view(torch.int32)):
                raise ValueError("Restored parameters violate certificate")


@torch.no_grad()
def reference(model: nn.Sequential, x: Tensor) -> Tensor:
    """Evaluate with sequential binary32 accumulation in eager CPU PyTorch."""
    _require_rounding()
    if (
        x.device.type != "cpu"
        or x.dtype != torch.float32
        or x.ndim == 0
        or x.shape[-1] != 2
        or not (x.abs() <= 1).all()
    ):
        raise ValueError("Expected finite binary32 points in [-1,1]^2")
    for i, layer in enumerate(layers(model)):
        _check_layer(layer, x.size(-1))
        value = layer.bias
        for j in range(layer.in_features):
            value = torch.add(value, layer.weight[:, j] * x[(..., j, None)])
        x = torch.relu(value) if i < 2 else value
    return x
