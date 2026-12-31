"""Discover paired renderings from two lists of passages with no editorial keys."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from fractions import Fraction
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.editions.discover.bridges import read, save
from ai.training.editions.discover.common import compile_study, project
from ai.training.editions.discover.multiple import distant
from ai.training.editions.discover.write import spellings

if TYPE_CHECKING:
    from ai.training.editions.discover.common import Words

type Pair = tuple[int, int]
type Choice = dict[str, tuple[Fraction, str | None]]
CORE = ("first", "second", "third")
CONDITIONS = (
    *CORE,
    "topic",
    "opposite",
    "rotate",
    "divide",
    "unused",
    "forward",
    "backward",
    "order",
    "flat",
    "mirror",
    "words",
    "different",
    "letters",
)


def prepare(source: Path, projected: Path) -> tuple[list[Words], set[str]]:
    """Sort this edition alone and keep the full and projected texts in lockstep."""
    with source.open(encoding="utf-8") as f:
        rows = sorted(tuple(s.casefold().split()) for s in f)
    if not rows or not all(rows):
        raise ValueError("Expected nonempty token sequences")
    vocabulary: set[str] = set()
    with projected.open("w", encoding="utf-8") as f:
        for row in rows:
            words = project(row, "full", 0)
            vocabulary.update(words)
            print(*words, file=f)
    return rows, vocabulary


def inventories(
    left: Path, right: Path, out: Path
) -> tuple[list[Words], list[Words], set[str], set[str]]:
    """Keep generated files separate from either original inventory."""
    if any(source.resolve().is_relative_to(out.resolve()) for source in (left, right)):
        raise ValueError("Use a separate directory for the discovery output")
    out.mkdir(parents=True, exist_ok=True)
    a, u = prepare(left, out / "left.txt")
    b, v = prepare(right, out / "right.txt")
    return a, b, u, v


def letters(left: set[str], right: set[str]) -> set[tuple[str, str]]:
    """Find unique reciprocal best spelling changes under the old letter screen."""

    def offer(best: Choice, x: str, y: str, score: Fraction) -> None:
        if x not in best or score > best[x][0]:
            best[x] = (score, y)
        elif score == best[x][0]:
            best[x] = (score, None)

    a: Choice = {}
    b: Choice = {}
    for x, y in spellings(left, right):
        width = min(len(x), len(y))
        i = 0
        while i < width and x[i] == y[i]:
            i += 1
        j = 0
        while i + j < width and x[-j - 1] == y[-j - 1]:
            j += 1
        score = Fraction(i + j, max(len(x), len(y)))
        offer(a, x, y, score)
        offer(b, y, x, score)
    return {(x, y) for x, (_, y) in a.items() if y is not None and b[y][1] == x}


def compile_cpp(temp: Path, source: Path) -> Path:
    """Build a fresh auxiliary binary in the temporary work directory."""
    program = temp / source.stem
    subprocess.run(
        [
            "g++",
            "-O3",
            "-std=c++20",
            "-Wall",
            "-Wextra",
            "-Werror",
            source,
            "-o",
            program,
        ],
        check=True,
    )
    return program


def controls(temp: Path, out: Path, left: set[str], right: set[str]) -> None:
    """Give the same projected texts to each alternative alignment procedure."""
    links = read(out / "edge.words")
    save(out / "different.words", {(x, y) for x, y in links if distant(x, y)})
    save(out / "letters.words", letters(left, right))
    program = compile_cpp(temp, Path(__file__).with_name("controls.cpp"))
    subprocess.run([program, out / "left.txt", out / "right.txt", out], check=True)


def export(out: Path, name: str, left: list[Words], right: list[Words]) -> list[Pair]:
    """Export whole token sequences, with independent indices in a separate file."""
    pairs: list[Pair] = []
    with (out / f"{name}.rows").open(encoding="ascii") as f:
        for line in f:
            s, t, _ = line.split("\t", 2)
            i, j = int(s), int(t)
            if not 0 <= i < len(left) or not 0 <= j < len(right):
                raise ValueError("Index outside independent text")
            pairs.append((i, j))
    if pairs != sorted(set(pairs)):
        raise ValueError("Expected distinct pairs sorted by independent indices")
    if name != "backward" and len({i for i, _ in pairs}) != len(pairs):
        raise ValueError("Repeated left selection")
    if name != "forward" and len({j for _, j in pairs}) != len(pairs):
        raise ValueError("Repeated right selection")
    with (
        (out / f"{name}.ids").open("w", encoding="ascii") as ids,
        (out / f"{name}.tsv").open("w", encoding="utf-8") as texts,
    ):
        for i, j in pairs:
            print(i, j, sep="\t", file=ids)
            print(" ".join(left[i]), " ".join(right[j]), sep="\t", file=texts)
    return pairs


def discover(
    left: Path, right: Path, out: Path, *, core: bool = False
) -> dict[str, list[Pair]]:
    """Find partners at zero-based indices within independent full-token orders."""
    a, b, u, v = inventories(left, right, out)
    x, y = out / "left.txt", out / "right.txt"
    with tempfile.TemporaryDirectory(dir=out) as directory:
        temp = Path(directory)
        program = compile_study("discover", temp)
        with (out / "counts.txt").open("w", encoding="utf-8") as summary:
            subprocess.run([program, x, y, out], stdout=summary, check=True)
        if not core:
            controls(temp, out, u, v)
    names = CORE if core else CONDITIONS
    results = {name: export(out, name, a, b) for name in names}
    if not core:
        common = set(results["forward"]) & set(results["backward"])
        if sorted(common) != results["second"]:
            raise ValueError("Directed choices disagree with reciprocal output")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("left", type=Path)
    parser.add_argument("right", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--core", action="store_true")
    args = parser.parse_args()
    for method, rows in discover(
        args.left, args.right, args.out, core=args.core
    ).items():
        print(method, len(rows), sep="\t")
