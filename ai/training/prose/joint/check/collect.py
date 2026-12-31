"""Choose audit cases and extract independent observations in one training pass."""

from __future__ import annotations

import argparse
import mmap
import subprocess
from bisect import bisect_right
from hashlib import sha256
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.prose.joint.check.replay import (
    BASE,
    HERE,
    PILOT,
    ROW_BYTES,
    SCRATCH,
)

if TYPE_CHECKING:
    from pathlib import Path

PRIMARY = Struct("<7I")
PROBE = Struct("<7I")
PRIORITY = Struct("<II96xI4xB15x")
SAMPLE = Struct("<II")
ID = Struct("<I")


def words(path: Path) -> memoryview[int]:
    """Read one binary table lazily."""
    with path.open("rb") as f:
        return memoryview(mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)).cast("I")


def draw(n: int, k: int, source: str) -> list[int]:
    """Choose one deterministic ordinal per equal-sized stratum before looking at text."""
    k = min(n, k)
    samples = []
    for i in range(k):
        first, stop = n * i // k, n * (i + 1) // k
        key = sha256(f"joint-check/{source}/{i}".encode()).digest()
        samples.append(first + int.from_bytes(key) % (stop - first))
    return samples


def probe(prefix: tuple[int, ...]) -> bytes:
    """Store up to seven final positions, left padded by zero."""
    return PROBE.pack(*((0,) * 7 + prefix)[-7:])


class Corpus:
    """Use pilot or full rows with no access to the posting index."""

    def __init__(self, name: str) -> None:
        """Match paragraph numbers to the original cut numbers."""
        self.split = "dev" if name == "pilot" else name
        self.work = SCRATCH / name
        self.root = PILOT if name == "pilot" else BASE.parent
        self.prose = self.root / "prose"
        self.ledger = BASE / "joint"
        self.stats = self.ledger / self.split
        if name == "pilot":
            self.ledger /= "pilot"
            self.stats = self.ledger
        self.work.mkdir(exist_ok=True, parents=True)
        self.text = words(self.prose / self.split / "text")
        self.first = [
            s - 2 - i for i, s in enumerate(words(self.prose / self.split / "starts"))
        ]
        self.one = words(self.prose / "literal" / f"{self.split}.one")
        if len(self.one) != 8 * self.first[-1] or PRIORITY.size != ROW_BYTES:
            raise ValueError("Inconsistent tables")

    def prefix(self, n: int) -> tuple[int, ...]:
        """Read only the visible portion, up to eight positions."""
        row = bisect_right(self.first, n) - 1
        at = n + row + 3
        lo = max(at - 8, self.first[row] + row + 2)
        return tuple(self.text[lo:at])

    def opening(self, n: int) -> tuple[tuple[int, ...], int]:
        """Locate the last eight visible positions and observer's actual next Mass."""
        row = bisect_right(self.first, n) - 1
        at = n + row + 3
        lo = max(at - 8, self.first[row] + row + 2)
        return tuple(self.text[lo:at]), self.text[at]

    def choose(self, raw: memoryview[int], changed: dict[int, int]) -> set[int]:
        """Take three samples, discarding duplicates between them."""
        asks = set(draw(self.first[-1], 8192, "cuts"))
        asks.update(raw[i * 32] for i in draw(len(raw) // 32, 4096, "origins"))
        changes = list(changed)
        asks.update(changes[i] for i in draw(len(changes), 4096, "changes"))
        return asks

    def prepare(self) -> None:
        """Mark all activations and the rows to replay completely."""
        changed = {
            n: y
            for n, y, *_ in PRIMARY.iter_unpack(
                (self.ledger / f"{self.split}.primary").read_bytes()
            )
        }
        raw = words(self.ledger / f"{self.split}.rows")
        sample = self.choose(raw, changed)
        present: dict[int, int] = {}
        active = []
        for i, (n, _, address, rank) in enumerate(PRIORITY.iter_unpack(raw)):
            if n in sample:
                present[n] = i + 1
            matches, run = divmod(rank, 8)
            if run and matches > self.one[8 * n]:
                active.append((n, address))
        with (
            (self.work / "sample").open("wb") as selected,
            (self.work / "anchors").open("wb") as origins,
            (self.work / "probes").open("wb") as sequences,
        ):
            for n in sorted(sample):
                prefix, _ = self.opening(n)
                row = present.get(n, 0)
                selected.write(SAMPLE.pack(n, row))
                if row:
                    d = raw[(row - 1) * 32 + 1]
                    origins.write(ID.pack(prefix[-d]))
                sequences.write(probe(prefix))
            with (
                (self.work / "sites").open("wb") as addresses,
                (self.work / "active").open("wb") as actions,
            ):
                for n, address in active:
                    actions.write(ID.pack(n))
                    addresses.write(ID.pack(address))
                    prefix, target = self.opening(n)
                    sequences.write(probe((*prefix, target)))
                    if n in changed:
                        sequences.write(probe((*prefix, changed[n])))
        print(
            f"{len(sample)} sampled, {len(present)} with origins, {len(active)} issued, {len(changed)} changed",
            flush=True,
        )


def collect(name: str) -> None:
    """Scan once and keep narrow excerpts only under the ignored local scratch path."""
    source = Corpus(name)
    source.prepare()
    binary = source.work / "observe"
    subprocess.run(
        [
            "g++",
            "-O3",
            "-std=c++20",
            "-Wall",
            "-Wextra",
            "-Werror",
            HERE / "collect.cpp",
            "-o",
            binary,
        ],
        check=True,
    )
    subprocess.run([binary, source.root, source.split, source.work], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=("pilot", "dev", "test"))
    collect(parser.parse_args().dataset)
