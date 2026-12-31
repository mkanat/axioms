"""Visit every aligned occurrence without giving the counter any target words."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT, Index
from ai.training.long_origins.audit import records
from ai.training.long_origins.origins import document_ends
from ai.training.long_origins.study import OUT

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

WORK = OUT / "exhaustive"
CORPORA = {"wiki": ("wiki",), "pg19": ("starts", "interior")}
RULES = ("nearest", "run", "veto", "reverse", "rotate")


class Choices(NamedTuple):
    """One choice per rule and the additional width of the original-order extension."""

    nearest: int
    run: int
    veto: int
    reverse: int
    rotate: int
    extra: int


class Comparison(NamedTuple):
    """Every original answer and a replay without the cap."""

    width: int
    size: int
    capped: Choices
    full: Choices


def read(path: Path) -> Iterator[Comparison]:
    """Read results in exactly the same order as the prompts."""
    with path.open(encoding="utf-8") as stream:
        for row in stream:
            width, size, *pairs = map(int, row.split())
            yield Comparison(width, size, Choices(*pairs[:6]), Choices(*pairs[6:]))


def compile_counter(folder: Path) -> Path:
    """Build the native integer counter in the working directory."""
    exe = folder / "count"
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-O3",
            Path(__file__).with_name("count.cpp"),
            "-o",
            exe,
        ],
        check=True,
    )
    return exe


def prepare(folder: Path, ends: list[int], prompts: Iterable[list[int]]) -> None:
    """Pass only training document boundaries and the input Masses in order."""
    (folder / "ends").write_text(" ".join(map(str, ends)), encoding="utf-8")
    with (folder / "prefixes").open("w", encoding="utf-8") as f:
        for prefix in prompts:
            print(len(prefix), *prefix, file=f)


def compare(exe: Path, folder: Path, index: Path, withheld: set[int] | None) -> Path:
    """Keep the right-context sensitivity check separate from the primary calculation."""
    inputs = [exe, index, folder / "ends", folder / "prefixes"]
    target = folder / ("ordinary" if withheld is None else "withdrawn")
    args = [*inputs, target]
    if withheld is not None:
        exclude = folder / "exclude"
        exclude.write_text(" ".join(map(str, sorted(withheld))), encoding="utf-8")
        args.append(exclude)
    subprocess.run(args, check=True)
    return target


def setup(corpus: str, folder: Path, index: Path) -> None:
    """Encode the original openings, including a distinct ID for an unknown Mass."""
    table = Index(index)
    prepare(
        folder,
        document_ends(corpus, table),
        (
            table.encode(r["prompt"].split())
            for name in CORPORA[corpus]
            for r in records(OUT / f"{name}.txt")
        ),
    )


def run(corpora: list[str], *, mode: str) -> None:
    """Replay the original study, reading the removal list only for the second pass."""
    WORK.mkdir(parents=True, exist_ok=True)
    exe = compile_counter(WORK)
    for corpus in corpora:
        folder = WORK / corpus
        folder.mkdir(exist_ok=True)
        index = ROOT / corpus / "index"
        setup(corpus, folder, index)
        if mode != "withdrawn":
            print(corpus, "ordinary", flush=True)
            compare(exe, folder, index, None)
        if mode != "ordinary":
            omit = {
                int(word)
                for name in CORPORA[corpus]
                for word in (OUT / f"{name}.omit").read_text(encoding="utf-8").split()
            }
            print(corpus, len(omit), "withdrawn", flush=True)
            compare(exe, folder, index, omit)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", nargs="+", choices=tuple(CORPORA))
    parser.add_argument(
        "--mode", choices=("both", "ordinary", "withdrawn"), default="both"
    )
    args = parser.parse_args()
    run(args.corpus, mode=args.mode)
