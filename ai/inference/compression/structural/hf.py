"""Recognize pretrained MLP weights by their checkpoint names."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai.inference.compression.structural.core import MatrixBlock, simplify

if TYPE_CHECKING:
    from collections.abc import Iterator

    from torch import Tensor


def hf_blocks(weights: dict[str, Tensor]) -> Iterator[tuple[str, MatrixBlock]]:
    """Recognize Llama SwiGLU, GPT-NeoX GELU and transposed GPT-2 Conv1D layouts."""
    for name in sorted(weights):
        if name.endswith("mlp.gate_proj.weight"):
            p = name.removesuffix(".gate_proj.weight")
            yield (
                p,
                MatrixBlock(
                    weights[name],
                    weights[p + ".down_proj.weight"],
                    "silu",
                    weights.get(p + ".gate_proj.bias"),
                    weights.get(p + ".down_proj.bias"),
                    weights[p + ".up_proj.weight"],
                    weights.get(p + ".up_proj.bias"),
                ),
            )
        elif name.endswith("mlp.dense_h_to_4h.weight"):
            p = name.removesuffix(".dense_h_to_4h.weight")
            yield (
                p,
                MatrixBlock(
                    weights[name],
                    weights[p + ".dense_4h_to_h.weight"],
                    "gelu",
                    weights.get(p + ".dense_h_to_4h.bias"),
                    weights.get(p + ".dense_4h_to_h.bias"),
                ),
            )
        elif name.endswith("mlp.c_fc.weight"):
            p = name.removesuffix(".c_fc.weight")
            yield (
                p,
                MatrixBlock(
                    weights[name].T,
                    weights[p + ".c_proj.weight"].T,
                    "gelu_tanh",
                    weights.get(p + ".c_fc.bias"),
                    weights.get(p + ".c_proj.bias"),
                ),
            )


def analyze_hf(weights: dict[str, Tensor]) -> list[dict[str, int | str]]:
    """Report certified elimination counts, treating each MLP input as unrestricted."""
    rows: list[dict[str, int | str]] = []
    for name, block in hf_blocks(weights):
        reduced, proof = simplify(block)
        dead = sum(step.target is None for step in proof)
        rows.append(
            {
                "name": name,
                "activation": block.activation,
                "hidden": block.hidden,
                "dead": dead,
                "merged": len(proof) - dead,
                "remaining": reduced.hidden,
                "original_params": block.params,
                "reduced_params": reduced.params,
            }
        )
    return rows
