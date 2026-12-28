"""Compare native Closest Rank strategies using the strategy guide's input model."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from random import Random
from statistics import median

from adaptive_batch import infer
from batch_closest import infer as uncapped
from similarity import compare, random_ranks


def verify_batches(executable: Path) -> None:
    """Compare all question choices to the Python strategies on small examples."""
    for n in (2, 3, 4, 7, 12, 24):
        for levels in (1, 2, 5, None):
            for seed in (42, 43):
                example(executable, n, levels, seed)


def example(executable: Path, n: int, levels: int | None, seed: int) -> None:
    """Verify both policies for a single input."""
    rng = Random(seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible examples
    ranks = random_ranks(rng, n * (n - 1) // 2, levels)
    trace: list[tuple[int, int]] = []

    def ask(batch: list[tuple[int, int]]) -> list[int]:
        trace.extend(batch)
        return [compare(ranks[i], ranks[j]) for i, j in batch]

    for arg in ("--matching", "--uncapped"):
        trace.clear()
        q, r, _ = infer(n, ask) if arg == "--matching" else uncapped(n, len(ranks), ask)
        expected = "".join(f"{i} {j}\n" for i, j in trace) + f"count {q}\nrounds {r}\n"
        got = subprocess.run(
            [executable, str(n), arg, "--trace"],
            input=" ".join(map(str, ranks)),
            capture_output=True,
            text=True,
            check=True,
        )
        if got.stdout != expected:
            raise ValueError(
                f"Trace mismatch with {n} Entities, {levels} levels, {seed=}, {arg}"
            )


def main() -> None:
    """Verify the two new modes and measure the three strategies on each input."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    parser.add_argument("--size", type=int, default=100)
    parser.add_argument("--repeats", type=int, default=3)
    args = parser.parse_args()
    exe: Path = args.executable.resolve()
    n: int = args.size
    if n < 2 or args.repeats < 1:
        parser.error("Require at least two Entities and a positive repeat count")
    verify_batches(exe)
    print("model,seed,policy,questions,rounds,median_ms")
    flags = ["", "--matching", "--uncapped"]
    for levels in (None, 5):
        for seed in (42, 43, 44):
            rng = Random(seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproduce guide
            ranks = random_ranks(rng, n * (n - 1) // 2, levels)
            data = " ".join(map(str, ranks))
            results: dict[str, list[float]] = {arg: [] for arg in flags}
            counts: dict[str, tuple[int, int]] = {}
            for run in range(args.repeats):
                for arg in flags:
                    out = subprocess.run(
                        [exe, str(n), *([arg] if arg else [])],
                        input=data,
                        capture_output=True,
                        text=True,
                        check=True,
                    )
                    fields = out.stdout.split()
                    q = int(fields[1])
                    r = int(fields[3]) if arg else q
                    if counts.setdefault(arg, (q, r)) != (q, r):
                        raise ValueError(f"Counts changed on {run=}")
                    results[arg].append(1000 * float(out.stderr.split()[1]))
                flags = flags[1:] + flags[:1]
            for arg, times in results.items():
                print(
                    levels or "strict",
                    seed,
                    arg or "sequential",
                    *counts[arg],
                    round(median(times), 3),
                    sep=",",
                    flush=True,
                )


if __name__ == "__main__":
    main()
