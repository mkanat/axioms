"""Omit the position-independent part of key biases in softmax attention."""

from __future__ import annotations

from typing import TYPE_CHECKING, override

import torch
from torch import nn
from torch.nn.utils import parametrize

if TYPE_CHECKING:
    from torch import Tensor


class _Unpack(nn.Module):
    """Store [query, rotated part of key, value] per QKV group."""

    def __init__(self, groups: int, width: int, rotary: int):
        super().__init__()
        self.groups = groups
        self.width = width
        self.rotary = rotary

    def right_inverse(self, full: Tensor) -> Tensor:
        """Discard the constant shift, choosing the equivalent zero representative."""
        q, k, v = full.reshape(self.groups, 3, self.width).unbind(1)
        return torch.cat((q, k[:, : self.rotary], v), 1).flatten()

    @override
    def forward(self, packed: Tensor) -> Tensor:
        """Build the full bias expected by the runtime's fused projection."""
        x = packed.reshape(self.groups, 2 * self.width + self.rotary)
        zeros = x.new_zeros((self.groups, self.width - self.rotary))
        return torch.cat((x[:, : -self.width], zeros, x[:, -self.width :]), 1).flatten()


def omit_key_bias(
    module: nn.Module, *, groups: int | None = None, rotary: int = 0
) -> int:
    """Replace a QKV parameter in place and report how many parameters were saved.

    For standard PyTorch MultiheadAttention pass the attention module itself.
    For a fused QKV projection, callers must establish the softmax attention
    assumptions and supply its group count and rotated key prefix per group.
    All keys in an attention row must receive the same transformation on the
    omitted coordinates. Start with a fresh cache when changing representations.
    """
    name = "bias"
    if isinstance(module, nn.MultiheadAttention):
        if (
            module.add_zero_attn  # pyrefly: ignore[partially-unknown-type]
            or module.bias_k is not None
            or groups not in {1, None}
            or rotary != 0
        ):
            raise ValueError("Expected ordinary self-attention with no extra keys")
        name = "in_proj_bias"
        groups = 1
    if groups is None:
        raise ValueError("Explicit QKV layout required for a fused projection")
    if parametrize.is_parametrized(module, name):
        raise ValueError("Bias already parametrized")
    if getattr(module, name, None) is None:
        return 0
    bias = module.get_parameter(name)
    if bias.ndim != 1 or not bias.is_floating_point() or not bias.isfinite().all():
        raise ValueError("Expected a finite floating-point bias vector")
    if groups <= 0 or bias.numel() % (3 * groups):
        raise ValueError("Expected groups of three equal-width QKV vectors")
    width = bias.numel() // (3 * groups)
    if not 0 <= rotary <= width:
        raise ValueError("Invalid rotary prefix")
    if rotary == width:
        return 0
    parametrize.register_parametrization(module, name, _Unpack(groups, width, rotary))
    return groups * (width - rotary)
