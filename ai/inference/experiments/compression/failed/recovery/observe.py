"""Measure Pythia's geometric comparisons or check independently restored rows."""

from __future__ import annotations

import argparse
import csv
from importlib import import_module
from pathlib import Path
from random import Random
from typing import TYPE_CHECKING

import numpy as np
from ai.inference.experiments.behavior.failed.judgments.words import WORDS
from ai.inference.experiments.behavior.failed.witness.verify import verify_files
from ai.inference.experiments.compression.failed.recovery.proof import (
    LEVELS,
    comparisons,
    slack,
)
from ai.inference.experiments.compression.failed.recovery.restore import (
    ANCHORS,
    COLUMNS,
    REFERENCES,
    TOKENS,
    WIDTH,
    units,
)
from numpy import asarray, int64, load, save
from numpy import sum as array_sum

if TYPE_CHECKING:
    from ai.inference.experiments.compression.failed.recovery.proof import Ints
    from ai.inference.experiments.compression.failed.recovery.restore import Table

COUNT = 2560


def checkpoint(path: Path) -> Table:
    """Load the pinned Pythia table and verify the public token catalog."""
    verify_files(path)
    tok = import_module("tokenizers").Tokenizer.from_file(str(path / "tokenizer.json"))
    if set(tok.get_vocab().values()) != set(range(TOKENS)):
        raise ValueError("Unexpected tokenizer IDs")
    for word, token in zip(WORDS, ANCHORS, strict=True):
        if tok.encode(" " + word).ids != [token]:
            raise ValueError("Mismatched target word")
    with import_module("safetensors").safe_open(
        path / "model.safetensors", framework="numpy"
    ) as model:
        values: Table = model.get_tensor("gpt_neox.embed_in.weight")
    if values.shape != (50304, WIDTH) or not (np.abs(values) < 1).all():
        raise ValueError("Unexpected Pythia table")
    return values


def _ordered_pairs(references: Ints, target: Ints) -> tuple[Ints, Ints, Ints]:
    # Each coordinate has magnitude below 2**24, so every distance is
    # less than 512 * 2**50 = 2**59 in the shared squared units.
    delta = references - target
    distance = array_sum(delta * delta, axis=1)
    order = np.argsort(distance, kind="stable")
    gaps = np.diff(distance[order])
    if (gaps == 0).any():
        raise ValueError("This experiment assumes a strict ordering")
    return order[:-1], order[1:], gaps


def _single(references: Ints, target: Ints, near: Ints, far: Ints) -> int:
    """Count unique values conditional on all other coefficients in this row."""
    matrix, rhs = comparisons(references[near], references[far])
    remaining = slack(matrix, rhs, target)
    levels = asarray(LEVELS, dtype=int64)
    i = np.searchsorted(levels, target)
    # The selected targets have |x|<1, nonzero, and an adjacent value in
    # either direction. Both step products are safely within int64.
    if (target == 0).any():
        raise ValueError("Signed zero is unidentified")
    up = matrix * (levels[i + 1] - target) > remaining[:, None]
    down = matrix * (levels[i - 1] - target) > remaining[:, None]
    return int(array_sum(up.any(axis=0) & down.any(axis=0)))


def _controls(
    references: Ints, target: Ints, near: Ints, far: Ints, rng: Random
) -> tuple[int, int]:
    """Compare random neighbors to arbitrary questions with the same answer budget."""
    random = rng.sample(range(len(near)), COUNT)
    adjacent = _single(references, target, near[random], far[random])
    # A random matching of reference IDs chosen independently of target values.
    # Use distances only to answer the resulting questions in the correct order.
    i, j = asarray(rng.sample(range(len(references)), 2 * COUNT)).reshape(2, COUNT)
    first = array_sum((references[i] - target) ** 2, axis=1)
    second = array_sum((references[j] - target) ** 2, axis=1)
    left = np.where(first < second, i, j)
    right = np.where(first < second, j, i)
    return adjacent, _single(references, target, left, right)


def transitive_count(indices: Ints) -> int:
    """Count comparisons implied by the retained links of one sorted chain."""
    total = run = 0
    previous = -2
    for i in sorted(map(int, indices)):
        run = run + 1 if i == previous + 1 else 1
        total += run
        previous = i
    return total


def _select(
    references: Ints, target: Ints, token: int, rng: Random
) -> tuple[Ints, Ints]:
    near, far, gaps = _ordered_pairs(references, target)
    tight = np.argsort(gaps, kind="stable")[:COUNT]
    chosen = _single(references, target, near[tight], far[tight])
    adjacent, arbitrary = _controls(references, target, near, far, rng)
    print(
        token,
        "settled by transitivity",
        transitive_count(tight),
        "individually forced, tight, random adjacent, random pairs",
        chosen,
        adjacent,
        arbitrary,
        flush=True,
    )
    return near[tight], far[tight]


def observe(table: Table, directory: Path, *, all_neighbors: bool = False) -> None:
    """Write only known reference rows and a sorted set of strict judgments."""
    known = table[list(REFERENCES)]
    references = units(known)
    directory.mkdir(parents=True, exist_ok=True)
    save(directory / "references.npy", known, allow_pickle=False)
    rng = Random(0)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - repeatable control sample
    with (directory / "questions.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(COLUMNS)
        for token in sorted(ANCHORS):
            target = units(table[token])
            if all_neighbors:
                near, far, _ = _ordered_pairs(references, target)
            else:
                near, far = _select(references, target, token, rng)
            writer.writerows(
                sorted(
                    (token, REFERENCES[int(i)], REFERENCES[int(j)])
                    for i, j in zip(near, far, strict=True)
                )
            )


def verify(table: Table, directory: Path) -> None:
    """Assemble the entire input table and check it against the untouched checkpoint."""
    known: Table = load(directory / "references.npy", allow_pickle=False)
    recovered: Table = load(directory / "restored.npy", allow_pickle=False)
    if recovered.shape != (len(ANCHORS), WIDTH) or recovered.dtype != table.dtype:
        raise ValueError("Unexpected recovered row format")
    assembled = table.copy()
    assembled[list(REFERENCES)] = known
    assembled[list(ANCHORS)] = recovered
    if assembled.tobytes() != table.tobytes():
        raise ValueError("Restoration changed at least one bit")
    print(
        "All",
        recovered.size,
        "missing weights recovered.",
        "Entire input table identical over",
        table.nbytes,
        "bytes.",
    )


def main() -> None:
    """Use the original checkpoint only for measurement and the final check."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--all-neighbors", action="store_true")
    args = parser.parse_args()
    table = checkpoint(args.checkpoint)
    if args.verify:
        verify(table, args.directory)
    else:
        observe(table, args.directory, all_neighbors=args.all_neighbors)


if __name__ == "__main__":
    main()
