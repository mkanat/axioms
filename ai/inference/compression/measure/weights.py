"""Storage controls on the same floating-point matrices in each checkpoint."""

from __future__ import annotations

import argparse
import csv
import subprocess
import sys
from importlib import import_module
from pathlib import Path
from tempfile import TemporaryFile
from typing import TYPE_CHECKING

import torch
from ai.inference.compression import codec
from ai.inference.compression.analyze import matrices
from ai.inference.compression.archive import Archive, read_header
from ai.inference.compression.structural import analyze_hf
from numpy import frombuffer
from numpy.random import default_rng

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.inference.compression.archive import TensorInfo
    from torch import Tensor


def _zipnn(source: Path) -> dict[str, int]:
    tensors: dict[str, Tensor] = import_module("safetensors.torch").load_file(
        str(source)
    )
    compressor = import_module("zipnn").ZipNN(input_format="torch", threads=1)
    size = count = output = 0
    for name, original in tensors.items():
        if original.ndim != 2 or not original.is_floating_point():
            continue
        # ZipNN can rearrange the input in place, even with the lossless options.
        packed = compressor.compress(original.clone())
        restored = compressor.decompress(packed)
        if not torch.equal(original.view(torch.uint8), restored.view(torch.uint8)):
            raise ValueError("ZipNN roundtrip failed")
        size += len(packed)
        count += original.numel()
        if name in {"embed_out.weight", "model.embed_tokens.weight", "wte.weight"}:
            output = len(packed)
    return {"values": count, "zipnn_bytes": size, "output_bytes": output}


def _zstd(source: Path) -> int:
    """Measure an ordinary whole-file archive and check decoded bytes."""
    with TemporaryFile() as tmp:
        subprocess.run(
            ["zstd", "-q", "-3", "--single-thread", "-c", "--", str(source)],
            stdout=tmp,
            check=True,
        )
        size = tmp.tell()
        tmp.seek(0)
        with (
            source.open("rb") as original,
            subprocess.Popen(
                ["zstd", "-d", "-q", "-c"], stdin=tmp, stdout=subprocess.PIPE
            ) as decoder,
        ):
            if decoder.stdout is None:
                raise RuntimeError("No Zstandard output")
            while chunk := decoder.stdout.read(codec.BLOCK):
                if original.read(len(chunk)) != chunk:
                    raise ValueError("Zstandard roundtrip failed")
            if decoder.wait() or original.read(1):
                raise ValueError("Incomplete Zstandard data")
    return size


def _precision(tensors: dict[str, Tensor]) -> dict[str, int]:
    """Check binary16 representability of every binary32 bit pattern."""
    total = exact = 0
    for tensor in tensors.values():
        if tensor.dtype == torch.float32:
            total += tensor.numel()
            values = tensor.flatten()
            stride = codec.BLOCK // 4
            for start in range(0, values.numel(), stride):
                chunk = values[start : start + stride]
                recovered = chunk.half().float().view(torch.int32)
                exact += int((recovered == chunk.view(torch.int32)).sum())
    return {"fp32_values": total, "fp32_exact_half": exact}


def shuffled(source: Path) -> Iterator[tuple[str, TensorInfo, bytearray]]:
    """Keep the exact histogram of scalar bit patterns in each matrix."""
    rng = default_rng(1729)
    with source.open("rb") as file:
        header, info = read_header(file)
        for name, t in info.items():
            if len(t.shape) != 2 or t.dtype not in {"F32", "F16", "BF16", "F64"}:
                continue
            file.seek(len(header) + t.start)
            data = bytearray(file.read(t.size))
            if len(data) != t.size:
                raise ValueError(f"Truncated tensor {name!r}")
            rng.shuffle(frombuffer(data, dtype=f"<u{t.width}"))
            yield name, t, data


def _shuffle(source: Path) -> int:
    size = 0
    for _, t, data in shuffled(source):
        for i in range(0, t.size, codec.BLOCK):
            _, compressed = codec.encode(
                bytes(data[i : i + codec.BLOCK]),
                t.width,
                fp32=t.dtype == "F32",
                columns=t.shape[1],
            )
            size += 9 + len(compressed)
    return size


def _measure(directory: Path, archive: str) -> dict[str, int | float]:
    source = directory / "model.safetensors"
    with (directory / archive).open("rb") as file, source.open("rb") as raw:
        data = Archive(file)
        data.verify(original=raw)
        counts = matrices(data)
    tensors: dict[str, Tensor] = import_module("safetensors.torch").load_file(
        str(source)
    )
    layers = analyze_hf(tensors)
    return {
        "checkpoint_bytes": source.stat().st_size,
        "archive_bytes": data.size,
        **counts,
        "shuffled_bytes": _shuffle(source),
        **_precision(tensors),
        "hidden": sum(int(layer["hidden"]) for layer in layers),
        "dead": sum(int(layer["dead"]) for layer in layers),
        "merged": sum(int(layer["merged"]) for layer in layers),
    }


def main() -> None:
    """Run separately in the ZipNN and Transformers environments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", nargs="+", type=Path)
    parser.add_argument("--archive", default="model.axwt")
    parser.add_argument("--zipnn", action="store_true")
    parser.add_argument("--zstd", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(2)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    for i, path in enumerate(args.directories):
        row = (
            _zipnn(path / "model.safetensors")
            if args.zipnn
            else _measure(path, args.archive)
        )
        if args.zstd:
            row["zstd_bytes"] = _zstd(path / "model.safetensors")
        if not i:
            writer.writerow(["model", *row])
        writer.writerow([path.name, *row.values()])
        sys.stdout.flush()


if __name__ == "__main__":
    main()
