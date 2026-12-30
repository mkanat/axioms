"""Generate ten randomly interleaved four-group controls."""

from __future__ import annotations

import random
import struct
import sys
from pathlib import Path


def generate(folder: Path, seed: int) -> None:
    """Hide four rules in four interleaved groups."""
    n = 768
    rng = random.Random(seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - deterministic experiment.
    group = [i % 4 for i in range(n)]
    rng.shuffle(group)
    labels = [rng.randrange(16) for _ in group]
    ranks = bytearray()
    for i in range(n):
        for j in range(i + 1, n):
            x, y = group[i], group[j]
            if x != y:
                rank = (2 * (x + y) + 1) % 16
            elif x == 0:
                rank = (labels[i] + labels[j]) % 16
            elif x == 1:
                rank = labels[i] ^ labels[j]
            elif x == 2:
                rank = (13 * i + 3 * j + 6) % 16
            else:
                rank = 15
            ranks.append(rank)
    header = struct.pack("<4sIBB", b"SR01", n, 16, 4)
    packed = bytes(a | (b << 4) for a, b in zip(ranks[::2], ranks[1::2], strict=True))
    (folder / f"control-{seed}.bin").write_bytes(header + packed)


if __name__ == "__main__":
    for trial in range(10):
        generate(Path(sys.argv[1]), trial)
