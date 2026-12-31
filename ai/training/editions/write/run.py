"""Generate paired continuations while withholding every token after the opening."""

from __future__ import annotations

import argparse
import subprocess
from dataclasses import dataclass
from itertools import permutations
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus.editions.lookup import DEST, EDITIONS, rows

if TYPE_CHECKING:
    from collections.abc import Iterator

HERE = Path(__file__).parent
OUT = DEST / "write"
type Seq = tuple[str, ...]
WIDE = 6
END = "[End]"


def compile_program(out: Path = OUT) -> Path:
    """Build the alignment and writing code with a C++20 compiler."""
    out.mkdir(parents=True, exist_ok=True)
    exe = out / "experiment"
    with TemporaryDirectory(dir=out) as tmp:
        target = Path(tmp) / "experiment"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-O3",
                HERE / "experiment.cpp",
                "-o",
                target,
            ],
            check=True,
        )
        target.replace(exe)
    return exe


def text(line: Seq, *, words_only: bool) -> Seq:
    """Retain position order, optionally removing punctuation."""
    return tuple(w.casefold() for w in line if not words_only or w[0].isalnum())


def pairs(split: str, a: str, b: str, *, words_only: bool) -> Iterator[tuple[Seq, Seq]]:
    """Supply two editions only."""
    for r in rows(split, (a, b)):
        yield (
            text(r.text[a], words_only=words_only),
            text(r.text[b], words_only=words_only),
        )


def training(folder: Path, a: str, b: str, *, words_only: bool) -> Path:
    """Give the writers both whole training rows with no identifying fields."""
    source = folder / "train"
    with TemporaryDirectory(dir=folder) as tmp:
        staged = Path(tmp) / "source"
        with staged.open("w", encoding="utf-8") as f:
            for x, y in pairs("train", a, b, words_only=words_only):
                print(" ".join(x), " ".join(y), sep="\t", file=f)
        staged.replace(source)
    return source


@dataclass(frozen=True)
class Direction:
    """Keep one pair of editions, text projection and row selection together."""

    a: str
    b: str
    step: int = 1
    words_only: bool = False

    @property
    def name(self) -> str:
        """Separate subsamples and views of the text."""
        stem = self.a + "-" + self.b + ("-words" if self.words_only else "")
        return stem if self.step == 1 else f"{stem}-{self.step}"

    @property
    def folder(self) -> Path:
        """Give each direction its own temporary records."""
        return OUT / self.name

    def examples(self, split: str) -> Iterator[tuple[Seq, Seq]]:
        """Read the chosen renderings without supplying the address."""
        return pairs(split, self.a, self.b, words_only=self.words_only)

    def requests(self, split: str) -> Iterator[tuple[int, Seq, Seq, int]]:
        """Supply every nonempty beginning, including the last real Mass."""
        for i, (x, y) in enumerate(self.examples(split)):
            if i % self.step:
                continue
            for k in range(1, len(y) + 1):
                yield i, x, y, k

    def prepare(self, split: str) -> Path:
        """Expose no answer, verse ID or remaining length to the writer."""
        source = self.folder / f"{split}.requests"
        with source.open("w", encoding="utf-8") as f:
            for _, x, y, k in self.requests(split):
                print(" ".join(x), " ".join(y[:k]), sep="\t", file=f)
        return source

    def run(self, split: str, exe: Path) -> None:
        """Write a ledger using the same English training material on every request."""
        folder = self.folder
        folder.mkdir(exist_ok=True, parents=True)
        source = training(folder, self.a, self.b, words_only=self.words_only)
        requests = self.prepare(split)
        with TemporaryDirectory(dir=folder) as tmp:
            product = Path(tmp) / "output"
            with (
                requests.open(encoding="utf-8") as prompts,
                product.open("w", encoding="utf-8") as output,
                (folder / f"{split}.log").open("w", encoding="utf-8") as log,
            ):
                subprocess.run(
                    [exe, source], stdin=prompts, stdout=output, stderr=log, check=True
                )
            product.replace(folder / f"{split}.tsv")


def directions(
    a: str | None, b: str | None, step: int, *, words_only: bool
) -> Iterator[Direction]:
    """Run one declared direction or all ordered pairs."""
    if (a is None) != (b is None) or (a is not None and a == b) or step < 1:
        raise ValueError("Expected two different editions or none and a positive step")
    for first, second in permutations(EDITIONS, 2):
        if a is None or (a, b) == (first, second):
            yield Direction(first, second, step, words_only=words_only)


def arguments(doc: str | None) -> tuple[str, list[Direction]]:
    """Keep selection identical for generating and scoring."""
    parser = argparse.ArgumentParser(description=doc)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("a", choices=EDITIONS, nargs="?")
    parser.add_argument("b", choices=EDITIONS, nargs="?")
    parser.add_argument("--step", type=int, default=1)
    parser.add_argument("--words-only", action="store_true")
    o = parser.parse_args()
    return o.split, list(directions(o.a, o.b, o.step, words_only=o.words_only))


if __name__ == "__main__":
    part, tasks = arguments(__doc__)
    executable = compile_program()
    for task in tasks:
        print(part, task.name, flush=True)
        task.run(part, executable)
