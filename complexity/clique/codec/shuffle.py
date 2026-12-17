"""Test the 100-vertex protocol in 201 independent processes with shuffled edges."""

from __future__ import annotations

import subprocess
import sys
from itertools import chain
from random import Random
from time import perf_counter
from typing import TYPE_CHECKING

from .digits import require

if TYPE_CHECKING:
    from collections.abc import Iterator

N = 100
TRIALS = 100


def _run(text: str) -> str:
    result = subprocess.run(
        [sys.executable, "-m", "complexity.clique.codec.hundred"],
        input=text,
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def _words(rng: Random, k: int) -> Iterator[str]:
    for word in ("0", "1", "01", "10", "0011", "01101001"):
        yield (word * k)[:k]
    for bit in (0, 1, 938, 939, 940, k - 2, k - 1):
        w = "0" * bit + "1" + "0" * (k - bit - 1)
        yield w
        yield w.translate(str.maketrans("01", "10"))
    while True:
        yield f"{rng.getrandbits(k):0{k}b}"


def _shuffle(rng: Random, text: str) -> str:
    names = rng.sample(range(1, N + 1), N)
    first, *data = text.splitlines()
    require(len(data) == int(first), "Incorrect edge count")
    pairs = []
    for line in data:
        a, b = map(int, line.split())
        require(1 <= a < b <= N, "Expected increasing valid endpoints")
        if rng.getrandbits(1):
            a, b = b, a
        pairs.append(f"{names[a - 1]} {names[b - 1]}")
    rng.shuffle(pairs)
    return "\n".join(chain(("B", first), pairs)) + "\n"


def main() -> None:
    """Verify the reported length and run a reproducible 100-message trial."""
    k = int(_run("N\n"))
    width = 4425
    require(k == width, "Incorrect message length")
    rng = Random(679)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - test cases
    worst = 0.0
    words = _words(rng, k)
    for _ in range(TRIALS):
        word = next(words)
        start = perf_counter()
        graph = _run(f"A\n{word}\n")
        encode_time = perf_counter() - start
        shuffled = _shuffle(rng, graph)
        start = perf_counter()
        answer = _run(shuffled)
        worst = max(worst, encode_time, perf_counter() - start)
        require(answer == word, "Message changed during transmission")
    print(
        f"Passed {TRIALS} shuffled messages of {k} bits, max process time {worst:.3f}s"
    )


if __name__ == "__main__":
    main()
