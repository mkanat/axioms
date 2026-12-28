"""Restore Pythia token rows using only reference rows and token judgments."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np
from ai.inference.experiments.compression.failed.recovery.proof import (
    comparisons,
    slack,
)
from ai.inference.experiments.compression.failed.recovery.solve import (
    InconclusiveError,
    estimated_order,
    recover,
)
from numpy import asarray, float16, float64, int64, load, save, stack

if TYPE_CHECKING:
    from ai.inference.experiments.compression.failed.recovery.proof import Ints
    from numpy.typing import NDArray

type Table = NDArray[float16]

# Pythia-70M tokenizer IDs in the order of judgments/words.py.
ANCHORS = (
    5798,
    4370,
    1966,
    19126,
    13735,
    36767,
    1113,
    1685,
    6194,
    6951,
    8597,
    3722,
    5101,
    12334,
    4177,
)
TOKENS = 50277
REFERENCES = tuple(i for i in range(TOKENS) if i not in ANCHORS)
WIDTH = 512
SCALE = 1 << 24
COLUMNS = ("anchor", "nearer", "farther")


def units(rows: Table) -> Ints:
    """Convert the dyadic reference coordinates to exact integer units."""
    if rows.dtype != float16 or not np.isfinite(rows).all():
        raise ValueError("Expected finite binary16 values")
    return asarray(asarray(rows, dtype=float64) * SCALE, dtype=int64)


def _questions(path: Path) -> dict[int, list[tuple[int, int]]]:
    position = {token: i for i, token in enumerate(REFERENCES)}
    grouped: dict[int, list[tuple[int, int]]] = {token: [] for token in ANCHORS}
    with path.open(encoding="utf-8", newline="") as file:
        reader = csv.reader(file, strict=True)
        if tuple(next(reader)) != COLUMNS:
            raise ValueError("Expected anchor, nearer and farther IDs")
        for line in reader:
            anchor, near, far = map(int, line)
            if (
                anchor not in grouped
                or near == far
                or near not in position
                or far not in position
            ):
                raise ValueError("Expected an anchor comparing two distinct known rows")
            grouped[anchor].append((position[near], position[far]))
    # Normalize even if someone reorders the file. No distance gaps are given.
    return {k: sorted(set(v)) for k, v in grouped.items()}


def select(matrix: Ints, rhs: Ints) -> list[int]:
    """Retain a sufficient subset using only observed order and known vectors."""
    order = estimated_order(matrix, rhs)
    for budget in (2560, 2816):
        chosen = sorted(map(int, order[:budget]))
        try:
            answer, _ = recover(matrix[chosen], rhs[chosen])
        except InconclusiveError as error:
            print(budget, "questions:", error, flush=True)
            continue
        if int(slack(matrix, rhs, answer).min()) < 0:
            raise ValueError("The subset predicts a different ranking")
        return chosen
    raise InconclusiveError("Neither tested subset sufficed")


def _reduce(directory: Path, destination: Path) -> None:
    references: Table = load(directory / "references.npy", allow_pickle=False)
    supplied = _questions(directory / "questions.csv")
    selected: list[tuple[int, int, int]] = []
    for token in ANCHORS:
        pairs = supplied[token]
        if len(pairs) != len(REFERENCES) - 1:
            raise ValueError("Supply the complete list of consecutive comparisons")
        near = [i for i, _ in pairs]
        far = [j for _, j in pairs]
        chosen = select(
            *comparisons(units(references[list(near)]), units(references[list(far)]))
        )
        selected.extend(
            (token, REFERENCES[near[i]], REFERENCES[far[i]]) for i in chosen
        )
        print(token, len(chosen), "retained questions", flush=True)
    destination.mkdir(parents=True, exist_ok=False)
    save(destination / "references.npy", references, allow_pickle=False)
    with (destination / "questions.csv").open(
        "w", encoding="utf-8", newline=""
    ) as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(COLUMNS)
        writer.writerows(sorted(selected))


def restore(directory: Path) -> Table:
    """Use no model, original checkpoint digest, prompts or hidden row data."""
    refs: Table = load(directory / "references.npy", allow_pickle=False)
    if refs.shape != (len(REFERENCES), WIDTH):
        raise ValueError("Unexpected reference table shape")
    supplied = _questions(directory / "questions.csv")
    identified = []
    for token in ANCHORS:
        pairs = supplied[token]
        near, far = zip(*pairs, strict=True)
        matrix, rhs = comparisons(units(refs[list(near)]), units(refs[list(far)]))
        answer, rounds = recover(matrix, rhs)
        restored = asarray(answer / SCALE, dtype=float16)
        if not np.array_equal(units(restored), answer):
            raise AssertionError("Rounded during reconstruction")
        identified.append(restored)
        print(
            token,
            len(pairs),
            "judgments, coefficients proved per round",
            rounds,
            flush=True,
        )
    return stack(identified)


def main() -> None:
    """Reconstruct only the missing rows in catalog order."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument(
        "--reduce-to",
        type=Path,
        help="Select comparisons from a complete ranking into a new directory",
    )
    args = parser.parse_args()
    if args.reduce_to is not None:
        _reduce(args.directory, args.reduce_to)
        return
    recovered = restore(args.directory)
    save(args.directory / "restored.npy", recovered, allow_pickle=False)


if __name__ == "__main__":
    main()
