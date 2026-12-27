"""Test column sign prediction on token embeddings and three shuffle controls."""

from __future__ import annotations

import argparse
import csv
import sys
from math import isfinite
from pathlib import Path
from typing import TYPE_CHECKING

from ai.inference.compression import codec
from ai.inference.compression.archive import read_header
from numpy import (
    asarray,
    count_nonzero,
    einsum,
    float64,
    frombuffer,
    maximum,
    mean,
    signbit,
)
from numpy.random import default_rng

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.inference.compression.archive import TensorInfo
    from numpy import ndarray

_EMBEDDINGS = (
    "embed_out.weight",
    "gpt_neox.embed_in.weight",
    "model.embed_tokens.weight",
    "wte.weight",
)


def _controls(bits: ndarray) -> Iterator[tuple[str, ndarray]]:
    """Permute whole scalars independently in each column, each row or globally."""
    yield "original", bits
    rng = default_rng(1729)
    yield "within_column", rng.permuted(bits, axis=0)
    yield "within_row", rng.permuted(bits, axis=1)
    yield "global", rng.permuted(bits, axis=None).reshape(bits.shape)


def _majority(negative: ndarray) -> ndarray:
    fraction = mean(negative, axis=0)
    return maximum(fraction, 1 - fraction)


def _stats(bits: ndarray, t: TensorInfo) -> dict[str, float]:
    """Predict unseen rows using a fixed prefix. The codec fits its own blocks."""
    if t.dtype == "BF16":
        weights = frombuffer(asarray(bits, dtype="<u4") << 16, dtype="<f4")
    else:
        weights = frombuffer(bits, dtype=f"<f{t.width}")
    weights = weights.reshape(t.shape)
    rows = len(weights)
    fit = min(1024, rows // 2)
    negative = signbit(weights)
    predicted = count_nonzero(negative[:fit], axis=0) > fit // 2
    majority = _majority(negative)
    means = mean(weights, axis=0, dtype=float64)
    total = float(einsum("ij,ij->", weights, weights, dtype=float64))
    if not isfinite(total) or total == 0:
        raise ValueError("Expected finite embeddings with nonzero energy")
    # This diagnostic subtracts the common row in binary64. The codec never does.
    centered = _majority(signbit(weights - means))
    return {
        "fit_rows": fit,
        "negative": round(float(mean(negative)), 8),
        "majority": round(float(mean(majority)), 8),
        "held_out": round(float(mean(negative[fit:] == predicted)), 8),
        "columns_95": round(float(mean(majority >= 0.95)), 8),
        "mean_energy": round(rows * float(means @ means) / total, 8),
        "centered_majority": round(float(mean(centered)), 8),
    }


def _storage(bits: ndarray, t: TensorInfo) -> dict[str, int]:
    """Count payloads and nine-byte block records. Check both decoders bitwise."""
    raw = memoryview(bits).cast("B")
    plain = enabled = selected = 0
    for i in range(0, len(raw), codec.BLOCK):
        data = bytes(raw[i : i + codec.BLOCK])
        for columns in (0, t.shape[1]):
            method, payload = codec.encode(
                data, t.width, fp32=t.dtype == "F32", columns=columns
            )
            if codec.decode(method, payload, len(data), t.width) != data:
                raise ValueError("Block reconstruction failed")
            if columns:
                enabled += 9 + len(payload)
                selected += int(bool(method & codec.SIGNS))
            else:
                plain += 9 + len(payload)
    return {
        "sign_blocks": selected,
        "plain_bytes": plain,
        "enabled_bytes": enabled,
        "saved_bytes": plain - enabled,
    }


def _measure(directory: Path) -> Iterator[dict[str, str | float]]:
    with (directory / "model.safetensors").open("rb") as file:
        header, info = read_header(file)
        names = [name for name in _EMBEDDINGS if name in info]
        if not names:
            raise ValueError(f"No recognized token embeddings in {directory}")
        for name in names:
            t = info[name]
            if (
                len(t.shape) != 2
                or min(t.shape) < 2
                or t.dtype not in {"BF16", "F16", "F32"}
            ):
                raise ValueError(f"Unsupported embedding {name}")
            file.seek(len(header) + t.start)
            bits = frombuffer(file.read(t.size), dtype=f"<u{t.width}").reshape(t.shape)
            for control, values in _controls(bits):
                yield {
                    "model": directory.name,
                    "tensor": name,
                    "control": control,
                    "rows": t.shape[0],
                    "columns": t.shape[1],
                    **_stats(values, t),
                    **_storage(values, t),
                }


def main() -> None:
    """Write one CSV row per embedding and control."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", nargs="+", type=Path)
    args = parser.parse_args()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    rows = (r for path in args.directories for r in _measure(path))
    for i, row in enumerate(rows):
        if not i:
            writer.writerow(row)
        writer.writerow(row.values())
        sys.stdout.flush()


if __name__ == "__main__":
    main()
