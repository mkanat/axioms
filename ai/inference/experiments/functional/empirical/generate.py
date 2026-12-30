"""Make independent SR01 rank lists from two UCI archives, without labels."""

from __future__ import annotations

import hashlib
import struct
import sys
from pathlib import Path
from typing import TYPE_CHECKING
from zipfile import ZipFile

import numpy as np

if TYPE_CHECKING:
    from numpy.typing import NDArray


def votes(archive: ZipFile) -> NDArray[np.uint8]:
    """Compare votes with half a disagreement for an unknown position."""
    rows = archive.read("house-votes-84.data").splitlines()
    values = {b"y": 1, b"n": -1, b"?": 0}
    ballots = np.array(  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
        [[values[x] for x in row.split(b",")[1:]] for row in rows], dtype=np.int16
    )
    if ballots.shape != (435, 16):
        raise ValueError(ballots.shape)
    # 1 - x*y counts double disagreements and single missing comparisons.
    twice = 16 - ballots @ ballots.T
    return np.minimum(15, twice[np.triu_indices(len(rows), 1)] // 2).astype(np.uint8)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.


def digits(archive: ZipFile) -> NDArray[np.uint8]:
    """Compare ink by weighted intersection over union."""
    blocks = []
    for source in ("optdigits.tra", "optdigits.tes"):
        with archive.open(source) as stream:
            blocks.append(np.loadtxt(stream, delimiter=",", dtype=np.int16)[:, :-1])  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    images = np.concatenate(blocks)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    n = len(images)
    if images.shape != (5620, 64):
        raise ValueError(images.shape)
    packed = np.empty(n * (n - 1) // 2, dtype=np.uint8)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    offset = 0
    for i, image in enumerate(images):
        others = images[i + 1 :]
        union = np.maximum(image, others).sum(axis=1)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
        overlap = np.minimum(image, others).sum(axis=1)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
        packed[offset : offset + len(others)] = np.minimum(
            15, 16 * (union - overlap) // union
        )
        offset += len(others)
    return packed


def build(folder: Path, output: Path) -> None:
    """Verify the pinned archives and write their four-bit lists."""
    output.mkdir(parents=True, exist_ok=True)
    for name, n, convert, checksum in [
        (
            "votes",
            435,
            votes,
            "ffec9d9328f28f151d95d2f8d36fd94ed8d2b0cdd0c9bd284bd8e65031a5e6a6",
        ),
        (
            "digits",
            5620,
            digits,
            "0d7b054fea010270e9b3f06411c654c5e59547732ad626381980baffe0a23fb0",
        ),
    ]:
        path = folder / f"{name}.zip"
        if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
            raise ValueError(f"unexpected version of {path}")
        with ZipFile(path) as archive:
            entries = convert(archive)
        print(name, len(entries), np.bincount(entries, minlength=16).tolist())
        words = entries[::2].copy()
        words[: len(entries) // 2] |= entries[1::2] << 4
        payload = struct.pack("<4sIBB", b"SR01", n, 16, 4) + words.tobytes()
        print(len(payload), hashlib.sha256(payload).hexdigest())
        (output / f"{name}.bin").write_bytes(payload)


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))
