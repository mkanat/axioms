"""Read the native pair files directly in CPython and check each result."""

from __future__ import annotations

import csv
import mmap
import struct
import sys
from bisect import bisect_left
from itertools import starmap
from pathlib import Path
from random import Random
from time import perf_counter_ns
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable

N = 1_003_516
SLOTS = 1 << 23
PHI = 11_400_714_819_323_198_485
MASK = (1 << 64) - 1
GROUP = (1 << 24) - 1
COUNT = 4096
METHODS = ("packed", "wide", "flat", "csr", "degree", "buckets")


def make_lookup(
    method: str, words: memoryview[int], ints: memoryview[int]
) -> Callable[[int, int], int]:
    """Make one specialized reader for the given array layout."""

    def packed(a: int, b: int) -> int:
        if a > b:
            a, b = b, a
        k = (a << 20) | b
        i = ((k * PHI) & MASK) >> 41
        while v := words[i]:
            if v >> 24 == k:
                return v & GROUP
            i = (i + 1) & (SLOTS - 1)
        return 0

    def wide(a: int, b: int) -> int:
        if a > b:
            a, b = b, a
        i = ((((a << 32) | b) * PHI) & MASK) >> 41
        while v := ints[3 * i + 2]:
            if ints[3 * i] == a and ints[3 * i + 1] == b:
                return v
            i = (i + 1) & (SLOTS - 1)
        return 0

    def flat(a: int, b: int) -> int:
        if a > b:
            a, b = b, a
        k = (a << 20) | b
        i = bisect_left(words, k << 24)
        if i < len(words) and words[i] >> 24 == k:
            return words[i] & GROUP
        return 0

    def csr(a: int, b: int) -> int:
        if a > b:
            a, b = b, a
        end = ints[a + 1]
        i = bisect_left(words, b << 32, ints[a], end)
        if i < end and words[i] >> 32 == b:
            return words[i] & 0xFFFFFFFF
        return 0

    def buckets(a: int, b: int) -> int:
        if a > b:
            a, b = b, a
        k = (((a << 26) | b) * PHI) & ((1 << 52) - 1)
        a, b = k >> 32, k & 0xFFFFFFFF
        end = ints[a + 1]
        i = bisect_left(words, b << 32, ints[a], end)
        if i < end and words[i] >> 32 == b:
            return words[i] & 0xFFFFFFFF
        return 0

    return {
        "buckets": buckets,
        "packed": packed,
        "wide": wide,
        "flat": flat,
        "csr": csr,
        "degree": csr,
    }[method]


def trial(
    folder: Path, method: str, pairs: list[tuple[int, int]], block: int
) -> tuple[int, list[int], tuple[int, ...]]:
    """Time the first lookup in a new mapping and two batches in a warmed one."""
    path = folder / method
    a, b = pairs[0]
    offset = 4 * (N + 2) if method in {"csr", "degree"} else 0
    if method == "buckets":
        offset = 4 * ((1 << 20) + 2)
    start = perf_counter_ns()
    with (
        path.open("rb", buffering=0) as stream,
        mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as data,
        memoryview(data)[offset:].cast("Q") as words,
        memoryview(data).cast("I") as ints,
    ):
        lookup = make_lookup(method, words, ints)
        hit = lookup(a, b)
        first = perf_counter_ns() - start
        # Touch one byte per page before timing repeated random accesses.
        if not sum(data[::4096]):
            raise ValueError(method)
        elapsed = [0, 0]
        answers: list[list[int]] = [[], []]
        for kind in (block % 2, 1 - block % 2):
            batch = pairs[kind * COUNT : (kind + 1) * COUNT]
            start = perf_counter_ns()
            answers[kind] = list(starmap(lookup, batch))
            elapsed[kind] = perf_counter_ns() - start
        return hit, answers[0] + answers[1], (first, *elapsed)


def main(folder: Path) -> None:
    """Process the question file from pairs.cpp and print timings as CSV."""
    rng = Random(738342)  # ruff: ignore[suspicious-non-cryptographic-random-usage]  # Schedule only.
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("block", "method", "first_ns", "hits_ns", "misses_ns"))
    with (folder / "questions").open("rb") as inputs:
        for block in range(-1, 40):
            records = list(struct.iter_unpack("<IIIII", inputs.read(2 * COUNT * 20)))
            if len(records) != 2 * COUNT:
                raise ValueError("Truncated data")
            raw = [(a, b) for a, b, _, _, _ in records]
            permuted = [(x, y) for _, _, _, x, y in records]
            expected = [v for _, _, v, _, _ in records]
            for method in rng.sample(METHODS, len(METHODS)):
                hit, answers, times = trial(
                    folder, method, permuted if method == "degree" else raw, block
                )
                if hit != expected[0] or answers != expected:
                    raise ValueError((block, method))
                if block >= 0:
                    writer.writerow((block, method, *times))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
