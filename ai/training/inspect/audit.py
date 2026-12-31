"""Compare agreement in separate columns to agreement at one actual position."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai.training.corpus.prepare import ROOT
from ai.training.mobility.run import Matrix, Results, cases, train

if TYPE_CHECKING:
    from pathlib import Path

type Origins = list[tuple[str, int]]


def support(matrix: Matrix, origins: Origins) -> tuple[int, int]:
    """Return two sets of alphabetic Masses using the same chosen origins."""
    if not origins:
        raise ValueError("Choose at least one origin")
    separate = -1
    for word, shift in origins:
        separate &= matrix.at(word, shift)
    if not separate:
        return 0, 0
    # Every joint match needs this particular occurrence, even for repeated words.
    origin, d = min(origins, key=lambda x: len(matrix.occurrences[x[0]]))
    together = 0
    for row, j in matrix.occurrences[origin]:
        i = j + d
        if (
            0 < i < len(row) - 1
            and row[i] in matrix.bits
            and all(
                0 <= i - shift < len(row) and row[i - shift] == word
                for word, shift in origins
            )
        ):
            together |= 1 << matrix.bits[row[i]]
    if together & separate != together:
        raise AssertionError("A joint witness must supply every column")
    return separate, together


def evaluate(folder: Path) -> None:
    """Use the existing test masks, varying only the visible positions."""
    matrix = Matrix(train(folder / "train.txt", 1, shuffle=False))
    for task, distances in (
        ("neighbors", (1, -1)),
        ("radius2", (1, -1, 2, -2)),
        ("prefix4", (1, 2, 3, 4)),
    ):
        columns = Results()
        position = Results()
        prefer = Results()
        for words, blank, target in cases(folder / "test.tsv"):
            if task == "prefix4" and blank < 4:
                continue
            chosen = [
                (words[blank - d], d) for d in distances if 0 <= blank - d < len(words)
            ]
            separate, together = support(matrix, chosen)
            answer = 1 << matrix.bits[target] if target in matrix.bits else 0
            for report, mask in (
                (columns, separate),
                (position, together),
                (prefer, together or separate),
            ):
                report.add([], mask, mask, answer)
        for label, result in (
            ("separate", columns),
            ("together", position),
            ("prefer", prefer),
        ):
            print(
                folder.name,
                task,
                label,
                result.total,
                len(result.sizes),
                result.retained,
                result.sizes.count(1),
                result.unique_hits,
                f"{sum(result.credits) / result.total:.3%}",
            )


if __name__ == "__main__":
    print("Corpus Task Rule N Nonempty Retained Unique UniqueRight Credit")
    for source in ("brown", "books"):
        evaluate(ROOT / source)
