"""Compare compact key biases with unmodified Hugging Face language models."""

from __future__ import annotations

import argparse
import csv
import sys
from importlib import import_module
from pathlib import Path
from typing import TYPE_CHECKING

import torch
from ai.inference.compression.structural.attention import omit_key_bias

if TYPE_CHECKING:
    from collections.abc import Iterator

    from torch import Tensor, nn


def _omit(model: nn.Module, kind: str) -> int:
    # The two adapters below are specific to GPT-2 and the original Pythia-70m.
    if kind == "gpt2":
        return sum(
            omit_key_bias(
                model.get_submodule(f"transformer.h.{i}.attn.c_attn"), groups=1
            )
            for i in range(12)
        )
    if kind != "pythia":
        raise ValueError("Expected GPT-2 or Pythia-70m")
    return sum(
        omit_key_bias(
            model.get_submodule(f"gpt_neox.layers.{i}.attention.query_key_value"),
            groups=8,
            rotary=16,
        )
        for i in range(6)
    )


def _forward(model: nn.Module, ids: Tensor) -> Tensor:
    result: Tensor = model(ids, use_cache=False).logits
    return result


def _differences(
    reference: list[Tensor], actual: Iterator[Tensor]
) -> tuple[int | float | str, ...]:
    bad_ref = bad_new = positions = different = total = changes = 0
    worst = 0.0
    for y, z in zip(reference, actual, strict=True):
        first = y.isfinite().all(dim=-1)
        second = z.isfinite().all(dim=-1)
        bad_ref += int((~first).sum())
        bad_new += int((~second).sum())
        valid = first & second
        if valid.any():
            a, b = y[valid], z[valid]
            positions += len(a)
            total += a.numel()
            different += int(
                (a.view(torch.uint8) != b.view(torch.uint8))
                .view(*a.shape, -1)
                .any(-1)
                .sum()
            )
            changes += int((a.argmax(-1) != b.argmax(-1)).sum())
            worst = max(worst, float((a - b).abs().max()))
    return (
        bad_ref,
        bad_new,
        positions,
        total,
        different,
        worst if positions else "",
        changes if positions else "",
    )


def trial(
    path: Path, text: str, dtype: torch.dtype, backend: str, batches: int
) -> None:
    """Run one model twice with identical tokens, backend and precision."""
    # Load optional packages only for the standalone language model experiment.
    api = import_module("transformers")
    cfg = api.AutoConfig.from_pretrained(
        path, local_files_only=True, trust_remote_code=False
    )
    if path.name == "pythia" and (
        cfg.model_type,
        cfg.hidden_size,
        cfg.num_attention_heads,
        cfg.num_hidden_layers,
        cfg.rotary_pct,
    ) != ("gpt_neox", 512, 8, 6, 0.25):
        raise ValueError("Expected the Pythia-70m architecture")
    if path.name == "gpt2" and (
        cfg.model_type,
        cfg.n_embd,
        cfg.n_head,
        cfg.n_layer,
    ) != ("gpt2", 768, 12, 12):
        raise ValueError("Expected the GPT-2 base architecture")
    model: nn.Module = (
        api.AutoModelForCausalLM.from_pretrained(
            path,
            local_files_only=True,
            dtype=dtype,
            attn_implementation=backend,
            use_safetensors=True,
            trust_remote_code=False,
        )
        .eval()
        .requires_grad_(requires_grad=False)
    )
    tokenizer = import_module("tokenizers").Tokenizer.from_file(
        str(path / "tokenizer.json")
    )
    ids = torch.tensor(tokenizer.encode(text).ids[: batches * 4 * 64]).view(
        batches, 4, 64
    )
    before = sum(p.numel() for p in model.parameters())
    reference = [_forward(model, batch) for batch in ids]
    if not torch.equal(
        reference[0].view(torch.uint8), _forward(model, ids[0]).view(torch.uint8)
    ):
        raise ValueError("Non-reproducible baseline")
    omitted = _omit(model, path.name)
    if before - sum(p.numel() for p in model.parameters()) != omitted:
        raise ValueError("Stored parameter count did not match the rewrite")
    csv.writer(sys.stdout, lineterminator="\n").writerow(
        (
            path.name,
            dtype,
            backend,
            before,
            omitted,
            *_differences(reference, (_forward(model, batch) for batch in ids)),
        )
    )


def main() -> None:
    """Evaluate local checkpoints, including a diagnostic on the eager backend."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "weights", type=Path, help="directory with gpt2/ and pythia/ subdirectories"
    )
    parser.add_argument("--article", type=Path, default=Path("ai/inference.md"))
    args = parser.parse_args()
    text = args.article.read_text(encoding="utf-8")
    torch.set_num_threads(2)
    print(
        "model,dtype,attention,parameters,omitted,nonfinite_before,nonfinite_after,valid_positions,logits,bit_changes,max_abs,top1_changes"
    )
    for name in ("gpt2", "pythia"):
        path = args.weights / name
        trial(path, text, torch.float64, "sdpa", 1)
        trial(path, text, torch.float32, "sdpa", 8)
        if name == "pythia":
            trial(path, text, torch.float16, "sdpa", 8)
            trial(path, text, torch.float16, "eager", 1)


if __name__ == "__main__":
    main()
