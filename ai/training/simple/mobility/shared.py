"""Recompute the four possible partners on the same eligible population."""

from __future__ import annotations

import argparse
import subprocess
from collections import Counter
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.simple.mobility.corroborate import HERE, assignments
from ai.training.simple.mobility.train import HOME, OUT, SOURCE, encode, freeze, paired

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.simple.mobility.corroborate import Rival

PROGRAM = OUT / "common"
PAIRS = ((0, 1), (2, 3), (0, 3), (2, 1))
METRICS = ("shared", "fresh", "reversed", "opposite")
SCOPES = ("main", "different")
type Column = tuple[str, int, str, str, str, str]


def compile_counter(folder: Path) -> Path:
    """Build a four-term reader of page pairs."""
    with TemporaryDirectory(dir=folder) as tmp:
        target = Path(tmp) / "program"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                SOURCE / "common.cpp",
                "-o",
                target,
            ],
            check=True,
        )
        return target.replace(folder / "common")


def ask(path: Path, rivals: list[Rival]) -> None:
    """Give the reader only two rows of proposed partners per assignment."""
    with path.open("w", encoding="utf-8") as f:
        for q in rivals:
            print(*q.a, sep="\t", file=f)
            print(*q.b, sep="\t", file=f)


def unused_vocabulary(base: Path, rivals: list[Rival]) -> None:
    """Give unseen words IDs for lookup only, keeping the observed rows untouched."""
    needed = {word for r in rivals for t in (*r.a, *r.b) for word in t.split()}
    vocab = base / "words"
    with vocab.open(encoding="utf-8") as f:
        needed.difference_update(raw.rstrip("\n").split("\t")[1] for raw in f)
    with vocab.open("a", encoding="utf-8") as f:
        for word in sorted(needed):
            print(int(word.isalpha()), word, sep="\t", file=f)


def observation(corpus: str, rivals: list[Rival]) -> Path:
    """Measure both assignments together with one common set of unseen contexts."""
    target = HERE / f"common-{corpus}.tsv"
    with TemporaryDirectory(dir=HERE) as tmp:
        work = Path(tmp)
        ask(work / "four.tsv", rivals)
        base = OUT
        if corpus == "different":
            base = work
            encode(paired(HOME / "different", "paired"), base)
            unused_vocabulary(base, rivals)
        subprocess.run([PROGRAM, base, work / "four.tsv", work / "results"], check=True)
        (work / "results").replace(target)
    return target


def rank(values: list[int], exposure: list[int]) -> tuple[int, int]:
    """Prefer the larger sum of common counts, then independently of relative shares."""
    if len(values) != 4 or len(exposure) != 4:
        raise ValueError("Expected four alternatives")
    relative = [
        Fraction(n, max(1, exposure[i] + exposure[j]))
        for n, (i, j) in zip(values, PAIRS, strict=True)
    ]
    absolute = values[0] + values[1] - values[2] - values[3]
    margin = relative[0] + relative[1] - relative[2] - relative[3]
    return (absolute > 0) - (absolute < 0), (margin > 0) - (margin < 0)


def summaries(rows: list[int], q: Rival) -> Iterator[tuple[Column, int]]:
    """Read every direction and retain exposures, ties and exact count controls."""
    if len(rows) != 23:
        raise ValueError("Incomplete count record")
    _, reach, opposite, *rest = rows
    coverage = rest[:4]
    direction = "back" if opposite else "forward"
    admitted = ["all", "covered"] if all(coverage) else ["all"]
    for i, name in enumerate(METRICS, 1):
        totals = rank(rest[4 * i : 4 * i + 4], coverage)
        for scope in admitted:
            for unit, result in zip(("count", "share"), totals, strict=True):
                yield (q.kind, reach, direction, name, scope, unit), result


def aggregate(path: Path, rivals: list[Rival], output: Path) -> None:
    """Check complete groups of four before producing the table."""
    counts: dict[Column, Counter[int]] = {}
    expected = ((i, d, r) for i in range(len(rivals)) for d in (1, 2) for r in (0, 1))
    with path.open(encoding="utf-8") as f:
        for code, line in zip(expected, f, strict=True):
            row = list(map(int, line.split("\t")))
            if tuple(row[:3]) != code:
                raise ValueError("Missing observations")
            for key, v in summaries(row, rivals[row[0]]):
                counts.setdefault(key, Counter())[v] += 1
    with output.open("w", encoding="utf-8") as f:
        print(
            "sample",
            "distance",
            "direction",
            "metric",
            "scope",
            "unit",
            "wins",
            "ties",
            "losses",
            sep="\t",
            file=f,
        )
        for key, values in sorted(counts.items()):
            print(*key, values[1], values[0], values[-1], sep="\t", file=f)


def execute(reuse: list[str]) -> None:
    """Check the intact same-title pool and the independent different-title articles."""
    if len(reuse) != len(SCOPES):
        compile_counter(OUT)
    rivals = list(assignments(HERE / "rivals.tsv"))
    folder = HERE / "common"
    folder.mkdir(exist_ok=True)
    files = []
    for label in SCOPES:
        path = (
            HERE / f"common-{label}.tsv"
            if label in reuse
            else observation(label, rivals)
        )
        results = folder / f"{label}.tsv"
        aggregate(path, rivals, results)
        files.extend([path, results])
    freeze(folder, files)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reuse", action="append", choices=SCOPES, default=[])
    args = parser.parse_args()
    execute(args.reuse)
