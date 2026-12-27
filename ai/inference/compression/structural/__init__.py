"""Exact, local structural simplification of dense and gated MLP blocks."""

from __future__ import annotations

from ai.inference.compression.structural.attention import omit_key_bias
from ai.inference.compression.structural.core import (
    Certificate,
    Hull,
    LayerNorm,
    MatrixBlock,
    Step,
    replay,
    simplify,
)
from ai.inference.compression.structural.hf import analyze_hf, hf_blocks
from ai.inference.compression.structural.square import (
    pad_square,
    replay_square,
    simplify_square,
)

__all__ = [
    "Certificate",
    "Hull",
    "LayerNorm",
    "MatrixBlock",
    "Step",
    "analyze_hf",
    "hf_blocks",
    "omit_key_bias",
    "pad_square",
    "replay",
    "replay_square",
    "simplify",
    "simplify_square",
]
