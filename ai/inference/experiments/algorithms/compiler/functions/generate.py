"""Generate a consistent synthetic completion and adjacent decisions per word."""

from __future__ import annotations

import csv
import math
import sys
from collections import Counter
from graphlib import TopologicalSorter
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np
from ai.inference.experiments.algorithms import cases, chains
from ai.inference.experiments.algorithms.compiler.functions import model

if TYPE_CHECKING:
    from numpy.typing import NDArray

    type Matrix = NDArray[np.uint8]


def levels(rows: list[cases.Row]) -> dict[chains.Pair, int]:
    """Assign every observed pair the smallest positive level respecting the CSV."""
    classes = chains.Closure(rows)
    pairs: dict[chains.Pair, int] = {}
    order = TopologicalSorter[int]()
    for p, a, b, sign in rows:
        group: list[int] = []
        for alt in (a, b):
            pair = min(p, alt), max(p, alt)
            index = classes.class_id(pair)
            if index is None:
                raise ValueError(pair)
            pairs[pair] = index
            order.add(index)
            group.append(index)
        if sign < 0:
            order.add(group[1], group[0])
        if sign > 0:
            order.add(group[0], group[1])
    order.prepare()
    depth: dict[int, int] = {}
    level = 0
    while order.is_active():
        ready = order.get_ready()
        level += 1
        depth.update(dict.fromkeys(ready, level))
        order.done(*ready)
    return {pair: depth[i] for pair, i in pairs.items()}


def complete(n: int, known: dict[chains.Pair, int]) -> tuple[Matrix, int]:
    """Use the fewest level-one links between two words as a synthetic rank."""
    graph: list[list[int]] = [[] for _ in range(n)]
    for (a, b), value in known.items():
        if value == 1:
            graph[a].append(b)
            graph[b].append(a)
    matrix = np.empty((n, n), dtype=np.uint8)  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    for a in range(n):
        matrix[a] = model.distances(graph, a, 255)
    missing = matrix == 255
    matrix[missing] = 0
    cap = max(int(matrix.max()), *known.values()) + 1
    matrix[missing] = cap
    for (a, b), value in known.items():
        matrix[(a, b)] = matrix[(b, a)] = value
    return matrix, cap


def save_table(matrix: Matrix, cap: int, folder: Path) -> None:
    """Store upper triangle in increasing (subject, alternative) order."""
    n = len(matrix)
    width = (cap - 1).bit_length()
    ranks = np.concatenate([row[i + 1 :] for i, row in enumerate(matrix)])  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    print("Ranks", np.bincount(ranks).tolist(), "bits", width)
    bits = ((ranks[:, None] - 1) >> np.arange(width, dtype=np.uint8)) & 1  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
    packed = np.packbits(bits, bitorder="little")
    with (folder / "ranks.bin").open("wb") as stream:
        stream.write(model.HEADER.pack(b"SR01", n, cap, width))
        packed.tofile(stream)


def decide(matrix: Matrix, folder: Path) -> None:
    """Materialize the adjacent decisions sufficient to force all individual answers."""
    n = len(matrix)
    tied = equal_questions = 0
    with (folder / "orders.bin").open("wb") as stream:
        for row in matrix:
            alternatives = np.argsort(row, kind="stable")[1:]
            ordered = row[alternatives]
            same = ordered[1:] == ordered[:-1]
            tied += int(same.sum())
            equal_questions += sum(
                math.comb(int(count), 2) for count in np.bincount(row)
            )
            entries = alternatives.astype("<u2")  # pyrefly: ignore[partially-unknown-type]  # NumPy overloads.
            entries[1:] |= same.astype("<u2") << 15
            entries.tofile(stream)
    print("Adjacent decisions", n * (n - 2), "including ties", tied)
    print("All questions", n * math.comb(n - 1, 2), "including ties", equal_questions)


def generate(path: Path, folder: Path) -> None:
    """Read the pinned demo and output the labels and both binary files."""
    rows = cases.words(path)
    with path.open(encoding="utf-8", newline="") as stream:
        names = dict.fromkeys(
            word.removesuffix("[1]")
            for row in list(csv.reader(stream))[1:]
            for word in row[:3]
        )
    folder.mkdir(exist_ok=True, parents=True)
    (folder / "words.txt").write_text(
        "".join(f"{name}\n" for name in names), encoding="utf-8"
    )
    known = levels(rows)
    print("Names", len(names), "known", len(known), Counter(known.values()))
    matrix, cap = complete(len(names), known)
    save_table(matrix, cap, folder)
    decide(matrix, folder)


if __name__ == "__main__":
    generate(Path(sys.argv[1]), Path(sys.argv[2]))
