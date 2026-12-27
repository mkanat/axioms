"""Test Pythia output heads with sign corrections omitted or columns centered."""

from __future__ import annotations

import argparse
import csv
import sys
from math import log
from pathlib import Path
from typing import TYPE_CHECKING

import torch
from ai.inference.compression.archive import Archive
from ai.inference.compression.measure.inference import TEXT, inputs
from ai.inference.compression.runtime import reference
from torch.nn.functional import cross_entropy, linear

if TYPE_CHECKING:
    from torch import Tensor

_HEAD = "embed_out.weight"


def _weights(directory: Path) -> tuple[Tensor, Tensor, int]:
    """Apply only the templates chosen by the archive, including signed zeros."""
    with (
        (directory / "model.axwt").open("rb") as file,
        (directory / "model.safetensors").open("rb") as source,
    ):
        archive = Archive(file)
        archive.verify(original=source)
        spec = archive.info[_HEAD]
        if spec.dtype != "F16" or sys.byteorder != "little":
            raise ValueError("Expected a binary16 head on a little-endian CPU")
        raw = torch.frombuffer(archive.tensor(_HEAD), dtype=torch.float16)
        predicted = raw.clone()
        high = predicted.view(torch.uint8)[1::2]
        count = 0
        for start, signs in archive.predictions(_HEAD):
            mask = torch.frombuffer(bytearray(signs), dtype=torch.uint8)
            part = high[start : start + len(mask)]
            part.bitwise_and_(127).bitwise_or_(mask)
            if not torch.equal(part & 128, mask):
                raise ValueError("Predicted signs differ from the codec")
            count += len(mask)
        if not torch.equal(
            raw.view(torch.int16) & 32767, predicted.view(torch.int16) & 32767
        ):
            raise ValueError("Magnitude bits changed")
        return raw.view(spec.shape), predicted.view(spec.shape), count


def _changes(a: Tensor, b: Tensor) -> int:
    """Count scalar bit patterns that differ, distinguishing signed zeros."""
    if a.dtype != b.dtype or a.shape != b.shape:
        raise ValueError("Incompatible tensors")
    kind = torch.int16 if a.dtype == torch.float16 else torch.int32
    return int((a.view(kind) != b.view(kind)).sum())


def _quality(logits: list[Tensor], ids: Tensor, label: str) -> dict[str, int | float]:
    """Use the same next-token targets and FP32 loss as quality.py."""
    loss = 0.0
    correct = count = 0
    for values, batch in zip(logits, ids, strict=True):
        scores = values[:, :-1, :].flatten(0, 1).float()
        targets = batch[:, 1:].flatten()
        loss += float(cross_entropy(scores, targets, reduction="sum"))
        correct += int((scores.argmax(-1) == targets).sum())
        count += targets.numel()
    return {
        f"bits_per_token_{label}": round(loss / (log(2) * count), 5),
        f"correct_{label}": correct,
    }


def _score(
    batches: list[tuple[Tensor, Tensor]], weight: Tensor, ids: Tensor
) -> dict[str, int | float]:
    changed = greedy = strict = 0
    variation = []
    outputs = []
    for hidden, original in batches:
        altered = linear(hidden, weight)
        if not altered.isfinite().all():
            raise ValueError("Nonfinite ablated logits")
        outputs.append(altered)
        changed += _changes(original, altered)
        a = original.argmax(-1, keepdim=True)
        b = altered.argmax(-1, keepdim=True)
        greedy += int((a != b).sum())
        # A strict reversal excludes ties between the two chosen tokens.
        strict += int(
            (
                (original.gather(-1, a) > original.gather(-1, b))
                & (altered.gather(-1, a) < altered.gather(-1, b))
            ).sum()
        )
        p = original.softmax(-1, dtype=torch.float64)
        q = altered.softmax(-1, dtype=torch.float64)
        variation.append(p.sub_(q).abs_().sum(-1) / 2)
    tv = torch.cat(variation)
    return {
        "positions": tv.numel(),
        "logits_changed": changed,
        "greedy_changed": greedy,
        "strict_reversals": strict,
        "mean_tv": float(tv.mean()),
        "max_tv": float(tv.max()),
        "targets": ids[:, :, 1:].numel(),
        **_quality([original for _, original in batches], ids, "before"),
        **_quality(outputs, ids, "after"),
    }


@torch.inference_mode()
def _measure(directory: Path, ids: Tensor) -> list[dict[str, str | float]]:
    raw, predicted, covered = _weights(directory)
    centered = raw.double()
    centered.sub_(centered.mean(0))
    rows = []
    for dtype in (torch.float16, torch.float32):
        model = reference(directory, dtype)
        weight = model.get_parameter(_HEAD)
        if _changes(weight, raw.to(dtype)):
            raise ValueError("Original head differs from the checkpoint")
        batches: list[tuple[Tensor, Tensor]] = []
        for batch in ids:
            result = model(batch, use_cache=True, output_hidden_states=True)
            hidden: Tensor = result.hidden_states[-1]
            logits: Tensor = result.logits
            if not logits.isfinite().all() or _changes(logits, linear(hidden, weight)):
                raise ValueError("Head replay must match the full model bit for bit")
            batches.append((hidden, logits))
            del result
        for label, replacement in (("template", predicted), ("centered", centered)):
            altered = replacement.to(dtype)
            rows.append(
                {
                    "model": directory.name,
                    "dtype": str(dtype),
                    "condition": label,
                    "weights": weight.numel(),
                    "template_coverage": covered,
                    "weights_changed": _changes(weight, altered),
                    **_score(batches, altered, ids),
                }
            )
        del model
    return rows


def main() -> None:
    """Evaluate both heads on the same 1,024 prefill positions as inference.py."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", nargs="+", type=Path)
    parser.add_argument("--text", type=Path, default=TEXT)
    args = parser.parse_args()
    torch.set_num_threads(4)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    rows = (
        r for path in args.directories for r in _measure(path, inputs(path, args.text))
    )
    for i, row in enumerate(rows):
        if not i:
            writer.writerow(row)
        writer.writerow(row.values())
        sys.stdout.flush()


if __name__ == "__main__":
    main()
