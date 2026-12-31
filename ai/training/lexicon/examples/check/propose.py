"""Reuse the original book tables for a disjoint set of link-based questions."""

from __future__ import annotations

import hashlib
from itertools import batched
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.lexicon.examples import compare, panels, predict
from ai.training.lexicon.examples.draw import OUT
from ai.training.lexicon.examples.positions import cases, table
from ai.training.readings.corpus import OUT as READINGS

if TYPE_CHECKING:
    from collections.abc import Iterator
    from fractions import Fraction

    from ai.training.lexicon.examples.positions import Case, Matrix

WORK = OUT / "check"
ORDERS = ((0, 1, 2, 3), (0, 2, 1, 3), (0, 3, 1, 2))
type Window = tuple[str, ...]
type Group = tuple[Window, ...]


def groups() -> Iterator[tuple[int, Group]]:
    """Keep one presentation of each spelling. Never consult the source keys here."""
    prior = {row.center for row in panels.windows(OUT / "contexts.tsv")}
    seen: set[str] = set()
    with (READINGS / "test.0.text").open(encoding="utf-8") as f:
        for n, rows in enumerate(batched(f, 4), 1):
            original = tuple(tuple(row.split()) for row in rows)
            if (
                len(original) != 4
                or any(len(row) != 13 for row in original)
                or len({row[6] for row in original}) != 1
            ):
                raise ValueError("Bad linked windows")
            folded = tuple(tuple(word.casefold() for word in row) for row in original)
            x = folded[0][6]
            if x in seen:
                raise ValueError("Repeated central spelling")
            seen.add(x)
            if (
                x not in prior
                and len(set(folded)) == 4
                and all(
                    row.count(x) == 1 and sum(w.isalpha() for w in row) >= 4
                    for row in folded
                )
            ):
                yield n, original


def order(x: str) -> list[int]:
    """Pick a layout order without using the destination IDs or any scores."""
    return sorted(
        range(3),
        key=lambda j: hashlib.sha256(f"layout/{x.casefold()}/{j}".encode()).digest(),
    )


def prepare() -> None:
    """Predict all layouts. The scoring program can then consider valid ones."""
    WORK.mkdir(parents=True, exist_ok=True)
    count = 0
    with (
        (WORK / "contexts.tsv").open("w", encoding="utf-8") as text,
        (WORK / "layouts.tsv").open("w", encoding="ascii") as saved,
    ):
        for n, group in groups():
            for k in order(group[0][6]):
                count += 1
                print(count, n, k, sep="\t", file=saved)
                for j, index in enumerate(ORDERS[k]):
                    print(
                        4 * count - 3 + j,
                        6,
                        " ".join(group[index]),
                        sep="\t",
                        file=text,
                    )
    visible, _ = panels.split(WORK)
    panels.store(WORK / "alphabetic.tsv", sorted(visible))
    print("groups", count // 3, "layouts", count)


def mismatch(matrix: Matrix, case: Case) -> dict[str, int]:
    """Reflect one use per compared pair. Count eligible positions before deduplication."""
    given, private = compare.cues(matrix, case)
    allowed = matrix.allowed(case)
    sets = tuple(
        (
            compare.union(matrix, r, allowed),
            compare.union(matrix, tuple((-i, u) for i, u in r), allowed),
        )
        for r in private
    )

    def score(a: tuple[int, int], b: tuple[int, int]) -> Fraction:
        return (compare.similarity(a[0], b[1]) + compare.similarity(a[1], b[0])) / 2

    eligible = sum(
        u in matrix.alphabetic and u != case.x and 0 < matrix.count(u) <= panels.LIMIT
        for row in case.uses
        for _, u in row
    )
    return {
        "opposite": compare.sign(compare.difference(sets, score)),
        "eligible": eligible,
        "retained": sum(map(len, given)),
    }


def extra(work: Path, name: str) -> None:
    """Record coverage of continuation offers without reading which one is right."""
    with (
        table(work, "matrix") as matrix,
        (WORK / f"{name}.tsv").open("w", encoding="ascii") as output,
    ):
        common = {
            c.n
            for c in cases(work, prefix=True)
            if all(y in matrix.origin and y in matrix.row for y in c.offers)
        }
        for case in cases(work, prefix=False):
            row = mismatch(matrix, case)
            row["common"] = int(case.n in common)
            predict.write(output, case.n, row)


def propose() -> None:
    """Use the original fixed books. The new token inventory is for literal tests only."""
    prepare()
    with TemporaryDirectory(dir=WORK) as d:
        stage = Path(d)
        for name in (*predict.INVENTORY, "full.tsv", "prefix.tsv", "matrix.bin"):
            base = WORK if name in {"alphabetic.tsv", "full.tsv", "prefix.tsv"} else OUT
            (stage / name).hardlink_to(base / name)
        for left in (True, False):
            predict.predict(stage, "matrix", prefix=left)
        extra(stage, "linked")
        for name in ("support", "match", "end"):
            (stage / f"{name}.matrix.tsv").replace(WORK / f"{name}.matrix.tsv")
    extra(OUT, "original")


if __name__ == "__main__":
    propose()
