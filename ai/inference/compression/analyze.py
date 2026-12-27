"""Profile numerical storage separately from mathematical network rewrites."""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.inference.compression.archive import Archive, pack, read_header

if TYPE_CHECKING:
    from torch import Tensor


def _activation(source: Path) -> str | None:
    """Reject a sibling config that contradicts the name-based adapters."""
    path = source.with_name("config.json")
    if not path.is_file():
        return None
    config: dict[str, object] = json.loads(path.read_text(encoding="utf-8"))
    layouts = {
        "gpt2": ("activation_function", "gelu_new", "gelu_tanh"),
        "gpt_neox": ("hidden_act", "gelu", "gelu"),
        "llama": ("hidden_act", "silu", "silu"),
    }
    layout = (
        layouts.get(str(config.get("model_type"))) if isinstance(config, dict) else None
    )
    if layout is None:
        raise ValueError("No structural adapter for the supplied config.json")
    key, default, activation = layout
    if config.get(key, default) != default:
        raise ValueError(f"Unsupported {key} in config.json, expected {default}")
    return activation


def _mlps(source: Path) -> list[dict[str, int | str]]:
    """Read just the floating-point MLP tensors referenced by the adapters."""
    # Keep standard compression usable with only NumPy installed.
    import torch  # ruff: ignore[import-outside-top-level]
    from ai.inference.compression.structural import analyze_hf  # ruff: ignore[import-outside-top-level]

    if sys.byteorder != "little":
        raise ValueError("Structural checks require a little-endian CPU")
    dtypes = {
        "F32": torch.float32,
        "BF16": torch.bfloat16,
        "F16": torch.float16,
        "F64": torch.float64,
    }
    tensors: dict[str, Tensor] = {}
    with source.open("rb") as file:
        header, info = read_header(file)
        for name, t in info.items():
            if "mlp." not in name:
                continue
            if t.dtype not in dtypes or not t.size:
                raise ValueError(f"Expected dense floating-point weights for {name!r}")
            file.seek(len(header) + t.start)
            raw = bytearray(file.read(t.size))
            tensors[name] = torch.frombuffer(raw, dtype=dtypes[t.dtype]).view(t.shape)
    return analyze_hf(tensors)


def matrices(archive: Archive) -> dict[str, int | float]:
    """Exclude biases, normalization vectors, regenerated masks and file framing."""
    tensors = [
        (name, t)
        for name, t in archive.info.items()
        if len(t.shape) == 2 and t.dtype in {"F32", "F16", "BF16", "F64"}
    ]
    count = sum(t.size // t.width for _, t in tensors)
    raw = sum(t.size for _, t in tensors)
    packed = sum(archive.packed_sizes[name] for name, _ in tensors)
    return {
        "values": count,
        "original_bytes": raw,
        "packed_bytes": packed,
        "bits_per_value": round(8 * packed / count, 5) if count else 0,
    }


def analyze(
    source: Path, *, structural: bool = False, detail: bool = False
) -> dict[str, object]:
    """Try the lossless encoder and verify it without keeping a second file."""
    with TemporaryDirectory() as work:
        trial = Path(work) / "trial.axwt"
        result = pack(source, trial)
        with trial.open("rb") as file:
            archive = Archive(file)
            result["matrices"] = matrices(archive)
            if detail:
                by_name = {name: archive.sign_stats(name) for name in archive.info}
                totals: Counter[str] = Counter()
                for stats in by_name.values():
                    totals.update(stats)
                result["sign_prediction"] = dict(totals)
                result["per_tensor"] = {
                    name: {
                        "dtype": t.dtype,
                        "shape": t.shape,
                        "original": t.size,
                        "packed": archive.packed_sizes[name],
                        "sign_prediction": by_name[name],
                    }
                    for name, t in archive.info.items()
                }
    if structural:
        expected = _activation(source)
        layers = _mlps(source)
        counts: Counter[str] = Counter()
        for row in layers:
            if expected is not None and row["activation"] != expected:
                raise ValueError("MLP tensor names disagree with config.json")
            counts.update({k: v for k, v in row.items() if isinstance(v, int)})
        result["real_arithmetic_only"] = {
            "recognized_mlps": len(layers),
            "activation_source": "config.json and tensor names"
            if expected
            else "tensor names only",
            "assumed_activations": sorted({str(row["activation"]) for row in layers}),
            "assumptions": "Complete standard dense MLPs with zero bias where absent",
            **counts,
        }
        if detail:
            result["layers"] = layers
    return result
