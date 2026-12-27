"""Score the original model and the histogram-preserving shuffle on the same text."""

from __future__ import annotations

import argparse
import csv
import sys
from math import log
from pathlib import Path
from typing import TYPE_CHECKING

import torch
from ai.inference.compression.measure.inference import TEXT, inputs
from ai.inference.compression.measure.weights import shuffled
from ai.inference.compression.runtime import reference
from torch import nn
from torch.nn.functional import cross_entropy

if TYPE_CHECKING:
    from torch import Tensor


def _permute(model: nn.Module, checkpoint: Path) -> int:
    # Tied input and output embeddings must share the same permutation. Replace
    # parameters wholesale so a file-backed reference can never be modified.
    aliases: dict[int, list[str]] = {}
    names = dict(model.named_parameters(remove_duplicate=False))
    for name, param in names.items():
        if param.ndim == 2:
            aliases.setdefault(id(param), []).append(name)
    count = 0
    for name, spec, data in shuffled(checkpoint):
        key = name if name in names else "transformer." + name
        param = names[key]
        dtype = {"BF16": torch.bfloat16, "F16": torch.float16, "F32": torch.float32}[
            spec.dtype
        ]
        matrix = torch.frombuffer(data, dtype=dtype).view(spec.shape)
        if matrix.shape != param.shape:
            raise ValueError(f"Shape mismatch for {key}")
        replacement = nn.Parameter(matrix.float(), requires_grad=False)
        for alias in aliases.pop(id(param)):
            prefix, _, local = alias.rpartition(".")
            setattr(model.get_submodule(prefix), local, replacement)
        count += matrix.numel()
    if aliases:
        raise ValueError("Some matrices were not shuffled")
    return count


@torch.inference_mode()
def _score(model: nn.Module, ids: Tensor) -> tuple[int, float, int]:
    total = correct = 0
    loss = 0.0
    for batch in ids:
        logits: Tensor = model(batch, use_cache=False).logits[:, :-1, :].flatten(0, 1)
        targets = batch[:, 1:].flatten()
        if not logits.isfinite().all():
            raise ValueError("Nonfinite logits")
        loss += float(cross_entropy(logits, targets, reduction="sum"))
        total += targets.numel()
        correct += int((logits.argmax(-1) == targets).sum())
    return total, round(loss / (log(2) * total), 5), correct


def main() -> None:
    """Use float32 for both conditions and every checkpoint."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", nargs="+", type=Path)
    parser.add_argument("--text", type=Path, default=TEXT)
    args = parser.parse_args()
    torch.set_num_threads(4)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        [
            "model",
            "values",
            "targets",
            "bits_per_token",
            "correct",
            "shuffled_bits_per_token",
            "shuffled_correct",
        ]
    )
    for directory in args.directories:
        ids = inputs(directory, args.text)
        model = reference(directory, torch.float32)
        baseline = _score(model, ids)
        count = _permute(model, directory / "model.safetensors")
        control = _score(model, ids)
        writer.writerow([directory.name, count, *baseline, *control[1:]])
        sys.stdout.flush()
        del model


if __name__ == "__main__":
    main()
