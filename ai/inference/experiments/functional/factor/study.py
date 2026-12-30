"""Measure exact spectral encodings of two frozen symmetric rank tables."""

from __future__ import annotations

import struct
import subprocess
import sys
import zlib
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np
from ai.inference.experiments.algorithms.compiler.functions import fit
from numpy import asarray, concatenate, frombuffer, mean

if TYPE_CHECKING:
    from numpy.typing import NDArray

    type Float = NDArray[np.float32]
    type Byte = NDArray[np.uint8]

HEADER = struct.Struct("<4sIHHI")


def train(a: Byte) -> tuple[Float, Float, Float]:
    """Compute a randomized eigendecomposition of centered symmetric scores."""
    n = len(a)
    bias = asarray(mean(a, axis=1, dtype=np.float64) - mean(a) / 2, dtype=np.float32)
    scores = bias[:, None] + bias[None, :] - a
    q = np.random.default_rng(555).standard_normal((n, 640), dtype=np.float32)
    for _ in range(4):
        q = np.linalg.qr(scores @ q)[0]
    vals, vecs = np.linalg.eigh(q.T @ (scores @ q))
    indices = np.argsort(abs(vals))[::-1][:512]
    return (
        bias,
        asarray(vals[indices], dtype=np.float32),
        asarray(q @ vecs[:, indices], dtype=np.float32),
    )


def encode(bias: Float, vals: Float, vecs: Float, rank: int, scale: int) -> bytes:
    """Store signed factors in one byte per coefficient."""
    w = vals[:rank]
    v = vecs[:, :rank] * np.sqrt(abs(w))
    encoded = asarray(np.rint(scale * v).clip(-127, 127), dtype=np.int8)
    signs = asarray(np.sign(w), dtype=np.int8)
    raw = (
        asarray(np.rint(bias * 256), dtype="<i2").tobytes()
        + signs.tobytes()
        + encoded.tobytes()
    )
    blob = zlib.compress(raw, 1)
    return HEADER.pack(b"SF01", len(bias), rank, scale, len(blob)) + blob


def triangle(a: Byte) -> Byte:
    """Flatten the strict upper triangle in the order used in the input."""
    return concatenate([row[i + 1 :] for i, row in enumerate(a)])


def predict(model: bytes) -> Byte:
    """Rebuild the contexts from serialized coefficients alone."""
    magic, n, rank, scale, size = HEADER.unpack_from(model)
    if magic != b"SF01" or size + HEADER.size != len(model):
        raise ValueError("Invalid header")
    raw = zlib.decompress(model[HEADER.size :])
    b = asarray(frombuffer(raw, dtype="<i2", count=n), dtype=np.float32) * (
        scale**2 // 256
    )
    signs = frombuffer(raw, dtype=np.int8, count=rank, offset=2 * n)
    v = asarray(
        frombuffer(raw, dtype=np.int8, offset=2 * n + rank).reshape(n, rank),
        dtype=np.float32,
    )
    # Even a sum of 512 products of 127 fits exactly in binary32.
    scores = (v * signs) @ v.T
    scores *= -1
    scores += b[:, None]
    scores += b[None, :]
    scores *= 16 / (scale**2)
    scores -= 8
    np.floor(scores, out=scores)
    return triangle(asarray(scores.clip(0, 255), dtype=np.uint8))


def measure(path: Path, exe: Path) -> None:
    """Verify both the nibble residual and the conditionally coded stream."""
    a, _ = fit.load(path.read_bytes())
    true = triangle(a) - 1
    params = train(a)
    for rank in [0, 16, 64, 128, 160, 192, 224, 256, 320, 384, 512]:
        for scale in [32] if rank == 0 else [16, 32, 64]:
            model = encode(*params, rank, scale)
            ctx = predict(model)
            score = ctx >> 4
            errors = (true - score) & 15
            packed = errors[::2].copy()
            packed[: len(errors) // 2] |= errors[1::2] << 4
            blob = zlib.compress(packed.tobytes(), 1)
            recovered = frombuffer(zlib.decompress(blob), dtype=np.uint8)
            if (
                not np.array_equal(recovered & 15, errors[::2])
                or not np.array_equal(recovered[: len(errors) // 2] >> 4, errors[1::2])
                or not np.array_equal((errors + score) & 15, true)
            ):
                raise ValueError("Residual mismatch")
            output = subprocess.run(
                [str(exe), str(len(true))],
                input=true.tobytes() + ctx.tobytes(),
                stdout=subprocess.PIPE,
                check=True,
            )
            ans = int(output.stdout)
            print(
                path.parent.name,
                rank,
                scale,
                np.count_nonzero(errors),
                len(model),
                len(blob) + len(model),
                ans,
                ans + len(model),
                sep=",",
                flush=True,
            )


if __name__ == "__main__":
    print("table,rank,scale,misses,model,deflate_total,ans,ans_total", flush=True)
    for filename in sys.argv[2:]:
        measure(Path(filename), Path(sys.argv[1]))
